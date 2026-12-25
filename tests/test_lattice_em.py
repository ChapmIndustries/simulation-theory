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


# v0.2. The original v0.1 cases above continue to exercise the default API.
def plasma_box(n: int, w: int = 5, h: int = 3) -> em.EMState:
    s = em.EMState.vacuum(w, h, ruleset=em.RULESET_PLASMA)
    for j in range(h):
        for i in range(w):
            s.pos[j][i] = s.neg[j][i] = n
    return s


def audited_step(s: em.EMState) -> em.EMState:
    before = s.state_root()
    arr = em.to_arrays(s)
    t = s.step()
    other = em.from_arrays(em.step_arrays(arr), s.tick + 1)
    assert s.state_root() == before == em.from_arrays(arr, s.tick).state_root()
    assert t == other and t.state_root() == other.state_root()
    assert t.pos == s.pos and t.token_totals() == s.token_totals()
    assert all(min(row) >= 0 for row in t.pos + t.neg)
    assert t.gauss_residuals() == s.gauss_residuals()
    return t


def test_legacy_codec_and_drift_regression() -> None:
    # Computed with the untouched 5eb2f00 implementation.
    s = em.EMState.vacuum(4, 3)
    s.pos[1][0], s.neg[1][3], s.bz[2][3] = 3, 3, -5
    s.ex[1][:3] = [3] * 3
    assert len(em.to_arrays(s)) == 5
    assert s.state_root().hex() == "4af7a6a8b12908cb6986931e9a4075c0dab20465fcff23b75afd614af03c36cc"
    for _ in range(19):
        s = s.step()
    assert s.state_root().hex() == "c06d19dd2e9e347709a2f5dcd6a5a9ca55d729a7e8dd25a2afae6a5fd6e9507a"


def test_six_tick_cold_slab_and_codec() -> None:
    # Exact full-amplitude cycle. The root vectors use separately packed analytic rows.
    m = em.MASS
    s = plasma_box(0)
    for j in range(3):
        s.pos[j] = [0, m, m, m, 0]
        s.neg[j] = [0, m - 4, m, m + 4, 0]
        s.ex[j] = [0, 4, 4, 0, 0]
        s.px[j] = [0, 2, 2, 0, 0]
    original = s.copy()
    assert s.state_root().hex() == "d77cacf057b553ea5f47f35452342665332b8538f546b33113331b0681f9b355"
    assert not any(map(any, s.gauss_residuals()))
    for e, p in [(2, -2), (-2, -4), (-4, -2), (-2, 2), (2, 4), (4, 2)]:
        t = audited_step(s)
        assert t.ex == [[0, e, e, 0, 0]] * 3
        assert t.px == [[0, p, p, 0, 0]] * 3
        assert t.neg == [[0, m - e, m, m + e, 0]] * 3
        assert t.kinetic_energy() == 6 * m * p**2
        assert em.total_shadow_energy(s, t) == 72 * m
        s = t
    assert s.grids() == original.grids()
    assert s.state_root().hex() == "4dc026051a39f12be2eb456e2191d40458f9e606171261d9e124e9f4368919fe"


@pytest.mark.parametrize("p,grant", [(1, 0), (-1, 0), (3, 2), (-3, -2), (5, 2), (-5, -2)])
def test_momentum_alone_drives_wrapped_flux(p: int, grant: int) -> None:
    n = em.MASS // 2
    s = plasma_box(n)
    s.px[1][-1] = p
    s.py[-1][2] = -p
    t = audited_step(s)
    assert (t.ex[1][-1], t.ey[-1][2]) == (grant, -grant)
    assert (t.neg[1][-1], t.neg[1][0]) == (n - grant, n + grant)
    assert (t.neg[-1][2], t.neg[0][2]) == (n + grant, n - grant)
    assert t.px == s.px and t.py == s.py


def test_ordered_donor_cap_and_no_same_tick_respending() -> None:
    s = plasma_box(em.MASS)
    s.neg[1][1] = 5
    s.px[1][1], s.py[1][1], s.px[1][0], s.py[0][1] = 2, 2, -2, -2
    s.neg[1][2], s.px[1][2] = 0, 9  # receives two, cannot forward either
    t = audited_step(s)
    assert (t.ex[1][1], t.ey[1][1], t.ex[1][0], t.ey[0][1]) == (2, 2, -1, 0)
    assert (t.neg[1][1], t.neg[1][2], t.ex[1][2]) == (0, 2, 0)
    assert t.px == s.px and t.py == s.py


