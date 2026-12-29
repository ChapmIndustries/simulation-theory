"""QuantumH2 v0.1 regressions. No provider or network. Qiskit needs the quantum extra."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from math import cos, exp, hypot, pi, sin, sqrt

import pytest

from simtheory.quantum import h2_curve as m
from simtheory.quantum import h2_draft as q

# Independent PySCF 2.15.1 direct_spin1 FCI in bohr, STO-3G. See the SD run note.
FCI = (
    (0.40, -0.91414970520594), (0.50, -1.05515979479756), (0.60, -1.11628600702397),
    (0.70, -1.13618945409900), (0.74144, -1.13726973717792), (0.80, -1.13414766662558),
    (0.90, -1.12056028119004), (1.10, -1.07919294479336), (1.40, -1.01546824910338),
    (1.70, -0.97142668832808), (2.00, -0.94864111210618), (3.00, -0.93363184455471),
)


@pytest.mark.parametrize(("r", "expected"), FCI)
def test_sector_and_ry(r: float, expected: float) -> None:
    h = m.hamiltonian(r)
    a, b = h.spectrum()
    d = hypot(h.x, h.z)
    assert abs(a - expected) < 1e-8
    assert abs(a - (h.i - d)) < 1e-11
    assert abs(b - (h.i + d)) < 1e-11
    assert h.x > 0 and h.triplet > a
    t = h.angle()
    assert -pi / 2 < t < 0
    assert abs(h.expectation(t) - a) < 1e-11
    assert abs(h.expectation(t + pi) - b) < 1e-11
    assert h.expectation(t - 0.001) > a and h.expectation(t + 0.001) > a
    assert a < h.expectation(0)
    assert abs(h.expectation(0.42) - (h.i + h.z * cos(0.42) + h.x * sin(0.42))) < 1e-11


def test_integral_checks() -> None:
    h = m.hamiltonian(0.74144)
    assert abs(h.i + 0.32876395190581) < 1e-10
    assert abs(h.z + 0.78791824502813) < 1e-10
    assert abs(h.x - 0.18129104768370) < 1e-10
    assert abs(h.triplet + 0.53252762222329) < 1e-10
    assert m._boys0(0) == 1
    assert abs(m._boys0(1) - 0.746824132812427) < 1e-14
    ab = m._products(0, 1.5)
    ba = m._products(1.5, 0)
    aa = m._products(0, 0)
    assert abs(m._eri(ab, aa) - m._eri(aa, ba)) < 1e-14
    assert abs(m._h(ab, (0, 1.5)) - m._h(m._products(2, 3.5), (2, 3.5))) < 1e-14


def test_dissociation_and_continuous_minimum() -> None:
    assert tuple(r for r, _ in FCI) == m.GRID
    assert abs(m.atom_energy() + 0.46658184955727533) < 1e-12
    ref = 2 * m.atom_energy()
    assert abs(m.energy(15) - ref) < 1e-11
    assert -0.05 < (m.energy(3) - ref) * m.EH_EV < 0
    result = m.minimum()
    assert 0 < result.bracket_a < 1e-7
    assert 0.69 <= result.r_a <= 0.74
    assert 5.0 <= result.depth_ev <= 5.9
    assert abs(result.r_a - 0.73486521) < 2e-7
    assert abs(result.energy_eh - m.energy(result.r_a)) < 1e-12
    assert abs(result.depth_ev - 5.55499639236) < 1e-8
    assert result.energy_eh < min(e for _, e in FCI)
    assert result.energy_eh < min(m.energy(result.r_a + d) for d in (-1e-4, 1e-4))


def test_isolated_ledger_and_switch() -> None:
    assert isinstance(m.ledger_pair(0.74144), Fraction)
    assert abs(m.ledger_pair(0.74144) + 4.7446) < 1e-4
    assert m.ledger_pair(1.7) == m.ledger_pair(2) == m.ledger_pair(3) == 0
    for r in m.GRID:
        t = max(0.0, min(1.0, (r - 1.10) / 0.60))
        window = 1 - 10 * t**3 + 15 * t**4 - 6 * t**5
        y = exp(-1.9450445656998024 * (r - 0.74144))
        assert abs(float(m.ledger_pair(r)) - 4.7446 * window * (y * y - 2 * y)) < 0.001


@pytest.mark.parametrize("r", [True, 0.0, 0.399, 21, float("inf"), float("nan")])
def test_domain(r: float) -> None:
    with pytest.raises(ValueError):
        m.hamiltonian(r)
    with pytest.raises(ValueError):
        m.ledger_pair(r)


def test_schedule_and_budget() -> None:
    plan = q.settings()
    assert len(plan) == 24 and q.SHOTS == 1536
    for j, s in enumerate(plan):
        axis = ("Z", "X")[j % 2]
        assert (s.name, s.basis, s.r_a) == (f"h2_{j // 2:02d}_{axis}", axis, FCI[j // 2][0])
    assert abs(q.budget() - 14.9024) < 1e-10
    assert q.budget(3) < 20
    for n in (0, 4):
        with pytest.raises(ValueError):
            q.budget(n)
    with pytest.raises(ValueError):
        q.budget(1, 500)


def test_channel_and_quantiles() -> None:
    assert q.count_bounds(q.forecast(0.74144).pz) == (1474, 1513)
    assert q.count_bounds(q.forecast(3).px) == (11, 41)
    for r in m.GRID:
        h = m.hamiltonian(r)
        f = q.forecast(r)
        z, x = cos(h.angle()), sin(h.angle())
        assert abs(f.pz - (1 + 0.9711 * z) / 2) < 1e-12
        assert abs(f.px - (1 + 0.9711 * x) / 2) < 1e-12
        assert abs(f.mean_eh - (h.i + 0.9711 * (h.z * z + h.x * x))) < 1e-12
        var = h.z**2 * f.pz * (1 - f.pz) + h.x**2 * f.px * (1 - f.px)
        assert abs(f.sd_eh - 2 * sqrt(var / 1536)) < 1e-12


def test_count_gate() -> None:
    settings = q.settings()
    bounds = [q.count_bounds(p) for r in m.GRID for p in (q.forecast(r).pz, q.forecast(r).px)]
    for side in (0, 1):
        rows = tuple(q.Counts(s.name, b[side], q.SHOTS - b[side]) for s, b in zip(settings, bounds, strict=True))
        ok, estimates = q.check_counts(rows)
        assert ok and len(estimates) == 12
        h = m.hamiltonian(0.4)
        assert abs(estimates[0] - (h.i + h.z * (rows[0].zero / 768 - 1) + h.x * (rows[1].zero / 768 - 1))) < 1e-12
        k = rows[-1].zero + (1 if side else -1)
        assert not q.check_counts((*rows[:-1], replace(rows[-1], zero=k, one=q.SHOTS - k)))[0]
    for broken in (rows[:-1], (*rows, rows[0]), tuple(reversed(rows)), (rows[1], *rows[1:]),
                   (replace(rows[0], zero=True, one=1535), *rows[1:]),
                   (replace(rows[0], zero=-1, one=1537), *rows[1:]),
                   (replace(rows[0], one=0), *rows[1:])):
        with pytest.raises(ValueError):
            q.check_counts(broken)


def test_logical_circuits() -> None:
    pytest.importorskip("qiskit")
    from qiskit.quantum_info import Statevector

    for s, qc in zip(q.settings(), q.circuits(), strict=True):
        assert qc.name == s.name and qc.num_qubits == qc.num_clbits == 1
        ops = [instr.operation.name for instr in qc.data]
        assert ops == (["ry", "measure"] if s.basis == "Z" else ["ry", "h", "measure"])
        m0 = 2 * Statevector.from_instruction(qc.remove_final_measurements(inplace=False)).probabilities()[0] - 1
        h = m.hamiltonian(s.r_a)
        a = h.z if s.basis == "Z" else h.x
        assert abs(m0 + a / hypot(h.z, h.x)) < 1e-11
