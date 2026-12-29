"""Independent cold, moving-source and detached-wave checks for XB-15."""

from collections import defaultdict
from dataclasses import replace
from fractions import Fraction as F

import numpy as np
import pytest

from simtheory.contracts import free_recoil as fr

ZERO = (F(0), F(0))
P2 = (F(-660, 3631696), F(-1331, 3631696))
P3 = (F(11, 16 * 122**2), F(-11, 16 * 122**2))
S = 1 << 24


def currents(s):
    return {key: F(v, s.F) for key, v in s.j.items() if v}


def direct(old, s):
    """Rebuild both fields, signed work and the two quadratic mesh sums."""
    pad = (len(s.b) - len(old.b)) // 2
    def rescale(a):
        out = np.zeros_like(s.b)
        out[pad:pad+len(a), pad:pad+len(a)] = a * (s.F // old.F)
        return out

    x, y = (rescale(a) for a in old.e)
    curl = np.roll(y, -1, 1) - y + x - np.roll(x, -1, 0)
    b = rescale(old.b) - curl // 4
    mid = len(b) // 2
    j = np.zeros_like(s.e)
    for (axis, dx, dy), v in s.j.items():
        j[axis, mid + dy, mid + dx] = v
    assert np.array_equal(b, s.b)
    assert np.array_equal(x + b - np.roll(b, 1, 0) - j[0], s.e[0])
    assert np.array_equal(y - b + np.roll(b, 1, 1) - j[1], s.e[1])
    assert s.work == F((j * (np.stack((x, y)) + s.e)).sum(), 2 * s.F**2)
    x, y = s.e
    curl = np.roll(y, -1, 1) - y + x - np.roll(x, -1, 0)
    assert s.H == F((x*x + y*y + b*(4*b - curl)).sum(), 2 * s.F**2)
    px = 2 * (b * (y + np.roll(y, -1, 1))).sum()
    py = -2 * (b * (x + np.roll(x, -1, 0))).sum()
    assert s.P == (F(-px, s.F**2), F(-py, s.F**2))
    assert s.T == sum(z*z for z in s.P) / (32 * s.Q**2)
    assert s.k + s.T + s.H == s.Q**2 and s.support == 0
    assert s.k - old.k == s.work + old.T - s.T
    fr.audit(s)


@pytest.mark.parametrize("Q", [4, 8])
def test_cold_then_translate(Q):
    initial = fr.start(Q)
    first = fr.step(initial)
    assert first.h == 4096 and first.P == first.X == ZERO
    assert currents(first) == {(0, 0, 0): F(1, 244), (1, 0, 0): F(-11, 244)}
    assert first.H == -first.work == F(1, 976)
    second = fr.step(first)
    assert second.h == 4096 and second.P == P2 and second.X == ZERO
    assert currents(second) == {(0, 0, 0): F(181, 14884), (1, 0, 0): F(-649, 14884)}
    third = fr.step(second)
    assert third.X == tuple(z / (16 * Q**2) for z in P2)
    assert fr.snapshot(third.X) == ((-12, -24) if Q == 4 else (-3, -6))
    # First displacement is southwest. Send each charge west, then split
    # its southward flow between the old and new columns.
    west, south = (F(-v, S) for v in fr.snapshot(third.X))
    expected: defaultdict[tuple[int, int, int], F] = defaultdict(F)
    a, b = F(third.psi[1]**2, third.D), F(2 * third.psi[3]**2, third.D) - F(1, 4)
    expected[0, 0, 0] = a - F(second.psi[1]**2, second.D)
    expected[1, 0, 0] = b + F(1, 4) - F(2 * second.psi[3]**2, second.D)
    for x, y, rho in ((0, 0, -a-b), (1, 0, a), (0, 1, b)):
        expected[0, x-1, y] -= west * rho
        expected[1, x, y-1] -= (1-west) * south * rho
        expected[1, x-1, y-1] -= west * south * rho
    assert any(x or y for _, x, y in third.j)
    assert currents(third) == {k: v for k, v in expected.items() if v}
    for before, after in ((initial, first), (first, second), (second, third)):
        direct(before, after)


@pytest.mark.parametrize("Q", [4, 8])
def test_pulse_and_coast(Q):
    s = fr.start(Q, "pulse")
    for t in range(1, 17):
        old, s = s, fr.step(s)
        if t < 3:
            continue
        assert s.h == (-1 if t == 3 else 0)
        assert s.P == P3
        assert s.X == tuple((z + (t-3)*w) / (16 * Q**2) for z, w in zip(P2, P3, strict=True))
        assert s.H > 0 and s.T == F(11, 16 * 122**2)**2 / (16 * Q**2)
        if t > 3:
            assert not s.j and s.work == 0 and s.k == old.k
        if t in (3, 16):
            direct(old, s)
            x, y = s.e
            assert not (x - np.roll(x, 1, 1) + y - np.roll(y, 1, 0)).any()


@pytest.mark.parametrize("Q", [4, 8])
def test_live_feedback_and_nulls(Q):
    a, b, c = (fr.start(Q, mode) for mode in ("live", "frozen", "neutral"))
    u, v = 1, 0
    changed = False
    for _ in range(12):
        parent = a
        a, b, c = fr.step(a), fr.step(b), fr.step(c)
        u, v = 11*u-v, u+11*v
        assert a.h == fr.bin_index(parent.k, Q)
        assert b.h == c.h == 4096
        for s in (b, c):
            for value, ref in zip(s.psi, (2*u, 2*v, u+v, v-u), strict=True):
                assert value * 2*u == ref * s.psi[0]
        assert c.P == c.X == ZERO and c.k == Q**2 and not c.j
        assert not c.e.any() and not c.b.any() and c.T == c.work == c.H == 0
        assert b.H > 0 and b.k + b.T + b.H == Q**2 and b.support == 0
        if not changed and a.h != b.h:
            assert a.h < b.h and currents(a) != currents(b)
            assert a.psi[0]*b.psi[1] != b.psi[0]*a.psi[1]
            changed = True
    assert changed


def test_resolution():
    tie = 64 - F(1, 128)
    assert fr.bin_index(tie, 8) == 4096
    assert fr.bin_index(tie - F(1, 2**50), 8) == 4095
    assert fr.bin_index(64 - F(1, 64), 8) == 4095
    assert fr.snapshot((F(3, 4*S), F(-3, 4*S))) == (1, -1)


def test_rejection_and_purity():
    with pytest.raises(ValueError):
        fr.start(2)
    with pytest.raises(ValueError):
        fr.start(4, "unknown")
    s = fr.step(fr.start(4))
    e, b, j = s.e.copy(), s.b.copy(), dict(s.j)
    assert not s.e.flags.writeable and not s.b.flags.writeable
    for bad in (replace(s, H=s.H + 1), replace(s, P=P3)):
        with pytest.raises(ValueError):
            fr.audit(bad)
    x, y = fr.step(s), fr.step(s)
    assert x.P == y.P and x.k == y.k and x.j == y.j
    assert np.array_equal(x.e, y.e) and np.array_equal(x.b, y.b)
    assert np.array_equal(s.e, e) and np.array_equal(s.b, b) and s.j == j


def test_mesh_types_guards_and_external_work():
    s = fr.start(8)
    bad = s.e.copy()
    bad[0, 7, 7] = np.int64(0)
    bad.flags.writeable = False
    for wrong in (replace(s, support=F(1)), replace(s, e=bad), replace(s, b=s.b.copy()),
                  replace(s, k=F(-1)), replace(s, F=s.F+1)):
        with pytest.raises(ValueError):
            fr.step(wrong)
    breach = s.e.copy()
    breach[0, 0, 0] = 1
    breach.flags.writeable = False
    with pytest.raises(ValueError, match="boundary"):
        fr.step(replace(s, e=breach))
    with pytest.raises(ValueError):
        fr.snapshot((F(1)+F(1, 2*S), F(0)))
    assert fr.snapshot((F(-1, 2*S), F(1, 2*S))) == (0, 1)


def test_refund_and_accumulated_motion():
    s = fr.start(4)
    returned = False
    for _ in range(24):
        old, s = s, fr.step(s)
        assert s.X == tuple(old.X[i]+old.P[i]/256 for i in (0, 1))
        assert s.k-old.k == s.work + old.T-s.T
        if s.work > 0:
            returned = True
            direct(old, s)
    assert returned
    fr.audit(s)


def test_locality_and_gather():
    # A distant vacuum perturbation can change an audit but cannot
    # contribute to a force, work receipt or source transfer.
    s = fr.step(fr.step(fr.start(4)))
    child = fr.step(s)
    old, new, j = fr._source(s, child.psi, child.D, child.F, child.X)
    fr._continuity(old, new, j)
    with pytest.raises(ValueError, match="continuity"):
        fr._continuity(old, new, {})
    far = s.e.copy()
    far[1, 5, 6] = 10**30
    impulse, work = fr._receipts(far, child.e, child.b, child.F//s.F, child.F, old, j)
    assert work == child.work and tuple(s.P[i]+impulse[i] for i in (0, 1)) == child.P
    far.flags.writeable = False
    with pytest.raises(ValueError, match="Gauss"):
        fr.step(replace(s, e=far))
    with pytest.raises(ValueError, match="direct field"):
        fr.audit(replace(s, e=far))


@pytest.mark.parametrize("direction", [-1, 1])
def test_chart_crossing(direction):
    # A synthetic deposition stencil crosses both zero planes. Its
    # first moments must translate while total net charge remains zero.
    x = F(direction, 4)
    s = replace(fr.step(fr.start(4)), X=(x, -x))
    old, new, j = fr._source(s, s.psi, s.D, s.F, (-x, x))
    fr._continuity(old, new, j)
    assert sum(old.values()) == sum(new.values()) == 0
    for a, b in ((old, new), (new, old)):
        for k in (0, 1):
            assert sum(p[k]*n for p, n in a.items()) == sum(p[k]*n for p, n in b.items())
    assert old != new and all(abs(p) <= 2 for edge in j for p in edge[1:])
