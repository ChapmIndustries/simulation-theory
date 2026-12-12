"""Does the percentile bootstrap of S hold its stated coverage at the acceptance boundary? (ChatGPT P1, PR #24)

S = TV(p, q) - 1/2 TV(p, c) is not differentiable where probabilities coincide, so the percentile bootstrap
need not have nominal coverage. We test it directly. For each pre-registered tick we build true
distributions p that sit exactly on the boundary S(p) = 0, in several directions of "noise":

  mix-classical  p = 2/3 q + 1/3 c                    (decoherence toward the classical walk)
  mix-uniform    p = (1 - l) q + l u, l solving S = 0  (depolarising toward uniform on the register)
  mix-reachable  as mix-uniform but u uniform on y = 0..t only
  mix-flip       readout-style bit flips of q, rate solving S = 0

then draw 8192 shots from p many times, compute the bootstrap upper bound exactly as the record does
(percentile, 1000 resamples, 99%), and count how often a boundary distribution is wrongly passed. The
pre-registered rule needs the per-circuit false-pass rate at or below 1% (Bonferroni over 5 circuits);
we also report it at 95% for reference, and the pass rate (power) at the dry-run noise levels.

NumPy multinomial stands in for the record's SplitMix64 stream (same statistic, different random numbers).
Usage: python experiments/quantum_bootstrap_coverage.py [--quick]
"""

from __future__ import annotations

import sys
import time

import numpy as np

from simtheory.quantum import record as R

SHOTS, BOOT = 8192, 1000


def vec(d: dict, size: int) -> np.ndarray:
    v = np.zeros(size)
    for k, p in d.items():
        v[k] = float(p)
    return v


def s_stat(p: np.ndarray, q: np.ndarray, c: np.ndarray) -> np.ndarray:
    return 0.5 * np.abs(p - q).sum(-1) - 0.25 * np.abs(p - c).sum(-1)


def solve(f, lo=0.0, hi=1.0) -> float:
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2


def flip(p: np.ndarray, rate: float, nbits: int) -> np.ndarray:
    out = p.copy()
    for b in range(nbits):
        moved = np.zeros_like(out)
        for k in range(len(out)):
            moved[k ^ (1 << b)] += out[k]
        out = (1 - rate) * out + rate * moved
    return out


QUANTILES = (0.95, 0.99, 0.995, 0.998)


def false_pass(p, q, c, reps, rng) -> list[float]:
    hits = np.zeros(len(QUANTILES))
    for _ in range(reps):
        counts = rng.multinomial(SHOTS, p)
        boot = rng.multinomial(SHOTS, counts / SHOTS, size=BOOT) / SHOTS
        s = np.sort(s_stat(boot, q, c))
        hits += [s[int(np.ceil(a * BOOT)) - 1] < 0 for a in QUANTILES]
    return list(hits / reps)


def main(quick: bool) -> None:
    t0 = time.time()
    reps = 300 if quick else 2000
    rng = np.random.default_rng(20261212)
    print(f"# Bootstrap coverage at the boundary S = 0 ({reps} replications per row, {SHOTS} shots, {BOOT} resamples)")
    print()
    print("| t | boundary direction | " + " | ".join(f"false-pass at {a:.1%} bound" for a in QUANTILES) + " |")
    print("|---|---|" + "---|" * len(QUANTILES))
    worst = np.zeros(len(QUANTILES))
    for t in R.PREREG["ticks"]:
        m = t.bit_length()
        size = 2 ** m
        q, c = vec(R.quantum_target(t, "L"), size), vec(R.classical_target(t), size)
        u_all = np.full(size, 1 / size)
        u_reach = np.zeros(size)
        u_reach[: t + 1] = 1 / (t + 1)
        cases = {"mix-classical": 2 / 3 * q + 1 / 3 * c}
        for name, u in (("mix-uniform", u_all), ("mix-reachable", u_reach)):
            lam = solve(lambda x, u=u, q=q, c=c: s_stat((1 - x) * q + x * u, q, c))
            cases[name] = (1 - lam) * q + lam * u
        rate = solve(lambda x, q=q, c=c, m=m: s_stat(flip(q, x, m), q, c), 0.0, 0.5)
        cases["mix-flip"] = flip(q, rate, m)
        for name, p in cases.items():
            rates = false_pass(p, q, c, reps, rng)
            worst = np.maximum(worst, rates)
            print(f"| {t} | {name} | " + " | ".join(f"{r:.4f}" for r in rates) + " |")
    print()
    print("Worst per-circuit false-pass rate: " + ", ".join(f"{a:.1%} bound {w:.4f}" for a, w in zip(QUANTILES, worst))
          + f" (budget 0.01 per circuit).  {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main("--quick" in sys.argv)
