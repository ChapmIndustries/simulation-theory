"""Preregistered: the lattice's hidden conserved quantities (staggered momenta) carry stress and diffuse 9 times
faster across their axis than along it. Two parameter-free predictions, made before any data.

WHY
  The hexagonal lattice gas conserves three quantities no real fluid has (Zanetti 1989): for each lattice axis a,
  the momentum component perpendicular to that axis, summed with a checkerboard sign in space and time
  (fhp_green_kubo.staggered_momenta; exact on even boxes, tested). Both outside reviews of PR 32 said the
  long-time tail of the stress correlation cannot be predicted until these modes are included: that needs (i) how
  strongly a pair of staggered modes feeds the stress (the vertex) and (ii) how fast the modes decay (their
  diffusivities). This script derives both without a free parameter and tests each directly, with strong signal,
  instead of through the tail itself (which this hardware cannot resolve in an hour).

THEORY (derivations in runs/2026-12-12_fhp_staggered.md)
  (i) Generalised Gibbs state. With staggered momentum G_a = theta N on axis a, the stationary state is a product
  of independent channels with occupation 1 / (1 + exp(-(h + lambda sigma w_i))), where sigma = +-1 is the
  checkerboard sign of the site and tick and w_i in {0, +1, -1} the integer weight of channel i (STAGGERED). The
  two channels along the axis sit at d0, the other four alternate between d+ and d-. Fixing the density d and
  theta fixes (h, lambda), and the mean shear stress per site follows exactly:
      (J_xy, (J_xx - J_yy)/2) / N = 1.5 (d0 - d) j_a,   j_0 = (0, 1), j_1 = (sqrt3/2, -1/2), j_2 = (-sqrt3/2, -1/2)
  (to second order: -theta^2 / 12 at d = 1/4). This is exact for the grand-canonical product state, which collisions
  (semi-detailed balance) and streaming both leave invariant; corrections for fixed totals are of order 1/N.
  What is tested is that the dynamics, started far from this state with the same conserved totals, relaxes to it:
  i.e. that the listed invariants are all of them at this level.
  (ii) Linearised Boltzmann theory at the staggered wave vector K_a + q: one tick is M = diag(exp(-i (K_a + q).c_i)) C
  with C the collision Jacobian of fhp_boltzmann_dispersion. The staggered mode's eigenvalue is -(1 - Dq^2):
      q along the axis:   D_par  -> 0.6651 (= the Boltzmann shear viscosity nu0) as q -> 0
      q across the axis:  D_perp -> 6.0, nine times larger (set by the slow three-body collision eigenvalue 0.789)
  and the mode stops being hydrodynamic across the axis already near q = 0.08 (the eigenvalue pair turns complex).

PART S (statics; C kernel, L = 256, seeds 500..507, axes 0, 1, 2, theta = 0.1, 0.2, 0.4; 72 runs)
  Start (deliberately NOT the Gibbs state): every channel at density 1/4, except that ONE pair of opposite
  channels (the first with weight +1 and its opposite) is occupied with probability 1/4 +- sigma theta / 2. The
  mean stress of this state is 0. Read the realised particle number and G_a from the state (both exactly
  conserved) and compute the prediction from those. Run 2,000 + 50,000 ticks recording S1, S2; average the last
  50,000. Per run R = (J . j_a) / (1.5 (d0 - d) N) and X = (J . j_a_perp) / (1.5 |d0 - d| N).
  S1 (each of the 9 cells axis x theta, mean over 8 seeds, 95% CI Student t):
      |mean R - 1| <= 0.02 and CI half-width <= 0.02 and |mean X| <= 0.02.
  PASS only if all 9 cells pass. Reported, not tests: whether each CI contains 1; the stress at tick 0 and the
  mean over ticks 1..8, 9..64 (the relaxation); the second-order formula against the exact one.

PART D (dynamics; C kernel, L = 512, seeds 600..615, antithetic pairs, amplitude 0.04 per channel)
  Start: channels with weight w_i occupied with probability 1/4 +- 0.04 w_i sigma sin(2 pi m s / L), s the phase
  coordinate of the wave. Record the staggered-mode amplitude (-1)^t sum sigma w n exp(-2 pi i m s / L); fit a
  single exponential from tick 20 until the 9-tick running mean falls to 20% of its tick-20 value (cap 1.5 ln 5 /
  rate_B ticks): the rule of every shear-wave run. D = rate / q^2. For each axis: q along it (wave number
  4 pi m / L, m = 2: q = 0.0491) and across it (2 pi m / L * 2 / sqrt3, m = 1: q = 0.0142; m = 2: 0.0283).
  Per seed: mean over the three axes.
  D1: R_par  = D_par(measured)  / D_B(par,  q = 0.0491) in [0.90, 1.10], CI half-width <= 0.05.
  D2: R_perp = D_perp(measured) / D_B(perp, q = 0.0142) in [0.90, 1.10], CI half-width <= 0.05.
  D3: D_perp(m = 1) / D_par (per seed): CI excludes 5 from above (ratio > 5; Boltzmann predicts about 9).
  The 10% band is a team choice (Chris may override): the shear viscosity sits 4 to 6% above its Boltzmann value,
  and we expect a beyond-Boltzmann shift of that order here; a larger one refutes the prediction as registered.
  Reported, not tests: across-axis m = 2; each axis separately.

TAIL ESTIMATE (printed; NOT tested here; Claude's derivation, not yet reviewed)
  Pairs of staggered modes add to the stress tail c(t) -> A / t:
      A_stag = (3/2) v^2 chi_s^2 (sqrt3/2) / (16 pi sqrt(D_par D_perp) chi),  v = -1/6, chi_s = 4 d (1 - d), chi = 3 d (1 - d)
  to be added to the ordinary-mode estimate 0.00070 (fhp_green_kubo.A_MCT_CORRECTED).

PREREGISTRATION: committed before any run on seeds 500..507 or 600..615. Pilots seen before this commit, all on
seed 1 and written down here so the reader can discount them: Part S at L = 64, theta = 0.4, 4,000 ticks gave
R = 1.00, 0.99, 0.98 for the three axes (run to debug the signs); Part D one pair at L = 128 (value in the tests'
loose band; see the test). The tests repeat both. The theory numbers above come from the deterministic functions
below, not from simulation.

Usage: python experiments/fhp_staggered.py [theory|run|analyse|all] [--workers N]
"""

