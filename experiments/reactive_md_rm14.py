"""RM-14. Capture all admitted fine frames without modifying PEROXIDE.

Run from repo root with PYTHONPATH=src:.  The disposable, deterministic
binary stream contains positions and synchronized R+J in permanent ID
order. The accepted ledger still stores staggered integers. Negative
ticks denote additional post-redraw views at the same position.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from simtheory import rm14_core as core
from simtheory.rm14_core import PACKET, PERIODS, REG, SEEDS, TARGET, Movie, check, lift, start  # noqa: F401 (re-export)
from simtheory.rm14_core import validate as validate
from simtheory.rm14_core import Row, _parameters, native_forces, observe, run  # noqa: F401 (re-export)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("period", type=int, choices=PERIODS)
    parser.add_argument("seed", type=int, choices=(*SEEDS, core.PILOT, *core.MATCH_SEEDS, *core.EQUIP_SEEDS))
    parser.add_argument("--rm22", action="store_true", help="use the species-resolved radial bath")
    parser.add_argument("--rm18", action="store_true", help="use the registered matched-temperature design")
    parser.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    parser.add_argument("--target", type=int, default=TARGET, help="stop early (RM-16 prefix replay); not with --rm18")
    args = parser.parse_args()
    check(not (args.rm18 and args.target != TARGET), "target")
    run(args.period, args.seed, args.work / f"{args.period}-{args.seed}", args.checkpoint, matched=args.rm18,
        target=args.target, equip=args.rm22)


if __name__ == "__main__":
    main()
