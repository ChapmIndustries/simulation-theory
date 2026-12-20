"""Preregistered follow-up 2: is the long-wavelength rise of FHP-I viscosity set by wavelength or by box size?

runs/2026-12-12_fhp_viscosity_sources.md found nu(m = 1) - nu(m = 4) = +0.057 +/- 0.018 at L = 256 and a
positive ln(1/k) term. In that test wavelength and box size were tied (m = 1 is the box-sized mode). Here the
wavenumber is held fixed while the box changes:

  k1 = 2 pi * 2/256 * 2/sqrt3 (0.0567): (L, m) = (128, 1), (256, 2), (512, 4)
  k2 = 2 pi * 1/256 * 2/sqrt3 (0.0283): (L, m) = (256, 1), (512, 2)

Hypotheses (either can fail):
  W (wavelength sets it): at fixed k, nu does not depend on L. Test: for k1, slope of nu against ln L,
    95% CI includes 0; and for k2, nu(512) - nu(256) 95% CI includes 0.
  S (box size matters): the k1 slope against ln L is positive with its CI excluding 0 (bigger box, more
    long-wavelength fluctuation modes feeding the tail, larger nu).
  Also reported: nu(k2) - nu(k1) at L = 512 (wavelength effect at fixed box), CI.
No numeric value is predicted.

PREREGISTRATION: committed before any run on seeds 0..11. Method exactly as fhp_viscosity_sources.py
(antithetic pairs, single shear mode, U0 = 0.12, fit window rule, d = 1/4, directions q, r, q+r), except
seeds 0..11 (kind "box", so the draws differ from the earlier test) and the box sizes above. Unit of
replication: the seed (mean over directions); Student t, 11 dof (2.201). No pilot run beyond timing one
(L = 512, m = 4) pair on seed 100.

Usage: python experiments/fhp_viscosity_boxsize.py [--workers N]
"""

from __future__ import annotations

import json
import math
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, "experiments")
from simtheory.fhp_obs import CVEC, DIRS, KHAT, SQ3, D, rng_for, run, s_field  # noqa: E402

NU_TH = 1 / (12 * D * (1 - D) ** 3) - 1 / 8
U0 = 0.12
K1 = ((128, 1), (256, 2), (512, 4))
K2 = ((256, 1), (512, 2))
SEEDS = range(12)
T11 = 2.201


def kmag(L: int, m: int) -> float:
    return 2 * math.pi * m / L * 2 / SQ3


def series(seed: bytes, L: int, direction: str, m: int, sign: int) -> np.ndarray:
    s = s_field(L, direction)
    kx, ky = KHAT[direction]
    tx, ty = -ky, kx
    u = sign * U0 * np.sin(2 * math.pi * m * s / L)
    rng = rng_for(seed, L, direction, "box")
    cells = np.zeros(s.shape, dtype=np.uint8)
    for i, (cx, cy) in enumerate(CVEC):
        p = D * (1 + 2 * (cx * tx + cy * ty) * u)
        cells |= (rng.random(s.shape) < p).astype(np.uint8) << i
    proj = np.array([cx * tx + cy * ty for cx, cy in CVEC])
    ph = np.exp(-2j * math.pi * m * s / L)
    k = kmag(L, m)
    T = int(1.5 * math.log(5) / (NU_TH * k * k))

    def observe(c):
        jp = sum(((c >> i) & 1).astype(np.float64) * proj[i] for i in range(6))
        return complex((jp * ph).sum())

    return np.array(run(seed, cells, T, observe))


