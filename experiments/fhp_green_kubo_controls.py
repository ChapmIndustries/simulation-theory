"""Preregistered controls for the Green-Kubo study, asked for by ChatGPT's review of PR 32.

C1, drive amplitude (review P1-32-09). Every shear wave so far used U0 = 0.12; antithetic pairs cancel even powers
  of U0 but a relative bias of order U0^2 = 1.4% could remain, the size of the effects under study. Here: L = 512,
  m = 4 (k1 = 0.0567), same method and kernel, at U0 = 0.06 (64 seeds 500..563) and U0 = 0.03 (128 seeds 600..727);
  more seeds because the signal-to-noise ratio falls with U0. Reference: U0 = 0.12, nu = 0.6889 +/- 0.0033 (32
  seeds, runs/2026-12-12_fhp_green_kubo.md).
  E = nu(0.12) - nu(0.03), Welch 95% CI. "NO AMPLITUDE EFFECT DETECTED" if the CI includes 0, else "AMPLITUDE
  EFFECT". Reported either way: E, the same for 0.06, the extrapolation to zero drive (4 nu(0.06) - nu(0.12)) / 3,
  and per level the number of fits that met a non-positive amplitude inside the fit window (the registered fit
  clamps those to 1e-9 before the logarithm, a possible bias) and the number that ran to the cap.

C2, same box (review P1-32-08). The follow-up compares k4 at L = 1024 with k3 at L = 512, so box size and
  wavelength change together. Here: L = 1024, m = 2 (k3 = 0.0142), the follow-up's seeds 300..315 and directions.
  BOX = nu(L = 1024, m = 2) - 0.7059 (the L = 512 value, 32 seeds, half-width 0.0034), Welch 95% CI: "NO BOX EFFECT
  DETECTED" if it includes 0.
  STEP_IN_BOX = nu(1024, m = 1) - nu(1024, m = 2), paired per seed (m = 1 values from the follow-up's file), 95% CI,
  15 dof. Each fixed forecast is "compatible" if inside the CI: LOG +0.0085, MIX +0.0050 (addendum A2),
  SATURATION +0.0007. This is a comparison of fixed forecast values, not of model families.

PREREGISTRATION: committed before any run of C1 or C2 and before any follow-up (L = 1024, m = 1) result was read.

Usage: python experiments/fhp_green_kubo_controls.py c1|c2 [--workers N]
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
from simtheory import fhp_green_kubo as gk  # noqa: E402
from simtheory import fhp_green_kubo_followup as fu  # noqa: E402
from simtheory.fhp_obs import CVEC, KHAT, D, rng_for, s_field  # noqa: E402

C1_L, C1_M = 512, 4
C1_LEVELS = {0.06: tuple(range(500, 564)), 0.03: tuple(range(600, 728))}
C1_REF = (0.6889, 0.0033, 32)
C2_L, C2_M, C2_SEEDS = 1024, 2, fu.SEEDS
FORECASTS = {"LOG": 0.0085, "MIX": 0.0050, "SATURATION": 0.0007}
OUT = gk.ROOT / "runs" / "2026-12-12_fhp_green_kubo_controls.json"
PARTIAL = gk.ROOT / "runs" / "2026-12-12_fhp_green_kubo_controls.partial.jsonl"


def amplitude(seed: bytes, L: int, direction: str, m: int, sign: int, u0: float) -> np.ndarray:
    """gk.shear_amplitude with the drive amplitude as a parameter (same draws, same tie key rule)."""
    s = s_field(L, direction)
    kx, ky = KHAT[direction]
    tx, ty = -ky, kx
    u = sign * u0 * np.sin(2 * math.pi * m * s / L)
    rng = rng_for(seed, L, direction, "gk")
    cells = np.zeros(s.shape, dtype=np.uint8)
    for i, (cx, cy) in enumerate(CVEC):
        cells |= (rng.random(s.shape) < D * (1 + 2 * (cx * tx + cy * ty) * u)).astype(np.uint8) << i
    proj = np.array([cx * tx + cy * ty for cx, cy in CVEC])
    k = gk.kmag(L, m)
    ticks = int(1.5 * math.log(5) / (gk.NU0 * k * k))
    return gk.mode_series(cells, gk.key_for(seed, f"shear{L}{direction}"), ticks, proj,
                          np.exp(-2j * math.pi * m * s / L))


def run(job: tuple[str, int, int, str, int, float]) -> dict:
    part, seed_i, L, direction, m, u0 = job
    seed = seed_i.to_bytes(32, "little")
    zp, zm = amplitude(seed, L, direction, m, +1, u0), amplitude(seed, L, direction, m, -1, u0)
    k = gk.kmag(L, m)
    nu, end = gk.fit_decay(zp, zm, k)
    e = zp[0] / abs(zp[0])
    a = (np.real(zp * np.conj(e)) - np.real(zm * np.conj(e))) / 2
    cap = int(1.5 * math.log(5) / (gk.NU0 * k * k))
    return {"part": part, "seed": seed_i, "L": L, "dir": direction, "m": m, "u0": u0, "nu": nu, "end": end,
            "nonpositive": int((a[20:end + 1] <= 0).sum()), "hit_cap": bool(end >= min(cap, len(a) - 1))}


def jobs_for(part: str) -> list[tuple[str, int, int, str, int, float]]:
    if part == "c1":
        return [("c1", s, C1_L, d, C1_M, u0) for u0, seeds in C1_LEVELS.items() for s in seeds for d in gk.DIRS]
    return [("c2", s, C2_L, d, C2_M, gk.U0) for s in C2_SEEDS for d in gk.DIRS]


def select(rows: list[dict], part: str) -> list[dict]:
    mine = [r for r in rows if r["part"] == part]
    got = [(r["part"], r["seed"], r["L"], r["dir"], r["m"], r["u0"]) for r in mine]
    if len(got) != len(set(got)) or set(got) != set(jobs_for(part)) or not all(np.isfinite(r["nu"]) for r in mine):
        raise ValueError(f"{part}: records do not match the registered job list exactly")
    return mine


def per_seed(rows: list[dict]) -> np.ndarray:
    return np.array([np.mean([r["nu"] for r in rows if r["seed"] == s]) for s in sorted({r["seed"] for r in rows})])


def analyse_c1(rows: list[dict]) -> list[str]:
    mine = select(rows, "c1")
    ref, ref_h, ref_n = C1_REF
    out = [f"C1 drive amplitude at k1 (L = {C1_L}, m = {C1_M}); reference U0 = 0.12: nu {ref:.4f} ± {ref_h:.4f}"]
    stats = {}
    for u0 in C1_LEVELS:
        level = [r for r in mine if r["u0"] == u0]
        x = per_seed(level)
        mu, h = gk.mean_ci(x)
        stats[u0] = (mu, h, len(x))
        d, dh = gk.welch(ref, ref_h / gk.t975(ref_n - 1), ref_n, mu, h / gk.t975(len(x) - 1), len(x))
        out.append(f"- U0 = {u0}: nu {mu:.4f} ± {h:.4f} ({len(x)} seeds); nu(0.12) - nu({u0}) = {d:+.4f} ± {dh:.4f}; "
                   f"fits with a non-positive amplitude in the window: {sum(r['nonpositive'] > 0 for r in level)} of "
                   f"{len(level)}; ran to the cap: {sum(r['hit_cap'] for r in level)}")
    mu, h, n = stats[0.03]
    e, eh = gk.welch(ref, ref_h / gk.t975(ref_n - 1), ref_n, mu, h / gk.t975(n - 1), n)
    out.append(f"- E = nu(0.12) - nu(0.03) = {e:+.4f} ± {eh:.4f}  ->  "
               f"{'NO AMPLITUDE EFFECT DETECTED' if abs(e) <= eh else 'AMPLITUDE EFFECT'} "
               f"(an effect up to {abs(e) + eh:.4f} is not excluded)")
    out.append(f"- zero-drive extrapolation (4 nu(0.06) - nu(0.12)) / 3 = {(4 * stats[0.06][0] - ref) / 3:.4f}")
    return out


def analyse_c2(rows: list[dict], followup_rows: list[dict]) -> list[str]:
    mine = select(rows, "c2")
    fu.analyse(followup_rows)  # validates the follow-up record set
    x2 = per_seed(mine)
    x1 = per_seed(followup_rows)
    mu, h = gk.mean_ci(x2)
    box, box_h = gk.welch(mu, h / gk.t975(len(x2) - 1), len(x2), fu.NU_K3, fu.NU_K3_HALF / gk.t975(fu.NU_K3_N - 1),
                          fu.NU_K3_N)
    step, step_h = gk.mean_ci(x1 - x2)
    out = [f"C2 same box: L = {C2_L}, m = {C2_M} (k3): nu {mu:.4f} ± {h:.4f}",
           f"- BOX = nu(L = 1024, k3) - nu(L = 512, k3) = {box:+.4f} ± {box_h:.4f}  ->  "
           f"{'NO BOX EFFECT DETECTED' if abs(box) <= box_h else 'BOX EFFECT'}",
           f"- STEP_IN_BOX = nu(1024, m = 1) - nu(1024, m = 2) = {step:+.4f} ± {step_h:.4f} (paired, 16 seeds)"]
    out += [f"- forecast {name} {v:+.4f}: {'compatible' if abs(step - v) <= step_h else 'outside the interval'}"
            for name, v in FORECASTS.items()]
    return out


def main() -> None:
    part = sys.argv[1]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    rows = [json.loads(x) for x in PARTIAL.read_text().splitlines() if x.strip()] if PARTIAL.exists() else []
    done = {(r["part"], r["seed"], r["L"], r["dir"], r["m"], r["u0"]) for r in rows}
    gk.kernel()
    t0 = time.time()
    with open(PARTIAL, "a") as fh, Pool(workers) as pool:
        for r in pool.imap_unordered(run, [j for j in jobs_for(part) if j not in done]):
            rows.append(r)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
    lines = analyse_c1(rows) if part == "c1" else analyse_c2(
        rows, [json.loads(x) for x in fu.PARTIAL.read_text().splitlines() if x.strip()])
    print("\n".join(lines))
    previous = json.loads(OUT.read_text()) if OUT.exists() else {"rows": [], "summary": {}}
    keep = [r for r in previous["rows"] if r["part"] != part] + [r for r in rows if r["part"] == part]
    with open(OUT, "w") as fh:
        json.dump({"rows": sorted(keep, key=lambda r: (r["part"], r["u0"], r["seed"], r["dir"])),
                   "summary": previous["summary"] | {part: lines}}, fh, indent=1)
    print(f"[{time.time() - t0:.0f} s]")


if __name__ == "__main__":
    main()
