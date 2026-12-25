"""Tests for contracts/lattice_em.py (draft CONTRACT_LatticeEM_v0.1): exact laws first."""

from __future__ import annotations

import math
import random

import numpy as np
import pytest

from simtheory.contracts import lattice_em as em


def random_state(w: int, h: int, seed: int, charges: int = 12, fields: bool = False) -> em.EMState:
    rng = random.Random(seed)
    s = em.EMState.vacuum(w, h)
    for _ in range(charges):  # neutral start: a +/- pair on one node, so Gauss residual is zero
        i, j = rng.randrange(w), rng.randrange(h)
        s.pos[j][i] += 1
        s.neg[j][i] += 1
    for j in range(h):
        for i in range(w):
            s.bz[j][i] = rng.randint(-9, 9)
            if fields:
                s.ex[j][i] = rng.randint(-9, 9)
                s.ey[j][i] = rng.randint(-9, 9)
    return s


@pytest.mark.parametrize("x,den,want", [(2, 4, 0), (6, 4, 2), (-2, 4, 0), (-6, 4, -2),
                                        (3, 4, 1), (-3, 4, -1), (5, 4, 1), (7, 4, 2), (0, 4, 0)])
def test_round_half_even(x: int, den: int, want: int) -> None:
    assert em.round_half_even_div(x, den) == want


@pytest.mark.parametrize("fields", [False, True])
def test_gauss_and_charge_exact_every_tick(fields: bool) -> None:
    s = random_state(13, 11, seed=7, charges=20, fields=fields)
    g0, t0 = s.gauss_residuals(), s.token_totals()
    moved = 0
    for _ in range(150):
        moved += len(s.moves())
        s = s.step()
        assert s.gauss_residuals() == g0
        assert s.token_totals() == t0
        assert min(min(r) for r in s.pos) >= 0 and min(min(r) for r in s.neg) >= 0
    assert moved > 0  # the charge rule actually ran
    if not fields:
        assert all(v == 0 for row in g0 for v in row)


def test_vectorised_engine_matches_reference() -> None:
    for seed in range(4):
        s = random_state(12, 9, seed=seed, charges=25, fields=True)
        a = em.to_arrays(s)
        for _ in range(60):
            s = s.step()
            a = em.step_arrays(a)
            assert em.from_arrays(a, s.tick).state_root() == s.state_root()


def test_vacuum_exactly_reversible() -> None:
    s0 = random_state(10, 10, seed=3, charges=0, fields=True)
    s = s0
    for _ in range(300):
        s = s.step()
    for _ in range(300):
        s = s.unstep_vacuum()
    assert s.state_root() == s0.state_root()


def _crossing_frequency(series: list[int]) -> float:
    ts = []
    for t in range(1, len(series)):
        a, b = series[t - 1], series[t]
        if (a < 0) != (b < 0):
            ts.append(t - 1 + a / (a - b))
    return math.pi * (len(ts) - 1) / (ts[-1] - ts[0])


@pytest.mark.parametrize("modes", [2, 4, 8])
def test_axis_dispersion_matches_yee(modes: int) -> None:
    """A plane wave oscillates at the Yee frequency sin(w/2) = sin(k/2) / sqrt(DEN)."""
    w, h, amp = 64, 3, 1 << 24
    k = 2 * math.pi * modes / w
    ey = np.array([[round(amp * math.cos(k * (i + 0.5))) for i in range(w)]] * h, dtype=np.int64)
    z = np.zeros_like(ey)
    a = (z.copy(), ey, z.copy(), z.copy(), z.copy())
    series = []
    for _ in range(800):
        a = em.step_arrays(a)
        series.append(int(a[1][0, 0]))
    want = 2 * math.asin(math.sin(k / 2) / math.sqrt(em.DEN))
    assert _crossing_frequency(series) == pytest.approx(want, rel=2e-3)


def test_vacuum_shadow_energy_bounded() -> None:
    """Shadow energy stays within 1% over 3000 ticks for a dispersing pulse (rounding is unbiased)."""
    w = h = 48
    s = em.EMState.vacuum(w, h)
    for j in range(h):
        for i in range(w):
            s.bz[j][i] = round(5000 * math.exp(-((i - 24) ** 2 + (j - 24) ** 2) / 18))
    before = em.to_arrays(s)
    after = em.step_arrays(before)
    e0 = em.shadow_energy(before, after)
    for t in range(3000):
        before, after = after, em.step_arrays(after)
        if t % 50 == 0:
            assert em.shadow_energy(before, after) / e0 == pytest.approx(1, abs=0.01)


def test_influence_spreads_at_most_two_cells_per_tick() -> None:
    a = random_state(21, 21, seed=11, charges=40, fields=True)
    b = a.copy()
    b.ex[10][10] += 5
    for t in range(1, 5):
        a, b = a.step(), b.step()
        for g1, g2 in ((a.ex, b.ex), (a.ey, b.ey), (a.bz, b.bz), (a.pos, b.pos), (a.neg, b.neg)):
            for j in range(21):
                for i in range(21):
                    if g1[j][i] != g2[j][i]:
                        assert abs(i - 10) <= 2 * t and abs(j - 10) <= 2 * t


def test_work_by_currents_is_accounted() -> None:
    """A5: shadow energy + recorded heat stays flat while currents move a large share of the energy."""
    s = random_state(16, 16, seed=5, charges=60, fields=True)
    for g in (s.ex, s.ey, s.bz):
        for row in g:
            row[:] = [40 * v for v in row]
    first = None
    for _ in range(300):
        nxt = s.step()
        w = em.work_adjusted_energy(s, nxt)
        first = first or w
        assert w / first == pytest.approx(1, abs=0.01)
        s = nxt
    assert abs(s.heat) > 0.05 * first  # the heat term is doing real work in this test


def test_capacitor_energy_exact_when_no_rounding_occurs() -> None:
    """Fields uniform along y keep curl E = 0, so nothing is rounded and A5 holds exactly."""
    n, sheet, gap = 24, 12, 4
    s = em.EMState.vacuum(n, n)
    a0 = n // 2 - gap // 2
    for j in range(n):
        s.pos[j][a0] = sheet
        s.neg[j][a0 + gap] = sheet
        for i in range(a0, a0 + gap):
            s.ex[j][i] = sheet
    values = set()
    for _ in range(100):
        nxt = s.step()
        values.add(em.work_adjusted_energy(s, nxt))
        s = nxt
    assert len(values) == 1 and s.heat != 0


def test_out_of_range_state_is_refused_by_both_engines() -> None:
    s = em.EMState.vacuum(3, 3)
    s.ey[0][0], s.ey[0][1] = -(2**62), 2**62
    with pytest.raises(ValueError):
        s.step()
    with pytest.raises(ValueError):
        em.to_arrays(s)
    z = np.zeros((3, 3), dtype=np.int64)
    big = z.copy()
    big[0, 1] = 2**62
    with pytest.raises(ValueError):
        em.step_arrays((z, big, z, z, z))
