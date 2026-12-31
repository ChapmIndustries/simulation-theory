"""RM-10. Run from repo root, PYTHONPATH=src:. One process per trajectory."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from simtheory.rm10_core import (  # noqa: E402
    prepare,
    run,
    score,
)
from simtheory.ignited import (  # noqa: E402
    BAND as BAND, KB as KB, LENGTH as LENGTH, ORIGINAL as ORIGINAL, PLAN as PLAN, REG as REG,
    RESET as RESET, STRIDE as STRIDE, Row as Row, census as census, check as check, check_plan,
    emit, initial as initial, redraw as redraw, source as source, temp as temp,
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["prepare", "molecules", "fresh", "ignited", "score"])
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--version", type=int, choices=[6, 7])
    ap.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    args = ap.parse_args()
    check_plan()
    if args.mode == "prepare":
        prepare(args.checkpoint)
    elif args.mode == "molecules":
        from simtheory.rm10_minima import measure

        emit(**measure())
    elif args.mode == "score":
        from simtheory.rm10_minima import measure

        results = score(args.files)
        m = measure()["pass"]
        emit(**results, M=m, overall=m and results["B"] and results["P"])
    elif args.version is not None:
        run(args.mode, args.version, args.checkpoint)
    else:
        ap.error("specify --version 6 or 7")


if __name__ == "__main__":
    main()