from __future__ import annotations

import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_boltzmann_dispersion as bd  # noqa: E402
import fhp_green_kubo as gk  # noqa: E402
from simtheory.fhp_obs import CVEC, SQ3, D, rng_for  # noqa: E402

from simtheory.contracts import lattice_gas as lg  # noqa: E402

S_L, S_SEEDS, S_THETAS, S_BURN, S_T = 256, tuple(range(500, 508)), (0.1, 0.2, 0.4), 2_000, 50_000
D_L, D_SEEDS, D_AMP = 512, tuple(range(600, 616)), 0.04
D_SETTINGS = (("par", 2), ("perp", 1), ("perp", 2))
TOL_S, TOL_D, HALF_D, RATIO_MIN = 0.02, 0.10, 0.05, 5.0
# unit stress direction (J_xy, J_n) per axis, and the lattice-coordinate wave directions (a, b) of s = a q + b r
J_DIR = ((0.0, 1.0), (SQ3 / 2, -0.5), (-SQ3 / 2, -0.5))
WAVE = {(0, "par"): (2, 1), (0, "perp"): (0, 1), (1, "par"): (1, 2), (1, "perp"): (1, 0),
        (2, "par"): (-1, 1), (2, "perp"): (1, 1)}
OUT = gk.ROOT / "runs" / "2026-12-12_fhp_staggered.json"
PARTIAL = gk.ROOT / "runs" / "2026-12-12_fhp_staggered.partial.jsonl"


