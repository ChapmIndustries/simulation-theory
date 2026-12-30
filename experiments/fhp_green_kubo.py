"""Preregistered: a Green-Kubo prediction of how fast FHP-I viscosity grows with wavelength, then a held-out test.

Three preregistered runs found that the shear viscosity of the FHP-I lattice gas at density d = 1/4 rises slowly
with wavelength, nu(k) = a + b ln(1/k), with an exploratory b = 0.0165 +/- 0.0125 (shear waves) and 0.013 to 0.026
(Poiseuille channel). No number for b was ever predicted. Both outside reviews (docs/reviews/
REVIEW_Physics_PoS_v0.7_ChatGPT.md P1-03, REVIEW_Poiseuille_PR26_ChatGPT.md) name the missing step: measure the
equilibrium stress autocorrelation tail independently, register b = 2A, then test it on transport data nobody has
seen. This script does that.

THEORY (leading order; an approximation, not an exact law)
  Discrete-time Green-Kubo for a lattice gas: nu = sum_{t >= 0} c(t) - c(0)/2, with
      c(t) = <J(0) J(t)> / (N chi),   chi = 3 d (1 - d) = 0.5625 (momentum variance per site and component),
  J a total shear stress of the pre-collision state, N the number of sites. Two independent shear stresses exist
  in 2D and are equal by hexagonal symmetry: J_xy = sum c_x c_y = (sqrt3/4) S1 and (J_xx - J_yy)/2 = S2/4, where
  S1 = N1 + N4 - N2 - N5, S2 = 2(N0 + N3) - N1 - N2 - N4 - N5 (Ni = particles in channel i). Exactly, c(0) = 1/4,
  which gives the known propagation term -1/8; in the Boltzmann approximation c(t) = (1/4)(1 - lambda)^t with
  lambda = 3 d (1 - d)^3, whose sum is nu0 = 0.665123.
  In 2D mode coupling adds a tail c(t) -> A / t. A shear wave of wavenumber k cuts the tail off at t ~ const /
  (nu k^2), so nu(k) = const + A ln(1 / k^2) = const + 2A ln(1/k):   b = 2A.
  The asymptotic law is really 1/(t sqrt(ln t)) at extreme times; A is measured at t = 32..128 and applied to
  t ~ 500..7000. That extrapolation is part of what is tested.
  For orientation only (speculative; Claude's derivation, not reviewed): continuum mode coupling with FHP's
  non-Galilean factor g = 1/3, without the lattice's staggered-momentum modes, gives
      A_mct = g^2 (chi / rho^2) (sqrt3/2) (1/nu + 1/Gamma) / (32 pi) = 0.00106   (nu = 0.68, Gamma = nu/2),
  i.e. b = 0.0021, eight times below the exploratory 0.0165. Kadanoff, McNamara and Zanetti (1989) needed the
  staggered modes before theory matched; the measurement below does not assume either number.

ENGINE
  experiments/c/fhp_kernel.c: ruleset 1 collision and streaming, tie bits from the SplitMix64 counter PRF of
  docs/PROPOSAL_TieBitPRF_v0.1.md (not BLAKE2b; 500 million cell-ticks per second per core). Bit-exact against
  simtheory.fast.step given the same bits (tests/test_fhp_kernel.py). The tie-bit source differs from every
  earlier viscosity run, so the transport part includes a calibration against published values (K below).

PART 1, Green-Kubo (equilibrium, no flow)
  L x L periodic box, L = 256. Initial state: each channel occupied with probability 1/4 (PCG64 seeded from
  BLAKE2b(seed, L, "gk")), then repaired to exactly 6 d L^2 particles and exactly zero total momentum (a non-zero
  total momentum P would add a constant g P_x P_y / (N rho) to J and a spurious plateau to c). Burn-in 2,000
  ticks, then T = 1,500,000 ticks recording S1 and S2 every tick. c(t) for t = 0..512 from all time origins
  (unbiased, no mean subtracted, since <J> = 0 by symmetry), average of the two stresses. 32 runs, seeds 100..131.
  Estimator, per run: A_r = sum_{t=32..128} c(t)/t / sum_{t=32..128} 1/t^2 (least squares of c on 1/t, no
  intercept). A = mean over runs, 95% CI Student t, 31 dof. b_pred = 2A.
  G0 (normalisation, must pass or the prediction is void): |c(0) - 1/4| <= 0.0025 and nu_16 = sum_{t=0..16} c(t)
     - 1/8 within 10% of nu0 = 0.665123.
  G1 (a tail exists): A > 0 with its 95% CI excluding 0.
  Reported, not tests: windows 16..64, 48..192, 64..256; even and odd lags separately; the two stresses
  separately; L = 128 (8 runs, T = 1,000,000, seeds 200..207; expected a few percent lower because a finite box
  lacks the q = 0 mode pair); whether the CI of A contains A_mct.

PART 2, held-out transport (shear waves, method exactly as experiments/fhp_viscosity_boxsize.py: antithetic
  pairs, single shear mode, U0 = 0.12, same fit window rule, directions q, r, q+r; only the engine, the seeds and
  the modes differ)
  L = 512, m = 4, 2, 1: k1 = 0.0567, k2 = 0.0283 (both measured before), k3 = 0.0142 (never measured). 32 seeds
  100..131 (kind "gk", so the draws differ from every earlier run). Per seed: mean over directions at each k,
  then the least-squares slope of nu against ln(1/k) over the three k; b_meas = mean over seeds, 95% CI, 31 dof.
  K (calibration of the new engine): nu(k1) and nu(k2) agree with the published L = 512 values 0.6878 +/- 0.0068
     and 0.6994 +/- 0.0068 (12 seeds, runs/2026-12-12_fhp_viscosity_boxsize.md): Welch 95% CI of each difference
     includes 0. If K fails, P is reported but marked UNCALIBRATED.
  P (the prediction): d = b_meas - b_pred, Welch standard error and degrees of freedom.
     INCONCLUSIVE if the 95% half-width of d exceeds 0.006 (the test could not tell 2A from the exploratory b);
     otherwise AGREE if the CI of d includes 0, DISAGREE if not.
  Reported, not tests: whether the CI of b_meas excludes 0; whether it contains the exploratory 0.0165 and b_mct
  = 0.0021; nu(k3) - nu(k2) against 2A ln 2.

PREREGISTRATION: committed before any run on seeds 100..131 or 200..207. Pilots: seed 1 only (L = 256, T = 2,000
stress run for timing; bit-exactness boxes up to 33 x 32; L = 64 pipeline checks in the tests). No tail value was
looked at before this commit. Team decisions (Chris may override): window 32..128 (Boltzmann transient
(1/4)(0.684)^32 = 1.3e-6 is under 5% of even A_mct/32; finite-size loss 8 pi nu t / (L^2 sqrt3/2) is under 4% at
t = 128); zero-momentum start; the 0.006 resolution rule.

Usage: python experiments/fhp_green_kubo.py [gk|shear|analyse|all] [--workers N] [--quick]
"""

