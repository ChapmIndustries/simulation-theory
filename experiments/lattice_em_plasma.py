"""Release a neutral cold slab at two densities. Run with PYTHONPATH=src python experiments/lattice_em_plasma.py.

All time evolution and audit sums are integer. Only the prediction, crossing times and
reported ratios use floats. The fixed test plan is in runs/2026-12-25_lattice_em_plasma.md.
"""

from __future__ import annotations

import math

from simtheory.contracts import lattice_em as em

WIDTH, HEIGHT = 24, 5
LEFT, RIGHT = 6, 17
AMPLITUDE, TICKS = 1 << 22, 4096
DENSITIES = (1 << 28, 1 << 26)


def prediction(n: int) -> float:
    return 2 * math.asin(math.sqrt(n / em.MASS) / 2)


def slab(n: int) -> em.EMState:
    s = em.EMState.vacuum(WIDTH, HEIGHT, em.RULESET_PLASMA)
    for j in range(HEIGHT):
        for i in range(LEFT, RIGHT + 1):
            s.pos[j][i] = s.neg[j][i] = n
            if i < RIGHT:
                s.ex[j][i] = AMPLITUDE
                s.px[j][i] = AMPLITUDE // 2  # zero *centered* momentum at release
        s.neg[j][LEFT] -= AMPLITUDE
        s.neg[j][RIGHT] += AMPLITUDE
    return s


def dipole(s: em.EMState) -> int:
    return sum(i * (s.pos[j][i] - s.neg[j][i]) for j in range(s.height) for i in range(s.width))


def downward_crossings(series: list[int]) -> list[float]:
    return [t + a / (a - b) for t, (a, b) in enumerate(zip(series, series[1:])) if a > 0 >= b]


def check_mode(s: em.EMState, prev: em.EMState, n: int) -> None:
    """Extra diagnostics independent of the dipole estimator. Fail on any denied request."""
    e, p = s.ex[0][LEFT], s.px[0][LEFT]
    for j in range(HEIGHT):
        for i in range(WIDTH):
            active = LEFT <= i < RIGHT
            if (s.ex[j][i], s.px[j][i]) != ((e, p) if active else (0, 0)):
                raise RuntimeError(f"slab mode lost at tick {s.tick}")
            if s.ey[j][i] or s.bz[j][i] or s.py[j][i]:
                raise RuntimeError(f"unexpected transverse component at tick {s.tick}")
            # B stays zero, so Ex' - Ex is the signed grant. Test nearest-even independently.
            grant = s.ex[j][i] - prev.ex[j][i]
            error = 2 * abs(em.MASS * grant - n * s.px[j][i])
            if error > em.MASS or (error == em.MASS and grant % 2):
                raise RuntimeError(f"limited or incorrectly rounded flux at tick {s.tick}")


def run(n: int) -> None:
    start = slab(n)
    s = start
    arrays = em.to_arrays(s)
    totals = s.token_totals()
    g = s.gauss_residuals()
    if totals[0] != totals[1] or any(any(row) for row in g):
        raise RuntimeError("invalid initial charge or Gauss residual")
    series = [dipole(s)]
    energies: list[int] = []
    peak_kinetic = 0
    for t in range(TICKS + 1):
        replay = em.from_arrays(arrays, t)
        if replay != s or replay.state_root() != s.state_root():
            raise RuntimeError(f"replay disagrees at tick {t}")
        if s.pos != start.pos or s.token_totals() != totals or any(min(row) < 0 for row in s.neg + s.pos):
            raise RuntimeError(f"A1 failed at tick {t}")
        if s.gauss_residuals() != g:
            raise RuntimeError(f"A2 failed at tick {t}")
        if t == TICKS:
            break
        prev, s = s, s.step()
        arrays = em.step_arrays(arrays)
        check_mode(s, prev, n)
        series.append(dipole(s))
        energies.append(em.total_shadow_energy(prev, s))
        peak_kinetic = max(peak_kinetic, s.kinetic_energy())

    crossings = downward_crossings(series)
    if len(crossings) < 75:
        raise RuntimeError(f"too few oscillations at N={n}")
    measured = math.tau * (len(crossings) - 1) / (crossings[-1] - crossings[0])
    error = measured / prediction(n) - 1
    h0 = energies[0]
    if h0 <= 0:
        raise RuntimeError("initial shadow energy must be positive")
    peak = max(abs(h - h0) for h in energies)
    print(f"N={n} ticks={TICKS} audited_states={TICKS+1} A1=A2=replay=exact limited_links=0")
    print(f"  D0={series[0]} Dmin={min(series)} Dmax={max(series)}")
    print(f"  downward={len(crossings)} first={crossings[0]:.9f} last={crossings[-1]:.9f}")
    print(f"  measured={measured:.15f} rad/tick relative_error={error:+.9e}")
    print(f"  H0={h0} Hmin={min(energies)} Hmax={max(energies)} Hlast={energies[-1]}")
    print(f"  peak_drift={peak/h0:.9e} final_drift={(energies[-1]-h0)/h0:+.9e} peak_K/H0={peak_kinetic/h0:.9f}")
    print(f"  final_root={s.state_root().hex()}")
    if not abs(error) <= 2e-5 or peak * 1000 > h0:
        raise RuntimeError(f"frequency or energy outside tolerance at N={n}")


def main() -> None:
    print("Limits: abs(relative frequency error) <= 2e-5, peak abs(relative H change) <= 1e-3")
    for n in DENSITIES:
        print(f"N={n} prediction={prediction(n):.15f} rad/tick", flush=True)
    for n in DENSITIES:
        run(n)
    print("PASS both densities")


if __name__ == "__main__":
    main()
