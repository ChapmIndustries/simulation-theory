"""AC-1. PYTHONPATH=src python experiments/rphase_ledger_chain.py [--output NEW_DIR]."""

from __future__ import annotations

import argparse
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns, process_time_ns

from simtheory import ledger as L
from simtheory import rphase_audit as A
from simtheory import rphase_ledger as R
from simtheory.contracts.rational_phase_walk import (
    FULL,
    Orbit,
    RationalPhaseWalk as State,
    Site,
    nearest_even,
)
from simtheory.verify_tool import format_block

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "runs/2026-12-26_rphase_ledger_REGISTRATION.md"
FROZEN = "e87c52de7a36a09ac46006fe4dc195dc5c9b38b590f1c20dcb4c07483a0eae4a"
LAW_SHA = "d8386d4686f44763a20f98e5a9f84e680381c89acec5cef843283c9d9f830723"
T, SHORT, TRIALS = 1000, 8, 4096


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def freeze(path: Path = PLAN) -> None:
    require(sha256(path.read_bytes()).hexdigest() == FROZEN, "registration mismatch")
    contract = ROOT / "src/simtheory/contracts/rational_phase_walk.py"
    require(sha256(contract.read_bytes()).hexdigest() == LAW_SHA, "changed contract")


def beacon(label: str) -> bytes:
    return sha256(("AC-1/" + label).encode("ascii")).digest()


def elapsed(label: str, start: int) -> None:
    print(f"{label}_ns={perf_counter_ns() - start}", file=sys.stderr, flush=True)


def bounds(q: int) -> tuple[int, int]:
    """Both exact inclusive tails for p=1/q must reach 1/6000."""
    total = q**TRIALS
    mass = (q - 1)**TRIALS
    below = 0
    accepted = []
    for c in range(TRIALS + 1):
        if 6000 * min(below + mass, total - below) >= total:
            accepted.append(c)
        below += mass
        mass = mass * (TRIALS - c) // ((c + 1) * (q - 1))
    require(below == total, "bad binomial recurrence")
    return min(accepted), max(accepted)


def reference(pin: A.Pin, salt: bytes, m: int, k: int) -> tuple[A.Sample, ...]:
    """Literal shrinking arrays, independently framed draws, no production sampler."""
    def choose(pool: list[int], count: int, axis: bytes, extra: bytes = b"") -> list[int]:
        ans: list[int] = []
        counter = 0
        while len(ans) < count:
            msg = b"AC-1/" + axis + pin.publication + salt + extra + counter.to_bytes(8, "little")
            counter += 1
            quot, j = divmod(int(sha256(msg).hexdigest(), 16), len(pool))
            if quot == 2**256 // len(pool):
                continue
            ans.append(pool[j])
            pool[j] = pool[-1]
            pool.pop()
        return ans

    heights = sorted(choose(list(range(1, pin.length + 1)), m, b"H"))
    return tuple(A.Sample(h, tuple(choose(list(range(16)), k, b"C", h.to_bytes(8, "little")))) for h in heights)


def negate(site: Site) -> Site:
    a, b, c, d = ((-x, -y) for x, y in site)
    return a, b, c, d