from __future__ import annotations

import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from simtheory.fhp_obs import DIRS, SQ3, D  # noqa: E402


from simtheory.fhp_green_kubo import (  # noqa: E402
    A_MCT_CORRECTED,
    CHI,
    G_FACTOR,
    KERNEL_SRC as KERNEL_SRC,
    MAXLAG,
    NU0,
    ROOT,
    SHEAR_L,
    SHEAR_MODES,
    SHEAR_SEEDS,
    STAGGERED as STAGGERED,
    U0 as U0,
    WINDOW,
    _KERNEL as _KERNEL,
    _run_kernel as _run_kernel,
    acf as acf,
    equilibrium,
    evolve,
    fit_decay as fit_decay,
    fit_tail,
    kernel,
    kernels_from_series,
    key_for,
    kmag,
    mean_ci,
    mode_series as mode_series,
    shear_amplitude as shear_amplitude,
    shear_run,
    staggered_momenta as staggered_momenta,
    stress_series,
    t975,
    totals,
    welch,
)

A_MCT = G_FACTOR ** 2 * (CHI / (6 * D) ** 2) * (SQ3 / 2) * (1 / 0.68 + 2 / 0.68) / (32 * math.pi)
B_EXPLORATORY = 0.0165

GK_L, GK_T, GK_BURN, GK_SEEDS = 256, 1_500_000, 2_000, tuple(range(100, 132))
GK_L_SMALL, GK_T_SMALL, GK_SEEDS_SMALL = 128, 1_000_000, tuple(range(200, 208))
OTHER_WINDOWS = ((16, 64), (48, 192), (64, 256))
PUBLISHED = {4: (0.6878, 0.0068, 12), 2: (0.6994, 0.0068, 12)}  # nu, 95% half-width, seeds (L = 512)
RESOLUTION = 0.006
GK_JSON = ROOT / "runs" / "2026-12-12_fhp_green_kubo.json"
PARTIAL = ROOT / "runs" / "2026-12-12_fhp_green_kubo.partial.jsonl"


