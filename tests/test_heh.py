"""Behavioral checks for the molecular curve, product-basis payload and device rule."""

from __future__ import annotations

from dataclasses import replace
from math import sqrt

import pytest

pytest.importorskip("numpy")
import numpy as np

from simtheory.quantum import h2_curve as m
from simtheory.quantum import h2_draft as tc
from simtheory.quantum import heh_draft as vc


def test_atomic() -> None:
    assert abs(m.helium() + 2.807783957539975) < 1e-10
    assert abs(m.heh_energy(20)-m.helium()) < 1e-9
    assert abs(m.heh_energy(0.7743) + 2.851467686281) < 1e-10
    s, h, g, v = m.heh_ao(0.7)
    assert abs(v - 2*m.BOHR_A/0.7) < 1e-13
    assert np.allclose(s.diagonal(), 1., atol=1e-14, rtol=0)
    assert np.allclose(h, h.T) and h[0, 0] < h[1, 1]
    assert np.allclose(g, g.transpose(2, 3, 0, 1))
    assert np.allclose(g, g.transpose(1, 0, 2, 3))


@pytest.mark.parametrize("r", [True, 0., -1., float("nan"), float("inf"), 20.01])
def test_domain(r: float) -> None:
    with pytest.raises(ValueError):
        m.heh_ao(r)


def test_spectrum() -> None:
    k = m.heh(1.2)
    assert np.max(abs(np.array(k.roots) - [-2.845425337793, -2.324173251244,
                                            -2.235076012305, -0.805267486097])) < 1e-10
    assert abs(k.concurrence()-0.09886561788467) < 1e-10
    assert np.max(abs(k.prepared() - k.state)) < 1e-11
    assert np.max(abs(k.matrix() @ k.state - k.roots[0]*np.array(k.state))) < 1e-10
    assert abs(k.matrix()[0, 1]) < 1e-11
    assert abs(k.matrix()[1, 3]-0.241813262544) < 1e-10
    assert abs(k.matrix()[0, 3] - k.matrix()[1, 2]) < 1e-12


def test_minimal() -> None:
    assert m.radii() == (0.913522, 1.2)
    for r in m.radii():
        law = m.heh(r)
        a = law.matrix()
        e = np.eye(4)[:, 0]
        assert np.linalg.matrix_rank(np.column_stack((e, a @ e, a @ a @ e)), tol=1e-8) == 3
        assert law.concurrence() > 0.09
        triplet = np.array([0., 1., -1., 0.])/sqrt(2)
        assert triplet @ a @ triplet > law.roots[0]
        assert abs(triplet @ law.state) < 1e-12


def test_shots() -> None:
    jobs = vc.plan()
    assert [s.name for s in jobs[:4]] == ["vc_cal_00", "vc_cal_01", "vc_cal_10", "vc_cal_11"]
    assert [s.name for s in jobs[4:]] == [f"vc_{j}_{b}" for j in (0, 1) for b in ("ZZ", "XX", "ZX", "XZ")]
    assert [s.shots for s in jobs] == [6144, 2048, 2048, 2048] + [7168, 5120, 1024, 1024]*2
    assert tc.PAIR == (136, 143)
    assert abs(vc.budget(1, 200, 1)-16.336) < 1e-12
    assert abs(vc.budget(2, 350, 2)-18.336) < 1e-12
    for args in [(0, 350., 2.), (3, 350., 2.), (2, 390.625, 2.), (1, float("nan"), 2.), (True, 350., 2.)]:
        rejected = False
        try:
            vc.budget(*args)
        except ValueError:
            rejected = True
        assert rejected


def test_payload() -> None:
    pytest.importorskip("qiskit")
    from qiskit.quantum_info import Statevector

    for s, qc in zip(vc.plan(), vc.circuits(), strict=True):
        x = Statevector.from_instruction(qc.remove_final_measurements(inplace=False))
        assert np.max(abs(x.probabilities()-vc.ideal(s))) < 1e-11
        assert qc.count_ops().get("cx", 0) == int(s.prep is None)
        if s.basis == "ZZ":
            assert np.max(abs(x.data - m.heh(s.r_a).state)) < 1e-10
        if s.basis == "ZX":
            assert qc.find_bit(next(o.qubits[0] for o in qc.data if o.operation.name == "h")).index == 0


def test_oracle() -> None:
    pytest.importorskip("pyscf")
    from pyscf import fci, gto, scf

    for r in m.HEH_GRID:
        mol = gto.M(atom=f"He 0 0 0; H 0 0 {r/m.BOHR_A}", unit="Bohr", basis="sto-3g", charge=1, verbose=0)
        mf = scf.RHF(mol).run(conv_tol=1e-12)
        assert mf.converged
        exact, _ = fci.FCI(mf).kernel()
        assert abs(m.heh_energy(r)-exact) < 1e-8
        s, h, g, _ = m.heh_ao(r)
        assert np.max(abs(mol.intor("int1e_ovlp")-s)) < 1e-8
        assert np.max(abs(mf.get_hcore()-h)) < 1e-8
        assert np.max(abs(mol.intor("int2e")-g)) < 1e-8


