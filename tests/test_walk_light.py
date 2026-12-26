"""Integration, rejection and inference tests for RationalPhaseWalk v0.3."""

from dataclasses import replace

import pytest

from experiments import walk_light5 as xb
from simtheory.contracts.walk_light import FEEDBACK_OFF, FULL, PHASE_OFF, Light, Mesh, Setup
from simtheory.contracts.walk_waves import D, bar, mul, phase


def box(w=4, h=4, mode=FULL):
    return Setup(Mesh(w, h), 14, 3, mode, ((1, 0),) * (w * h), 1, ((0, 0),) * (w * h))


def test_impulse_and_circulation():
    cfg = box()
    g = Light.start(replace(cfg, pulse=((1, 0),) + cfg.pulse[1:]))
    first = g.step()
    assert g.t == 0 and first.L == D
    assert first.B == D**2 << 15
    unit = first.B >> 16
    assert first.b == tuple(unit * (int(i == 12) - int(i == 0)) for i in range(16))
    assert first.e[0] == (2 * unit, unit)
    assert first.v[0] == (-355 * 4 * unit, 0)
    assert first.j == cfg.pulse and first.work == first.external == 0
    z, den = phase(0, -355, 1 << 14)
    assert z[1] < 0 and mul(z, bar(z)) == (den**2, 0)
    assert first.mesh.curl(first.v, 0) == -1420 * unit
    assert first.step().j != cfg.pulse
    assert first.state_root() == g.step().state_root() != g.state_root()


def test_cold_work_and_causality():
    c = box(8, 8)
    state = Light.start(c)
    g = state.step(((3, -2),) * 64)
    unit = g.B >> 14
    assert g.e == ((-3 * unit, 2 * unit),) * 64
    assert g.energy == -g.external == 64 * 13 * unit**2
    assert g.work == 0
    perturbed = Light.start(replace(c, pulse=((7, -5),) + c.pulse[1:]))
    for t in range(1, 4):
        state, perturbed = state.step(), perturbed.step()
        for y in range(8):
            for x in range(8):
                if max(min(x, 8 - x), min(y, 8 - y)) > t:
                    i = x + 8 * y
                    for name in ("psi", "e", "v", "b", "j", "rho"):
                        assert getattr(state, name)[i] == getattr(perturbed, name)[i]


@pytest.mark.parametrize("mode", (FULL, FEEDBACK_OFF, PHASE_OFF))
def test_reduces_to_undriven_v02(mode):
    c = box(8, 4, mode)
    c = replace(c, pulse=tuple(((7 * i) % 13 - 7, (3 * i) % 5 - 2) for i in range(32)))
    old, new = c.start(), Light.start(c)
    for _ in range(4):
        old, new = old.step(), new.step()
        for name in ("t", "L", "B", "psi", "e", "b", "v", "rho", "j"):
            assert getattr(old, name) == getattr(new, name)
        assert new.external == 0


