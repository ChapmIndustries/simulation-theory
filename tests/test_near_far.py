"""Behavioural and independent checks for the XB-14 launch, cuts and verdict."""

from dataclasses import replace
from fractions import Fraction as F

import numpy as np
import pytest

from simtheory import near_far as obs
from simtheory.contracts import near_far as law
from simtheory.contracts.dipole_recoil import _accounts, _impulse


def test_first_transfer():
    a = law.start("mirror")
    b = law.step(a)
    assert tuple(F(v, b.D) for v in b.current) == (F(1, 244), F(-11, 244))
    assert F(b.field, 4*b.D**2) == F(1, 976)
    assert F(b.k, 4*b.D**2) == 16-F(1, 976)
    assert F(b.matter[0], b.D**2) == F(32, 244)
    assert b.supply == b.heat == b.magnet == 0
    assert obs.angle(a, b) == pytest.approx(0.18131977440149022)


def test_charge_off():
    s = law.step(law.start("neutral"))
    assert not any(s.current) and not s.e.any() and not s.b.any()
    assert not s.work and not s.field and s.k == 4*16*s.D**2
    assert s.matter[0] != 0
    obs.unloaded(s)


def test_powered_account():
    s = law.step(law.start("powered"))
    assert F(s.k, 4*s.D**2) == 16
    assert F(s.supply, 4*s.D**2) == 16-F(1, 976)


def test_bin_halves_up_and_Q():
    for case, q in (("live4", 4), ("live8", 8)):
        s = law.start(case)
        assert s.Q == q and s.k == 4*s.D**2*q*q
        assert law.coin(s) == 256
        tie = s.k*511//512
        assert law.coin(replace(s, k=tie)) == 256
        assert law.coin(replace(s, k=tie-1)) == 255


def test_feedback_and_contour_start():
    s = law.start("mirror")
    loaded = False
    for t in range(1, 15):
        before = s
        s = law.step(s)
        law.mw.audit_full(s)
        if t <= 2:
            assert not any(s.outside)
        if t == 3:
            assert s.outside[0] > 0
        if law.coin(before) != 256:
            loaded = True
            assert obs.angle(before, s) < .181
    assert loaded
    assert s.outside[0] > s.outside[1] > 0


@pytest.mark.parametrize("name,d,loss", [
    ("mirror", 35, 0), ("mirror", 36, 64), ("taper", 15, 0),
    ("taper", 16, 1), ("taper", 21, 2), ("taper", 35, 16), ("taper", 36, 64)
])
def test_face_scatter(name, d, loss):
    s = law.start(name)
    i = len(s.b)//2
    wall, layer, terms = law.rings(s.width, s.absorbing)
    mask = np.zeros_like(s.b)
    mask[wall] = 64
    mask[layer] = terms
    assert mask[i, i+d] == mask[i-d-1, i] == loss


@pytest.mark.parametrize("case,offset", [("mirror", 36), ("taper", 28)])
def test_electric_pulse_and_layer_reaction(case, offset):
    # Synthetic tangential pulse at the mirror or inside the taper.
    # Independent dense charge impulse and full-grid shadow on both sides.
    s = law.start(case)
    i = len(s.b)//2
    e0 = s.e.copy()
    e0[1, i, i+offset] = 16
    e0.flags.writeable = False
    m = 256
    e, b, heat, mag, gain = law.fields(replace(s, e=e0), m, (0, 0))
    H0, p0 = _accounts(e0, s.b)
    H, p = _accounts(e, b)
    lorentz = _impulse(e0, b, np.zeros_like(e), m)
    assert 2*H+heat == 2*m*m*H0
    assert all(p[k]-p0[k]*m*m == gain[k]-lorentz[k] for k in range(2))
    assert mag == b.sum() and gain[0] != 0
    if case == "taper":
        assert heat > 0
        # d=28 has fractional loss 7/32. CE=-16 on its right face.
        assert F(b[i, i+28], m) == F(57, 16)
    else:
        assert not heat and not b[i, i+36] and b[i, i+35] == -4*m


def test_step_rejects_bad_parent():
    s = law.start("neutral")
    with pytest.raises(TypeError):
        law.step(replace(s, Q=4.0))
    with pytest.raises(ValueError):
        law.step(replace(s, D=7))
    with pytest.raises(TypeError):
        law.step(replace(s, e=s.e.copy()))
    with pytest.raises(ValueError):
        law.step(replace(s, outside=(1, 0, 0, 0)))
    assert s.t == 0 and not s.b.any() and not s.e.any()


