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

REPLICATION (registered after the first run, before any run on seeds 800..831)
  The first run's registered verdicts were DIFFERENT on both tests, each by about two standard errors (d1 = +0.0058
  ± 0.0058, d2 = +0.0038 ± 0.0032; the two statistics share most of their noise). That is either a 1-in-20
  accident or a real effect of the tie source, and the first run cannot say which. So: a second, independent run
  with five times the hashed ticks. Arm C replaces arm B: the same ledger tie bits, computed by
  experiments/c/fhp_kernel_ledger.c (it includes the C ledger impl/c/stledger.c and calls its collide() and
  hash; bit for bit the same states as arm B's engine, tested), T = 1,500,000 ticks per run. Arm P as before.
  Seeds 800..831 for both arms. Tests R-E0, R-E1, R-E2: the same statistics, limits and verdict rule as E0, E1,
  E2, on the replication data alone. Reading rule, fixed now: if R-E1 and R-E2 are both SAME, the first run is
  read as a chance excursion and the kernel stands; if either is DIFFERENT with the same sign as the first run,
  the tie source matters and every PR 32 fluctuation number is a statement about the PRF gas only, until redone
  on ledger bits. Reported, not a test: the pooled difference over both runs (inverse-variance weights).
  Pilot: seed 9, 20,000 ticks of arm C for timing (13,800 ticks per second per core; stress not looked at).

Usage: python experiments/fhp_tie_source.py [--replication] [--workers N]
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from simtheory import fhp_green_kubo as gk  # noqa: E402

from simtheory import fast  # noqa: E402

L, SEEDS, BURN, T_B, T_P, MAXLAG = 64, tuple(range(700, 732)), 2_000, 300_000, 3_000_000, 64
R_SEEDS, R_T_C = tuple(range(800, 832)), 1_500_000
LIMIT_NU, LIMIT_X = 0.010, 0.004
X_BOLTZMANN = 0.25 * sum((1 - 3 * gk.D * (1 - gk.D) ** 3) ** t for t in range(8, 33))
OUT = gk.ROOT / "runs" / "2026-12-12_fhp_tie_source.json"
PARTIAL = gk.ROOT / "runs" / "2026-12-12_fhp_tie_source.partial.jsonl"
R_OUT = gk.ROOT / "runs" / "2026-12-12_fhp_tie_source_replication.json"
R_PARTIAL = gk.ROOT / "runs" / "2026-12-12_fhp_tie_source_replication.partial.jsonl"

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


LEDGER_KERNEL_SRC = gk.ROOT / "experiments" / "c" / "fhp_kernel_ledger.c"
_LEDGER_KERNEL: Path | None = None


def ledger_kernel() -> Path:
    """Compile experiments/c/fhp_kernel_ledger.c once per process tree (as fhp_green_kubo.kernel)."""
    global _LEDGER_KERNEL
    if _LEDGER_KERNEL is None:
        env = os.environ.get("ST_FHP_KERNEL_LEDGER")
        if env and Path(env).exists():
            _LEDGER_KERNEL = Path(env)
        else:
            cc = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc") or shutil.which("clang")
            if cc is None:
                raise RuntimeError("no C compiler found")
            out = Path(tempfile.mkdtemp(prefix="fhp_kernel_ledger_")) / "fhp_kernel_ledger"
            # stledger.c is included whole, so most of its functions are unused here
            flags = ["-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic", "-Wno-unused-function"]
            flags += (["-O1", "-g", "-fsanitize=undefined,address", "-fno-sanitize-recover=all"]
                      if os.environ.get("ST_SANITIZE") else ["-O2"])  # -O2 as the ledger's own build: at -O3
            # gcc 13 reports a false stringop-overflow inside stledger.c's force_key (not used here)
            subprocess.run([cc, *flags, "-o", str(out), str(LEDGER_KERNEL_SRC)], check=True)
            os.environ["ST_FHP_KERNEL_LEDGER"] = str(out)
            _LEDGER_KERNEL = out
    return _LEDGER_KERNEL


def c_ledger(cells: np.ndarray, seed: bytes, first_tick: int, ticks: int, mode: str) -> np.ndarray:
    """The C ledger-hash kernel: mode "state" gives the cells after `ticks` ticks, "stress" the (ticks + 1, 2)
    int64 series of S1, S2. Same states as ledger_stress_series (tested)."""
    if cells.ndim != 2 or cells.dtype != np.uint8 or int(cells.max()) > 63 or len(seed) != 32:
        raise ValueError("cells must be a 2D uint8 array of channel bytes and seed 32 bytes")
    h, w = cells.shape
    res = subprocess.run([str(ledger_kernel()), str(w), str(h), seed.hex(), str(first_tick), str(ticks), mode],
                         input=np.ascontiguousarray(cells).tobytes(), capture_output=True, check=True)
    if mode == "state":
        return np.frombuffer(res.stdout, dtype=np.uint8).reshape(cells.shape).copy()
    return np.frombuffer(res.stdout, dtype=np.int64).reshape(-1, 2)


def run(job: tuple) -> dict:
    arm, seed_i, box, burn, ticks = job
    seed = seed_i.to_bytes(32, "little")
    cells = gk.equilibrium(seed, box)
    if arm == "B":
        _, cells = ledger_stress_series(cells, seed, 0, burn)
        s, _ = ledger_stress_series(cells, seed, burn, ticks)
    elif arm == "C":
        cells = c_ledger(cells, seed, 0, burn, "state")
        s = c_ledger(cells, seed, burn, ticks, "stress")
    else:
        cells = gk.evolve(cells, gk.key_for(seed, "tie-burn"), burn)
        s = gk.stress_series(cells, gk.key_for(seed, "tie-run"), ticks)
    if gk.totals(cells) != (round(6 * gk.D * box * box), 0, 0):
        raise RuntimeError("conservation violated in burn-in")
    c = gk.kernels_from_series(s, box * box, MAXLAG).mean(axis=0)
    return {"arm": arm, "seed": seed_i, "L": box, "T": ticks, "c": c.tolist()}


def all_jobs(replication: bool = False) -> list[tuple]:
    if replication:
        return [("C", s, L, BURN, R_T_C) for s in R_SEEDS] + [("P", s, L, BURN, T_P) for s in R_SEEDS]
    return [("B", s, L, BURN, T_B) for s in SEEDS] + [("P", s, L, BURN, T_P) for s in SEEDS]


def _stats(x: np.ndarray) -> tuple[float, float]:
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))


