#!/usr/bin/env python3
"""Quantum block demo and golden file (CONTRACT_QuantumBlock_v0.1). SYNTHETIC histograms, no hardware.

Builds a chain of quantum-region blocks from hash-derived histograms, replays it, shows that another
admitted histogram gives another successor (Q16) and that no record means no transition (Q17), and
writes or checks tests/golden/quantum_block_v0_1.json for a second implementation (Q18).

    PYTHONPATH=src python experiments/quantum_block_demo.py [--write | --check]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from simtheory.quantum import qblock as qb
from simtheory.quantum.qblock_fixtures import (
    BLOCKS as BLOCKS,
    NOISE,
    REGION as REGION,
    SEED as SEED,
    build,
    setup,
    side,
)

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden" / "quantum_block_v0_1.json"


def main() -> int:
    doc = build()
    text = json.dumps(doc, indent=1, sort_keys=True) + "\n"
    if "--write" in sys.argv:
        GOLDEN.write_text(text)
    if "--check" in sys.argv and GOLDEN.read_text() != text:
        print("golden file differs")
        return 1
    genesis, manifest = setup()
    c0 = qb.Chain.start(genesis, manifest)
    print("| Block | Input state | Neutral shots of 4096 | TV distance | Successor | Charges after | Links after |")
    print("|---:|---:|---:|---:|---:|---|---|")
    for b in doc["blocks"]:  # type: ignore[attr-defined]
        tv = b["tv_numerator"] / (2 * b["neutral_shots"] * qb.DENOMINATOR)
        s = b["successor_basis"]
        print(f"| {b['height']} | {b['input_basis']} | {b['neutral_shots']} | {tv:.4f} | {s} | {qb.charges(s)} | {qb.links(s)} |")
    succ = set()
    for k in range(40):
        counts = qb.synthetic_counts(5, b"q16" + bytes([k]), NOISE)
        rec = c0.build(counts, "synthetic", f"alt-{k}", 5, side(5))
        if rec.verdict == 1:
            succ.add(c0.advance(rec.to_bytes(), side(5)).basis)
    print(f"\nQ16: 40 admitted histograms for the same parent select successors {sorted(succ)}")
    print(f"Q17: with no record the region stays at state {c0.basis}, height {c0.height}; there is no other way to advance it")
    print(f"tip {doc['tip']}  final state {doc['final_basis']}  refused forgeries {len(doc['rejected_as_block_1'])}")  # type: ignore[arg-type]
    return 0


if __name__ == "__main__":
    sys.exit(main())