def gk_run(job: tuple[int, int, int, int]) -> dict:
    seed_i, L, ticks, burn = job
    seed = seed_i.to_bytes(32, "little")
    cells = equilibrium(seed, L)
    cells = evolve(cells, key_for(seed, "burn"), burn)
    count, p1, p2 = totals(cells)
    if (count, p1, p2) != (round(6 * D * L * L), 0, 0):
        raise RuntimeError("conservation violated in burn-in")
    c = kernels_from_series(stress_series(cells, key_for(seed, "run"), ticks), L * L)
    return {"part": "gk", "seed": seed_i, "L": L, "T": ticks, "c_xy": c[0].tolist(), "c_n": c[1].tolist()}


def job_id(r: dict) -> tuple:
    return (r["part"], r["seed"], r["L"], r.get("dir"), r.get("m"))


def analyse_gk(rows: list[dict], L: int = GK_L) -> tuple[list[str], dict]:
    runs = [r for r in rows if r["part"] == "gk" and r["L"] == L]
    cxy = np.array([r["c_xy"] for r in runs])
    cn = np.array([r["c_n"] for r in runs])
    c = (cxy + cn) / 2
    a, ah = mean_ci([fit_tail(x) for x in c])
    c0, c0h = mean_ci(c[:, 0])
    nu16, nu16h = mean_ci(c[:, :17].sum(axis=1) - 1 / 8)
    g0 = abs(c0 - 0.25) <= 0.0025 and abs(nu16 / NU0 - 1) <= 0.10
    out = [f"Green-Kubo, L = {L}, {len(runs)} runs of {runs[0]['T']} ticks:",
           f"- c(0) = {c0:.5f} ± {c0h:.5f} (exact 0.25); c(1)/c(0) = {c[:, 1].mean() / c0:.4f} "
           f"(Boltzmann {1 - 3 * D * (1 - D) ** 3:.4f})",
           f"- nu_16 = {nu16:.4f} ± {nu16h:.4f} (Boltzmann nu0 = {NU0:.4f}, {100 * (nu16 / NU0 - 1):+.1f}%)",
           f"- G0 (normalisation): {'PASS' if g0 else 'FAIL'}",
           f"- A (window {WINDOW[0]}..{WINDOW[1]}) = {a:.5f} ± {ah:.5f}  ->  b_pred = 2A = {2 * a:.4f} ± {2 * ah:.4f}",
           f"- G1 (tail exists, CI excludes 0): {'PASS' if a - ah > 0 else 'FAIL'}",
           f"- continuum mode-coupling estimate A_mct = {A_MCT:.5f}: "
           f"{'inside' if abs(a - A_MCT) <= ah else 'outside'} the CI of A (ratio A / A_mct = {a / A_MCT:.2f})",
           f"- (added after review P1-32-01) corrected ordinary-mode estimate {A_MCT_CORRECTED:.5f}: "
           f"{'inside' if abs(a - A_MCT_CORRECTED) <= ah else 'outside'} the CI of A"]
    for w in OTHER_WINDOWS:
        m, h = mean_ci([fit_tail(x, w) for x in c])
        out.append(f"- window {w[0]}..{w[1]} (not a test): A = {m:.5f} ± {h:.5f}")
    for name, arr in (("J_xy only", cxy), ("(J_xx - J_yy)/2 only", cn)):
        m, h = mean_ci([fit_tail(x) for x in arr])
        out.append(f"- {name}: A = {m:.5f} ± {h:.5f}")
    for name, start in (("even lags", WINDOW[0]), ("odd lags", WINDOW[0] + 1)):
        m, h = mean_ci([fit_tail(x, step=2, start=start) for x in c])
        out.append(f"- {name}: A = {m:.5f} ± {h:.5f}")
    for t in (32, 64, 128, 256, 512):
        if t <= c.shape[1] - 1:
            m, h = mean_ci(c[:, : t + 1].sum(axis=1) - 1 / 8)
            out.append(f"- running Green-Kubo sum to t = {t}: nu = {m:.4f} ± {h:.4f}")
    return out, {"A": a, "A_half": ah, "n": len(runs), "g0": g0, "g1": a - ah > 0,
                 "c_mean": c.mean(axis=0).tolist()}