def differences(rows: list[dict], replication: bool = False) -> dict[str, tuple[float, float]]:
    """name -> (ledger arm minus kernel arm, its standard error) for nu64 and X."""
    arm = "C" if replication else "B"
    c = {a: np.array([r["c"] for r in rows if r["arm"] == a]) for a in (arm, "P")}
    out = {}
    for name, fn in (("nu64", lambda a: a.sum(axis=1) - 0.125), ("X", lambda a: a[:, 8:33].sum(axis=1))):
        (mb, sb), (mp, sp) = _stats(fn(c[arm])), _stats(fn(c["P"]))
        out[name] = (mb - mp, float(np.hypot(sb, sp)))
    return out


def pooled(first: list[dict], second: list[dict]) -> list[str]:
    """Inverse-variance pooled differences over the first run and the replication (reported, not a test)."""
    d1, d2 = differences(first), differences(second, True)
    out = []
    for name in ("nu64", "X"):
        w1, w2 = 1 / d1[name][1] ** 2, 1 / d2[name][1] ** 2
        mean, se = (w1 * d1[name][0] + w2 * d2[name][0]) / (w1 + w2), (w1 + w2) ** -0.5
        out.append(f"- pooled over both runs, {name}: ledger hash - kernel = {mean:+.4f} ± {1.96 * se:.4f} "
                   f"(1.96 standard errors)")
    return out


