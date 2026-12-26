"""XB-1. Independent uniform-mode calculation, measurement, controls and failure paths."""

import hashlib
import os
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from experiments import walk_plasma as xb
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.lattice_em import RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk_gauge import Layer

STDOUT = "1bbce5e2a490559b763244a0c9676e254c4297903fffc2de5e83ef0c1bf306c4"


def _stokes(a, b):
    # Real and imaginary cross coherence and channel imbalance, in injection units.
    ar, ai = a
    br, bi = b
    aa, bb = ar * ar + ai * ai, br * br + bi * bi
    return aa + bb, (2 * (ar * br + ai * bi), 2 * (ar * bi - ai * br), aa - bb)


def _transport(stokes, turn, mix):
    x, y, z = stokes
    if mix:
        # H sigma_x H = sigma_z, H sigma_y H = -sigma_y.
        x, y, z = z, -y, x
    for _ in range(turn % 4):
        x, y = -y, x
    return x, y, z


def oracle(arm, s, K, q) -> list[tuple[Fraction, int, int]]:
    """Return post-hop (normalized crossing, Ex, Ey) for XB-1, F with s=1."""
    ex, ey = {"O": (0, 0), "D": (4, -4), "T": (0, 0), "A": (4, 0), "F": (0, 0)}[arm]
    if arm == "F":
        if s != 1:
            raise ValueError("F has unit amplitude multiplier")
        pos = ((129, 0), (0, -128))
        neg = ((128, 0), (0, -129))
    elif arm == "T":
        pos = ((128, 1), (-1, -128))
        neg = ((128, -1), (1, -128))
    else:
        pos = neg = ((128, 1), (1, -128))

    wp, plus = _stokes(*pos)
    wm, minus = _stokes(*neg)
    if wp != wm:
        raise ArithmeticError("opposite drifts do not cancel")
    # No spatial propagation is needed. At a fixed Fourier mode, the ratio
    # of N to E transport phases is i**(2 + q*(Ay-Ax)). The opposite pair
    # gets the conjugate. Integrate the unwrapped relative phase alone.
    turn = 2
    out = []
    for t in range(1, 4 if arm == "F" else 33):
        if ex % 4 or ey % 4:
            raise ArithmeticError("illegal electric step")
        turn += q * ((ex - ey) // 4)
        mix = arm != "F" or t > 1
        plus = _transport(plus, turn, mix)
        minus = _transport(minus, -turn, mix)
        vx = Fraction(plus[2] - minus[2], 2 * (wp + wm))
        jx = vx * K * s * s * (wp + wm)
        if jx.denominator != 1:
            raise ArithmeticError("fractional current")
        ex -= jx.numerator
        ey += jx.numerator
        out.append((vx, ex, ey))
    return out


@pytest.mark.parametrize("case", xb.CASES, ids=lambda c: f"{c.arm}-{c.s}-{c.mode}")
def test_every_sample_against_pair_coherences(case):
    trace, roots = xb.measure(case)
    assert len(roots) == 32 * (len(trace) + 1)
    assert list(trace) == oracle(case.arm, case.s, case.units, case.charge)
    assert trace == xb.predict(case)
    if case.arm != "F":
        assert xb.periods(trace) == xb.target_periods(case)


def test_frozen_bytes_and_stdout(tmp_path):
    assert len(set(xb.CASES)) == len(xb.CASES) == 39
    root = Path(__file__).resolve().parents[1]
    altered = tmp_path / "altered.md"
    altered.write_bytes(xb.REGISTRATION.read_bytes() + b" ")
    with pytest.raises(xb.InvalidRun, match="registration"):
        xb.check_registration(altered)
    proc = subprocess.run(
        [sys.executable, "experiments/walk_plasma.py"],
        cwd=root,
        env={**os.environ, "PYTHONPATH": str(root / "src")},
        capture_output=True,
        check=True,
    )
    assert hashlib.sha256(proc.stdout).hexdigest() == STDOUT
    assert b"exact_predictions=PASS" in proc.stdout
    assert b"plasma_signature=FAIL" in proc.stdout


def test_polarization_is_not_visible_in_site_density():
    case = xb.Case("T", 3, "full")
    a = case.inject()
    b = a.step(Layer(True))
    assert case.density == 2533429409218560
    assert a.walk.n0 == 16 * 65540 * 9
    assert b.background == a.background
    assert b.em.ex[0][0] == 19791209299968
    assert b.em.ey[0][0] == -19791209299968
    for site in xb.SITES:
        assert a.walk.probability(site) == b.walk.probability(site) == Fraction(1, 16)


def test_smallest_rest_spinors_cannot_bypass_the_charge_denominator():
    em = EMState.vacuum(4, 4, RULESET_PLASMA)
    cells = {}
    cycle = ((1, 0), (0, 1), (-1, 0), (0, -1))
    for x, y in xb.SITES:
        cells[x, y] = (cycle[(x - y) % 4], cycle[(x - y - 1) % 4]) * 2
    genesis = BackreactingBlock.start(em, cells, units=1)
    assert genesis.background[0][0] == -4
    with pytest.raises(ValueError, match="fractional charge"):
        genesis.step(Layer(True))
    one = BackreactingBlock.start(em, cells, units=2).step(Layer(True))
    assert one.scale == 1
    with pytest.raises(ValueError, match="fractional charge"):
        one.step(Layer(True))


def test_last_permitted_mix_and_atomic_rejection():
    case = xb.Case("D", 1, "full")
    state = case.inject()
    for layer in case.layers:
        state = state.step(layer)
    assert state.walk.mixes == 32 and state.scale == 1 and state.em.ex[0][0] == 4
    root = state.state_root()
    with pytest.raises(ValueError, match="fractional charge"):
        state.step(Layer(True))
    assert state.state_root() == root


def test_no_false_period_from_partial_or_short_records():
    assert xb.period((42,) * 32) == 0
    assert xb.period(tuple(i % 10 for i in range(32))) == 10
    assert xb.period(tuple(i % 11 for i in range(32))) == -1
    damaged = tuple(i % 4 for i in range(31)) + (99,)
    assert xb.period(damaged) == -1
    with pytest.raises(xb.InvalidRun):
        xb.period((0, 1) * 15)


def test_synthetic_frequency_gate_can_pass_and_rejects_wrong_ratios_and_controls():
    # Scoring test only. These records do not represent legal block histories.
    def artificial(p):
        return tuple(xb.Sample(Fraction(t % p, 100), t % p, -(t % p)) for t in range(32))

    data = {case: artificial(1) for case in xb.CASES if case.arm == "D"}
    for s, p in enumerate((6, 3, 2), 1):
        data[xb.Case("D", s, "full")] = artificial(p)
    assert xb.plasma(data, "D")[0]
    for mode in ("source-off", "phase-off"):
        key = xb.Case("D", 2, mode)
        data[key] = artificial(3)
        assert not xb.plasma(data, "D")[0]
        data[key] = artificial(1)
    data[xb.Case("D", 1, "full")] = artificial(7)
    assert not xb.plasma(data, "D")[0]
    data[xb.Case("D", 1, "full")] = tuple(row._replace(ex=0) for row in artificial(6))
    assert not xb.plasma(data, "D")[0]


def test_failed_positive_control_invalidates_interpretation():
    data = {c: xb.predict(c) for c in xb.CASES}
    case = xb.Case("F", 1, "full")
    data[case] = data[xb.Case("F", 1, "phase-off")]
    transcript, ok = xb.report(data, "synthetic")
    assert not ok and "sensitivity=FAIL" in transcript and "plasma_signature=INVALID" in transcript


def test_disabling_response_is_caught_by_short_control(monkeypatch):
    # An actual faulty transition. Disconnect the field from transport but
    # restore the original q in the header so the metadata audit cannot help.
    from dataclasses import replace

    from simtheory.contracts import backreaction as law

    advance = law._advance

    def blind(w, em, layer, temporal):
        after = advance(replace(w, charge=0), em, layer, temporal)
        return replace(after, charge=w.charge)

    monkeypatch.setattr(law, "_advance", blind)
    tilt, check = xb.Case("T", 1, "full"), xb.Case("F", 1, "full")
    assert xb.measure(tilt)[0] == xb.predict(tilt)
    trace = xb.measure(check)[0]
    assert trace != xb.predict(check)
    assert trace[-1].v == Fraction(-257, 66050)


def test_false_uniform_current_detected_even_if_gauss_holds(monkeypatch):
    from simtheory.contracts import backreaction as law

    current = law._current

    def corrupt(walk, scale):
        jx, jy = current(walk, scale)
        return [[j + 4 for j in row] for row in jx], jy

    monkeypatch.setattr(law, "_current", corrupt)
    with pytest.raises(xb.InvalidRun, match="Ampere"):
        xb.measure(xb.Case("O", 1, "full"))
