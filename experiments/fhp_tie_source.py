"""Preregistered: does the ledger's own tie-bit hash (BLAKE2b) give the same stress memory as the fast kernel's PRF?

Every fluctuation measurement since PR 32 (Green-Kubo kernel, the slow non-Boltzmann transient, the viscosity
plateau 0.700) was made on experiments/c/fhp_kernel.c, whose tie bits come from the SplitMix64 counter PRF and not
from the ledger's BLAKE2b. Only a viscosity (calibration K, +-0.007) links the two. ChatGPT's review (P2-32-09) and
both reviewers' next-step lists ask for the stress correlation itself to be compared. This script does that at the
only size the hashed engine can afford.

RUNS  L = 64 periodic box, seeds 700..731, start = fhp_green_kubo.equilibrium (exact particle number, zero total
  momentum), burn-in 2,000 ticks, then record S1 and S2 every tick.
  arm B (ledger): simtheory.fast.step with fast.tie_bits_lazy (the ledger's BLAKE2b tie bits; bit-exact with the
     reference ledger, tests/test_fast.py), tie seed = the 32-byte run seed, T = 300,000 ticks per run.
  arm P (kernel): fhp_kernel.c, T = 3,000,000 ticks per run, same 32 start states.
  c(t), t = 0..64, per run as in fhp_green_kubo (average of the two shear stresses). Per run:
     nu64 = sum_{t=0..64} c(t) - 1/8          (the Green-Kubo sum to lag 64)
     X    = sum_{t=8..32} c(t)                (the slow transient; Boltzmann value 0.25 * sum 0.68359^t = 0.037674)
TESTS  (95% intervals, Student t over runs, Welch for differences)
  E0 (the hashed arm is sane): |c_B(0) - 1/4| <= 0.0025.
  E1: d1 = nu64_B - nu64_P. INCONCLUSIVE if the half-width of d1 exceeds 0.010; else SAME if the CI contains 0,
      DIFFERENT if not.
  E2: d2 = X_B - X_P. Same rule with half-width limit 0.004 (the transient's excess over Boltzmann is about 0.012
      at L = 256, so 0.004 can see a third of it). Also reported: whether X_B alone exceeds the Boltzmann value
      with its CI (the slow transient exists on the ledger's own bits).
  Reported, not tests: the number of lags 1..64 at which |c_B(t) - c_P(t)| exceeds its own 95% interval (about 3
  expected by chance); the largest such difference; both arms' nu64 against the L = 256 kernel value 0.6995.
  A finite-size shift at L = 64 is expected and is the same for both arms; this test is only about the tie source.

PREREGISTRATION: committed before any run on seeds 700..731. Pilot: seed 1, 2,000 ticks of arm B for timing only
(2,970 ticks per second per core; no stress recorded).

Usage: python experiments/fhp_tie_source.py [--workers N]
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_green_kubo as gk  # noqa: E402

from simtheory import fast  # noqa: E402

L, SEEDS, BURN, T_B, T_P, MAXLAG = 64, tuple(range(700, 732)), 2_000, 300_000, 3_000_000, 64
LIMIT_NU, LIMIT_X = 0.010, 0.004
X_BOLTZMANN = 0.25 * sum((1 - 3 * gk.D * (1 - gk.D) ** 3) ** t for t in range(8, 33))
OUT = gk.ROOT / "runs" / "2026-12-12_fhp_tie_source.json"
PARTIAL = gk.ROOT / "runs" / "2026-12-12_fhp_tie_source.partial.jsonl"

_W1, _W2 = (0, 1, -1, 0, 1, -1), (2, -1, -1, 2, -1, -1)
S1TAB = np.array([sum(_W1[i] for i in range(6) if s >> i & 1) for s in range(64)], dtype=np.int64)
S2TAB = np.array([sum(_W2[i] for i in range(6) if s >> i & 1) for s in range(64)], dtype=np.int64)


def ledger_stress_series(cells: np.ndarray, seed: bytes, first_tick: int, ticks: int) -> tuple[np.ndarray, np.ndarray]:
    """(ticks + 1, 2) int64 S1, S2 of the hashed engine at ticks first_tick..first_tick + ticks, and the last state."""
    out = np.empty((ticks + 1, 2), dtype=np.int64)
    for t in range(ticks + 1):
        out[t] = (S1TAB[cells].sum(), S2TAB[cells].sum())
        if t < ticks:
            bits, _ = fast.tie_bits_lazy(seed, first_tick + t, cells)
            cells, _ = fast.step(cells, bits)
    return out, cells


def run(job: tuple) -> dict:
    arm, seed_i, box, burn, ticks = job
    seed = seed_i.to_bytes(32, "little")
    cells = gk.equilibrium(seed, box)
    if arm == "B":
        _, cells = ledger_stress_series(cells, seed, 0, burn)
        s, _ = ledger_stress_series(cells, seed, burn, ticks)
    else:
        cells = gk.evolve(cells, gk.key_for(seed, "tie-burn"), burn)
        s = gk.stress_series(cells, gk.key_for(seed, "tie-run"), ticks)
    if gk.totals(cells) != (round(6 * gk.D * box * box), 0, 0):
        raise RuntimeError("conservation violated in burn-in")
    c = gk.kernels_from_series(s, box * box, MAXLAG).mean(axis=0)
    return {"arm": arm, "seed": seed_i, "L": box, "T": ticks, "c": c.tolist()}


def all_jobs() -> list[tuple]:
    return [("B", s, L, BURN, T_B) for s in SEEDS] + [("P", s, L, BURN, T_P) for s in SEEDS]


def _stats(x: np.ndarray) -> tuple[float, float]:
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))


def analyse(rows: list[dict]) -> list[str]:
    want = {(j[0], j[1]): j[4] for j in all_jobs()}
    got = [(r["arm"], r["seed"]) for r in rows]
    if set(got) != set(want) or len(got) != len(want) or any(
            r["L"] != L or r["T"] != want[(r["arm"], r["seed"])] or len(r["c"]) != MAXLAG + 1 for r in rows):
        raise ValueError("records do not match the registered job list exactly")
    c = {arm: np.array([r["c"] for r in sorted(rows, key=lambda r: r["seed"]) if r["arm"] == arm]) for arm in "BP"}
    out = [f"L = {L}, {len(SEEDS)} runs per arm; ledger hash arm {T_B} ticks per run, kernel arm {T_P}:"]
    c0, c0h = gk.mean_ci(c["B"][:, 0])
    out.append(f"E0: c_B(0) = {c0:.5f} ± {c0h:.5f} (exact 0.25)  ->  {'PASS' if abs(c0 - 0.25) <= 0.0025 else 'FAIL'}")
    for name, fn, limit in (("E1 nu64", lambda a: a.sum(axis=1) - 0.125, LIMIT_NU),
                            ("E2 X = sum c(8..32)", lambda a: a[:, 8:33].sum(axis=1), LIMIT_X)):
        (mb, sb), (mp, sp) = _stats(fn(c["B"])), _stats(fn(c["P"]))
        d, h = gk.welch(mb, sb, len(SEEDS), mp, sp, len(SEEDS))
        verdict = "INCONCLUSIVE" if h > limit else "SAME (no difference detected)" if abs(d) <= h else "DIFFERENT"
        out.append(f"{name}: ledger hash {mb:.4f} ± {gk.mean_ci(fn(c['B']))[1]:.4f}; kernel {mp:.4f} ± "
                   f"{gk.mean_ci(fn(c['P']))[1]:.4f}; difference {d:+.4f} ± {h:.4f} (limit {limit})  ->  {verdict}")
    xb, xbh = gk.mean_ci(c["B"][:, 8:33].sum(axis=1))
    out.append(f"- slow transient on the ledger's own bits: X_B - Boltzmann ({X_BOLTZMANN:.4f}) = "
               f"{xb - X_BOLTZMANN:+.4f} ± {xbh:.4f}: {'excludes 0' if abs(xb - X_BOLTZMANN) > xbh else 'includes 0'}")
    outside, worst = 0, (0.0, 0)
    for t in range(1, MAXLAG + 1):
        (mb, sb), (mp, sp) = _stats(c["B"][:, t]), _stats(c["P"][:, t])
        d, h = gk.welch(mb, sb, len(SEEDS), mp, sp, len(SEEDS))
        outside += abs(d) > h
        if abs(d) / h > worst[0]:
            worst = (abs(d) / h, t)
    out.append(f"- lags 1..64 where the arms differ by more than the 95% interval: {outside} of 64 (about 3 expected "
               f"by chance); largest ratio {worst[0]:.2f} at lag {worst[1]}")
    out.append(f"- c(1)/c(0): ledger hash {c['B'][:, 1].mean() / c['B'][:, 0].mean():.4f}, kernel "
               f"{c['P'][:, 1].mean() / c['P'][:, 0].mean():.4f} (Boltzmann 0.6836)")
    return out


def main() -> None:
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    rows = [json.loads(x) for x in PARTIAL.read_text().splitlines() if x.strip()] if PARTIAL.exists() else []
    done = {(r["arm"], r["seed"]) for r in rows}
    jobs = [j for j in all_jobs() if (j[0], j[1]) not in done]
    gk.kernel()
    t0 = time.time()
    with open(PARTIAL, "a") as fh, Pool(workers) as pool:
        for r in pool.imap_unordered(run, jobs):
            rows.append(r)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
    lines = analyse(rows)
    print("\n".join(lines))
    with open(OUT, "w") as fh:
        json.dump({"rows": sorted(rows, key=lambda r: (r["arm"], r["seed"])), "summary": lines,
                   "runtime_s_this_invocation": time.time() - t0}, fh, indent=1)


if __name__ == "__main__":
    main()