# ---------------------------------------------------------------- theory

def _fd(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def _bisect(f, lo: float, hi: float) -> float:
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def gibbs(theta: float, d: float = D) -> tuple[float, float, float]:
    """(d0, d+, d-) of the generalised Gibbs state with density d and staggered momentum theta per site (in the
    integer units of staggered_momenta) on one axis: 2 d0 + 2 d+ + 2 d- = 6 d and 2 (d+ - d-) = theta."""
    if not (0 < d < 1 and abs(theta) < 2 * min(3 * d, 3 * (1 - d), 1)):
        raise ValueError("no state with this density and staggered momentum")

    def h_for(lam: float) -> float:
        return _bisect(lambda h: 2 * _fd(h) + 2 * _fd(h + lam) + 2 * _fd(h - lam) - 6 * d, -60, 60)

    def excess(lam: float) -> float:
        h = h_for(lam)
        return 2 * (_fd(h + lam) - _fd(h - lam)) - abs(theta)

    lam = _bisect(excess, 0.0, 60.0)
    h = h_for(lam)
    dp, dm = _fd(h + lam), _fd(h - lam)
    return (_fd(h), dp, dm) if theta >= 0 else (_fd(h), dm, dp)


def stress_scale(theta: float, d: float = D) -> float:
    """Predicted mean stress per site along j_a: 1.5 (d0 - d). Negative; about -theta^2 / 12 at d = 1/4."""
    return 1.5 * (gibbs(theta, d)[0] - d)


def vertex(d: float = D) -> float:
    """v in  stress per site = (v / 2) theta^2 + ...:  v = -(1 - 2d) / (16 d (1 - d)), evaluated numerically."""
    e = 1e-3
    return 2 * stress_scale(e, d) / e ** 2


def staggered_k(axis: int) -> np.ndarray:
    (alpha, beta), _ = gk.STAGGERED[axis]
    return np.array([math.pi * (alpha * a + beta * b) for a, b in lg.OFFSETS])


def wave_vector(axis: int, kind: str, m: int, box: int) -> np.ndarray:
    """Cartesian wave vector of exp(2 pi i m (a q + b r) / box)."""
    a, b = WAVE[(axis, kind)]
    # cell (q, r) sits at x = q + r/2, y = r sqrt3/2; the reciprocal vectors of q and r:
    gq, gr = np.array([1.0, -1 / SQ3]), np.array([0.0, 2 / SQ3])
    return 2 * math.pi * m / box * (a * gq + b * gr)


def d_boltzmann(axis: int, qvec: np.ndarray, d: float = D) -> float:
    """Diffusivity of staggered mode `axis` at small wave vector qvec (linearised Boltzmann)."""
    cv = np.array(CVEC)
    m = np.diag(np.exp(-1j * (staggered_k(axis) + cv @ qvec))) @ bd.jacobian(d)
    w, v = np.linalg.eig(m)
    weights = np.array(gk.STAGGERED[axis][1], dtype=float)
    slow = [i for i in range(6) if abs(w[i]) > 0.9]
    if not slow:
        raise ValueError("no slow mode at this wave vector")
    i = max(slow, key=lambda i: abs(weights @ v[:, i]) / np.linalg.norm(v[:, i]))
    if abs(w[i].imag) > 1e-9 or w[i].real > 0:
        raise ValueError("the staggered mode is not a purely decaying mode at this wave vector")
    return float(-math.log(abs(w[i])) / float(qvec @ qvec))


def d_limits(d: float = D) -> tuple[float, float]:
    """(D_par, D_perp) as q -> 0."""
    q = 2e-3
    ax = np.array(CVEC[0])
    return d_boltzmann(0, q * ax, d), d_boltzmann(0, q * np.array([-ax[1], ax[0]]), d)


def a_stag(d: float = D) -> float:
    dpar, dperp = d_limits(d)
    chi_s, chi = 4 * d * (1 - d), 3 * d * (1 - d)
    return 1.5 * vertex(d) ** 2 * chi_s ** 2 * (SQ3 / 2) / (16 * math.pi * math.sqrt(dpar * dperp) * chi)


def theory_lines() -> list[str]:
    dpar, dperp = d_limits()
    out = ["Gibbs stress along j_a per site: " + ", ".join(
        f"theta {t}: {stress_scale(t):+.6f} (second order {-t * t / 12:+.6f})" for t in S_THETAS),
           f"vertex v = {vertex():+.5f} (-1/6 = {-1 / 6:+.5f})",
           f"D_par(q -> 0) = {dpar:.5f} (nu0 = {bd.NU0:.5f}); D_perp(q -> 0) = {dperp:.4f}; ratio {dperp / dpar:.2f}"]
    for kind, m in D_SETTINGS:
        q = wave_vector(0, kind, m, D_L)
        out.append(f"D_B({kind}, m {m}, q = {np.linalg.norm(q):.5f}) = {d_boltzmann(0, q):.4f}")
    a_s = a_stag()
    out.append(f"tail estimate: A_stag = {a_s:.5f}; with ordinary modes {gk.A_MCT_CORRECTED:.5f}: "
               f"A = {a_s + gk.A_MCT_CORRECTED:.5f}, b = 2A = {2 * (a_s + gk.A_MCT_CORRECTED):.4f}")
    return out


# ---------------------------------------------------------------- runs

def sigma_field(axis: int, box: int) -> np.ndarray:
    (alpha, beta), _ = gk.STAGGERED[axis]
    r, q = np.mgrid[0:box, 0:box]
    return 1 - 2 * ((alpha * q + beta * r) & 1)


def static_start(seed: bytes, axis: int, theta: float, box: int) -> np.ndarray:
    weights = gk.STAGGERED[axis][1]
    i1 = weights.index(1)
    i2 = (i1 + 3) % 6
    sig = sigma_field(axis, box)
    rng = rng_for(seed, box, f"axis{axis}theta{theta}", "stag-s")
    cells = np.zeros((box, box), dtype=np.uint8)
    for i in range(6):
        p = D + (sig * theta / 2 if i == i1 else -sig * theta / 2 if i == i2 else 0.0)
        cells |= (rng.random((box, box)) < p).astype(np.uint8) << i
    return cells


def static_run(job: tuple) -> dict:
    _, seed_i, axis, theta, box, burn, ticks = job
    seed = seed_i.to_bytes(32, "little")
    cells = static_start(seed, axis, theta, box)
    n = box * box
    g = gk.staggered_momenta(cells, 0)
    dens = gk.totals(cells)[0] / (6 * n)
    s = gk.stress_series(cells, gk.key_for(seed, f"stag-s{axis}{theta}"), burn + ticks).astype(np.float64)
    j = np.stack([SQ3 / 4 * s[:, 0], s[:, 1] / 4], axis=1) / n  # (J_xy, J_n) per site, every tick
    jx, jn = J_DIR[axis]
    par, perp = j @ np.array([jx, jn]), j @ np.array([-jn, jx])
    scale = stress_scale(g[axis] / n, dens)
    return {"part": "S", "seed": seed_i, "axis": axis, "theta": theta, "L": box, "G": list(g), "density": dens,
            "pred": scale, "R": float(par[burn:].mean() / scale), "X": float(perp[burn:].mean() / abs(scale)),
            "relax": [float(par[0] / scale), float(par[1:9].mean() / scale), float(par[9:65].mean() / scale)]}


def mode_amplitude(seed: bytes, axis: int, kind: str, m: int, sign: int, box: int) -> np.ndarray:
    a, b = WAVE[(axis, kind)]
    weights = gk.STAGGERED[axis][1]
    r, q = np.mgrid[0:box, 0:box]
    s = (a * q + b * r) % box
    sig = sigma_field(axis, box)
    rng = rng_for(seed, box, f"axis{axis}{kind}", "stag-d")
    wave = sign * D_AMP * sig * np.sin(2 * math.pi * m * s / box)
    cells = np.zeros((box, box), dtype=np.uint8)
    for i in range(6):
        cells |= (rng.random((box, box)) < D + weights[i] * wave).astype(np.uint8) << i
    qvec = wave_vector(axis, kind, m, box)
    rate = d_boltzmann(axis, qvec) * float(qvec @ qvec)
    ticks = int(1.5 * math.log(5) / rate)
    z = gk.mode_series(cells, gk.key_for(seed, f"stag-d{box}{axis}{kind}"), ticks, np.array(weights, dtype=float),
                       sig * np.exp(-2j * math.pi * m * s / box))
    return z * (1 - 2 * (np.arange(len(z)) & 1))


def fit_rate(zp: np.ndarray, zm: np.ndarray) -> tuple[float, int]:
    """The single-exponential rule of fhp_green_kubo.fit_decay; returns the decay rate per tick."""
    e = zp[0] / abs(zp[0])
    a = (np.real(zp * np.conj(e)) - np.real(zm * np.conj(e))) / 2
    rm = np.convolve(a, np.ones(9) / 9, mode="same")
    end = len(a) - 5
    for t in range(20, len(a) - 5):
        if rm[t] < 0.2 * a[20]:
            end = t
            break
    t = np.arange(20, end + 1)
    return float(-np.polyfit(t, np.log(np.maximum(a[20:end + 1], 1e-9)), 1)[0]), int(end)


def dynamic_run(job: tuple) -> dict:
    _, seed_i, axis, kind, m, box = job
    seed = seed_i.to_bytes(32, "little")
    rate, end = fit_rate(mode_amplitude(seed, axis, kind, m, +1, box), mode_amplitude(seed, axis, kind, m, -1, box))
    qvec = wave_vector(axis, kind, m, box)
    q2 = float(qvec @ qvec)
    return {"part": "D", "seed": seed_i, "axis": axis, "kind": kind, "m": m, "L": box, "q": math.sqrt(q2),
            "D": rate / q2, "D_B": d_boltzmann(axis, qvec), "end": end}


def run_job(job: tuple) -> dict:
    return static_run(job) if job[0] == "S" else dynamic_run(job)


def all_jobs() -> list[tuple]:
    jobs: list[tuple] = [("S", s, a, th, S_L, S_BURN, S_T) for s in S_SEEDS for a in range(3) for th in S_THETAS]
    jobs += [("D", s, a, kind, m, D_L) for s in D_SEEDS for a in range(3) for kind, m in D_SETTINGS]
    return jobs


def job_id(r: dict) -> tuple:
    return ("S", r["seed"], r["axis"], r["theta"]) if r["part"] == "S" else (
        "D", r["seed"], r["axis"], r["kind"], r["m"])


# ---------------------------------------------------------------- analysis

def analyse(rows: list[dict]) -> list[str]:
    expected = {j[:4] if j[0] == "S" else j[:5] for j in all_jobs()}
    got = [job_id(r) for r in rows]
    if set(got) != expected or len(got) != len(expected) or any(
            r["L"] != (S_L if r["part"] == "S" else D_L) for r in rows):
        raise ValueError("records do not match the registered job list exactly")
    out = ["Part S, stress carried by staggered momentum (L = 256, 8 seeds per cell, 50,000 ticks each):"]
    ok_s = True
    for axis in range(3):
        for theta in S_THETAS:
            cell = [r for r in rows if r["part"] == "S" and r["axis"] == axis and r["theta"] == theta]
            r_mean, r_half = gk.mean_ci([r["R"] for r in cell])
            x_mean, x_half = gk.mean_ci([r["X"] for r in cell])
            passed = abs(r_mean - 1) <= TOL_S and r_half <= TOL_S and abs(x_mean) <= TOL_S
            ok_s &= passed
            relax = np.mean([r["relax"] for r in cell], axis=0)
            out.append(f"- axis {axis}, theta {theta}: predicted stress {np.mean([r['pred'] for r in cell]):+.5f}; "
                       f"R = {r_mean:.4f} ± {r_half:.4f}; X = {x_mean:+.4f} ± {x_half:.4f}; "
                       f"CI contains 1: {'yes' if abs(r_mean - 1) <= r_half else 'no'}; "
                       f"relaxation R(tick 0, 1..8, 9..64) = {relax[0]:+.2f}, {relax[1]:.2f}, {relax[2]:.2f}"
                       f"  ->  {'pass' if passed else 'FAIL'}")
    out.append(f"S1 (all nine cells within 2%): {'PASS' if ok_s else 'FAIL'}")

    def col(kind: str, m: int, key: str = "D", axis: int | None = None) -> np.ndarray:
        return np.array([np.mean([r[key] for r in rows if r["part"] == "D" and r["seed"] == s and r["kind"] == kind
                                  and r["m"] == m and (axis is None or r["axis"] == axis)]) for s in D_SEEDS])

    out.append("Part D, diffusion of the staggered modes (L = 512, 16 seeds, mean over the three axes):")
    res = {}
    for kind, m in D_SETTINGS:
        d_b = float(col(kind, m, "D_B").mean())
        mu, half = gk.mean_ci(col(kind, m))
        res[(kind, m)] = (mu / d_b, half / d_b)
        q = float(np.mean([r["q"] for r in rows if r["part"] == "D" and r["kind"] == kind and r["m"] == m]))
        per_axis = ", ".join(f"{col(kind, m, axis=a).mean():.4f}" for a in range(3))
        out.append(f"- {kind}, m {m} (q = {q:.5f}): D = {mu:.4f} ± {half:.4f}; Boltzmann {d_b:.4f}; "
                   f"ratio {mu / d_b:.4f} ± {half / d_b:.4f}; per axis {per_axis}")
    for name, key in (("D1 (along the axis)", ("par", 2)), ("D2 (across the axis)", ("perp", 1))):
        r, h = res[key]
        out.append(f"{name}: measured / Boltzmann = {r:.4f} ± {h:.4f}  ->  "
                   f"{'PASS' if abs(r - 1) <= TOL_D and h <= HALF_D else 'FAIL'}")
    ratio, rh = gk.mean_ci(col("perp", 1) / col("par", 2))
    pred = float(col("perp", 1, "D_B").mean() / col("par", 2, "D_B").mean())
    out.append(f"D3 (anisotropy): D_perp / D_par = {ratio:.2f} ± {rh:.2f} (Boltzmann {pred:.2f})  ->  "
               f"{'PASS' if ratio - rh > RATIO_MIN else 'FAIL'}")
    return out


def main() -> None:
    what = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "all"
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    if what in ("theory", "all"):
        print("\n".join(theory_lines()))
    rows = [json.loads(x) for x in PARTIAL.read_text().splitlines() if x.strip()] if PARTIAL.exists() else []
    t0 = time.time()
    if what in ("run", "all"):
        done = {job_id(r) for r in rows}
        jobs = [j for j in all_jobs() if (j[:4] if j[0] == "S" else j[:5]) not in done]
        gk.kernel()
        with open(PARTIAL, "a") as fh, Pool(workers) as pool:
            for r in pool.imap_unordered(run_job, jobs):
                rows.append(r)
                fh.write(json.dumps(r) + "\n")
                fh.flush()
    if what in ("run", "analyse", "all"):
        lines = analyse(rows)
        print("\n".join(lines))
        with open(OUT, "w") as fh:
            json.dump({"rows": sorted(rows, key=lambda r: [str(x) for x in job_id(r)]), "theory": theory_lines(),
                       "summary": lines, "runtime_s_this_invocation": time.time() - t0}, fh, indent=1)


if __name__ == "__main__":
    main()
