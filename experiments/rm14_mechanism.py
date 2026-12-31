"""Descriptive summaries from shipped tables, plus optional trajectory checks."""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from simtheory.rm14_core import PREFIX  # noqa: E402
from simtheory.rm14_mechanism import describe, follow_exits  # noqa: E402


def main() -> None:
    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("runs")
    (dest / (PREFIX + "diagnostics.tsv")).write_text(describe(dest), encoding="utf8")
    if len(sys.argv) > 2:
        exits, ancestry = follow_exits(dest, Path(sys.argv[2]))
        (dest / (PREFIX + "exits.tsv")).write_text(exits, encoding="utf8")
        (dest / (PREFIX + "origins.tsv")).write_text(ancestry, encoding="utf8")
    print("Reconciled histograms, occupancy, incident lifetimes, redraws and quiet losses.")


if __name__ == "__main__":
    main()