def test_forecast_calibration():
    p = obs.forecast()
    assert p["power"] == pytest.approx(0.00018785457664394735, rel=1e-11, abs=0)
    assert p["physical_power"][0] == pytest.approx(2.8664333594e-9/16, rel=2e-10, abs=0)
    assert p["physical_power"][0] == 4*p["physical_power"][1]
    assert p["radii"] == [2, 4, 8, 12, 16, 24]
    assert 2 < p["near_scale"] < 3
    assert p["resolution"] < .001 and all(np.diff(p["mean_H"]) > 0)
    assert p["dc_rings"][0] == 4*p["dc_rings"][1]
    assert p["mean_L"] == 1/32


def test_temporal_offsets_and_positive_annuli():
    w = obs.window()
    assert len(w) == 137 and w[0] == 1/35**4 and w[1] == 4/35**4
    assert np.all(w == w[::-1]) and abs(sum(w)-1) < 1e-14
    f = {r: list(range(1, 217)) for r in obs.RADII}
    inside = {r: [3*t for t in range(1, 217)] for r in obs.RADII}
    e = np.zeros((2, 34, 34))
    e[0, 17, 22] = 2
    e[1, 17, 26] = 1
    got = obs.measure(f, inside, e, list(range(1, 217)))
    assert got["dc_rings"] == [2, .5]
    assert got["mean_L"] == pytest.approx(148)
    assert got["mean_H"] == pytest.approx([444]*6)
    expected = [137*(76+3*r) for r in obs.RADII]
    assert got["fluence"] == pytest.approx(expected)
    assert got["rectangular"] == expected


def ideal():
    return dict(steps=216, fluence=[1.]*6, mean_H=[1.]*6, mean_L=1., dc_rings=[4., 1.],
                epsilon=.01, first_loaded=10, S=0, debit=.1, mean_debit=1.)


def judge(**overrides):
    p = dict(fluence=1., power=1., mean_H=[1.]*6, mean_L=1., dc_rings=[4., 1.])
    return obs.primary(ideal() | overrides, p)


def test_verdict_gates_independent():
    assert judge()["transport"] and judge()["storage"]
    assert judge(fluence=[1.05]*6)["transport"]
    assert judge(fluence=[1.03]+[1.]*5)["transport"]
    assert not judge(fluence=[1.031]+[1.]*5)["transport"]
    assert not judge(fluence=[1.051]*6)["transport"]
    assert not judge(fluence=[-1.]*6)["transport"]
    assert not judge(first_loaded=None)["transport"]
    assert not judge(epsilon=.01001)["transport"]
    assert not judge(S=1.)["transport"]
    assert not judge(debit=0.)["transport"]
    assert not judge(mean_H=[1.061]*6)["storage"]
    assert not judge(mean_L=1.041)["storage"]
    assert not judge(dc_rings=[4.7, 1.])["storage"]
    assert not judge(dc_rings=[4.81, 1.2])["storage"]
    with pytest.raises(ValueError):
        judge(steps=215)


def test_return_rejection():
    rows = {k: dict(late12=[v]*72, early="abc", heat=int(k == "taper"))
            for k, v in (("live4", 0.), ("mirror", 2.), ("taper", .99))}
    assert obs.boundary_control(rows, 1.)["ok"]
    rows["taper"]["late12"] = [-1.]*72
    assert not obs.boundary_control(rows, 1.)["ok"]
    rows["taper"].update(late12=[0.]*72, early="bad")
    assert not obs.boundary_control(rows, 1.)["ok"]


def test_static_field_obeys_gauss_for_neutral_dipole():
    """Grok UB survivor: the k=0 shortcut in static_e assumes a neutral
    source. Discrete divergence of the window field must equal the dipole
    (-1/4 at the origin, +1/4 one cell along axis 1) at every interior node."""
    h = 6
    e = obs.static_e(64, h)
    div = (e[0, 1:, 1:] - e[0, 1:, :-1]) + (e[1, 1:, 1:] - e[1, :-1, 1:])
    want = np.zeros_like(div)
    want[h - 1, h - 1], want[h - 1, h] = -.25, .25
    assert np.max(np.abs(div - want)) < 1e-12
