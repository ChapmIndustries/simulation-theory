"""NC descriptive k=16 sweep. Enter through the registered watcher runner."""

from __future__ import annotations

import random
import zlib
from hashlib import sha256
from statistics import median
from time import process_time_ns as cpu

from simtheory import em_ledger
from simtheory import em_spot as spot
from simtheory import replica_core as rr
from simtheory import sampled_challenge as lc
from simtheory.challenge_wire import emit, unframe
from simtheory.contracts.lattice_em import EMState
from simtheory.replica_core import require


def initial(s: int, a: int) -> EMState:
    state = EMState.vacuum(s, s)
    rng = random.Random(f"NC/density/{s}")
    for i in rng.sample(range(s*s), a*s*s//1024):
        raw = sha256(f"NC/bz/{s}/{i}".encode("ascii")).digest()
        state.bz[i//s][i % s] = 1 + int.from_bytes(raw[:2], "little")
    return state


class VacuumReplica(rr.Replica):
    """Change only the trusted initial fixture. Inherit Replica.decide verbatim."""

    def __init__(self, state: EMState):
        self.world = state.copy()
        self.tip = em_ledger.genesis(self.world)
        self.image = rr.snapshot(self.world)


def provisional(gate: lc.FullCheckpoint, old: spot.Tree, new: spot.Tree,
                child: spot.Tip, nonce: bytes) -> tuple[int, int]:
    window = lc.Window(gate, 3, 16, draw=lambda n: nonce[:n])
    header = rr.frame(child.encode())
    start = cpu()
    request = rr.frame(window.begin(unframe(header)))
    elapsed = cpu() - start
    proof = rr.frame(lc.serve(old, new, child, unframe(request)))
    start = cpu()
    ok = window.answer(unframe(proof))
    reply = rr.frame((b"P" if ok else b"R") + window.head.hash())
    elapsed += cpu() - start
    require(ok and unframe(reply) == b"P" + child.hash(), "provisional receipt mismatch")
    require(window.canonical is gate and window.pending == (lc.Pending(child, 3),), "early promotion")
    return elapsed, len(header) + len(proof)


def measure(s: int, a: int) -> tuple[bool, bool]:
    state = initial(s, a)
    chain = em_ledger.Chain.start(state)
    replica = VacuumReplica(state)
    gate = lc.FullCheckpoint(state)
    old = spot.Tree(state)
    require(spot.genesis(old) == gate.tip and chain.blocks[0] == gate.flat == replica.tip, "genesis mismatch")
    block = chain.advance()
    new = spot.Tree(chain.world, old)
    child = spot.successor(gate.tip, new)
    truth = rr.snapshot(chain.world)
    full = rr.frame(b"B" + block.encode() + rr.delta(rr.snapshot(state), truth))
    start = cpu()
    response = rr.frame(replica.decide(unframe(full)))
    full_ns = cpu() - start
    require(unframe(response) == rr.receipt(block) and replica.tip == block
            and replica.image == truth and replica.world == chain.world, "full replay mismatch")
    sample_ns: list[int] = []
    sample_B: list[int] = []
    for j in range(9):
        nonce = sha256(f"NC/k16/{s}/{a}/{j}".encode("ascii")).digest()
        elapsed, size = provisional(gate, old, new, child, nonce)
        sample_ns.append(elapsed)
        sample_B.append(size)
    emit(kind="density", s=s, a=a, changed=new.changed, full_ns=full_ns, full_B=len(full),
         sample_ns=sample_ns, sample_B=sample_B, child=child.hash().hex())
    return median(sample_B) < len(full), 10 * median(sample_ns) <= full_ns


def run() -> bool:
    for a in (0, 1, 4, 16, 64, 256, 1024):
        rows = {s: measure(s, a) for s in (32, 64, 128, 256, 512)}
        emit(kind="crossover", a=a, zlib=zlib.ZLIB_RUNTIME_VERSION,
             first_fewer_bytes=next((s for s, (less, _) in rows.items() if less), None),
             first_10x_cpu=next((s for s, (_, gain) in rows.items() if gain), None))
    return True
