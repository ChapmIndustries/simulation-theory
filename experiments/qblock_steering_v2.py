"""FILE: experiments/qblock_steering_v2.py
Steering search against selection rule version 2 (commit-then-reveal from NIST-style beacon).

An attacker may prepare any number of passing histograms before committing, but must commit to
exactly one. We report, for each of the six neutral targets, the maximum probability of landing
on that target over 100_000 sampled beacon values, and compare it with the honest probability
given by the reference weights.

Also describes the abort-and-retry attack and the rule that defeats it.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_select2 as s2  # noqa: E402
import quantum_block_demo as demo  # noqa: E402


def proportional_counts(M: int, weights: dict[int, int], bases: list[int]) -> list[int]:
    D = qb.DENOMINATOR
    counts = [M * weights[b] // D for b in bases]
    rem = M - sum(counts)
    rems = sorted(((M * weights[b] % D, i) for i, b in enumerate(bases)), reverse=True)
    for i in range(rem):
        counts[rems[i][1]] += 1
    return counts


def tv_numerator(counts: list[int], M: int, weights: dict[int, int], bases: list[int]) -> int:
    D = qb.DENOMINATOR
    return sum(abs(D * c - M * weights[b]) for c, b in zip(counts, bases))


def max_share_histogram(weights: dict[int, int], target: int, bases: list[int]) -> tuple[int, ...] | None:
    """Find a passing histogram that gives the target the largest share of neutral shots.

    The acceptance rule allows a total variation of 1/10 between the histogram and the
    reference, so about a tenth of the neutral shots can be moved onto the target. For every
    neutral total M the search starts from the proportional histogram, moves `delta` shots
    onto the target taken from the other five states in proportion to their weights, and keeps
    the largest delta that `qb.statistics` still passes. The result is a lower bound on the
    best attack; the ceiling is the honest probability plus 1/10 (plus rounding).

    (The first version of this search tried shifts of at most 30 shots and so reported a gain
    of about 0.01. The automated review of pull request 68 showed a passing histogram with a
    gain of 0.10; this version finds it.)
    """
    best_share = -1.0
    best_full: tuple[int, ...] | None = None
    ti = bases.index(target)
    others = [i for i in range(len(bases)) if i != ti]
    w_other = sum(weights[bases[i]] for i in others)
    for M in range(3277, 4097):
        props = proportional_counts(M, weights, bases)
        for delta in range(M // 10 + 2, -1, -1):
            trial = props[:]
            take = [delta * weights[bases[i]] // w_other for i in others]
            order = sorted(others, key=lambda i: -(delta * weights[bases[i]] % w_other))
            for k in range(delta - sum(take)):
                take[others.index(order[k])] += 1
            if any(trial[i] < t for i, t in zip(others, take)):
                continue
            for i, t in zip(others, take):
                trial[i] -= t
            trial[ti] += delta
            full = [0] * 16
            for b, c in zip(bases, trial):
                full[b] = c
            full[0] = 4096 - M
            if qb.statistics(tuple(full), weights).passed:
                if trial[ti] / M > best_share:
                    best_share = trial[ti] / M
                    best_full = tuple(full)
                break
    return best_full


def empirical_prob(counts: tuple[int, ...], target: int, n_beacons: int = 100_000, seed: int = 20261214) -> float:
    """Fraction of random beacons for which select2 lands on target, given a fixed commit."""
    commit = s2.commit_digest(counts)
    rng = random.Random(seed)
    hits = 0
    for _ in range(n_beacons):
        beacon = rng.getrandbits(256).to_bytes(32, "little")
        try:
            succ = s2.select2(beacon, commit, counts)
            if succ == target:
                hits += 1
        except s2.Reject:
            pass
    return hits / n_beacons


def main() -> None:
    genesis, manifest = demo.setup()
    qb.Chain.start(genesis, manifest)
    weights = qb.reference_weights(5)
    bases = list(qb.NEUTRAL)
    print("Reference weights (basis 5):", {b: weights[b] for b in bases})
    print("Honest probabilities (weights / 1_000_000):")
    for b in bases:
        print(f"  {b}: {weights[b] / qb.DENOMINATOR:.6f}")
    print()
    print("Attacker who prepares any number of histograms but must commit to one,")
    print("then faces 100_000 sampled beacon values (NIST-style, unpredictable at commit):")
    print()
    for target in bases:
        hist = max_share_histogram(weights, target, bases)
        if hist is None:
            print(f"Target {target}: no passing histogram found")
            continue
        m = sum(hist[b] for b in bases)
        share = hist[target] / m
        emp = empirical_prob(hist, target)
        honest = weights[target] / qb.DENOMINATOR
        print(f"Target {target}: honest {honest:.6f}, best share found {share:.6f} (M={m}, gain {share - honest:+.6f}), "
              f"empirical over 100k beacons: {emp:.6f}")
        # sanity: select2 with a fixed beacon should match the cumulative rule
        beacon = b"\x00" * 32
        commit = s2.commit_digest(hist)
        s2.select2(beacon, commit, hist)
        # just check it runs
    print()
    print("Abort-and-retry attack:")
    print("  If the producer may see the beacon and then choose not to reveal, he can keep")
    print("  submitting new commits (new jobs) until one beacon selects the target.")
    print("  Expected attempts = 1 / p, where p is the empirical probability above.")
    print()
    print("Rule that defeats it:")
    print("  A commit that is never revealed must be recorded as a FAIL block and consume")
    print("  the job label. The producer cannot reuse the job_id, and each attempt costs a")
    print("  distinct job (and is archived as FAIL). Unlimited free retries are impossible.")


if __name__ == "__main__":
    main()