@pytest.mark.parametrize("mode", (FULL, FEEDBACK_OFF, PHASE_OFF))
def test_exact_lift_with_source_and_frames(mode):
    w = 8
    lanes = tuple((i % w + i // w) % w for i in range(w * w))
    cfg = replace(
        box(w, w, mode),
        F=5,
        frames=tuple(((3, 4), (0, -5), (-4, 3), (5, 0))[r % 4] for r in lanes),
        pulse=tuple((r - 3, r * r % 7 - 4) for r in lanes),
    )
    full, strip = Light.start(cfg), Light.start(cfg, 1)
    for t in range(5):
        src = tuple((v, -v) for v in ((r + t) % 3 for r in range(w)))
        full, strip = full.step(tuple(src[r] for r in lanes)), strip.step(src)
        assert (full.work, full.external, full.energy) == (strip.work, strip.external, strip.energy)
        for i, r in enumerate(lanes):
            for key in ("e", "v", "b", "rho", "j"):
                assert getattr(full, key)[i] == getattr(strip, key)[r]
            sign = (-1) ** (i // w)
            assert full.psi[i].psi == tuple((sign * x, sign * y) for x, y in strip.psi[r].psi)


def test_bad_inputs_fail_without_mutating():
    c = box()
    g = Light.start(c)
    root = g.state_root()
    for src in [((1, 0),) + c.pulse[1:], c.pulse[:-1], ((1 << 15, 0),) * 16, ((True, 0),) * 16, [(0, 0)] * 16]:
        with pytest.raises((TypeError, ValueError)):
            g.step(src)
        assert g.state_root() == root
    with pytest.raises(ValueError, match="symmetry"):
        Light.start(replace(c, pulse=((1, 0),) + c.pulse[1:]), 1)
    with pytest.raises(ValueError, match="square"):
        Light.start(box(8, 4), 1)
    with pytest.raises(TypeError):
        Light.start(c, True)
    with pytest.raises(ValueError, match="phase overflow"):
        Light.start(replace(c, pulse=((1 << 14, 0),) * 16)).step()
    first = g.step()
    with pytest.raises(ValueError, match="signed energy"):
        replace(first, external=-1)
    with pytest.raises(ValueError, match="flux"):
        replace(first, b=(1,) + first.b[1:])
    with pytest.raises(ValueError, match="Gauss"):
        replace(first, e=((1, 0),) + c.pulse[1:])
    with pytest.raises(ValueError, match="clock"):
        replace(first, t=137)


def test_poles_and_freeze(tmp_path):
    xb.freeze()
    f = tmp_path / "altered"
    f.write_bytes(xb.REG.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration"):
        xb.freeze(f)
    for s, p in ((2, 11117919), (3, 16753912)):
        assert xb.div(xb.plasma(s) * 10**8, xb.Q) == p
        for w in (16, 24):
            for c in xb.pattern(w, 1):
                a, b, d = xb.roots(s, c)
                assert -2 * xb.Q <= a < b < d <= 2 * xb.Q
                assert abs(a + b + d - xb.Q - c) <= 3
        assert xb.div(xb.cutoff(s, False) * 10**8, xb.Q) == (11011957 if s == 2 else 20437013)
        assert xb.div(xb.cutoff(s, True) * 10**8, xb.Q) == (46351846 if s == 2 else 42151814)


def test_standing_spectrum_not_tied_to_prediction():
    f = xb.div(27182818 * xb.Q, 10**8)
    v = xb.pattern(24, 1)
    trace = tuple(tuple(xb.div(a * xb.cos(f * t + 1234567), xb.Q) for a in v) for t in range(81))
    rate, loss, leak = xb.standing_fit(trace, v)
    assert abs(rate - f) * 10**8 < xb.Q and max(loss, leak) * 10**12 < xb.Q
    with pytest.raises(ValueError):
        xb.standing_fit(trace[:-1], v)
    with pytest.raises(ValueError):
        xb.standing_fit(((0,) * 24,) * 81, v)


@pytest.mark.parametrize("upper", [False, True])
def test_detuned_spatial_law_with_switch_on_ringing(upper):
    # Give the estimator a deliberately different spatial frequency from the cubic.
    # Add free oscillations at the uniform and first spatial harmonics.
    q = xb.Q
    rate = xb.div((37 if upper else 14) * q, 100)
    u = xb.div(xb.PI, 9 if upper else 40)
    p = xb.plasma(3)
    f = xb.prediction(3, 24, 1, FULL)
    k = xb.pattern(24, 1)
    synthetic = []
    for t in range(1, 129):
        row = []
        for r in range(24):
            y = xb.cos(u * t - rate * (r - 14)) if upper else xb.div(xb.cosh(rate * (r - 12)) * xb.sin(u * t), q)
            row.append(y + 3 * xb.cos(p * t) + xb.div(k[r] * xb.sin(f * t), q))
        synthetic.append(tuple(row))
    profiles = xb.extract(tuple(synthetic), 3, upper)
    got, loss, _, shape = xb.spatial_fit(profiles, upper)
    assert shape and abs(got - rate) * 10**8 < q and loss * 10**12 < q
    if upper:
        x, quadrature = profiles
        assert not xb.spatial_fit((x, tuple(-v for v in quadrature)), True)[-1]
        assert not xb.spatial_fit((x, (0,) * 24), True)[-1]


def test_sheet_phase_and_amplitudes():
    assert xb.sheets(20, False)[0] == (70 << 24, -(70 << 24))
    assert xb.sheets(40, False) == ((0, 0),) * 24
    assert xb.sheets(18, True)[4] == (70 << 24, -(70 << 24))
    assert xb.sheets(18, True)[23] == (0, 0)


def test_registered_matrix_complete():
    assert xb.MODES == (FULL, FEEDBACK_OFF, PHASE_OFF)
    assert xb.STANDING == ((2, 24, 1), (2, 16, 1), (2, 24, 2), (3, 24, 1), (3, 16, 1), (3, 24, 2))
    assert xb.DRIVEN == ((2, False), (2, True), (3, False), (3, True))
    with pytest.raises(ValueError, match="drive window"):
        xb.extract(((0,) * 24,) * 127, 2, True)


def test_snapshot_encoding():
    from hashlib import blake2b

    g = xb.launch(2, 24, 0, FULL).step(xb.sheets(1, True))
    h = blake2b(digest_size=32, person=b"st-walk-light03")
    fields = [0x52500003, 24, 24, 1, 44, 2, 0, 1, 1, D, g.work, g.external]
    for r in range(24):
        fields.extend((1, 0, 0, 0, *g.e[r], *g.v[r]))
        for z in g.psi[r].psi:
            fields.extend(z)
        fields.append(g.b[r])
    for x in fields:
        magnitude = abs(x).to_bytes((x.bit_length() + 7) // 8, "little")
        h.update(bytes([x < 0]) + len(magnitude).to_bytes(4, "little") + magnitude)
    assert g.state_root() == h.digest()
