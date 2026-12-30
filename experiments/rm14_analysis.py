"""Off-ledger RM-14. Deterministic per-cell analysis followed by paired scoring.

The optional --detail mode retains one TSV line for every HOO observation,
including pre/post views of real redraws. Default output retains the digest,
episode table and redraw histories instead. Binary frame p holds R+J already.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from simtheory.rm14_analysis import (  # noqa: E402
    CELLS,
    analyse,
    check,
    score,
    Row as Row,
    Tracker as Tracker,
    endpoints as endpoints,
    forecast as forecast,
    histogram as histogram,
    packets as packets,
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("work", type=Path)
    ap.add_argument("--cell", type=int, nargs=2)
    ap.add_argument("--detail", action="store_true")
    ap.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    ap.add_argument("--dest", type=Path, default=Path("runs"))
    args = ap.parse_args()
    if args.cell is not None:
        check(tuple(args.cell) in CELLS, "cell")
        analyse(args.work, args.cell[0], args.cell[1], detail=args.detail, checkpoint=args.checkpoint)
    else:
        score(args.work, args.dest)


if __name__ == "__main__":
    main()