def test_weights() -> None:
    law = m.heh(1.2)
    w = vc.weights(law)
    assert w.shape == (10, 4, 4)
    for psi in (law.state, (0.6, 0.8, 0., 0.), (0., -0.6, 0., 0.8)):
        x = np.array([[1., 1.], [1., -1.]])/sqrt(2)
        z = np.eye(2)
        p = np.array([(np.kron(a, b) @ psi)**2 for a, b in [(z, z), (x, x), (z, x), (x, z)]])
        obs = vc.point(law, np.eye(4), p, p)
        assert abs(obs.energy - psi @ law.matrix() @ psi) < 1e-12
        for value, term in zip(obs.paulis, m.TERMS[1:], strict=True):
            assert abs(value - psi @ m.pauli(term) @ psi) < 1e-12
        assert abs(obs.witness-(obs.paulis[2]-obs.paulis[3])) < 1e-12


def test_delta() -> None:
    # Nonsymmetric readout. Differentiate the actual inversion along each
    # simplex influence direction using both shared calibration and science rows.
    cal = np.array([[94, 2, 3, 1], [1, 96, 2, 1], [2, 0, 97, 1], [1, 4, 1, 94]])/100
    f = np.array([[37, 21, 23, 19], [31, 14, 47, 8], [25, 33, 9, 33], [41, 7, 12, 40]])/100
    freq = np.vstack([cal, f])
    w = vc.weights(m.heh(1.2))
    p = np.linalg.solve(cal.T, f.T).T
    sd = vc.uncertainty(cal, f, p, w)
    expected = np.zeros(10)

    def values(a: np.ndarray) -> np.ndarray:
        dist = np.linalg.solve(a[:4].T, a[4:].T).T
        return np.sum(dist*w, axis=(1, 2))

    for k, n in enumerate(vc.CAL + vc.SHOTS):
        for outcome, prob in enumerate(freq[k]):
            dx = np.zeros_like(freq)
            dx[k] = 1e-5*(np.eye(4)[outcome]-freq[k])
            diff = (values(freq+dx)-values(freq-dx))/2e-5
            expected += prob * diff**2 / (n-1)
    assert np.max(abs(sd-np.sqrt(expected))) < 2e-10


def test_thresholds() -> None:
    a = vc.Point(-2.8, 1., -2.8, -0.0016, 0.0005, (1.03,)*8, (0.01,)*8, 1.10, 0.02)
    assert a.failures() == []
    assert replace(a, error=0.00161).failures() == ["accuracy"]
    assert replace(a, error=-0.00161).failures() == ["accuracy"]
    assert replace(a, sem=0.000501).failures() == ["SEM"]
    assert replace(a, paulis=(0.,)*7 + (-1.031,)).failures() == ["Pauli"]
    assert replace(a, witness=1.06).failures() == ["witness"]
    assert replace(a, sem=float("nan")).failures() == ["invalid estimate"]
    assert vc.Score((a, replace(a, error=0.002))).failures() == ("1.accuracy",)
    assert vc.Score((replace(a, sem=0.001), a)).failures() == ("0.SEM",)


def fixture() -> tuple[tc.Histogram, ...]:
    data: list[tc.Histogram] = []
    for s in vc.plan():
        n = np.rint(vc.ideal(s) * s.shots).astype(int)
        n[n.argmax()] += s.shots - n.sum()
        data.append(tc.Histogram(s.name, dict(zip(tc.WORDS, map(int, n), strict=True))))
    return tuple(data)


def test_record() -> None:
    rows = fixture()
    assert vc.score(rows).failures() == ("0.SEM", "1.SEM")
    bad = replace(rows[0], counts={"00": 5000, "01": 1144})
    assert vc.score((bad, *rows[1:])).failures() == ("calibration",)
    for changed in (rows[:-1], rows + rows[:1], (rows[1], rows[0], *rows[2:]),
                    (replace(rows[0], counts={"00": 6143, "01": True}), *rows[1:]),
                    (replace(rows[0], counts={"00": 6144, "xx": 0}), *rows[1:]),
                    (replace(rows[0], counts={"00": 6145, "11": -1}), *rows[1:]),
                    (replace(rows[0], counts={"00": 6143}), *rows[1:])):
        with pytest.raises(ValueError):
            vc.score(changed)


def test_correction() -> None:
    cal = np.array([[94, 2, 3, 1], [1, 96, 2, 1], [2, 0, 97, 1], [1, 4, 1, 94]])/100
    p = np.stack([vc.ideal(s) for s in vc.plan()[4:]])
    p[2] = [-0.001, 0.2, 0.301, 0.5]
    adjusted = tc._correct(np.vstack([cal, p @ cal]))
    assert adjusted is not None
    assert np.max(abs(adjusted-p)) < 1e-12
