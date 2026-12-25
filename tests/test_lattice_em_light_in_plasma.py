"""Exact transverse modes, local sources, recurrence defects and UB measurement controls."""

import cmath
import hashlib
import math
from fractions import Fraction

import numpy as np
import pytest

from experiments import lattice_em_light_in_plasma as ub
from simtheory.contracts import lattice_em as em


def _light_box(w, h, density):
    s = em.EMState.vacuum(w, h, em.RULESET_PLASMA)
    for j in range(h):
        s.pos[j] = [density] * w
        s.neg[j] = [density] * w
    return s


def _advance_pair(s, arrays, sheet=None):
    old_root = s.state_root()
    t = s.step(sheet=sheet)
    updated = em.step_arrays(arrays, sheet=sheet)
    assert old_root == s.state_root() == em.from_arrays(arrays, s.tick).state_root()
    other = em.from_arrays(updated, s.tick + 1)
    assert t == other and t.state_root() == other.state_root()
    assert t.pos == s.pos and t.token_totals() == s.token_totals()
    assert t.gauss_residuals() == s.gauss_residuals()
    return t, updated


@pytest.mark.parametrize("transpose,root0,root6", [
    (False, "aef38df9935951347f8b69ae8f99caf1974ad2bc89d82f51530e009234e89c3d",
            "ca1fecc9ac8a0b51d48883db62dd24df967133142f91d608e4e0e5ea80f5a000"),
    (True, "09659e755bd8522ed1814b8cd17ac651f46ef6b62f038c2e5881890d5ba39b92",
           "df0233dd106119aa316cca22514d268237871e3be315103dc98576394a3435e4"),
])
def test_exact_transverse_cycle(transpose, root0, root6):
    """Golden vectors use independent struct.pack('<4Q84q', ...) of the analytic planes."""
    w, h = (3, 4) if transpose else (4, 3)
    s = _light_box(w, h, em.MASS // 2)
    e, p = (s.ex, s.px) if transpose else (s.ey, s.py)
    sign = -1 if transpose else 1
    for j in range(h):
        for i in range(w):
            k = j if transpose else i
            e[j][i] = (8, 0, -8, 0)[k]
            p[j][i] = e[j][i] // 2
            s.bz[j][i] = sign * (-1, -1, 1, 1)[k]
    assert s.state_root().hex() == root0
    start, arrays = s.copy(), em.to_arrays(s)
    for target in [(4, -4, 1), (-4, -8, 2), (-8, -4, 1), (-4, 4, -1), (4, 8, -2), (8, 4, -1)]:
        t, arrays = _advance_pair(s, arrays)
        e, p = (t.ex, t.px) if transpose else (t.ey, t.py)
        assert (e[0][0], p[0][0], sign * t.bz[0][0]) == target
        assert em.total_shadow_energy(s, t) == 288 * em.MASS
        s = t
    assert s.grids() == start.grids() and s.state_root().hex() == root6


def test_sheet_on_wrap_column_and_exact_source_work():
    s = _light_box(5, 3, em.MASS)
    for j in range(3):
        for i in range(5):
            s.ex[j][i], s.ey[j][i] = 16 * (j * j + i), 16 * (i * i - j)
    assert any(map(any, s.gauss_residuals()))
    expected = s.step()
    for row in expected.ey:
        row[4] += 24
    t, arrays = _advance_pair(s, em.to_arrays(s), em.SheetDrive(4, 24))
    assert t == expected
    u, _ = _advance_pair(t, arrays, em.SheetDrive(4, -16))
    # Exact Faraday and flux on both steps, so only source work remains.
    work = em.MASS * (24 - 16) * sum(row[4] for row in t.ey)
    assert work != 0 and em.total_shadow_energy(t, u) - em.total_shadow_energy(s, t) == work


@pytest.mark.parametrize("column,increment,error", [
    (True, 0, TypeError), (1.0, 2, TypeError), (1, False, TypeError), (1, 2.0, TypeError),
    (np.int64(1), 2, TypeError), (1, np.int64(2), TypeError),
    (-1, 0, ValueError), (3, 0, ValueError), (0, 1 << 63, OverflowError), (2, -(1 << 63) - 1, OverflowError),
])
def test_invalid_sheet(column, increment, error):
    s = _light_box(3, 3, 0)
    with pytest.raises(error):
        s.step(sheet=em.SheetDrive(column, increment))
    with pytest.raises(error):
        em.step_arrays(em.to_arrays(s), sheet=em.SheetDrive(column, increment))


def test_legacy_rejects_drive():
    s = em.EMState.vacuum(3, 3)
    with pytest.raises(ValueError):
        s.step(sheet=em.SheetDrive(1, 1))
    with pytest.raises(ValueError):
        em.step_arrays(em.to_arrays(s), sheet=em.SheetDrive(1, 1))


@pytest.mark.parametrize("sign,limit", [(1, (1 << 63) - 1), (-1, -(1 << 63))])
def test_sheet_widens_before_final_range_check(sign, limit):
    s = _light_box(3, 3, 0)
    for row in s.ey:
        row[:] = [limit] * 3
    arrays, original = em.to_arrays(s), s.state_root()
    with pytest.raises(OverflowError):
        s.step(sheet=em.SheetDrive(2, sign))
    with pytest.raises(OverflowError):
        em.step_arrays(arrays, sheet=em.SheetDrive(2, sign))
    assert original == s.state_root() == em.from_arrays(arrays, 0).state_root()
    for row in s.bz:
        row[2] = -sign  # Ampere alone overflows at x=2. The full step is representable.
    t, _ = _advance_pair(s, em.to_arrays(s), em.SheetDrive(2, -sign))
    assert t.ey == [[limit - sign, limit, limit]] * 3


def test_zero_sheet_matches_free_evolution():
    s = ub.initial(ub.LOW, 2)
    t, _ = _advance_pair(s, em.to_arrays(s), em.SheetDrive(0, 0))
    assert t == s.step()


@pytest.mark.parametrize("invalid", [(0, 1), 1])
def test_bad_source_object(invalid):
    s = ub.initial(ub.LOW, 2)
    with pytest.raises(TypeError):
        s.step(sheet=invalid)
    with pytest.raises(TypeError):
        em.step_arrays(em.to_arrays(s), sheet=invalid)


def test_sheet_front_is_local():
    s = _light_box(17, 3, em.MASS // 4)
    arrays = em.to_arrays(s)
    for n in range(1, 7):
        s, arrays = _advance_pair(s, arrays, em.SheetDrive(0, 4096) if n == 1 else None)
        for x in range(17):
            if min(x, 17 - x) >= n:
                assert s.ey[0][x] == s.bz[0][x] == s.py[0][x] == 0
        assert s.ey[0][n - 1] == s.ey[0][1 - n] == 4096 // 4**(n - 1)


def test_exact_integer_equation_including_both_roundings_and_time_dependent_source():
    m, density, w = em.MASS, em.MASS // 16, 7
    s = _light_box(w, 3, density)
    for row in s.ey:
        row[:] = [6, -5, 3, 2, -8, 1, 4]
    arrays = em.to_arrays(s)
    last_e = last_d = last_source = [0] * w
    saw_b = saw_d = False
    for n in range(32):
        source = [0] * w
        source[n % w] = (n % 9) - 4
        t, arrays = _advance_pair(s, arrays, em.SheetDrive(n % w, source[n % w]))
        e, y = s.ey[0], t.ey[0]
        b = [e[(x + 1) % w] - e[x] + 4 * (t.bz[0][x] - s.bz[0][x]) for x in range(w)]
        d = []
        for x, p in enumerate(t.py[0]):
            grant = y[x] - e[x] - source[x] - t.bz[0][x - 1] + t.bz[0][x]
            assert grant == round(Fraction(density * p, m))
            d.append(m * grant - density * p)
            if n:
                lap = e[x - 1] - 2 * e[x] + e[(x + 1) % w]
                assert 4 * m * (y[x] - 2 * e[x] + last_e[x]) == (
                    m * (lap + b[x - 1] - b[x]) - 4 * density * e[x]
                    + 4 * (d[x] - last_d[x]) + 4 * m * (source[x] - last_source[x])
                )
        saw_b |= any(b)
        saw_d |= any(d)
        last_e, last_d, last_source, s = e, d, source, t
    assert saw_b and saw_d


def test_clipping_can_preserve_every_count_but_must_fail_ub():
    s = _light_box(3, 3, em.MASS // 4)
    for row in s.py:
        row[1] = em.MASS + 8
    t, arrays = _advance_pair(s, em.to_arrays(s))
    assert t.neg == s.neg and t.ey[0][1] == em.MASS // 4
    ub.audit_state(t, em.from_arrays(arrays, 1), em.MASS // 4)
    with pytest.raises(RuntimeError, match="grant"):
        ub.audit_step(s, t, 0, [0] * 3)


def test_registration_and_launch_tables():
    assert hashlib.sha256(ub.PLAN.read_bytes()).hexdigest() == ub.PLAN_SHA256
    assert [ub.cosine(x) for x in range(64)] == [round(ub.A * math.cos(math.tau * x / 64)) for x in range(64)]
    assert ub.SOURCE == tuple(round(ub.A * math.sin(math.tau * n / 16)) for n in range(16))


def test_free_frequency_is_insufficient_without_direction():
    run = ub.evolve(ub.LOW, 8)
    assert run.final_root == "059401731dbbe7bfc9e21751055a8bdb480eed3db44616fc1020491a2d81c06d"
    ub.check_mode(run.electric, 8, ub.LOW)
    reversed_rows = run.electric[::-1]
    w, ratio, turn = ub.measure_mode(reversed_rows, 8)
    assert w == pytest.approx(0.461182965692994, rel=2e-5, abs=0)
    assert ratio > 1 and turn < 0
    with pytest.raises(RuntimeError, match="direction"):
        ub.check_mode(reversed_rows, 8, ub.LOW)


@pytest.mark.parametrize("density", [ub.LOW, ub.HIGH])
def test_phase_sensitive_response_and_periodic_green_function(density):
    target = ub.predicted_transfer(density)
    delta = density / em.MASS - 4 * math.sin(ub.FREQ / 2)**2
    for x, value in enumerate(target):
        lap = target[x - 1] - 2 * value + target[(x + 1) % len(target)]
        rhs = 1 - cmath.exp(1j * ub.FREQ) if x == 0 else 0
        assert abs(delta * value - lap / 4 - rhs) < 1e-13
    # Synthetic lock-in input, ending with an extra successor which must be ignored.
    rows = [[round((1j * ub.A * v * cmath.exp(-1j * ub.FREQ * n)).real) for v in target]
            for n in range(128)]
    rows.append([10**12] * len(target))
    ub.check_drive(rows, density)
    # A sign reversal preserves all magnitudes but violates the registered complex response.
    with pytest.raises(RuntimeError, match="complex response"):
        ub.check_drive([[-v for v in row] for row in rows], density)


def test_one_quantum_wave_does_not_follow_the_homogeneous_symbol():
    s = _light_box(4, 3, em.MASS // 16)
    for row in s.ey:
        row[:] = [1, -1, 1, -1]
    t, _ = _advance_pair(s, em.to_arrays(s))
    assert t.ey == s.ey and t.bz == s.bz and t.neg == s.neg
    assert t.py == [[-1, 1, -1, 1]] * 3


def test_missing_trial_cannot_print_pass(monkeypatch, capsys):
    monkeypatch.setattr(ub, "MODES", (2, 4, 8, 16))
    monkeypatch.setattr(ub, "evolve", lambda n, m: ub.Trace([[]] * (4097 if m is None else 513), 0.0, "", ""))
    monkeypatch.setattr(ub, "check_mode", lambda *_: None)
    monkeypatch.setattr(ub, "check_drive", lambda *_: None)
    with pytest.raises(RuntimeError, match="incomplete"):
        ub.main()
    assert "PASS" not in capsys.readouterr().out
