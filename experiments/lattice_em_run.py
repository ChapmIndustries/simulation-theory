"""First measurements of the lattice electromagnetism contract (draft CONTRACT_LatticeEM_v0.1).

Run: python experiments/lattice_em_run.py   (about a minute; prints a summary and writes JSON)

1. Light: plane waves along an axis and along a diagonal, measured frequency vs the Yee formula
   sin^2(w/2) = (sin^2(kx/2) + sin^2(ky/2)) / DEN, and the resulting speed of light and anisotropy.
2. Energy: drift of the leapfrog shadow energy over 100,000 ticks at two amplitudes (rounding error
   is relatively larger for weak fields).
3. Charge: a "capacitor" of separated + and - token sheets joined by their exact field, released.
   Gauss residual and token totals are audited on every tick.
"""

from __future__ import annotations

import json
import math
import sys

import numpy as np

from simtheory.contracts import lattice_em as em


def crossing_frequency(series: list[int]) -> float:
    ts = [t - 1 + a / (a - b) for t, (a, b) in enumerate(zip(series, series[1:]), 1) if (a < 0) != (b < 0)]
    return math.pi * (len(ts) - 1) / (ts[-1] - ts[0])


def yee_omega(kx: float, ky: float) -> float:
    return 2 * math.asin(math.sqrt((math.sin(kx / 2) ** 2 + math.sin(ky / 2) ** 2) / em.DEN))


def plane_wave(n: int, mx: int, my: int, ticks: int = 1500, amp: int = 1 << 24) -> dict:
    kx, ky = 2 * math.pi * mx / n, 2 * math.pi * my / n
    ii, jj = np.meshgrid(np.arange(n), np.arange(n))
    # E perpendicular to k, sampled at the Yee link midpoints; B starts at zero (standing wave)
    ux, uy = (-ky, kx) if (mx, my) != (0, 0) else (0, 1)
    norm = math.hypot(ux, uy)
    ex = np.rint(amp * ux / norm * np.cos(kx * (ii + 0.5) + ky * jj)).astype(np.int64)
    ey = np.rint(amp * uy / norm * np.cos(kx * ii + ky * (jj + 0.5))).astype(np.int64)
    z = np.zeros_like(ex)
    a = (ex, ey, z.copy(), z.copy(), z.copy())
    probe = 1 if abs(uy) >= abs(ux) else 0
    series = []
    for _ in range(ticks):
        a = em.step_arrays(a)
        series.append(int(a[probe][0, 0]))
    w = crossing_frequency(series)
    k = math.hypot(kx, ky)
    return {"mx": mx, "my": my, "k": k, "omega_measured": w, "omega_yee": yee_omega(kx, ky),
            "rel_error": w / yee_omega(kx, ky) - 1, "phase_speed": w / k}


def energy_drift(amp: int, ticks: int = 100_000, n: int = 48) -> dict:
    ii, jj = np.meshgrid(np.arange(n), np.arange(n))
    bz = np.rint(amp * np.exp(-((ii - n // 2) ** 2 + (jj - n // 2) ** 2) / 18)).astype(np.int64)
    z = np.zeros_like(bz)
    before = (z.copy(), z.copy(), bz, z.copy(), z.copy())
    after = em.step_arrays(before)
    e0 = em.shadow_energy(before, after)
    xs, ys = [], []
    for t in range(ticks):
        before, after = after, em.step_arrays(after)
        if t % 500 == 0:
            xs.append(t)
            ys.append(em.shadow_energy(before, after) / e0)
    slope = float(np.polyfit(xs, ys, 1)[0])
    return {"amp": amp, "ticks": ticks, "min": min(ys), "max": max(ys), "final": ys[-1],
            "trend_per_10k_ticks": slope * 1e4}


def capacitor(n: int = 32, sheet: int = 3, gap: int = 4, ticks: int = 400) -> dict:
    """+sheet tokens per node on column a, -sheet on column a+gap, field sheet on links between."""
    s = em.EMState.vacuum(n, n)
    a0 = n // 2 - gap // 2
    for j in range(n):
        s.pos[j][a0] = sheet
        s.neg[j][a0 + gap] = sheet
        for i in range(a0, a0 + gap):
            s.ex[j][i] = sheet
    g0 = s.gauss_residuals()
    assert all(v == 0 for row in g0 for v in row)
    t0 = s.token_totals()
    arr = em.to_arrays(s)
    sep, field_e, check_every = [], [], 10
    for t in range(1, ticks + 1):
        arr = em.step_arrays(arr)
        pos, neg = arr[3], arr[4]
        cols = np.arange(n)
        # dipole moment along x per row: sum x*(pos-neg) measured relative to the start centre
        d = float((((pos - neg).sum(axis=0)) * (cols - n / 2)).sum()) / n
        sep.append(d)
        field_e.append(int((arr[0] ** 2).sum() + (arr[1] ** 2).sum()))
        if t % check_every == 0:
            st = em.from_arrays(arr, t)
            assert st.gauss_residuals() == g0, "Gauss residual changed"
            assert st.token_totals() == t0, "tokens not conserved"
    sign_changes = sum(1 for x, y in zip(sep, sep[1:]) if (x > 0) != (y > 0))
    return {"n": n, "sheet": sheet, "gap": gap, "ticks": ticks, "dipole_start": -sheet * gap,
            "dipole_first_20": [round(x, 2) for x in sep[:20]], "dipole_min": min(sep),
            "dipole_max": max(sep), "dipole_sign_changes": sign_changes,
            "field_energy_first": field_e[0], "field_energy_last": field_e[-1],
            "audits": f"Gauss and token totals exact at every {check_every}th tick"}


def main() -> None:
    n = 64
    light = [plane_wave(n, m, 0) for m in (1, 2, 4, 8)] + [plane_wave(n, m, m) for m in (1, 2, 4, 8)]
    # anisotropy at equal |k| from the (verified) Yee formula
    aniso = []
    for k in (0.1, 0.5, 1.0, 1.5):
        wa = yee_omega(k, 0)
        wd = yee_omega(k / math.sqrt(2), k / math.sqrt(2))
        aniso.append({"k": k, "speed_axis": wa / k, "speed_diag": wd / k, "diag_over_axis": wd / wa})
    out = {"den": em.DEN, "threshold": em.THRESHOLD, "continuum_c": 1 / math.sqrt(em.DEN),
           "light": light, "anisotropy": aniso,
           "energy": [energy_drift(5000), energy_drift(5_000_000)],
           "capacitor": capacitor()}
    path = sys.argv[1] if len(sys.argv) > 1 else "runs/2026-12-25_lattice_em_first.json"
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    for r in light:
        print(f"wave ({r['mx']},{r['my']}): k={r['k']:.4f} w={r['omega_measured']:.6f} "
              f"yee={r['omega_yee']:.6f} err={r['rel_error']:+.2e} speed={r['phase_speed']:.4f}")
    for r in aniso:
        print(f"|k|={r['k']}: axis {r['speed_axis']:.4f} diag {r['speed_diag']:.4f} ratio {r['diag_over_axis']:.4f}")
    for r in out["energy"]:
        print(f"energy amp={r['amp']}: min {r['min']:.5f} max {r['max']:.5f} final {r['final']:.5f} "
              f"trend {r['trend_per_10k_ticks']:+.5f}/10k")
    c = out["capacitor"]
    print("capacitor:", {k: c[k] for k in c if k != "dipole_first_20"})
    print("dipole first 20 ticks:", c["dipole_first_20"])


if __name__ == "__main__":
    main()
