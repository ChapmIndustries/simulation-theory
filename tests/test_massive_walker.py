"""Independent, physical assertions on the XB-13 transition and its reports."""

from dataclasses import replace
from fractions import Fraction as F

import numpy as np
import pytest

from experiments import massive_walker as run
from simtheory.contracts import massive_walker as mw


def energy(s, num):
    return F(num, 4*s.D*s.D)


def pair(s, v):
    return tuple(F(x, s.D) for x in v)


def at(s, dx=0, dy=0):
    i = len(s.b)//2
    return pair(s, s.e[:, i+dy, i+dx])


def iterate(s, count):
    for _ in range(count):
        s = mw.step(s)
    return s


@pytest.mark.parametrize("n", [11, 14])
def test_cold_hop_and_force(n):
    first = mw.step(mw.start(n))
    N = n*n+1
    x, y = F(1, 2*N), F(-n, 2*N)
    assert pair(first, first.current) == (x, y)
    assert at(first) == (-x, -y)
    assert np.count_nonzero(first.e) == 2 and not first.b.any()
    assert energy(first, first.field) == F(1, 8*N) == energy(first, -first.work)
    assert energy(first, first.k) == 1-F(1, 8*N)
    assert tuple(F(v, first.D**2) for v in first.mount) == (-2*x, -2*y)
    assert first.outside == (0, 0) and first.supply == 0
    second = mw.step(first)
    u, v = F(3*n*n-1, 2*N*N), F(-n*(n*n-3), 2*N*N)
    assert pair(second, second.current) == (u, v)
    assert at(second) == (-x/2-y/4-u, -y/2-x/4-v)
    i = len(second.b)//2
    assert F(second.b[i, i], second.D) == (x-y)/4
    assert energy(second, second.field) == F(4*N*N+3*(n*n-1)*N-2*n*(n*n-1), 16*N**3)
    assert F(1, 512) < energy(second, second.field) < F(3, 512)


@pytest.mark.parametrize("n", [11, 14])
def test_live_return_and_no_supply(n):
    a = mw.start(n)
    b = mw.start(n, "powered")
    for t in range(1, 6):
        prev = a
        a, b = mw.step(a), mw.step(b)
        assert energy(a, a.k) - energy(prev, prev.k) == energy(a, a.work)
        assert a.supply == 0 and energy(b, b.k) == 1
        assert energy(b, b.supply) == 1-energy(b, b.field) < 1
        assert (pair(a, a.current) == pair(b, b.current)) == (t < 3)
        assert (pair(a, mw.heads(a.psi)) == pair(b, mw.heads(b.psi))) == (t < 3)
        if t == 3:
            # Direct tangent of half the angle between the actual Born centres.
            x, y = (1-4*z for z in pair(prev, mw.heads(prev.psi)))
            u, v = (1-4*z for z in pair(a, mw.heads(a.psi)))
            assert (x*v-y*u)/(1+x*u+y*v) == F(255, 256*n)


@pytest.mark.parametrize("n", [11, 14])
def test_charge_switch_and_clamp(n):
    a, b = mw.start(n, "neutral"), mw.start(n, "frozen")
    for _ in range(7):
        a, b = mw.step(a), mw.step(b)
        assert a.psi == b.psi and a.matter == b.matter != (0, 0)
        assert a.mobile == (0, 0) and any(b.mobile)
        for s in (a, b):
            assert s.current == (0, 0) and s.supply == s.work == s.field == 0
            assert s.k == 4*s.D*s.D and not s.e.any() and not s.b.any()


def test_locality_of_field_step():
    # Two inputs agree around the pivot. An imposed distant edge must
    # change its own neighbourhood only, in unscaled physical units.
    s = mw.start(11)
    e = s.e.copy()
    i = len(s.b)//2
    e[1, i+7, i-6] = 123
    e.flags.writeable = False
    _, e1, b1 = mw._fields(replace(s, e=e), 4, (0, 0))
    assert b1[i+7, i-7] == -123 and b1[i+7, i-6] == 123
    mask = np.ones(b1.shape, dtype=bool)
    mask[i+6:i+9, i-7:i-4] = False
    assert not e1[:, mask].any() and not b1[mask].any()


def test_zero_fuel_stalls_and_exact_rounding():
    s = mw.start(14)
    # Exercise the empty account using a cold local coin, independently
    # of the global genesis rule. The normalized identity may rescale.
    p, m = mw.rotate(s.psi, 14, 0)
    assert p == tuple(2*v for v in s.psi) and m == 4
    assert mw.norm(p) == m*s.D
    assert mw.rotate((0, 1, 1, 0), 11, 256) == ((-2, 22, 22, 2), 488)


