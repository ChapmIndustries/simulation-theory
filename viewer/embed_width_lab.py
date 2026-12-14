"""Builds the WIDTH_LAB constant that viewer/explorer.html embeds, from the stored run records.

Usage: python viewer/embed_width_lab.py          prints the constant's JSON (one line)
       python viewer/embed_width_lab.py --write  replaces the `const WIDTH_LAB = ...;` line in viewer/explorer.html
tests/test_js_viewer.py checks that the page's line equals what this builds.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"


def build() -> dict:
    lab = json.loads((RUNS / "2026-12-13_width_lab.json").read_text())
    sup = json.loads((RUNS / "2026-12-13_width_lab_supplement.json").read_text())
    stage2 = {}
    for n in (16, 20):
        d = json.loads((RUNS / f"2026-12-13_width_lab_rows{n}.json").read_text())
        stage2[str(n)] = {
            "blocks": d["blocks"], "page": {"seed_text": d["page"]["seed_text"], "hash200": d["page"]["hash200"]},
            "Q": d["Q"], "u_max": d["u_max"], "verdict": d["verdict"],
            "predictions": {k: {"Q": d["predictions"][k]["Q"], "se": d["predictions"][k]["se"]} for k in "ABC"},
            "model_c": {"wall_shift_rows": d["predictions"]["C"]["wall_shift_rows"], "nu": d["predictions"]["C"]["nu"]},
        }
    return {
        "blocks": lab["blocks"], "warm": lab["warm"], "t95": lab["t95"], "page": lab["page"], "summary": lab["summary"],
        "dots": {"narrow": [s["u_max"] for s in lab["narrow"]], "wide": [s["u_max"] for s in lab["wide"]]},
        "stage2": stage2,
        "supplement": {k: sup[k] for k in ("alternatives", "B_worst_case", "mean_free_path")},
    }


def line() -> str:
    return "const WIDTH_LAB = " + json.dumps(build(), separators=(",", ":")) + ";"


if __name__ == "__main__":
    if "--write" in sys.argv:
        page = ROOT / "viewer" / "explorer.html"
        html, n = re.subn(r"^const WIDTH_LAB = \{.*\};$", lambda _: line(), page.read_text(), flags=re.M)
        assert n == 1, "the page's WIDTH_LAB line was not found exactly once"
        page.write_text(html)
    else:
        print(line())
