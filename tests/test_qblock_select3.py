"""Tests for selection rule version 3 (reference-gated selection)."""

from __future__ import annotations

import pytest

from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_select2 as s2
from simtheory.quantum import qblock_select3 as s3


def test_select3_matches_reference_distribution_shape() -> None:
    """Over many beacons the empirical frequencies match the reference weights (within sampling)."""
    counts = qb.synthetic_counts(5, b"honest", 0)
    commit = s2.commit_digest(counts)
    weights = qb.reference_weights(5)
    hits = {b: 0 for b in qb.NEUTRAL}
    n = 20_000
    for i in range(n):
        beacon = i.to_bytes(8, "little") + b"\x00" * 24
        succ = s3.select3(beacon, commit, counts, 5)
        hits[succ] += 1
    for b in qb.NEUTRAL:
        empirical = hits[b] / n
        expected = weights[b] / qb.DENOMINATOR
        assert abs(empirical - expected) < 0.01  # loose for 20k samples


def test_failing_histogram_rejected() -> None:
    counts = (0,) * 16  # fails neutrality and TV
    commit = s2.commit_digest(counts)
    with pytest.raises(s3.Reject, match="acceptance"):
        s3.select3(b"beacon-32-bytes-long-enough!!", commit, counts, 5)


def test_digest_mismatch_rejected() -> None:
    counts = qb.synthetic_counts(5, b"x", 0)
    bad = s2.commit_digest((1,) * 16)
    with pytest.raises(s3.Reject, match="reveal does not match"):
        s3.select3(b"x" * 32, bad, counts, 5)


def test_attacker_cannot_bias() -> None:
    """Even an extreme passing histogram (the 0.32 share example) yields reference probabilities."""
    # the histogram Claude found that gives 0.3215 on state 9 under rule 2
    counts = [0] * 16
    extreme = {3: 267, 5: 670, 6: 908, 9: 1317, 10: 672, 12: 262}
    for b, c in extreme.items():
        counts[b] = c
    counts_t = tuple(counts)
    assert qb.statistics(counts_t, qb.reference_weights(5)).passed
    commit = s2.commit_digest(counts_t)
    # under select3 the probability of 9 must be the reference 0.221677
    hits = 0
    n = 10_000
    for i in range(n):
        beacon = (i * 17).to_bytes(8, "little") + b"\x00" * 24
        if s3.select3(beacon, commit, counts_t, 5) == 9:
            hits += 1
    empirical = hits / n
    expected = qb.reference_weights(5)[9] / qb.DENOMINATOR
    assert abs(empirical - expected) < 0.015


def test_max_attacker_gain_is_zero() -> None:
    assert s3.max_attacker_gain() == 0.0


def test_honest_noise_still_passes() -> None:
    """Repository noise model (synthetic_counts with noise_per_mille) passes >=95%."""
    passed = 0
    n = 200
    for i in range(n):
        counts = qb.synthetic_counts(5, i.to_bytes(4, "little"), 100)  # 10% noise
        try:
            commit = s2.commit_digest(counts)
            s3.select3(b"fixed-beacon-32bytes-padding!!", commit, counts, 5)
            passed += 1
        except s3.Reject:
            pass
    assert passed / n >= 0.95