def corrupt(state: State, vector: bytes, j: int) -> bytes:
    opposite = negate(state.site(j % 4, j // 4))
    forged = vector[:32*j] + A.cell(state.t, j, opposite) + vector[32*(j+1):]
    require(forged != vector, "unchanged site")
    return forged


def anchor(blocks: Sequence[L.Block], rows: Sequence[bytes]) -> A.Pin:
    tip = blocks[-1].hash()
    return A.Pin(blocks[0].state_root, len(rows), tip, A.commitment(tip, rows))


def trials(
    raw: bytes, headers: Sequence[L.Block], states: Sequence[bytes], vectors: Sequence[bytes],
    manifest: Sequence[bytes],
) -> None:
    t = SHORT
    honest = R.read_snapshot(states[t], headers[t])
    for arm, m, q in (("cell", 8, 4), ("joint", 2, 16), ("orbit", 2, 4)):
        low, high = bounds(q)
        trace = sha256()
        hits = 0
        for i in range(TRIALS):
            j = i % 16
            blocks = list(headers[:t + 1])
            if arm == "orbit":
                fake = replace(honest, orbit=Orbit(negate(honest.orbit.psi)))
                blocks[t] = replace(blocks[t], state_root=fake.state_root())
                require(blocks[t] != headers[t], "unchanged orbit")
                vec = A.expand(fake)
            else:
                vec = corrupt(honest, vectors[t - 1], j)
            rows = [*manifest[:t - 1], A.row(blocks[t], vec)]
            require(rows[-1] != manifest[t - 1], "unchanged row")
            fixed = anchor(blocks, rows)
            salt = beacon(f"{arm}/{i}")
            plan = reference(fixed, salt, m, 4)
            require(A.draw(fixed, salt, m, 4) == plan, "draw mismatch")
            expected = any(r.height == t and (arm == "orbit" or j in r.sites) for r in plan)
            opened: list[int] = []

            def get(h: int, last: bytes = vec, log: list[int] = opened) -> A.Opening:
                log.append(h)
                return A.Opening(states[h - 1], last if h == t else vectors[h - 1])

            caught = False
            try:
                got = A.audit(raw, blocks, rows, fixed, salt, m, 4, get)
                require(got == plan, "wrong actual sample")
            except R.ReplayMismatch:
                require(arm == "orbit" and opened[-1] == t, "unexpected native mismatch")
                caught = True
            except A.SampleMismatch as exc:
                require(arm != "orbit" and (exc.height, exc.site) == (t, j), "wrong cell detection")
                caught = True
            require(opened == [r.height for r in plan] and caught == expected, f"unexpected verdict {arm}/{i}")
            hits += int(caught)
            trace.update(fixed.publication + salt + bytes([caught]))
            for result in plan:
                trace.update(bytes([result.height, *result.sites]))
            if arm == "cell" and i == 0:
                try:
                    A.audit(raw, blocks, rows, fixed, salt, t, 16, get)
                except A.SampleMismatch as exc:
                    require((exc.height, exc.site) == (t, j), "census location")
                else:
                    raise RuntimeError("census missed false cell")
        print(f"{arm} m={m} k=4 p=1/{q} hits={hits}/{TRIALS} gate={low}..{high} trace={trace.hexdigest()}")
        require(low <= hits <= high, arm + " outside registration")


def cli(raw: bytes, blocks: Sequence[L.Block], stream: bytes) -> None:
    with TemporaryDirectory() as scratch:
        path = Path(scratch) / "base.bin"
        path.write_bytes(raw)
        root = blocks[0].state_root.hex()
        cmd = [sys.executable, "-m", "simtheory.verify_tool", "--verify", "--rphase", str(path), root]
        start = perf_counter_ns()
        ok = subprocess.run(cmd, input=stream, capture_output=True, check=False)
        elapsed("cli", start)
        require((ok.returncode, ok.stdout, ok.stderr) == (0, b"ok 1000\n", b""), f"CLI {ok!r}")
        lines = stream.splitlines(keepends=True)
        fake = replace(blocks[8], state_root=L.ZERO32)
        lines[8] = (format_block(fake) + "\n").encode()
        bad = subprocess.run(cmd, input=b"".join(lines), capture_output=True, check=False)
        require((bad.returncode, bad.stdout, bad.stderr) == (4, b"reject 8\n", b""), "false CLI acceptance")
        wrong = subprocess.run([*cmd[:-1], "00"*32], input=stream, capture_output=True, check=False)
        require(wrong.returncode == 2 and not wrong.stdout, "false CLI anchor")
        print("cli=ok 1000 rehashed=reject 8 wrong_genesis_exit=2")


def check_history(chain: R.Chain, history: list[State]) -> list[bytes]:
    require(len(history) == len(chain.blocks) == T + 1, "length")
    snapshots = []
    for t, (a, b) in enumerate(zip(history, chain.blocks, strict=True)):
        require((a.s, a.Q, a.p, a.mode, a.t, b.height) == (1, 1 << 30, 17, FULL, t, t), "XB-3 settings")
        require(a.L.bit_length() == 1 + 62*t and a.B == a.L**2 << (17+t), "scale")
        require(a.W + a.U**2 == (a.B >> 17)**2 and a.I == -a.current[0], "accounts")
        require(a.state_root() == b.state_root and len(b.encode()) == 148, "header")
        data = R.snapshot_bytes(a)
        require(R.read_snapshot(data, b) == a, "checkpoint round trip")
        snapshots.append(data)
    require(nearest_even(-355 * history[0].Q, 904 * history[0].B) == -3217, "first bin")
    require(history[1].current == (0, 0) and history[2].current[0] > 0, "early flux")
    return snapshots


def run(directory: Path) -> None:
    freeze()
    print("AC-1 registration_sha256=" + FROZEN)
    start = perf_counter_ns()
    initial = State.start(1, 1 << 30, 17, FULL)
    raw = R.genesis_bytes(initial)
    chain = R.Chain.start(initial)
    history = [initial]
    for _ in range(T):
        chain.advance()
        history.append(chain.world)
    elapsed("build", start)
    blocks = chain.blocks
    start = perf_counter_ns()
    states = check_history(chain, history)
    elapsed("checks_and_snapshot_roundtrips", start)
    start = perf_counter_ns()
    vectors = [A.expand(s) for s in history[1:]]
    rows = [A.row(b, vec) for b, vec in zip(blocks[1:], vectors, strict=True)]
    pin = anchor(blocks, rows)
    elapsed("sidecar", start)
    print(f"law={blocks[0].ruleset:#x} genesis={pin.genesis_root.hex()}")
    print(f"height={T} state={blocks[-1].state_root.hex()} tip={pin.tip_hash.hex()}")
    print(f"publication={pin.publication.hex()}")
    print("height L_bits L_bytes root_preimage_bytes")
    for h in (0, 1, 2, 8, 100, 250, 500, 750, T):
        bits = history[h].L.bit_length()
        print(h, bits, (bits + 7)//8, len(states[h]))
    lines = [(format_block(b) + "\n").encode("ascii") for b in blocks]
    stream = b"".join(lines)
    require(all(len(line) == 141 + len(str(t)) for t, line in enumerate(lines)), "line sizes")
    require(len(stream) == 144035 and len(raw) == 20, "packet prediction")
    print(f"binary_header=148 binary_all={148 * len(blocks)} text_all={len(stream)}")
    print(f"snapshot_children={sum(map(len, states[1:]))} snapshot_parents={sum(map(len, states[:-1]))}")
    files = {"base.hex": (raw.hex() + "\n").encode(), "base.chain": stream,
             "rows.hex": b"".join((r.hex() + "\n").encode() for r in rows)}
    print("genesis_bin_sha256=" + sha256(raw).hexdigest())
    for name, payload in files.items():
        print(f"{name} bytes={len(payload)} sha256={sha256(payload).hexdigest()}")
    cpu = process_time_ns()
    start = perf_counter_ns()
    result = R.replay(R.read_genesis(raw, pin.genesis_root), blocks)
    used = process_time_ns() - cpu
    elapsed("replay", start)
    print(f"replay_cpu_ns={used}", file=sys.stderr, flush=True)
    require(result == history[-1], "replay mismatch")

    def opening(h: int) -> A.Opening:
        return A.Opening(states[h - 1], vectors[h - 1])

    for label, m in (("benchmark", 16), ("honest", T)):
        salt = beacon(label)
        cpu = process_time_ns()
        start = perf_counter_ns()
        plan = A.audit(raw, blocks, rows, pin, salt, m, 4, opening)
        used = process_time_ns() - cpu
        elapsed(label, start)
        print(f"{label}_cpu_ns={used}", file=sys.stderr, flush=True)
        require(plan == reference(pin, salt, m, 4), "honest challenge")
        parents = sum(len(states[s.height - 1]) for s in plan)
        print(f"{label} transitions={m} cells={m * 4} parent_bytes={parents} vector_bytes={m * 512}")
        if m == 16:
            print("selected=" + ",".join(str(s.height) for s in plan))
    cli(raw, blocks, stream)
    start = perf_counter_ns()
    trials(raw, blocks, states, vectors, rows)
    elapsed("trials", start)
    require(sum(map(len, files.values())) < 3_000_000, "packet budget")
    for name, payload in files.items():
        (directory / name).write_bytes(payload)
    print("PASS AC-1 chain, replay, CLI, honest audits, census, 12288 tamper trials")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="publish in a new directory")
    args = parser.parse_args()
    if args.output is not None:
        args.output.mkdir(parents=True, exist_ok=False)
        run(args.output)
    else:
        with TemporaryDirectory() as tmp:
            run(Path(tmp))


if __name__ == "__main__":
    main()
