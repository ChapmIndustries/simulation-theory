"""Tests for selection rule version 2 (commit-then-reveal)."""

from __future__ import annotations

import pytest

from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_select2 as s2


def test_commit_then_reveal_matches() -> None:
    counts = qb.synthetic_counts(5, b"test-seed", 0)
    commit = s2.commit_digest(counts)
    beacon = b"nist-beacon-pulse-42" + b"\x00" * 16
    succ = s2.select2(beacon, commit, counts)
    assert succ in qb.NEUTRAL
    # wrong reveal fails
    bad = list(counts)
    bad[3] += 1
    bad[5] -= 1
    with pytest.raises(s2.Reject, match="reveal does not match"):
        s2.select2(beacon, commit, tuple(bad))


def test_unrevealed_is_fail_and_consumes_job() -> None:
    counts = qb.synthetic_counts(5, b"job-seed", 0)
    commit = s2.Commit("job-42", s2.commit_digest(counts))
    reason = s2.fail_unrevealed(commit)
    assert "FAIL" in reason
    assert "job-42" in reason
    assert "consumes job label" in reason


def test_select2_uses_beacon_not_known_at_commit() -> None:
    counts = qb.synthetic_counts(5, b"fixed", 0)
    commit = s2.commit_digest(counts)
    # two different beacons can select different successors
    beacons = [bytes([i]) * 32 for i in range(20)]
    succs = {s2.select2(b, commit, counts) for b in beacons}
    assert len(succs) > 1  # not deterministic from the commit alone


def test_beacon_too_short_rejected() -> None:
    counts = (0,) * 16
    counts = qb.synthetic_counts(5, b"x", 0)
    commit = s2.commit_digest(counts)
    with pytest.raises(s2.Reject, match="beacon"):
        s2.select2(b"short", commit, counts)


def test_tolerance_lets_a_tenth_of_the_shots_be_moved() -> None:
    """Rule 2 removes the certain steer, not the slack of the acceptance rule.

    Found by the automated review of pull request 68: this histogram passes the statistics
    check from state 5 yet gives state 9 a share of 0.3215 against an honest 0.2217.
    """
    weights = qb.reference_weights(5)
    counts = [0] * 16
    for basis, c in zip(qb.NEUTRAL, [267, 670, 908, 1317, 672, 262], strict=True):
        counts[basis] = c
    assert qb.statistics(tuple(counts), weights).passed
    gain = counts[9] / 4096 - weights[9] / qb.DENOMINATOR
    assert 0.099 < gain < 0.1001
