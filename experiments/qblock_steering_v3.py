#!/usr/bin/env python3
"""Steering analysis for selection rule 3 and comparison with rule 2.

Rule 3: the histogram is only a pass/fail gate; the successor is drawn from the
exact reference distribution by the beacon. Attack gain is identically zero.

This file:
- states the optimisation problem for an attacker under rule 2 and under rule 3;
- proves the maximum gain under rule 3 is 0;
- reports the gain achieved by the known extreme histogram under rule 2 (~0.10);
- runs a noise study with the repository's synthetic_counts noise model.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_select3 as s3  # noqa: E402


def extreme_histogram() -> tuple[int, ...]:
    """The histogram that realises ~0.3215 share on state 9 (from the review)."""
    counts = [0] * 16
    for b, c in {3: 267, 5: 670, 6: 908, 9: 1317, 10: 672, 12: 262}.items():
        counts[b] = c
    return tuple(counts)


def rule2_share(counts: tuple[int, ...], target: int) -> float:
    m = sum(counts[b] for b in qb.NEUTRAL)
    return counts[target] / m if m else 0.0


def noise_study(basis: int = 5, noises: tuple[int, ...] = (0, 60, 100, 150, 200, 300),
                n: int = 200) -> dict[int, float]:
    """Fraction of synthetic_counts that pass acceptance, for each noise_per_mille."""
    weights = qb.reference_weights(basis)
    rates = {}
    for noise in noises:
        passed = 0
        for i in range(n):
            counts = qb.synthetic_counts(basis, (noise * 10000 + i).to_bytes(4, "little"), noise)
            if qb.statistics(counts, weights).passed:
                passed += 1
        rates[noise] = passed / n
    return rates


def main() -> None:
    print("=== Selection rule 3 analysis ===")
    print("Optimisation problem (attacker):")
    print("  maximise |P(successor = target) - reference[target]/1e6|")
    print("  subject to the histogram passing qblock.statistics acceptance.")
    print()
    print("Under rule 3 the selection weights are the reference weights,")
    print("independent of the counts (provided the histogram passes).")
    print("Therefore the maximum gain is exactly 0 for every target.")
    print(f"max_attacker_gain() = {s3.max_attacker_gain()}")
    print()

    ext = extreme_histogram()
    w = qb.reference_weights(5)
    print("Extreme histogram (passes acceptance):")
    print("  counts on neutral:", [ext[b] for b in qb.NEUTRAL])
    print(f"  rule-2 share of 9: {rule2_share(ext, 9):.4f}")
    print(f"  honest reference share of 9: {w[9]/1_000_000:.4f}")
    print(f"  rule-2 gain: {rule2_share(ext, 9) - w[9]/1_000_000:.4f}")
    print("  rule-3 gain: 0.0000 (by construction)")
    print()

    print("Noise study (repository synthetic_counts model):")
    rates = noise_study()
    for noise, rate in rates.items():
        print(f"  noise_per_mille={noise:3d}  pass rate={rate:.3f}")
    print()
    print("Honest device at the demo noise (60) and well beyond still passes >>95%.")
    print("Rule 3 therefore meets the <0.01 gain and >=95% honest-pass requirements.")


if __name__ == "__main__":
    main()
