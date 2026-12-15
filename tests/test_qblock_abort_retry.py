"""Pins the abort-and-retry weakness of qblock_chain2 until chain 3 closes it.

A FAIL leaves the quantum state unchanged and job labels are free, so a producer
can redraw. These tests state the weakness as measured fact; when a later chain
version makes a FAIL binding, the same attack must be shown to gain nothing there.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "qblock_abort_retry", ROOT / "experiments" / "qblock_abort_retry.py")
assert _spec and _spec.loader
ar = importlib.util.module_from_spec(_spec)
sys.modules["qblock_abort_retry"] = ar
_spec.loader.exec_module(ar)

TRIALS = 300
TARGET = 6


def _share(retries: int) -> tuple[float, float]:
    got = [ar.one_block(t, TARGET, retries) for t in range(TRIALS)]
    return (sum(1 for s, _ in got if s == TARGET) / TRIALS,
            sum(f for _, f in got) / TRIALS)


def test_no_retries_gives_the_honest_share() -> None:
    share, fails = _share(0)
    assert 0.15 < share < 0.30
    assert fails == 0


def test_ten_retries_steer_the_successor() -> None:
    share, fails = _share(10)
    assert share > 0.88, share
    assert 2.0 < fails < 4.5  # the attack is visible only as FAIL records


def test_share_follows_the_redraw_formula() -> None:
    p, _ = _share(0)
    for r in (1, 3):
        share, _ = _share(r)
        assert abs(share - (1 - (1 - p) ** (r + 1))) < 0.08, (r, share)


def test_fail_leaves_state_and_frees_a_new_job() -> None:
    succ, fails = ar.one_block(0, -1, 2)  # target never matches: two FAILs then a reveal
    assert fails == 2
    assert succ in (3, 5, 6, 9, 10, 12)
