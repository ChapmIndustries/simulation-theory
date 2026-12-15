"""Reduced steering test.

Uses the six histograms discovered by the full exact search in
experiments/qblock_steering.py (run separately). Asserts each passes
verify/advance and selects its target. Completes in well under 10 seconds.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("quantum_block_demo", ROOT / "experiments" / "quantum_block_demo.py")
demo = importlib.util.module_from_spec(_spec)
sys.modules["quantum_block_demo"] = demo
_spec.loader.exec_module(demo)

from simtheory.quantum import qblock as qb


STEERED = {
    3: (135, 0, 0, 654, 0, 648, 878, 0, 0, 878, 650, 0, 253, 0, 0, 0),
    5: (776, 0, 0, 548, 0, 543, 736, 0, 0, 736, 545, 0, 212, 0, 0, 0),
    6: (812, 0, 0, 542, 0, 537, 728, 0, 0, 728, 539, 0, 210, 0, 0, 0),
    9: (794, 0, 0, 545, 0, 540, 732, 0, 0, 732, 542, 0, 211, 0, 0, 0),
    10: (636, 0, 0, 571, 0, 566, 767, 0, 0, 767, 568, 0, 221, 0, 0, 0),
    12: (153, 0, 0, 651, 0, 645, 874, 0, 0, 874, 647, 0, 252, 0, 0, 0),
}


def test_steered_histograms_pass_and_select_target() -> None:
    genesis, manifest = demo.setup()
    chain = qb.Chain.start(genesis, manifest)
    weights = qb.reference_weights(5)
    for target, counts in STEERED.items():
        assert qb.statistics(counts, weights).passed
        succ = qb.select(genesis.hash(), chain.tip, 1, genesis.region_id, counts)
        assert succ == target
        rec = chain.build(counts, "steer", f"job-{target}", 5, demo.side(5))
        assert rec.verdict == 1
        assert rec.successor_basis == target
        nxt = chain.advance(rec.to_bytes(), demo.side(5))
        assert nxt.basis == target
        assert nxt.height == 1