def nu_pair(job) -> dict:
    seed_i, L, direction, m = job
    seed = seed_i.to_bytes(32, "little")
    zp = series(seed, L, direction, m, +1)
    zm = series(seed, L, direction, m, -1)
    e = zp[0] / abs(zp[0])
    a = (np.real(zp * np.conj(e)) - np.real(zm * np.conj(e))) / 2
    k = kmag(L, m)
    cap = int(1.5 * math.log(5) / (NU_TH * k * k))
    rm = np.convolve(a, np.ones(9) / 9, mode="same")
    end = min(cap, len(a) - 1)
    for t in range(20, min(cap, len(a) - 5)):
        if rm[t] < 0.2 * a[20]:
            end = t
            break
    t = np.arange(20, end + 1)
    lam = -np.polyfit(t, np.log(np.maximum(a[20:end + 1], 1e-9)), 1)[0]
    return {"seed": seed_i, "L": L, "dir": direction, "m": m, "nu": float(lam / k ** 2), "end": int(end)}


def ci(x) -> tuple[float, float]:
    x = np.asarray(x, dtype=float)
    return float(x.mean()), float(T11 * x.std(ddof=1) / math.sqrt(len(x)))


def analyse(rows) -> list[str]:
    def col(L, m):
        return np.array([np.mean([r["nu"] for r in rows if r["seed"] == j and r["L"] == L and r["m"] == m])
                         for j in SEEDS])

    out = [f"Theory (Boltzmann): nu = {NU_TH:.6f}", ""]
    for name, group in (("k1 = 0.0567", K1), ("k2 = 0.0283", K2)):
        out.append(f"{name}:")
        for L, m in group:
            mu, h = ci(col(L, m))
            out.append(f"- L {L}, m {m}: nu {mu:.4f} ± {h:.4f} ({100 * (mu / NU_TH - 1):+.1f}%)")
    lnL = np.log([L for L, _ in K1])
    slopes = np.array([np.polyfit(lnL, [col(L, m)[j] for L, m in K1], 1)[0] for j in range(len(SEEDS))])
    s, sh = ci(slopes)
    d2, d2h = ci(col(512, 2) - col(256, 1))
    dk, dkh = ci(col(512, 2) - col(512, 4))
    w = (s - sh <= 0 <= s + sh) and (d2 - d2h <= 0 <= d2 + d2h)
    out += ["", f"- k1 slope of nu against ln L: {s:+.4f} ± {sh:.4f}",
            f"- k2 nu(L=512) - nu(L=256): {d2:+.4f} ± {d2h:.4f}",
            f"- W (fixed k, no L dependence): {'CONSISTENT' if w else 'REJECTED'}",
            f"- S (box size raises nu, k1 slope > 0, CI excludes 0): {'YES' if s - sh > 0 else 'NO'}",
            f"- wavelength effect at L = 512, nu(k2) - nu(k1): {dk:+.4f} ± {dkh:.4f}"]
    return out


def main() -> None:
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    jobs = [(s, L, d, m) for s in SEEDS for d in DIRS for L, m in K1 + K2]
    jobs.sort(key=lambda j: -(j[1] / j[3]) ** 2 * j[1] ** 2)  # longest first
    # Resume support (operational only; added after a container restart killed the first run):
    # finished pairs are appended to a partial file and skipped on restart.
    partial = "runs/2026-12-12_fhp_viscosity_boxsize.partial.jsonl"
    rows = []
    try:
        with open(partial) as fh:
            rows = [json.loads(line) for line in fh if line.strip()]
    except FileNotFoundError:
        pass
    done = {(r["seed"], r["L"], r["dir"], r["m"]) for r in rows}
    jobs = [j for j in jobs if j not in done]
    t0 = time.time()
    with Pool(workers) as pool, open(partial, "a") as fh:
        for i, r in enumerate(pool.imap_unordered(nu_pair, jobs)):
            rows.append(r)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            if i % 12 == 0:
                print(f"{i + 1}/{len(jobs)} {r}  [{time.time() - t0:.0f} s]", flush=True)
    lines = analyse(rows)
    print("\n".join(lines))
    with open("runs/2026-12-12_fhp_viscosity_boxsize.json", "w") as fh:
        json.dump({"rows": sorted(rows, key=lambda r: (r["seed"], r["dir"], r["L"], r["m"])),
                   "summary": lines, "runtime_s": time.time() - t0}, fh, indent=1)


if __name__ == "__main__":
    main()
