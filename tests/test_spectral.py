"""BC readout, exact controls and decision boundaries."""

from dataclasses import replace
from fractions import Fraction as F
from math import acos, tau
from pathlib import Path

import pytest

from experiments import spectral_xb34 as bc
from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF, RationalPhaseWalk
from simtheory.spectral import Spectrum, estimate


def tone(c: F, second: F, n: int = 173) -> list[F]:
    """Known cos(ω)=c. Generate a rational tone without calling a trig function."""
    data = [F(1), second]
    while len(data) < n:
        data.append(2 * c * data[-1] - data[-2])
    return data


@pytest.mark.parametrize("locked", [False, True])
def test_two_tone(locked: bool) -> None:
    a, b = F(127, 128), F(-1, 32)
    # cos(3ω/2)/cos(ω/2)=2c-1 for BC. Different phases exercise the general fit.
    x = tone(a, 2 * a - 1 if locked else a + F(1, 7))
    y = tone(b, 2 * b - 1 if locked else b - F(2, 3))
    z = [F(3, 8) + u - v / 400 for u, v in zip(x, y, strict=True)]
    exact = estimate(z, locked=locked)
    assert abs(exact.slow - acos(a)) < 1e-11
    assert abs(exact.fast - acos(b)) < 1e-11
    assert abs(exact.dc - 0.375) < 1e-11 and exact.rms < 1e-11
    big = [(v.numerator << 120000, v.denominator << 120000) for v in z]
    assert estimate(big, locked=locked) == exact
    flipped = estimate([-v for v in z], locked=locked)
    assert flipped == replace(exact, dc=-exact.dc)


def test_off_grid_with_rounding() -> None:
    a, b = F(97, 100), F(1, 7)
    x, y = tone(a, 2 * a - 1), tone(b, 2 * b - 1)
    series = [round(10**5 * (4 + u + v / 50)) for u, v in zip(x, y, strict=True)]
    result = estimate(series, locked=True)
    assert abs(result.slow - acos(a)) < 1e-7
    assert abs(result.fast - acos(b)) < 1e-6
    assert 0 < result.rms < 0.5


def test_input_limits_and_missing_tones() -> None:
    for data in ([1] * 7, [0] * 60, list(range(20)), [1, 0, -1, 0] * 30):
        with pytest.raises(ValueError):
            estimate(data)
    with pytest.raises(ValueError, match="rank"):
        estimate(tone(F(15, 16), F(9, 16)))
    for invalid in (True, 1.0, (False, 1), (1, 2.0)):
        with pytest.raises(TypeError):
            estimate([invalid] * 10)  # type: ignore[list-item]
    for pair in ((1, -1), (1, 0), (1, 1 << 2000), (1 << 2000, 1)):
        with pytest.raises(ValueError):
            estimate([pair] * 20)


def test_registration_and_integrity(tmp_path: Path) -> None:
    bc.freeze()
    drift = tmp_path / "plan"
    drift.write_bytes(bc.PLAN.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration mismatch"):
        bc.freeze(drift)
    with pytest.raises(ValueError, match="history count"):
        bc.score([], [])
    with pytest.raises(ValueError, match="root stream"):
        bc.Record("short", FULL).finish([(1, 1)], 10)
    with pytest.raises(ValueError, match="missing sign check"):
        bc.Record("no comparison", PHASE_OFF, bytearray(32)).finish([], 0)
    r = [bc.Record(f"XB3-{bc.xb3.CASES[i][0]}-s{s}", mode, bytearray(32 * 1025)) for i, s, mode in bc.xb3.JOBS]
    with pytest.raises(ValueError, match="positive root mismatch"):
        bc.score(r, [])


def test_gate_limits() -> None:
    f = Spectrum(tau / 32, 1.57, 0, 0.1, 0.001, 0.0002)
    limits = (31999, 32001)
    assert bc.gates(f, limits, 1.57) == (True, True)
    for bracket in ((32000, 32001), (31999, 32000)):
        assert bc.gates(f, bracket, 1.57) == (False, True)
    assert bc.gates(replace(f, slow_amplitude=0.099), limits, 1.57) == (False, True)
    for bad in (replace(f, fast=1.570101), replace(f, rms=0.000201), replace(f, fast_amplitude=0.00099)):
        assert bc.gates(bad, limits, 1.57) == (True, False)


@pytest.mark.parametrize("job", bc.xb3.JOBS)
def test_both_spins_against_walk(job: bc.xb3.Job) -> None:
    i, s, mode = job
    _, q, p, _ = bc.xb3.CASES[i]
    grid = RationalPhaseWalk.start(s, q, p, mode)
    a, b = bc.Spin.start(p, 1), bc.Spin.start(p, -1)
    for t in range(17):
        if t:
            grid, a, b = grid.step(), a.step(s, q, mode), b.step(s, q, mode)
        assert (grid.B, grid.U, grid.V, 128 * grid.current[0]) == (a.H << t, a.u << t, a.h << t, s * s * a.z << t)
        assert b == bc.Spin(a.H, -a.u, -a.h, -a.x, a.y, -a.z)
        if t == 2:
            assert (b.z < 0) == (mode != PHASE_OFF)


@pytest.mark.parametrize("job", bc.xb4.JOBS)
def test_same_edge_is_stronger_than_projection(job: bc.Pair) -> None:
    m, mode = job
    plus = bc.xb4.launch(m, mode)
    minus = bc.reversed_pulse(plus)
    field, probe = bc.Sign(), bc.Sign()
    for t in range(7):
        if t:
            plus, minus = plus.step(), minus.step()
        field.check(t, plus.e, minus.e, plus.cfg.pulse)
        probe.check(t, plus.j, minus.j, plus.cfg.pulse)
    assert field.modal == field.reflected == probe.modal == probe.reflected == 0
    assert field.first == ("3/x0/-" if m and mode == FULL else "-")
    assert probe.first == ("3/x0/+" if m and mode != PHASE_OFF else "-")
    if mode == FEEDBACK_OFF:
        assert field.bad == 0


def test_one_unit_residual_cannot_hide() -> None:
    sign = bc.Sign()
    z = ((0, 0),) * 4
    for t in range(136):
        sign.check(t, z, z, ((1, -1),) * 4)
    sign.check(136, z, (*z[:-1], (0, 1)), ((1, -1),) * 4)
    assert (sign.bad, sign.modal, sign.reflected, sign.first) == (1, 1, 1, "136/y3/+")
    with pytest.raises(ValueError, match="out of order"):
        sign.check(136, z, z, ((1, -1),) * 4)
    with pytest.raises(ValueError, match="edge count"):
        sign.check(0, z, z[:1], z)


def test_ideal_timing() -> None:
    for m, expected in enumerate((37.500066820, 37.800000892, 35.931956961, 28.960910025)):
        two, _ = bc.ideal(3, m, True)
        assert abs(two - expected) < 1e-9
    for s in (1, 2, 3):
        two, one = bc.ideal(s, 0, False)
        assert abs(two - one) > 0.001