def test_exact_half_count_rounds_up(monkeypatch):
    # Local tie input only. Stop before a putative mesh proposal.
    def probe(psi, n, h):
        assert h == 1
        raise LookupError("observed")

    monkeypatch.setattr(mw, "rotate", probe)
    with pytest.raises(LookupError, match="observed"):
        mw.step(replace(mw.start(11), D=16, psi=(4, 0, 0, 0), k=2))


def test_overdraw_rejects_before_commit():
    # Deliberately unaffordable local field. This is a rejection test,
    # not a second launch used by the registered experiment.
    s = mw.start(11)
    b = s.b.copy()
    i = len(s.b)//2
    b[i, i], b[i+4, i+4] = -1000*s.D, 1000*s.D
    b.flags.writeable = False
    bad = replace(s, b=b)
    with pytest.raises(ArithmeticError, match="overdraw"):
        mw.step(bad)
    assert bad.t == 0 and bad.k == 256


def test_independent_green_prefix():
    # Exact path counts on the plane, no Yee mesh. Reuse only the XB-12
    # unit response, convolve the measured currents at their real lags.
    from test_reaction_green import drive_kernel
    kernel = list(drive_kernel(18))
    s = mw.start(14)
    history = []
    for _ in range(18):
        s = mw.step(s)
        history.insert(0, pair(s, s.current))
        expected = tuple(sum(ab[0]*xy[k]+ab[1]*xy[1-k] for xy, ab in zip(history, kernel))
                         for k in range(2))
        assert at(s) == expected


def test_direct_shadow_and_impulse_each_step():
    s = mw.start(11)
    for _ in range(21):
        prev = s
        s = mw.step(s)
        mw.audit_full(s)
        assert all(type(v) is int for arr in (s.b, s.e) for v in arr.flat)
        assert not s.e.flags.writeable and not s.b.flags.writeable
        assert s.t == prev.t+1 and s.matter == tuple(2*s.D*x for x in s.current)
        assert tuple(-a-b for a,b in zip(s.field_p, s.matter, strict=True)) == s.mount
        assert s.field == -s.work + (s.D//prev.D)**2*prev.field
    assert s.outside[0] > s.outside[1] > 0


def test_flux_against_exterior_face_sum():
    s = iterate(mw.start(14, "powered"), 19)
    i = len(s.b)//2
    raw = [0, 0]
    for y in range(1, 2*i):
        for x in range(1, 2*i):
            bottom, right, top, left = s.e[0,y,x], s.e[1,y,x+1], s.e[0,y+1,x], s.e[1,y,x]
            b = s.b[y,x]
            h = sum(v*v for v in (bottom, right, top, left)) + 8*b*b - 2*b*(bottom+right-top-left)
            for k, r in enumerate((8, 16)):
                if not (i-r <= x < i+r and i-r <= y < i+r):
                    raw[k] += h
    assert tuple(raw) == s.outside


def test_nontrivial_credit_and_immutable_parent():
    s0 = mw.start(11)
    s = iterate(s0, 26)
    assert s.work > 0 and 0 < s.k < s0.k*(s.D//s0.D)**2
    assert s0.t == 0 and not s0.e.any() and not s0.b.any()
    with pytest.raises(ValueError):
        s.e[0,0,0] = 1


def test_no_hidden_float_or_wrapped_integer():
    s = mw.start(14)
    bad = s.b.copy()
    bad[0,0] = np.int64(0)
    bad.flags.writeable = False
    with pytest.raises(TypeError):
        mw.step(replace(s, b=bad))
    with pytest.raises(TypeError):
        mw.step(replace(s, k=256.))
    with pytest.raises(ValueError):
        mw.step(replace(s, t=240))
    with pytest.raises(ValueError):
        mw.step(replace(s, D=7))


def test_report_gates():
    p = dict(early=1., late=.9, drift=-.1, loss=1.)
    good = dict(**p, endpoint=.5, outside=[1., .7], complete=True, unsupported=True, depart=[3]*3)
    assert run.score(p, good)[:2] == (True, True)
    for key, val in (("endpoint", 0), ("outside", (1., 0.)), ("depart", (1, None, 2)),
                     ("complete", False), ("unsupported", False)):
        assert run.score(p, {**good, key: val})[:2] == (False, False)
    for key, val in (("early", 1.021), ("late", .88), ("loss", .849), ("loss", 1.151),
                     ("drift", -.0749), ("drift", .10)):
        assert run.score(p, {**good, key: val})[:2] == (True, False)


def test_taper_and_point_limit():
    assert run.taper(list(range(240))) == pytest.approx(119.5)
    assert run.larmor(1e-5) == pytest.approx(1e-15/32, abs=1e-26)
    for n in (11, 14):
        p = run.predict(n)
        assert p["shell_rel"] < 1e-10 and p["drift"] < 0 < p["loss"]