def analyse_shear(rows: list[dict], L: int = SHEAR_L, modes: tuple[int, ...] = SHEAR_MODES) -> tuple[list[str], dict]:
    seeds = sorted({r["seed"] for r in rows if r["part"] == "shear" and r["L"] == L})

    def col(m: int) -> np.ndarray:
        return np.array([np.mean([r["nu"] for r in rows if r["part"] == "shear" and r["L"] == L
                                  and r["seed"] == j and r["m"] == m]) for j in seeds])

    out = [f"Shear waves, L = {L}, {len(seeds)} seeds:"]
    stats = {}
    for m in modes:
        mu, h = mean_ci(col(m))
        stats[m] = (mu, h)
        out.append(f"- m {m} (k = {kmag(L, m):.4f}): nu {mu:.4f} ± {h:.4f} ({100 * (mu / NU0 - 1):+.1f}%)")
    x = np.log([1 / kmag(L, m) for m in modes])
    slopes = np.array([np.polyfit(x, [col(m)[j] for m in modes], 1)[0] for j in range(len(seeds))])
    b, bh = mean_ci(slopes)
    out.append(f"- b_meas (slope of nu against ln(1/k)): {b:+.4f} ± {bh:.4f}")
    k_ok = True
    for m, (pm, ph, pn) in PUBLISHED.items():
        if m in stats:
            mu, h = stats[m]
            d, dh = welch(mu, h / t975(len(seeds) - 1), len(seeds), pm, ph / t975(pn - 1), pn)
            k_ok &= abs(d) <= dh
            out.append(f"- calibration m {m}: new - published = {d:+.4f} ± {dh:.4f}")
    out.append(f"- K (new engine reproduces published values): {'PASS' if k_ok else 'FAIL'}")
    last = col(modes[-1]) - col(modes[-2])
    d, dh = mean_ci(last)
    return out, {"b": b, "b_half": bh, "n": len(seeds), "k_ok": k_ok, "last_step": (d, dh),
                 "last_ratio": math.log(kmag(L, modes[-2]) / kmag(L, modes[-1]))}


def check_records(rows: list[dict]) -> None:
    """Official verdicts only from exactly the registered job list (review P1-32-10): every job once, with the
    registered box sizes and run lengths, nothing missing, duplicated or extra."""
    expected = ({("gk", s, GK_L, None, None) for s in GK_SEEDS} | {("gk", s, GK_L_SMALL, None, None)
                                                                 for s in GK_SEEDS_SMALL}
                | {("shear", s, SHEAR_L, d, m) for s in SHEAR_SEEDS for d in DIRS for m in SHEAR_MODES})
    got = [job_id(r) for r in rows]
    if len(got) != len(set(got)) or set(got) != expected:
        raise ValueError("records do not match the registered job list exactly")
    for r in rows:
        if r["part"] == "gk" and (r["T"] != (GK_T if r["L"] == GK_L else GK_T_SMALL) or len(r["c_xy"]) != MAXLAG + 1
                                  or len(r["c_n"]) != MAXLAG + 1):
            raise ValueError("Green-Kubo record has the wrong run length or lag range")
        if r["part"] == "shear" and not math.isfinite(r["nu"]):
            raise ValueError("non-finite shear-wave fit")


def analyse(rows: list[dict]) -> list[str]:
    out, gk = analyse_gk(rows)
    if any(r["part"] == "gk" and r["L"] == GK_L_SMALL for r in rows):
        small, gs = analyse_gk(rows, GK_L_SMALL)
        out += ["", f"Finite-size diagnostic (not a test): L = {GK_L_SMALL}: A = {gs['A']:.5f} ± {gs['A_half']:.5f} "
                    f"(ratio to L = {GK_L}: {gs['A'] / gk['A']:.2f}); c(0) = {small[1].split('=')[1].split('(')[0].strip()}"]
    if not any(r["part"] == "shear" for r in rows):
        return out
    lines, sh = analyse_shear(rows)
    out += ["", *lines, ""]
    tq = t975(gk["n"] - 1)
    d, dh = welch(sh["b"], sh["b_half"] / t975(sh["n"] - 1), sh["n"], 2 * gk["A"], 2 * gk["A_half"] / tq, gk["n"])
    verdict = "INCONCLUSIVE" if dh > RESOLUTION else ("AGREE" if abs(d) <= dh else "DISAGREE")
    if not gk["g0"]:
        verdict += " (VOID: G0 failed)"
    if not sh["k_ok"]:
        verdict += " (UNCALIBRATED: K failed)"
    out += [f"P: b_meas - b_pred = {d:+.4f} ± {dh:.4f} (resolution limit {RESOLUTION})  ->  {verdict}",
            f"- CI of b_meas excludes 0: {'yes' if abs(sh['b']) > sh['b_half'] else 'no'}",
            f"- exploratory b = {B_EXPLORATORY} inside CI of b_meas: "
            f"{'yes' if abs(sh['b'] - B_EXPLORATORY) <= sh['b_half'] else 'no'}",
            f"- b_mct = {2 * A_MCT:.4f} inside CI of b_meas: {'yes' if abs(sh['b'] - 2 * A_MCT) <= sh['b_half'] else 'no'}",
            f"- nu(k3) - nu(k2) = {sh['last_step'][0]:+.4f} ± {sh['last_step'][1]:.4f}; "
            f"predicted 2A ln 2 = {2 * gk['A'] * sh['last_ratio']:+.4f} ± {2 * gk['A_half'] * sh['last_ratio']:.4f}"]
    return out


