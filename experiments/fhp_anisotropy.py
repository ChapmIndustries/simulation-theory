"""Preregistered: kinetic theory says FHP-I viscosity at finite wavelength depends on direction. Does it?

experiments/fhp_boltzmann_dispersion.py gives the linearised-Boltzmann shear viscosity nu_B(k, angle). Its k^2
coefficient is strongly anisotropic (a rank-6 lattice tensor, cos 6 theta): for a wave vector perpendicular to a
lattice direction (30, 90, 150 degrees; every shear wave this project has run so far) nu_B = nu0 - 2.54 k^2, but for
a wave vector along a lattice direction (0, 60, 120 degrees) nu_B = nu0 + 1.17 k^2. No simulation in this project
has looked at the second class. This is a prediction with a sign, a size and no free parameter, made before data.

Runs (C kernel, method of experiments/fhp_green_kubo.py: antithetic pairs, U0 = 0.12, same fit rule), L = 512,
16 seeds 400..415, three directions per class:
  class P (perpendicular; s = q, r, q + r; k = 2 pi m / L * 2 / sqrt3):  m = 6 (k = 0.08502), m = 8 (k = 0.11336)
  class A (along;         s = 2q + r, q + 2r, r - q; k = 4 pi m / L):   m = 4 (k = 0.09817)
Per seed: mean over the class's three directions.
  D = nu_A(0.09817) - [nu_P(0.08502) + nu_P(0.11336)] / 2,  mean over seeds, 95% CI (Student t, 15 dof).
Prediction: D_B = the same combination of nu_B (printed by the script; +0.0373), assuming the beyond-Boltzmann
excess (about 0.03, slowly varying in k) is the same in both classes.
  ANISO (must hold for the prediction to count as confirmed): the CI of D excludes 0, D > 0, and |D - D_B| <= 0.010
     (0.010 = one third of the beyond-Boltzmann excess: team choice for how direction-dependent that part may be).
  If the CI of D includes 0: ISOTROPIC (prediction refuted). Otherwise, with |D - D_B| > 0.010: WRONG SIZE.
Reported, not tests: each class's excess over nu_B.

PREREGISTRATION: committed before any run at L = 512 on any seed. No physics pilot: the tests run one pair in a
48-cell box to check the pipeline (a value between 0.2 and 1.5 is all they look at). (The class P method was run before
at other k; class A has never been run.)

Usage: python experiments/fhp_anisotropy.py [--workers N]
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
from simtheory import fhp_boltzmann_dispersion as bd  # noqa: E402
from simtheory import fhp_green_kubo as gk  # noqa: E402
from simtheory.fhp_obs import CVEC, SQ3, D, rng_for  # noqa: E402

L, SEEDS, TOL = 512, tuple(range(400, 416)), 0.010
# direction name -> (coefficients (a, b) of s = a q + b r, unit wave vector, k per unit m at box size L)
DIRECTIONS = {
    "q": ((1, 0), (SQ3 / 2, -0.5), "P"), "r": ((0, 1), (0.0, 1.0), "P"), "q+r": ((1, 1), (SQ3 / 2, 0.5), "P"),
    "2q+r": ((2, 1), (1.0, 0.0), "A"), "q+2r": ((1, 2), (0.5, SQ3 / 2), "A"), "r-q": ((-1, 1), (-0.5, SQ3 / 2), "A"),
}
SETTINGS = (("P", 6), ("P", 8), ("A", 4))
OUT = gk.ROOT / "runs" / "2026-12-12_fhp_anisotropy.json"
PARTIAL = gk.ROOT / "runs" / "2026-12-12_fhp_anisotropy.partial.jsonl"


def kmag(cls: str, m: int, box: int = L) -> float:
    return 2 * math.pi * m / box * (2 / SQ3 if cls == "P" else 2.0)


def phase_field(direction: str, box: int) -> np.ndarray:
    (a, b), _, _ = DIRECTIONS[direction]
    r, q = np.mgrid[0:box, 0:box]
    return (a * q + b * r) % box


def amplitude(seed: bytes, direction: str, m: int, sign: int, box: int = L) -> np.ndarray:
    _, (kx, ky), cls = DIRECTIONS[direction]
    s = phase_field(direction, box)
    tx, ty = -ky, kx
    u = sign * gk.U0 * np.sin(2 * math.pi * m * s / box)
    rng = rng_for(seed, box, direction, "aniso")
    cells = np.zeros(s.shape, dtype=np.uint8)
    for i, (cx, cy) in enumerate(CVEC):
        cells |= (rng.random(s.shape) < D * (1 + 2 * (cx * tx + cy * ty) * u)).astype(np.uint8) << i
    proj = np.array([cx * tx + cy * ty for cx, cy in CVEC])
    k = kmag(cls, m, box)
    ticks = int(1.5 * math.log(5) / (gk.NU0 * k * k))
    return gk.mode_series(cells, gk.key_for(seed, f"aniso{box}{direction}"), ticks, proj,
                          np.exp(-2j * math.pi * m * s / box))


def run(job: tuple[int, str, int, int]) -> dict:
    seed_i, direction, m, box = job
    seed = seed_i.to_bytes(32, "little")
    cls = DIRECTIONS[direction][2]
    nu, end = gk.fit_decay(amplitude(seed, direction, m, +1, box), amplitude(seed, direction, m, -1, box),
                           kmag(cls, m, box))
    return {"seed": seed_i, "dir": direction, "cls": cls, "m": m, "L": box, "nu": nu, "end": end}


def theory(cls: str, m: int) -> float:
    khat = next(v[1] for v in DIRECTIONS.values() if v[2] == cls)
    return bd.nu_boltzmann(kmag(cls, m), khat)


def analyse(rows: list[dict]) -> list[str]:
    expected = {(s, d, m) for s in SEEDS for cls, m in SETTINGS for d, v in DIRECTIONS.items() if v[2] == cls}
    got = [(r["seed"], r["dir"], r["m"]) for r in rows]
    if (set(got) != expected or len(got) != len(expected) or any(r["L"] != L for r in rows)
            or any(r["cls"] != DIRECTIONS[r["dir"]][2] for r in rows)):  # class comes from the direction (P2-32-R2-04)
        raise ValueError("records do not match the registered job list exactly")

    def col(cls: str, m: int) -> np.ndarray:
        return np.array([np.mean([r["nu"] for r in rows if r["seed"] == s and r["cls"] == cls and r["m"] == m])
                         for s in SEEDS])

    out = []
    for cls, m in SETTINGS:
        mu, h = gk.mean_ci(col(cls, m))
        out.append(f"class {cls}, m {m} (k = {kmag(cls, m):.5f}): nu {mu:.4f} ± {h:.4f}; Boltzmann {theory(cls, m):.4f}; "
                   f"excess {mu - theory(cls, m):+.4f}")
    d, dh = gk.mean_ci(col("A", 4) - (col("P", 6) + col("P", 8)) / 2)
    d_b = theory("A", 4) - (theory("P", 6) + theory("P", 8)) / 2
    # Review P2-32-R2-02 (after the run, which is unaffected): an interval containing both 0 and the prediction
    # cannot tell them apart; that is now called INCONCLUSIVE instead of ISOTROPIC.
    verdict = ("INCONCLUSIVE" if abs(d - d_b) <= dh else "ISOTROPIC (prediction refuted)") if abs(d) <= dh else (
        "ANISO (prediction confirmed)" if d > 0 and abs(d - d_b) <= TOL else "WRONG SIZE")
    out += [f"D = nu_A - mean(nu_P) = {d:+.4f} ± {dh:.4f}; Boltzmann prediction D_B = {d_b:+.4f}; "
            f"D - D_B = {d - d_b:+.4f} (tolerance {TOL})", f"verdict: {verdict}"]
    return out


def main() -> None:
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    rows = [json.loads(x) for x in PARTIAL.read_text().splitlines() if x.strip()] if PARTIAL.exists() else []
    done = {(r["seed"], r["dir"], r["m"]) for r in rows}
    jobs = [(s, d, m, L) for s in SEEDS for cls, m in SETTINGS for d, v in DIRECTIONS.items()
            if v[2] == cls and (s, d, m) not in done]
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
        json.dump({"rows": sorted(rows, key=lambda r: (r["seed"], r["dir"], r["m"])), "summary": lines,
                   "runtime_s_this_invocation": time.time() - t0}, fh, indent=1)


if __name__ == "__main__":
    main()
