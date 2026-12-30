"""QuantumH2 regressions. No provider or network. Qiskit needs the quantum extra."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from math import cos, exp, hypot, pi, sin, sqrt

import numpy as np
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


def test_codata_2022_units() -> None:
    # NIST allascii.txt, Bohr radius in metres and Hartree energy in eV.
    # Pin the published central values at the project's binary64 conversion boundary.
    assert m.BOHR_A == 529177210544 / 10**12
    assert m.EH_EV == 27211386245981 / 10**12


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


@pytest.mark.parametrize(("r", "expected"), FCI)
def test_spin_parity(r: float, expected: float) -> None:
    h, law = m.hamiltonian(r), m.spin_parity(r)
    a = law.matrix()
    odd = h.triplet + h.x
    assert np.max(abs(a[::3, ::3] - h.matrix())) < 1e-11
    assert np.max(abs(a[1:3, 1:3] - np.array([[odd, h.x], [h.x, odd]]))) < 1e-11
    assert not np.any(a[1:3, ::3]) and np.array_equal(a, a.T)
    assert max(abs(np.linalg.eigvalsh(a[::3, ::3]) - h.spectrum())) < 1e-11
    assert max(abs(np.linalg.eigvalsh(a[1:3, 1:3]) - (h.triplet, h.triplet + 2 * h.x))) < 1e-11
    assert abs(np.linalg.eigvalsh(a)[0] - expected) < 1e-8
    for t in (*q.ANGLES, h.angle(), h.angle() + pi):
        assert np.max(abs(m.paired_state(t) - [cos(t / 2), 0, 0, sin(t / 2)])) < 1e-12
        assert abs(law.expectation(t) - h.expectation(t)) < 1e-11
    assert abs(law.expectation(h.angle()) - h.spectrum()[0]) < 1e-11


def test_tc_plan() -> None:
    plan = q.parity_plan()
    assert len(plan) == 22 and q.PAIR == (136, 143)
    assert [p.name for p in plan[:4]] == ["tc_cal_00", "tc_cal_01", "tc_cal_10", "tc_cal_11"]
    assert [p.prep for p in plan[:4]] == [0, 1, 2, 3]
    assert [p.shots for p in plan[:4]] == [4096, 2048, 2048, 2048]
    for i, p in enumerate(plan[4:]):
        j, k = divmod(i // 2, 3)
        b = "ZX"[i % 2]
        assert (p.name, p.basis) == (f"tc_{j}_{k}_{b}", b)
        assert p.r_a == (0.50, 0.74144, 1.40)[j]
        assert p.theta == (-0.65, -0.226152585255770, 0.25)[k]
        assert p.shots == ({8: 10240, 9: 8192}.get(i, 768))
    assert sum(p.shots for p in plan) == 40960
    assert abs(q.parity_budget(1, 300, 1) - 16.336) < 1e-10
    assert abs(q.parity_budget(2, 350, 2) - 18.336) < 1e-10
    assert abs(q.parity_budget(1, 400, 3) - 19.384) < 1e-10
    for n, t, u in [(3, 350, 2), (0, 350, 2), (True, 350, 2), (1, 0, 2),
                    (1, 439.453125, 2), (2, 390.625, 2), (2, 350, 3), (1, float("nan"), 2)]:
        rejected = False
        try:
            q.parity_budget(n, t, u)
        except ValueError:
            rejected = True
        assert rejected, (n, t, u)
    with pytest.raises(ValueError):
        m.paired_state(float("inf"))
    assert abs(q._wilson(512, 512)[0] - 512 / (512 + 1.95996398454**2)) < 1e-12
    assert abs(q._wilson(256, 512)[0] + q._wilson(256, 512)[1] - 1) < 1e-12


def test_tc_payload() -> None:
    pytest.importorskip("qiskit")
    from qiskit.quantum_info import Statevector

    circuits = q.parity_circuits()
    for p, qc in zip(q.parity_plan(), circuits, strict=True):
        ops = [step.operation.name for step in qc.data]
        assert ops[-2:] == ["measure", "measure"]
        if p.prep is None:
            assert ops[:-2] == ["ry", "cx", "barrier"] + (["h", "h"] if p.basis == "X" else [])
            assert qc.data[0].operation.params == [p.theta]
            assert [qc.find_bit(w).index for w in qc.data[1].qubits] == [0, 1]
            if p.basis == "Z":
                state = Statevector.from_instruction(qc.remove_final_measurements(inplace=False))
                assert max(abs(state.data - m.paired_state(p.theta))) < 1e-11
        else:
            assert ops[:-2] == ["x"] * p.prep.bit_count()
        assert q._prob_error(p, qc, None) <= 1e-11
    damaged = circuits[4].remove_final_measurements(inplace=False)
    damaged.measure_all()
    with pytest.raises(ValueError):
        q._prob_error(q.parity_plan()[4], damaged, None)
    swapped = circuits[4].copy()
    del swapped.data[-2:]
    swapped.measure([0, 1], [1, 0])
    with pytest.raises(ValueError):
        q._prob_error(q.parity_plan()[4], swapped, None)


def test_tc_observables() -> None:
    for i in range(0, 18, 2):
        p, b = q.parity_plan()[4+i:6+i]
        law = m.spin_parity(p.r_a)
        e, zz, w = q._observe(law, np.array([q.ideal_probs(p), q.ideal_probs(b)]))
        assert abs(e - m.hamiltonian(p.r_a).expectation(p.theta)) < 1e-11
        assert abs(zz - 1) < 1e-12 and abs(w - (1 - sin(p.theta))) < 1e-12
    artificial = m.SpinParity(1, 2, 3, 4, 5)
    for zi in range(4):
        for xi in range(4):
            z1 = (-1) ** (zi // 2)
            z0 = (-1) ** (zi % 2)
            xx = (-1) ** xi.bit_count()
            obs = q._observe(artificial, np.eye(4)[[zi, xi]])
            assert tuple(obs) == (1 + 2*z1 + 3*z0 + 4*z1*z0 + 5*xx, z1*z0, z1*z0 - xx)


def _fixture(noisy: bool = False) -> tuple[q.Histogram, ...]:
    # Non-symmetric column-stochastic assignment. Contains correlated flips.
    a = np.eye(4) if not noisy else np.array([[976, 14, 15, 2], [18, 965, 4, 11],
                                             [5, 1, 979, 21], [1, 20, 2, 966]]) / 1000
    rows: list[q.Histogram] = []
    for p in q.parity_plan():
        probs = a @ q.ideal_probs(p)
        counts = np.rint(probs * p.shots).astype(int)
        counts[np.argmax(probs)] += p.shots - int(counts.sum())
        rows.append(q.Histogram(p.name, {word: int(n) for word, n in zip(q.WORDS, counts, strict=True) if n}))
    return tuple(rows)


def test_tc_score_and_dephasing() -> None:
    rows = _fixture()
    s = q.score_parity(rows)
    assert s.passed and len(s.energies) == 9
    assert abs(s.energies[4] + 1.137269737178) < 0.0002
    assert s.zz_lower == 1 and 1.19 < s.witness_lower < s.witness < 1.23
    # Dephase the paired state, retaining exactly the same Z populations.
    mixed = (*rows[:13], replace(rows[13], counts=dict.fromkeys(q.WORDS, 2048)), *rows[14:])
    d = q.score_parity(mixed)
    assert d.zz == d.witness == 1 and not d.passed
    assert {"raw", "witness", "energy"} <= set(d.failures)
    product = (*mixed[:12], replace(rows[12], counts={"00": 10240}), *mixed[13:])
    assert not q.score_parity(product).passed
    bad = q.score_parity((replace(rows[0], counts={"01": 4096}), *rows[1:]))
    assert not bad.passed and bad.failures == ("calibration",)
    assert q._correct(np.diag([0.899, 1, 1, 1])) is None
    assert q._correct(np.diag([0.9, 1, 1, 1])) is not None


def test_tc_malformed() -> None:
    rows = _fixture()
    for bad in (rows[:-1], (*rows, rows[1]), tuple(reversed(rows)), (rows[1], *rows[1:])):
        with pytest.raises(ValueError):
            q.score_parity(bad)
    for counts in ({"00": 4095, "01": True}, {"00": -1, "01": 4097}, {"00": 4096, "0": 0},
                   {"00": 4095}, {"00": 4097}, {"XX": 4096}):
        with pytest.raises(ValueError):
            q.score_parity((replace(rows[0], counts=counts), *rows[1:]))


def test_tc_readout_and_bootstrap() -> None:
    rows = _fixture(True)
    score = q.score_parity(rows)
    assert score.passed and abs(score.energies[4] + 1.137269737178) < 0.001
    assert abs(score.zz - 1) < 0.002 and score.witness > score.raw_witness
    freq = q._frequencies(rows)
    corr = q._correct(freq)
    assert corr is not None and np.min(corr) < 0.0
    assert np.max(abs(corr @ freq[:4] - freq[4:])) < 1e-12
    # Independent row-vector reconstruction and order statistics.
    rng = np.random.default_rng(122902)
    batch: list[np.ndarray] = []
    for k, n in zip((0, 1, 2, 3, 12, 13), (4096, 2048, 2048, 2048, 10240, 8192), strict=True):
        batch.append(rng.multinomial(n, freq[k], size=3999) / n)
    data = np.stack(batch, axis=1)
    z, x = (data[:, 4:] @ np.linalg.inv(data[:, :4])).transpose(1, 0, 2)
    zz = 1 - 2 * (z[:, 1] + z[:, 2])
    w = zz - (1 - 2 * (x[:, 1] + x[:, 2]))
    h = m.hamiltonian(0.74144)
    e = ((h.i + h.z)*z[:, 0] + (h.i - h.z)*z[:, 3] + (h.triplet + h.x)*(z[:, 1] + z[:, 2])
         + h.x * (zz - w))
    assert max(abs(np.sort(e)[[49, 3949]] - score.interval)) < 1e-12
    assert abs(np.sort(zz)[49] - score.zz_lower) < 1e-12
    assert abs(np.sort(w)[49] - score.witness_lower) < 1e-12


def test_tc_frozen_thresholds() -> None:
    _, refs, e = q._references()
    good = np.column_stack((refs, np.ones(9), np.full(9, 1.2)))
    bounds = np.array([[e - 0.020, 0.95, 1.1], [e + 0.020, 1.0, 1.3]])
    assert q._gates(good, bounds, 1.1).passed
    assert q._gates(good, bounds, 1.0).failures == ("raw",)
    for i, j, val, key in [(0, 0, e-0.020001, "energy"), (1, 0, e+0.020001, "energy"),
                           (0, 1, 0.9, "ZZ"), (0, 2, 1.05, "witness")]:
        changed = bounds.copy()
        changed[i, j] = val
        assert q._gates(good, changed, 1.1).failures == (key,)
    for i, j, val, key in [(4, 0, e+0.020001, "energy"), (4, 1, 0.90, "ZZ"),
                           (4, 2, 1.05, "witness"), (8, 0, refs[8]+0.09001, "grid"),
                           (1, 0, e, "shape"), (3, 0, e, "shape"), (5, 0, e, "shape"), (7, 0, e, "shape")]:
        changed = good.copy()
        changed[i, j] = val
        assert key in q._gates(changed, bounds, 1.1).failures
