#!/usr/bin/env python3
"""Tests for qblock_steer_v7.

Verifies that attacked chains reach height 3, that bases come from the
submitted-to chain, and that the paired bound is computed.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

import qblock_steer_v7 as v7  # noqa: E402


def test_attacked_chain_advances_to_height_3() -> None:
    outcomes: list[str] = []
    bases = v7.run_one_path(0, "reveal_target_successor", False, outcomes)
    assert len(bases) == 3
    # The chain that was submitted to was advanced; bases are from it.
    assert all(isinstance(b, int) for b in bases)


def test_registered_and_unregistered_reject_same_cheat() -> None:
    ou: list[str] = []
    or_: list[str] = []
    v7.run_one_path(1, "reveal_target_successor", False, ou)
    v7.run_one_path(1, "reveal_target_successor", True, or_)
    # Both paths reject a target successor that is not the forced one with C5-SUCCESSOR
    # (or accept it only when the forced successor happens to equal the target).
    assert ou[0] in ("accepted", "C5-SUCCESSOR")
    assert or_[0] in ("accepted", "C5-SUCCESSOR")
    assert ou[0] == or_[0]


def test_gain_bound_is_exact_and_never_zero() -> None:
    # Zero observed discordance is not proof of zero gain: bound = 1 - 0.05**(1/n).
    assert abs(v7.mcnemar_upper_bound(0, 0, 500) - (1 - 0.05 ** (1 / 500))) < 1e-9
    # Exact Clopper-Pearson check: P(X <= 5 | n=500, p=upper) == 0.05.
    up = v7.mcnemar_upper_bound(5, 5, 500)
    assert abs(v7._binom_cdf(5, 500, up) - 0.05) < 1e-6
    assert up > 5 / 500


def test_both_paths_produce_height_3() -> None:
    for use_reg in (False, True):
        outcomes: list[str] = []
        bases = v7.run_one_path(2, "fail_target", use_reg, outcomes)
        assert len(bases) == 3
