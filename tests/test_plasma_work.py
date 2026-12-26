"""VB-1. Exact work from consecutive plasma states and a separate known-drive oracle."""

import pytest

from simtheory.contracts import lattice_em as em

M = em.MASS


def _box(w=3, h=3, ions=0, electrons=0, px=0):
    s = em.EMState.vacuum(w, h, em.RULESET_PLASMA)
    for j in range(h):
        s.pos[j], s.neg[j], s.px[j] = [ions] * w, [electrons] * w, [px] * w
    return s


def test_drift_keeps_its_original_units():
    s = em.EMState.vacuum(3, 3)
    for y in range(3):
        s.pos[y], s.ex[y] = [1] * 3, [2] * 3
    t = s.step()  # Unit current on all nine x links, E falls from 2 to 1.
    assert em.tick_heat(s, t) == 27
    assert em.work_adjusted_energy(s, t, 10) == 46


def test_registered_hand_cases():
    clipped = _box(ions=M, electrons=2, px=9)
    tie = _box(ions=M // 2, electrons=M // 2, px=3)
    rounded = _box()
    rounded.ey[0][0] = rounded.bz[0][0] = 1
    for s, sheet, units in [(clipped, None, 126), (tie, None, -9),
                            (rounded, None, 2), (_box(), em.SheetDrive(2, 4), -48)]:
        t = s.step(sheet=sheet)
        assert t.neg == s.neg  # Net charge changes cannot identify circulating current.
        assert em.tick_heat(s, t) == em.plasma_work(s, t).heat == units * M


@pytest.mark.parametrize("energy", [72, 288])
def test_exact_cycles(energy):
    if energy == 72:  # Longitudinal slab, v0.2 section 6.
        s = _box(5)
        for j in range(3):
            s.pos[j], s.neg[j] = [0, M, M, M, 0], [0, M - 4, M, M + 4, 0]
            s.ex[j], s.px[j] = [0, 4, 4, 0, 0], [0, 2, 2, 0, 0]
    else:  # Transverse mode, v0.3 section 5.
        s = _box(4, ions=M // 2, electrons=M // 2)
        for j in range(3):
            s.ey[j], s.py[j], s.bz[j] = [8, 0, -8, 0], [4, 0, -4, 0], [-1, -1, 1, 1]
    start = s.copy()
    for _ in range(6):
        t = s.step()
        assert em.tick_heat(s, t) == 0
        assert em.work_adjusted_energy(s, t, 0) == em.total_shadow_energy(s, t) == energy * M
        s = t
    assert s.grids() == start.grids()


def _terms(s, t, column, increment):
    """Infer grants from Ampere using the prescribed source, independently of source inference."""
    r = f0 = f1 = a0 = a1 = 0
    for y in range(s.height):
        up = (y + 1) % s.height
        for x in range(s.width):
            right = (x + 1) % s.width
            src = increment if x == column else 0
            b, c = s.bz[y][x], t.bz[y][x]
            curl = s.ey[y][right] - s.ey[y][x] - s.ex[up][x] + s.ex[y][x]
            r += M * (b + c) * (curl + 4 * (c - b))
            fx = t.ex[y][x] - s.ex[y][x] - c + t.bz[y - 1][x]
            fy = t.ey[y][x] - s.ey[y][x] + c - t.bz[y][x - 1] - src
            dx = min(s.pos[y][x], s.pos[y][right]) * t.px[y][x] - M * fx
            dy = min(s.pos[y][x], s.pos[up][x]) * t.py[y][x] - M * fy
            f0 += dx * s.ex[y][x] + dy * s.ey[y][x]
            f1 += dx * t.ex[y][x] + dy * t.ey[y][x]
            a0 += M * src * s.ey[y][x]
            a1 += M * src * t.ey[y][x]
    return r, f0, f1, a0, a1


def test_changing_sheet_and_starved_nonuniform_plasma():
    s = _box(7, 4)
    for y in range(s.height):
        for x in range(s.width):
            s.pos[y][x] = (0, M, M // 2, M // 7, M // 16)[(x + 2 * y) % 5]
            s.neg[y][x] = (2 * x + y) % 4
            s.ex[y][x], s.ey[y][x], s.bz[y][x] = x * y - 11, 5 * x - y * y, y - x
    heat = 0
    balances, shadows = set(), set()
    for n in range(24):
        column, inc = n % s.width, n % 9 - 4
        sheet = em.SheetDrive(column, inc)
        t = s.step(sheet=sheet)
        roots = s.state_root(), t.state_root()
        q = em.plasma_work(s, t)
        assert q.sheet == (sheet if inc else None)
        terms = q.faraday, q.flux_before, q.flux_after, q.source_before, q.source_after
        assert all(type(v) is int for v in terms)
        r, f0, f1, a0, a1 = _terms(s, t, column, inc)
        assert terms == (r, f0, f1, a0, a1)
        assert q.source_work == a0 + a1 and q.correction == f0 - a0 - r
        assert em.tick_heat(s, t) == q.heat == f0 + f1 - a0 - a1 - r
        h = em.total_shadow_energy(s, t)
        w = em.work_adjusted_energy(s, t, heat)
        assert w == h + heat + f0 - a0 - r
        balances.add(w)
        shadows.add(h)
        heat += q.heat
        assert roots == (s.state_root(), t.state_root())
        s = t
    assert len(balances) == 1 and len(shadows) > 1


def test_wide_source_can_rescue_an_overflowing_intermediate():
    s = _box()
    high = (1 << 63) - 1
    for j in range(3):
        s.ey[j], s.bz[j][2] = [high] * 3, -1
    t = s.step(sheet=em.SheetDrive(2, -1))
    assert em.tick_heat(s, t) == 6 * high * M
    assert em.work_adjusted_energy(s, t, 1 << 150) == em.total_shadow_energy(s, t) + (1 << 150) + 3 * high * M


def test_reject_bad_pairs_and_fake_sheet():
    s = _box(ions=M, electrons=1)
    for t in (s, _box(4).step(), em.EMState.vacuum(3, 3).step(), _box().step()):
        with pytest.raises(ValueError):
            em.tick_heat(s, t)
        with pytest.raises(ValueError):
            em.work_adjusted_energy(s, t, 0)
    for grid in ("ex", "ey", "bz", "neg", "px", "py"):
        t = s.step()
        getattr(t, grid)[0][0] += 1  # In particular, one y link is not a complete sheet.
        with pytest.raises(ValueError):
            em.plasma_work(s, t)
    t = s.step(sheet=em.SheetDrive(0, 1))
    for row in t.ey:
        row[1] += 1  # Two closed loops preserve Gauss but violate the one-sheet rule.
    with pytest.raises(ValueError):
        em.tick_heat(s, t)
    with pytest.raises(TypeError):
        em.work_adjusted_energy(s, s.step(), True)