def analyse(rows: list[dict], replication: bool = False) -> list[str]:
    arm_b, seeds, t_b = ("C", R_SEEDS, R_T_C) if replication else ("B", SEEDS, T_B)
    tag = "R-" if replication else ""
    want = {(j[0], j[1]): j[4] for j in all_jobs(replication)}
    got = [(r["arm"], r["seed"]) for r in rows]
    if set(got) != set(want) or len(got) != len(want) or any(
            r["L"] != L or r["T"] != want[(r["arm"], r["seed"])] or len(r["c"]) != MAXLAG + 1 for r in rows):
        raise ValueError("records do not match the registered job list exactly")
    c = {"B" if arm == arm_b else "P": np.array(
        [r["c"] for r in sorted(rows, key=lambda r: r["seed"]) if r["arm"] == arm]) for arm in (arm_b, "P")}
    out = [f"L = {L}, {len(seeds)} runs per arm (seeds {seeds[0]}..{seeds[-1]}); ledger hash arm {arm_b} {t_b} ticks "
           f"per run, kernel arm {T_P}:"]
    c0, c0h = gk.mean_ci(c["B"][:, 0])
    out.append(f"{tag}E0: c_B(0) = {c0:.5f} ± {c0h:.5f} (exact 0.25)  ->  {'PASS' if abs(c0 - 0.25) <= 0.0025 else 'FAIL'}")
    for name, fn, limit in (("E1 nu64", lambda a: a.sum(axis=1) - 0.125, LIMIT_NU),
                            ("E2 X = sum c(8..32)", lambda a: a[:, 8:33].sum(axis=1), LIMIT_X)):
        (mb, sb), (mp, sp) = _stats(fn(c["B"])), _stats(fn(c["P"]))
        d, h = gk.welch(mb, sb, len(seeds), mp, sp, len(seeds))
        verdict = "INCONCLUSIVE" if h > limit else "SAME (no difference detected)" if abs(d) <= h else "DIFFERENT"
        out.append(f"{tag}{name}: ledger hash {mb:.4f} ± {gk.mean_ci(fn(c['B']))[1]:.4f}; kernel {mp:.4f} ± "
                   f"{gk.mean_ci(fn(c['P']))[1]:.4f}; difference {d:+.4f} ± {h:.4f} (limit {limit})  ->  {verdict}")
    xb, xbh = gk.mean_ci(c["B"][:, 8:33].sum(axis=1))
    out.append(f"- slow transient on the ledger's own bits: X_B - Boltzmann ({X_BOLTZMANN:.4f}) = "
               f"{xb - X_BOLTZMANN:+.4f} ± {xbh:.4f}: {'excludes 0' if abs(xb - X_BOLTZMANN) > xbh else 'includes 0'}")
    outside, worst = 0, (0.0, 0)
    for t in range(1, MAXLAG + 1):
        (mb, sb), (mp, sp) = _stats(c["B"][:, t]), _stats(c["P"][:, t])
        d, h = gk.welch(mb, sb, len(seeds), mp, sp, len(seeds))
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
    replication = "--replication" in sys.argv
    partial, final = (R_PARTIAL, R_OUT) if replication else (PARTIAL, OUT)
    rows = [json.loads(x) for x in partial.read_text().splitlines() if x.strip()] if partial.exists() else []
    done = {(r["arm"], r["seed"]) for r in rows}
    jobs = [j for j in all_jobs(replication) if (j[0], j[1]) not in done]
    gk.kernel()
    if replication:
        ledger_kernel()
    t0 = time.time()
    with open(partial, "a") as fh, Pool(workers) as pool:
        for r in pool.imap_unordered(run, jobs):
            rows.append(r)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
    lines = analyse(rows, replication)
    if replication and OUT.exists():
        lines += pooled(json.loads(OUT.read_text())["rows"], rows)
    print("\n".join(lines))
    with open(final, "w") as fh:
        json.dump({"rows": sorted(rows, key=lambda r: (r["arm"], r["seed"])), "summary": lines,
                   "runtime_s_this_invocation": time.time() - t0}, fh, indent=1)


if __name__ == "__main__":
    main()
