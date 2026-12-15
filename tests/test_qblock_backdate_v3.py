"""Chain 3 accepts a backdated commit: a known open hole, pinned so a fix must flip it.

The chain's byte checks do not bind a COMMIT to the time it was published. Until
chain 4 carries a checked witness receipt, a producer who commits after the
selecting pulse is public can pick the successor. These tests record the measured
size of that hole; when the hole is closed they must be rewritten to expect a reject.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("qblock_backdate_v3", ROOT / "experiments" / "qblock_backdate_v3.py")
assert _spec and _spec.loader
bd = importlib.util.module_from_spec(_spec)
sys.modules["qblock_backdate_v3"] = bd
_spec.loader.exec_module(bd)


def test_backdated_commit_steers_both_block_kinds() -> None:
    data = bd.run(trials=120, tries=(1, 16))
    one, sixteen = data["rows"]
    honest = data["honest_share"]
    assert abs(one["share_unverified_fail"] - honest) < 0.15
    assert abs(one["share_verified_reveal"] - honest) < 0.15
    assert sixteen["share_unverified_fail"] > 0.9
    assert sixteen["share_verified_reveal"] > 0.9


def test_steered_block_is_counted_as_verified() -> None:
    succ, chain = bd.backdated_reveal(3, 6, 64)
    assert succ == 6
    assert chain.basis == 6
    assert (chain.verified_blocks, chain.unverified_blocks) == (1, 0)
