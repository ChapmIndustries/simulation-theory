"""HD reproduction from the repository root. Run with PYTHONPATH=src:."""

import argparse
import sys
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import numpy as np

from experiments import walk_radiate9 as xb
from simtheory import ledger as L
from simtheory import radiate_ledger as R
from simtheory.contracts.walk_radiate import Radiator
from simtheory.contracts.walk_waves import require
from simtheory.verify_tool import format_block

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-27_radiate_ledger_REGISTRATION.md"
PIN = "6cdfa53f92df043b10ded1c50fb901e2bfa41095fcc29d34ad8cf310245b0daf"
# Printed ON checks in runs/2026-12-27_walk_radiate9.md. These are
# observations only. No floating value is passed to the ledger.
CHECKS = {
    16: (1099510193681, 11, "-0.56908685466 0.21918924718 +2.72549481684 -2.70961501328"),
    32: (1099511862742, 16, "-0.40634945960 0.09535566497 +1.98033852870 -1.98312828694"),
}
# Supplemental comparison derived from the archived GC integer worksheet.
# See CONTRACT_RadiatingWalkLedger_v0.1 for the reconstruction.
ACCOUNTS = {
    16: "215e0a96473e221be16ae2d1569c93bc5253bf33effddc05cb02120b511a7d65",
    32: "7f575d7b1863eb5e235266d5b66e78b47efd6c4a4474154518ff693de8d2527f",
}
TICKS = 32


def seam() -> R.State:
    launch = np.zeros((4, 16, 16, 8), dtype=object)
    launch[:, 15, 15, 0] = (-5, 5, 5, 5)
    launch[2, 15, 1, 4] = 2
    launch[0, 0, 14, 0] = -1
    return R.State.start(16, 16, 1, True, launch)


def emit(path: Path) -> None:
    chain = R.Chain.start(seam())
    with path.open("xb") as f:
        f.write(R.genesis_bytes(chain.world))
    print(format_block(chain.blocks[0]))
    for _ in range(TICKS):
        print(format_block(chain.advance()))


def trajectory(q: int) -> None:
    xb.freeze()
    expected_d, expected_first, printed = CHECKS[q]
    initial = R.State.start(q, xb.SIZE, 0, True, xb.launch(q))
    chain = R.Chain.start(initial)
    token = R.genesis_bytes(initial)
    anchor = chain.blocks[0].state_root
    bare = Radiator(q, xb.SIZE, 0, True)
    direct = bare.start(xb.launch(q))
    require(direct.d == expected_d, "launch norm")
    print(f"XB-9 ON gauge=A q={q} n={xb.SIZE} d0={direct.d} token_sha256={sha256(token).hexdigest()}")
    first = 0
    accounts = sha256()
    for t in range(TICKS + 1):
        if t:
            chain.advance()
            direct = bare.step(direct)
        block = chain.blocks[t]
        s = chain.world.slice
        for vector in (s.k, s.field, s.support, s.total):
            accounts.update((" ".join(map(str, vector)) + "\n").encode("ascii"))
        require(R.State(q, xb.SIZE, 0, True, direct).state_root() == block.state_root, f"bare mismatch at {t}")
        if not first and not np.array_equal(direct.links, bare.bias):
            first = t
        print(t, block.state_root.hex(), flush=True)
        if t == 31:
            k, re, h, support = xb.account(chain.world.slice)
            row = f"{k:+.11f} {1 - re:.11f} {h:+.11f} {support:+.11f}"
            require(row == printed, "XB-9 ON accounts at tick 31")
            print("K 1-Re H_excess support (t=31)", row)
    require(first == expected_first, "link switch")
    require(accounts.hexdigest() == ACCOUNTS[q], "archived XB-9b energy records")
    print("GC exact KHST t=0..32", accounts.hexdigest(), flush=True)
    tip = R.replay(R.read_genesis(token, anchor), chain.blocks)
    require(R.snapshot_bytes(tip) == R.snapshot_bytes(chain.world), "replay tip mismatch")
    print(
        f"PASS bare_roots={TICKS + 1} replay={tip.slice.t} first_link={first} tip_hash={chain.blocks[-1].hash().hex()}"
    )


def benchmark() -> None:
    initial = seam()
    law = Radiator(16, 16, 1, True)
    samples: dict[str, list[int]] = {"bare": [], "produce": [], "verify": []}
    for trial in range(-1, 5):
        chain = R.Chain.start(initial)
        direct = initial.slice
        checked = initial
        order = ("bare", "produce", "verify") if trial % 2 == 0 else ("produce", "bare", "verify")
        for name in order:
            start = perf_counter_ns()
            if name == "bare":
                for _ in range(TICKS):
                    direct = law.step(direct)
            elif name == "produce":
                for _ in range(TICKS):
                    chain.advance()
            else:
                for i in range(TICKS):
                    checked = L.validate(checked, chain.blocks[i], chain.blocks[i + 1])
            elapsed = perf_counter_ns() - start
            if trial >= 0:
                samples[name].append(elapsed)
        require(
            checked.state_root()
            == R.State(16, 16, 1, True, direct).state_root()
            == chain.world.state_root()
            == chain.blocks[-1].state_root,
            "timing tip mismatch",
        )
    print(f"Python={sys.version.split()[0]} numpy={np.__version__} n=q=16 gauge=B ON ticks={TICKS} warmups=1 pairs=5")
    base = median(samples["bare"]) / TICKS
    for name, ns in samples.items():
        per = median(ns) / TICKS
        print(name, "totals_ns", *ns)
        print(f"{name} median_ms/tick={per / 1e6:.6f} added_ms/tick={(per - base) / 1e6:.6f} ratio={per / base:.4f}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--xb9", type=int, choices=(16, 32))
    group.add_argument("--emit", type=Path, metavar="NEW_GENESIS_FILE")
    group.add_argument("--bench", action="store_true")
    args = parser.parse_args()
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "HD registration drift")
    if args.emit is not None:
        emit(args.emit)
    elif args.bench:
        benchmark()
    else:
        trajectory(args.xb9)


if __name__ == "__main__":
    main()
