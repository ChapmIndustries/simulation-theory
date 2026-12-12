"""Preregistered FHP-I sound-speed test (CONTRACT_LatticeGas_v0.1 section 6).

PREREGISTRATION: this file (estimators, windows, seeds, tolerances) is committed before any run on
seeds 0..7. Windows were set on pilot seeds 100..103 only. Deviations from the contract text are
listed in DEVIATIONS below and in the run note.

Physics: FHP-I without rest particles has c_s = 1/sqrt(2) at every density (Frisch et al. 1987).
Ticks use the faithful ruleset-1 engine (fast.step with lazy tie bits, bit-exact with the ledger).

Geometry: axial (q, r) with Cartesian x = q e1 + r e2, e1 = (1, 0), e2 = (1/2, sqrt3/2).
Three directions, each a family of lattice lines: s = q, s = r, s = q + r (mod L). |grad s| =
2/sqrt3 for all three, so a mode m has |k| = 2 pi m / L * 2/sqrt3 and one unit of s is sqrt3/2
of Cartesian distance.

Estimators
- Dispersion: travelling waves, f_i = d (1 + delta + 2 c_i . u), delta = A cos(k s), u = c0 delta
  k_hat, A = 0.04 per mode, modes m = 2..5 superposed. Complex amplitude Z_m(t) = sum over cells
  of density * exp(-i k_m s); unwrap its phase; fit phase = -omega t + b on ticks 0..T_end where
  T_end is the first tick |Z_m| < 20% of |Z_m(0)| (capped at 2 periods). Per seed and direction,
  fit omega(k) = c0 k + alpha k^3 (no intercept) over the 8 (box, m) points; c_disp = c0.
- Peak: Gaussian density pulse delta = A_p exp(-s'^2 / (2 w^2)), w = 16, zero momentum, splits
  into two lobes. Sum the density over each line s = const, subtract the mean; on each side find
  the maximum of the profile correlated with the pulse shape, then take the centroid of the excess
  within 1.5 w of it. Least-squares fit of position vs tick on ticks ceil(2.5 w / (c |grad s|))
  .. T_p, T_p = (L/2 - 3w) / (c |grad s|); c_peak = mean of |left| and |right| slopes, converted to
  Cartesian distance.

Uncertainty: one estimate per seed (mean over boxes and directions); Student-t 95% with 7 dof.

PASS (contract): pooled within 5% of 1/sqrt2; each direction within 5%; direction spread <= 3%;
peak and dispersion pooled estimates agree within 3%; 95% half-width <= 2.5% of 1/sqrt2.

DEVIATIONS from the contract text (decided before the run):
1. Initial occupations are drawn with NumPy PCG64 seeded from BLAKE2b(seed, box, direction,
   kind), not by per-cell ledger hashes (speed). Tie bits are the ledger's.
2. Pulse amplitude A_p = 1/8 instead of 1/64: at 1/64 the per-line excess is ~6 particles against
   ~17 of shot noise at L = 256 and lobe tracking is noise-dominated (pilot seeds 100, 101).
3. Peak estimator: windowed first moments from the origin (contract text) were biased by the
   overlapping lobes and by noise in the denominator (pilot: estimates 1.7 to 3.3); replaced by the
   correlate-then-centroid estimator above, fitted only after the lobes separate. Pilot seeds
   100..102 then gave 0.66 to 0.78 per run (L = 256 noisier than 512). Pilot data were used only to
   choose estimators and windows, never for the reported result.

Usage: python experiments/fhp_sound_prereg.py [--pilot]
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import time

import numpy as np

from simtheory import fast
from simtheory.contracts import lattice_gas as lg

C_TH = 1 / math.sqrt(2)
D = 0.25
SQ3 = math.sqrt(3)
DIRS = ("q", "r", "q+r")
KHAT = {"q": (SQ3 / 2, -0.5), "r": (0.0, 1.0), "q+r": (SQ3 / 2, 0.5)}
CVEC = [(a + b / 2, b * SQ3 / 2) for a, b in lg.OFFSETS]
MODES = (2, 3, 4, 5)
A_MODE = 0.04
A_PULSE = 1 / 8
W_PULSE = 16
BOXES = (256, 512)


def s_field(L: int, direction: str) -> np.ndarray:
    r, q = np.mgrid[0:L, 0:L]
    return {"q": q, "r": r, "q+r": (q + r) % L}[direction]


def rng_for(seed: bytes, L: int, direction: str, kind: str) -> np.random.Generator:
    h = hashlib.blake2b(seed + L.to_bytes(4, "little") + direction.encode() + kind.encode(),
                        digest_size=16, person=b"st-sound-init").digest()
    return np.random.Generator(np.random.PCG64(int.from_bytes(h, "little")))


def sample(rng, probs: list[np.ndarray]) -> np.ndarray:
    cells = np.zeros(probs[0].shape, dtype=np.uint8)
    for i, p in enumerate(probs):
        cells |= (rng.random(p.shape) < np.clip(p, 0, 1)).astype(np.uint8) << i
    return cells


def density(cells: np.ndarray) -> np.ndarray:
    return sum(((cells >> i) & 1).astype(np.int32) for i in range(6))


def run(seed: bytes, cells: np.ndarray, ticks: int, observe):
    out = [observe(cells)]
    for t in range(ticks):
        bits, _ = fast.tie_bits_lazy(seed, t, cells)
        cells, _ = fast.step(cells, bits)
        out.append(observe(cells))
    return out


def dispersion(seed: bytes, L: int, direction: str):
    s = s_field(L, direction)
    kx, ky = KHAT[direction]
    delta = np.zeros((L, L))
    ux = np.zeros((L, L))
    uy = np.zeros((L, L))
    for m in MODES:
        dm = A_MODE * np.cos(2 * math.pi * m * s / L)
        delta += dm
        ux += C_TH * dm * kx
        uy += C_TH * dm * ky
    probs = [D * (1 + delta + 2 * (cx * ux + cy * uy)) for cx, cy in CVEC]
    cells = sample(rng_for(seed, L, direction, "disp"), probs)
    phases = {m: np.exp(-2j * math.pi * m * s / L) for m in MODES}
    kmag = {m: 2 * math.pi * m / L * 2 / SQ3 for m in MODES}
    T = int(2 * 2 * math.pi / (C_TH * kmag[MODES[0]]))  # two periods of the lowest mode
    series = run(seed, cells, T, lambda c: {m: complex((density(c) * phases[m]).sum()) for m in MODES})
    out = []
    for m in MODES:
        z = np.array([x[m] for x in series])
        a0 = abs(z[0])
        period = 2 * math.pi / (C_TH * kmag[m])
        end = len(z)
        for t in range(len(z)):
            if abs(z[t]) < 0.2 * a0 or t > 2 * period:
                end = t
                break
        ph = np.unwrap(np.angle(z[:end]))
        t = np.arange(end)
        slope = np.polyfit(t, ph, 1)[0]
        out.append((kmag[m], -slope, end))
    return out


def peak(seed: bytes, L: int, direction: str):
    s = s_field(L, direction)
    sp = np.where(s >= L // 2, s - L, s)                # signed distance from s = 0 in s units
    delta = A_PULSE * np.exp(-(sp.astype(float) ** 2) / (2 * W_PULSE ** 2))
    probs = [D * (1 + delta) for _ in CVEC]
    cells = sample(rng_for(seed, L, direction, "peak"), probs)
    grad = 2 / SQ3
    Tp = int((L / 2 - 3 * W_PULSE) / (C_TH * grad))
    idx = np.arange(L)
    signed = np.where(idx >= L // 2, idx - L, idx)

    def profile(c):
        dens = density(c)
        prof = np.bincount(s.ravel(), weights=dens.ravel(), minlength=L)
        return prof - prof.mean()

    profs = run(seed, cells, Tp, profile)
    kern = np.exp(-(signed.astype(float) ** 2) / (2 * W_PULSE ** 2))
    kf = np.conj(np.fft.fft(kern))

    def lobe(prof, side):
        sm = np.real(np.fft.ifft(np.fft.fft(prof) * kf))   # circular correlation with the pulse shape
        mask = (signed > 0) if side > 0 else (signed < 0)
        i0 = signed[int(np.argmax(np.where(mask, sm, -np.inf)))]
        win = np.abs(signed - i0) <= 1.5 * W_PULSE           # centroid of the excess near the peak
        return float((prof[win] * signed[win]).sum() / prof[win].sum())

    t_start = math.ceil(2.5 * W_PULSE / (C_TH * grad))      # lobes separated by > 5 widths
    ts = np.arange(t_start, Tp + 1)
    pr = [lobe(profs[t], +1) for t in ts]
    pl = [lobe(profs[t], -1) for t in ts]
    vr = np.polyfit(ts, pr, 1)[0]
    vl = np.polyfit(ts, pl, 1)[0]
    return 0.5 * (abs(vr) + abs(vl)) / grad   # s-units per tick -> Cartesian distance per tick


def tquant975(dof: int) -> float:
    return {3: 3.182, 7: 2.365}[dof]


def main(pilot: bool) -> None:
    seeds = list(range(100, 104)) if pilot else list(range(8))
    t0 = time.time()
    rows = []
    for j in seeds:
        seed = j.to_bytes(32, "little")
        for direction in DIRS:
            pts = []
            peaks = []
            for L in BOXES:
                pts += dispersion(seed, L, direction)
                peaks.append(peak(seed, L, direction))
            k = np.array([p[0] for p in pts])
            w = np.array([p[1] for p in pts])
            X = np.stack([k, k ** 3], axis=1)
            c0, alpha = np.linalg.lstsq(X, w, rcond=None)[0]
            rows.append({"seed": j, "dir": direction, "c_disp": float(c0), "alpha": float(alpha),
                         "c_peak_256": float(peaks[0]), "c_peak_512": float(peaks[1]),
                         "points": [(float(a), float(b), int(c)) for a, b, c in pts]})
            print(f"seed {j} {direction:>3}: c_disp {c0:.4f} (alpha {alpha:+.3f}), "
                  f"c_peak {peaks[0]:.4f} / {peaks[1]:.4f}   [{time.time() - t0:.0f} s]", flush=True)
    report(rows, seeds, pilot)


def report(rows, seeds, pilot):
    n = len(seeds)
    tq = tquant975(n - 1)

    def per_seed(key):
        return np.array([np.mean([r[key] for r in rows if r["seed"] == j]) for j in seeds])

    disp = per_seed("c_disp")
    pk = np.array([np.mean([0.5 * (r["c_peak_256"] + r["c_peak_512"]) for r in rows if r["seed"] == j])
                   for j in seeds])
    pooled = disp.mean()
    half = tq * disp.std(ddof=1) / math.sqrt(n)
    by_dir = {d: np.mean([r["c_disp"] for r in rows if r["dir"] == d]) for d in DIRS}
    spread = (max(by_dir.values()) - min(by_dir.values())) / C_TH
    agree = abs(pk.mean() - pooled) / C_TH
    checks = {
        "pooled within 5%": abs(pooled / C_TH - 1) <= 0.05,
        "each direction within 5%": all(abs(v / C_TH - 1) <= 0.05 for v in by_dir.values()),
        "direction spread <= 3%": spread <= 0.03,
        "peak vs dispersion within 3%": agree <= 0.03,
        "95% half-width <= 2.5%": half / C_TH <= 0.025,
    }
    lines = [
        f"Pooled dispersion estimate c_s = {pooled:.4f} ± {half:.4f} (95%, t_{n - 1}), "
        f"theory {C_TH:.4f}, deviation {100 * (pooled / C_TH - 1):+.2f}%",
        f"Pooled peak estimate c_s = {pk.mean():.4f} (deviation {100 * (pk.mean() / C_TH - 1):+.2f}%)",
        "By direction (dispersion): " + ", ".join(f"{d} {v:.4f}" for d, v in by_dir.items())
        + f"; spread {100 * spread:.2f}%",
        f"Peak vs dispersion: {100 * agree:.2f}%",
    ] + [f"- {name}: {'PASS' if ok else 'FAIL'}" for name, ok in checks.items()]
    lines.append(f"OVERALL: {'PASS' if all(checks.values()) else 'FAIL'}")
    print("\n".join(lines))
    if not pilot:
        with open("runs/2026-12-12_fhp_sound_prereg.json", "w") as fh:
            json.dump({"rows": rows, "summary": lines}, fh, indent=1)


if __name__ == "__main__":
    main("--pilot" in sys.argv)
