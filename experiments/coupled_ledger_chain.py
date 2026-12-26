"""YC-1. Run with PYTHONPATH=src. Use --output NEW_DIRECTORY to publish replay inputs."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from simtheory import coupled_ledger as CL
from simtheory import coupled_pos as CP
from simtheory import ledger as L
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import Links, rotate
from simtheory.verify_tool import format_block

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-26_coupled_ledger_REGISTRATION.md"
DIGEST = "966b2b4edc26a5e65be2d6823c93db66f67c0254e2f944e7577bf2f64a1bad3a"


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise RuntimeError(reason)


def targets() -> list[tuple[str, int, str]]:
    raw = PLAN.read_bytes()
    require(sha256(raw).hexdigest() == DIGEST, "YC-1 registration digest")
    cases = [line.split() for line in raw.decode("utf-8").splitlines()[-4:]]
    return [(name, int(n), tip) for name, n, tip in cases]


def random_state() -> ClosedBlock:
    """Seeded separable input. Dynamics here use only the native closed contract."""

    def b(tag: str, i: int) -> int:
        return sha256(f"YC-1/{tag}/{i}".encode()).digest()[0]

    em = EMState.vacuum(7, 5, RULESET_PLASMA)
    plus, minus = {}, {}
    chi = tuple(tuple(b("chi", x + 7 * y) % 4 for x in range(7)) for y in range(5))
    for y in range(5):
        for x in range(7):
            i = x + 7 * y
            em.pos[y][x] = em.neg[y][x] = MASS
            em.px[y][x], em.py[y][x] = 4 * (b("px", x) - 128), 4 * (b("py", y) - 128)
            u = (1 + b("rx", x) % 32, 0)
            v = (1 + b("ry", y) % 32, 0)
            plus[x, y] = (rotate(u, b("e", i)), rotate(v, b("n", i)), ZERO, ZERO)
            minus[x, y] = (ZERO, ZERO, rotate(u, b("w", i)), rotate(v, b("s", i)))
    return ClosedBlock.start(em, plus, minus, units=4, links=Links.from_em(em).gauge(chi))


def initial(name: str) -> CL.State:
    if name == "random":
        return random_state()
    require(name in ("packet", "charged", "sheet"), "unknown case")
    rows = range(15) if name == "sheet" else [6]
    cells = {(4, y): ((1, 0), ZERO, ZERO, ZERO) for y in rows}
    return BackreactingBlock.start(EMState.vacuum(15, 15, RULESET_PLASMA), cells, units=0 if name == "packet" else 1024)


def terminal_test(chain: CL.Chain) -> None:
    tip = chain.world
    old = chain.blocks.copy()
    try:
        chain.advance()
    except L.InvalidBlock as e:
        require("divisible" in str(e), "wrong terminal rejection")
    else:
        raise RuntimeError("accepted tick seven")
    require(chain.world is tip and chain.blocks == old and tip.state_root() == old[-1].state_root, "partial commit")


def audit(chain: CL.Chain, history: list[CL.State], name: str, beacon: bytes) -> None:
    tip = chain.blocks[-1]
    h = CP.pick_height(tip, beacon)
    parent = history[h - 1]
    start = perf_counter_ns()
    result = CP.recheck(parent, chain.blocks[h - 1], chain.blocks[h])
    local_ns = perf_counter_ns() - start
    start = perf_counter_ns()
    bound = CP.spot_check(parent, chain.blocks, tip, beacon)
    elapsed = perf_counter_ns() - start
    require(result == bound == history[h], "spot disagreement")
    fake = replace(chain.blocks[h], state_root=L.ZERO32)
    try:
        CP.recheck(parent, chain.blocks[h - 1], fake)
    except L.InvalidBlock:
        pass
    else:
        raise RuntimeError("spot accepted false root")
    em = parent.em
    print(
        f"{name} beacon={beacon.hex()} sampled={h} sites={em.width * em.height} suffix_headers={tip.height - h + 2} "
        f"recheck_ns={local_ns} bound_check_ns={elapsed}",
        file=sys.stderr,
    )


def run(name: str, n: int, target: str, directory: Path) -> None:
    src = initial(name)
    chain = CL.Chain.start(src)
    history = [chain.world]  # demonstration host only, never supplied to the verifier
    start = perf_counter_ns()
    for t in range(1, n + 1):
        chain.advance()
        history.append(chain.world)
        if name == "charged":
            require(chain.world.em.ex[5 + t][4] == -(1024 // 4 ** (t - 1)), "front")
    build_ns = perf_counter_ns() - start
    tip = chain.blocks[-1]
    require(tip.height == n and len(chain.blocks) == n + 1 and tip.state_root.hex() == target, "registered tip " + name)
    if name == "charged":
        terminal_test(chain)
    if isinstance(src, ClosedBlock) and isinstance(chain.world, ClosedBlock):
        a = chain.world.accounts
        require(a.w_plus != a.w_minus and a.w_plus != 0 and a.w_minus != 0 and a.plasma == 0, "work")
        require(a.support_x != 0 and a.support_y != 0 and chain.world.totals() == src.origin, "momentum or energy")
        require(chain.world.plus.links != src.plus.links, "links")
    audit(chain, history, name, os.urandom(32))  # public post-commit draw, no effect on chain or stdout
    start = perf_counter_ns()
    replayed = CL.replay(src, chain.blocks)
    replay_ns = perf_counter_ns() - start
    require(replayed == chain.world, "tip replay")
    genesis = directory / (name + ".bin")
    path = directory / (name + ".chain")
    genesis.write_bytes(CL.genesis_bytes(src))
    path.write_bytes("".join(format_block(b) + "\n" for b in chain.blocks).encode("ascii"))
    anchor = src.state_root().hex()
    args = [sys.executable, "-m", "simtheory.verify_tool", "--verify", "--coupled", str(genesis), anchor]
    data = path.read_bytes()
    start = perf_counter_ns()
    ok = subprocess.run(args, input=data, capture_output=True)
    cli_ns = perf_counter_ns() - start
    require((ok.returncode, ok.stdout, ok.stderr) == (0, f"ok {n}\n".encode(), b""), f"CLI {ok!r}")
    lines = data.splitlines(keepends=True)
    lines[1] = (format_block(replace(chain.blocks[1], state_root=L.ZERO32)) + "\n").encode()
    bad = subprocess.run(args, input=b"".join(lines), capture_output=True)
    require((bad.returncode, bad.stdout, bad.stderr) == (4, b"reject 1\n", b""), "CLI forgery")
    print(f"{name} ns/block build={build_ns // n} replay={replay_ns // n} cli={cli_ns // n}", file=sys.stderr)
    print(f"{name} law={tip.ruleset:#x} genesis={anchor}")
    print(f"ok {n} tip={target} hash={tip.hash().hex()}")
    print(f"sha256 bin={sha256(genesis.read_bytes()).hexdigest()} chain={sha256(data).hexdigest()}")
    if name == "charged":
        print("Ex(4,11)=-1 tick=7 rejected atomically")
    if isinstance(chain.world, ClosedBlock):
        print(chain.world.accounts)
        print(f"origin={chain.world.origin}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="preserve genesis and chain files in a new directory")
    args = parser.parse_args()
    cases = targets()
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        if args.output is not None:
            directory = args.output
            directory.mkdir(parents=True, exist_ok=False)
        print(f"YC-1 registration SHA-256 {DIGEST}")
        for name, n, target in cases:
            run(name, n, target, directory)
        print("PASS 4 tips | 2206 transitions | 4 replay pairs | 4 sampled blocks | 4 CLI forgeries rejected")


if __name__ == "__main__":
    main()