def energy_defect(a: em.EMState, b: em.EMState, c: em.EMState) -> tuple[int, int]:
    """Independent work balance, inferring the actual flux from E and B on each transition."""
    magnetic = current = 0
    m = em.MASS
    for j in range(b.height):
        for i in range(b.width):
            r = b.curl_e(i, j) + 4 * (c.bz[j][i] - b.bz[j][i])
            assert abs(r) <= 2
            magnetic += m * r * (c.bz[j][i] + b.bz[j][i])
            nx, ny = b.link_densities(i, j)
            for old, new in ((a, b), (b, c)):
                fx = new.ex[j][i] - old.ex[j][i] - new.bz[j][i] + new.bz[j - 1][i]
                fy = new.ey[j][i] - old.ey[j][i] + new.bz[j][i] - new.bz[j][i - 1]
                current += b.ex[j][i] * (m * fx - nx * new.px[j][i])
                current += b.ey[j][i] * (m * fy - ny * new.py[j][i])
    return magnetic, current


@pytest.mark.parametrize("kind", ["neutral", "biased", "starved"])
def test_general_2d_audits_replay_and_energy_balance(kind: str) -> None:
    rng = random.Random(20261225)
    s = plasma_box(0, 11, 7)
    for j in range(s.height):
        for i in range(s.width):
            n = rng.choice([0, em.MASS // 16, em.MASS // 7, em.MASS // 2])
            s.pos[j][i] = n
            s.neg[j][i] = rng.randrange(5) if kind == "starved" else n
            s.bz[j][i] = rng.randint(-300, 300)
            if kind != "neutral":
                s.ex[j][i] = rng.randint(-300, 300)
                s.ey[j][i] = rng.randint(-300, 300)
    for j in range(s.height):
        for i in range(s.width):
            nx, ny = s.link_densities(i, j)
            if nx:
                s.px[j][i] = rng.randint(-400, 400)
            if ny:
                s.py[j][i] = rng.randint(-400, 400)
    g0, totals, arr = s.gauss_residuals(), s.token_totals(), em.to_arrays(s)
    assert any(map(any, g0)) == (kind != "neutral")
    prev = None
    saw_b = saw_flux = moved = False
    for _ in range(150):
        t, arr = s.step(), em.step_arrays(arr)
        other = em.from_arrays(arr, t.tick)
        assert t == other and t.state_root() == other.state_root()
        assert t.pos == s.pos and t.token_totals() == totals
        assert all(min(row) >= 0 for row in t.pos + t.neg)
        assert t.gauss_residuals() == g0
        moved |= t.neg != s.neg
        if prev is not None:
            mb, work = energy_defect(prev, s, t)
            saw_b |= mb != 0
            saw_flux |= work != 0
            assert em.total_shadow_energy(s, t) - em.total_shadow_energy(prev, s) == mb + work
        prev, s = s, t
    assert saw_b and saw_flux and moved


@pytest.mark.parametrize("density", [1 << 28, 1 << 26])
def test_rotated_neutral_slab_frequency_and_energy(density: int) -> None:
    """Different geometry and probe from the run. Measure signed surface charge along y."""
    s = plasma_box(0, 3, 6)
    amplitude = 1 << 22
    for i in range(s.width):
        for j in range(1, 5):
            s.pos[j][i] = s.neg[j][i] = density
            if j < 4:
                s.ey[j][i], s.py[j][i] = amplitude, amplitude // 2
        s.neg[1][i] -= amplitude
        s.neg[4][i] += amplitude
    initial = s.token_totals()
    h0 = 9 * amplitude**2 * (em.MASS - density // 4)
    series = [amplitude]
    for _ in range(1024):
        t = s.step()
        assert t.token_totals() == initial and all(min(r) >= 0 for r in t.neg + t.pos)
        assert not any(map(any, t.gauss_residuals()))
        assert 1000 * abs(em.total_shadow_energy(s, t) - h0) <= h0
        series.append(t.pos[1][0] - t.neg[1][0])
        s = t
    assert min(series) < -amplitude // 2
    expected = 2 * math.asin(math.sqrt(density / em.MASS) / 2)
    assert _crossing_frequency(series) == pytest.approx(expected, rel=2e-5, abs=0)


def test_plasma_cone_and_vacuum_inverse() -> None:
    a = plasma_box(em.MASS // 4, 21, 21)
    b = a.copy()
    b.px[10][10] = 300
    for tick in range(1, 5):
        a, b = audited_step(a), audited_step(b)
        assert a != b
        for g, other in zip(a.grids(), b.grids(), strict=True):
            for j in range(21):
                for i in range(21):
                    if abs(i - 10) + abs(j - 10) > 2 * tick:
                        assert g[j][i] == other[j][i]
    v = plasma_box(0)
    v.ex[1][1], v.bz[0][2] = 13, -21
    assert audited_step(v).unstep_vacuum() == v
    with pytest.raises(ValueError):
        b.unstep_vacuum()


def test_plasma_widen_before_products_and_check_outputs() -> None:
    s = plasma_box(em.MASS // 2)
    s.px[0][0] = (1 << 48) + 3  # N*p won't fit int64, p and grant will
    s.neg[0][0] = 1 << 55
    t = audited_step(s)
    assert t.ex[0][0] == (1 << 47) + 2
    assert em.total_shadow_energy(s, t) == (em.MASS // 2) * ((1 << 48) + 3) ** 2
    assert em.shadow_energy(em.to_arrays(t), em.to_arrays(t)) == ((1 << 47) + 2) ** 2
    # Both a momentum overflow and a token arrival overflow must reject the tick.
    over_p, over_n = plasma_box(em.MASS), plasma_box(em.MASS)
    over_p.px[0][0], over_p.ex[0][0] = (1 << 63) - 1, -1
    over_n.neg[0][1], over_n.px[0][0] = (1 << 63) - 1, 1
    for v in (over_p, over_n):
        with pytest.raises(OverflowError):
            v.step()
        with pytest.raises(OverflowError):
            em.step_arrays(em.to_arrays(v))


def test_ruleset_and_layout_cannot_drop_momentum() -> None:
    legacy = em.EMState.vacuum(5, 3)
    s = plasma_box(0)
    assert s.state_root() != legacy.state_root()
    assert len(em.to_arrays(s)) == 7
    with pytest.raises(ValueError):
        em.EMState.vacuum(5, 3, ruleset=999)
    with pytest.raises(ValueError):
        s.moves()
    with pytest.raises(ValueError):
        em.from_arrays(em.to_arrays(s)[:-1], 0)
    bad = list(em.to_arrays(s))
    bad[6] = bad[6].astype(float)
    with pytest.raises(TypeError):
        em.step_arrays(bad)
    active = plasma_box(17)
    x, y = active.copy(), active.copy()
    x.px[0][0] = y.py[0][0] = 1
    assert len({v.state_root() for v in (active, x, y)}) == 3
    for index, value in ((3, em.MASS + 1), (4, -1), (5, 1), (6, -1)):
        invalid, arrays = s.copy(), em.to_arrays(s)
        invalid.grids()[index][0][0] = value
        arrays[index][0, 0] = value
        with pytest.raises(ValueError):
            invalid.step()
        with pytest.raises(ValueError):
            invalid.state_root()
        with pytest.raises(ValueError):
            em.step_arrays(arrays)


@pytest.mark.parametrize("ruleset", [em.RULESET_LATTICE_EM_V0, em.RULESET_PLASMA])
def test_wide_curl_and_vacuum_replay(ruleset: int) -> None:
    # curl E reaches +/-2**64, while every stored component still fits signed int64.
    s = em.EMState.vacuum(4, 4, ruleset)
    for j in range(4):
        for i in range(4):
            s.ex[j][i] = (1 << 62) * (-1) ** (i + j)
            s.ey[j][i] = -s.ex[j][i]
    t = audited_step(s)
    assert t.bz == s.ey and t.ex == s.ey and t.ey == s.ex
    assert t.unstep_vacuum() == s


def test_work_by_currents_is_accounted() -> None:
    """A4/A5: shadow energy + derived heat stays flat while currents move a large share of the energy."""
    s = random_state(16, 16, seed=5, charges=60, fields=True)
    for g in (s.ex, s.ey, s.bz):
        for row in g:
            row[:] = [40 * v for v in row]
    first, heat = None, 0
    for _ in range(300):
        nxt = s.step()
        w = em.work_adjusted_energy(s, nxt, heat)
        first = first or w
        assert w / first == pytest.approx(1, abs=0.01)
        heat += em.tick_heat(s, nxt)
        s = nxt
    assert abs(heat) > 0.05 * first  # the heat term is doing real work in this test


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
    values, heat = set(), 0
    for _ in range(100):
        nxt = s.step()
        values.add(em.work_adjusted_energy(s, nxt, heat))
        heat += em.tick_heat(s, nxt)
        s = nxt
    assert len(values) == 1 and heat != 0