def quick() -> None:
    """CI smoke test: tiny runs through the whole pipeline (no physics claim)."""
    rows = [gk_run((s, 32, 20_000, 200)) for s in (1, 2, 3)]
    c = np.mean([(np.array(r["c_xy"]) + np.array(r["c_n"])) / 2 for r in rows], axis=0)
    nu8 = c[:9].sum() - 1 / 8
    print(f"quick: c(0) = {c[0]:.4f} (exact 0.25), c(1)/c(0) = {c[1] / c[0]:.3f}, nu_8 = {nu8:.3f}")
    assert abs(c[0] - 0.25) < 0.02 and abs(nu8 / NU0 - 1) < 0.25
    r = shear_run((1, 64, "q", 1))
    print(f"quick: shear wave L = 64, m = 1: nu = {r['nu']:.3f} (Boltzmann {NU0:.3f})")
    assert 0.4 < r["nu"] < 1.0
    print("quick: ok")


def main() -> None:
    stages = [a for a in sys.argv[1:] if a in ("gk", "shear", "analyse", "all")]
    unknown = [a for i, a in enumerate(sys.argv[1:], 1) if a not in ("gk", "shear", "analyse", "all", "--quick", "--workers")
               and sys.argv[i - 1] != "--workers"]
    if len(stages) > 1 or unknown:
        raise SystemExit(f"usage: fhp_green_kubo.py [gk|shear|analyse|all] [--workers N] [--quick]; got {sys.argv[1:]}")
    what = stages[0] if stages else "all"
    if "--quick" in sys.argv:
        quick()
        return
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    rows: list[dict] = []
    if PARTIAL.exists():
        rows = [json.loads(line) for line in PARTIAL.read_text().splitlines() if line.strip()]
    done = {job_id(r) for r in rows}
    if what in ("shear", "analyse") and not any(r["part"] == "gk" and r["L"] == GK_L for r in rows):
        # Codex review on PR 36: the analysis needs the Green-Kubo records; say so before an hour of shear runs
        raise SystemExit(f"no Green-Kubo records in {PARTIAL.name}: run the gk stage first")
    kernel()
    t0 = time.time()
    with open(PARTIAL, "a") as fh, Pool(workers) as pool:
        def collect(fn, jobs):
            for r in pool.imap_unordered(fn, jobs):
                rows.append(r)
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                print(f"{r['part']} seed {r['seed']} L {r['L']} {r.get('dir', '')} {r.get('m', '')} "
                      f"[{time.time() - t0:.0f} s]", flush=True)

        if what in ("gk", "all"):
            jobs = [(s, GK_L, GK_T, GK_BURN) for s in GK_SEEDS] + [(s, GK_L_SMALL, GK_T_SMALL, GK_BURN)
                                                                   for s in GK_SEEDS_SMALL]
            collect(gk_run, [j for j in jobs if ("gk", j[0], j[1], None, None) not in done])
        if what in ("shear", "all"):
            jobs = [(s, SHEAR_L, d, m) for m in SHEAR_MODES[::-1] for s in SHEAR_SEEDS for d in DIRS]
            collect(shear_run, [j for j in jobs if ("shear", j[0], j[1], j[2], j[3]) not in done])
    if what == "all" or what == "analyse":
        check_records(rows)
    lines = analyse(rows)
    print("\n".join(lines))
    _, gk = analyse_gk(rows)
    keep = [{k: v for k, v in r.items() if k not in ("c_xy", "c_n")} | (
        {"A_xy": fit_tail(np.array(r["c_xy"])), "A_n": fit_tail(np.array(r["c_n"])), "c0_xy": r["c_xy"][0],
         "c0_n": r["c_n"][0]} if r["part"] == "gk" else {}) for r in rows]
    with open(GK_JSON, "w") as fh:
        json.dump({"rows": sorted(keep, key=lambda r: [str(x) for x in job_id(r)]), "c_mean_L256": gk["c_mean"],
                   "summary": lines, "runtime_s_this_invocation": time.time() - t0}, fh, indent=1)


if __name__ == "__main__":
    main()
