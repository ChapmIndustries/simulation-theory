"""Behavioral checks for the molecular curve, product-basis payload and device rule."""

from __future__ import annotations

from dataclasses import replace
from math import sqrt

import pytest

pytest.importorskip("numpy")
import numpy as np
from pathlib import Path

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


def test_heh_active() -> None:
    from importlib import import_module

    pytest.importorskip("pyscf")
    from pyscf import lib

    with lib.with_omp_threads(1):
        full, projected, oracle, occ, coeff = import_module("scripts.audit_heh").active(0.7743)
    assert len(occ) == 10 and occ[0] > occ[1] > occ[2] > 0
    assert abs(sum(occ)-2) < 1e-10
    assert full < projected < m.heh_energy(0.7743)
    assert abs(full + 2.960789064999) < 1e-8
    assert abs(projected + 2.944723753666) < 1e-8
    mat = np.einsum("i,ijk->jk", coeff, [m.pauli(t) for t in m.TERMS])
    assert np.max(abs(mat-mat.T)) < 1e-12
    assert abs(np.linalg.eigvalsh(mat)[0]-oracle) < 1e-8


def test_wc_plan() -> None:
    specs = vc.wc_plan()
    assert [s.name for s in specs[:4]] == ["wc_cal_"+b for b in tc.WORDS]
    assert [s.name for s in specs[4:]] == [f"wc_{j}_{b}" for j in (0, 1) for b in ("E1","E3","E5","ZZ","XX")]
    assert [s.shots for s in specs] == [4096,512,512,512] + [10240,1536,5120,512,2304]*2
    assert [s.r_a for s in specs[4:]] == [0.913522]*5 + [1.2]*5
    assert abs(vc.wc_budget(2, 100, 1)-19.7696) < 1e-12
    assert abs(vc.wc_budget(1, 360, 2.5)-18.72016) < 1e-12
    for args in ((0, 350, 2), (3, 350, 2), (True, 350, 2), (1, float("nan"), 2),
                 (2, 350, 2.1152), (2, 356, 2), (1, 0, 2), (1, 350, False)):
        rejected = False
        try:
            vc.wc_budget(*args)
        except ValueError:
            rejected = True
        assert rejected


def test_wc_spectral() -> None:
    for r in m.radii():
        law = m.heh(r)
        u = vc.analysis_basis(law)
        assert np.max(abs(u.T @ np.diag(law.roots) @ u-law.matrix())) < 1e-12
        assert np.min(u[np.arange(4), np.argmax(abs(u), axis=1)]) > 0
        assert np.max(abs((u @ law.state)**2-[1,0,0,0])) < 1e-12
    assert np.array_equal(vc.LINEAR, np.array([19,2,-5])/16)
    assert np.array_equal(vc.QUADRATIC, np.array([15,-10,3])/8)
    assert vc.LINEAR @ np.array([1,3,5]) == 0
    assert vc.QUADRATIC @ np.array([1,9,25]) == 0


def test_wc_folding() -> None:
    pytest.importorskip("qiskit")
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Operator

    q = QuantumCircuit(2)
    q.sx(0)
    q.cz(0, 1)
    q.x(1)
    q.rz(.3, 1)
    for k in (1,3,5):
        folded = vc._fold(q, k)
        assert Operator(q).equiv(Operator(folded))
        assert all(folded.count_ops()[g] == k for g in ("sx", "x", "cz"))
    with pytest.raises(ValueError):
        vc._fold(q, 2)


def test_wc_rule() -> None:
    p = vc.Spectral(0., (0.,)*3, 0., -0.0016, .0016, .875, -.25, .01, .01, .02)
    assert not vc.wc_failures((p, p))
    assert vc.wc_failures((p,)) == ("calibration",)
    assert vc.wc_failures((p, replace(p, error=-.0016001))) == ("1.accuracy",)
    assert vc.wc_failures((replace(p, error=.0016001), p)) == ("0.accuracy",)
    assert replace(p, sem=.0016001).failures() == ["SEM"]
    assert replace(p, zz=1.031).failures() == ["Pauli"]
    assert replace(p, xx=-1.031).failures() == ["Pauli"]
    assert replace(p, zz=.875, xx=-.21875, witness_sem=.03125).failures() == ["witness"]
    assert replace(p, zz_sem=-1).failures() == ["invalid"]
    assert replace(p, scales=(0., float("nan"), 0.)).failures() == ["invalid"]


def test_wc_record() -> None:
    data = []
    for s in vc.wc_plan():
        p = np.eye(4)[0] if s.basis.startswith("E") else vc.ideal(s)
        n = np.rint(p*s.shots).astype(int)
        n[n.argmax()] += s.shots - n.sum()
        data.append(tc.Histogram(s.name, dict(zip(tc.WORDS, map(int, n), strict=True))))
    rows = tuple(data)
    assert vc.wc_failures(vc.wc_score(rows)) == ()
    bad = replace(rows[0], counts={"00": 3500, "01": 596})
    assert vc.wc_failures(vc.wc_score((bad, *rows[1:]))) == ("calibration",)
    for alt in (rows[1:], (*rows, rows[-1]), (*rows[:-2], rows[-1], rows[-2]),
                (replace(rows[0], counts={"00":4095,"01":True}), *rows[1:])):
        with pytest.raises(ValueError):
            vc.wc_score(alt)


def test_wc_delta() -> None:
    # Numerical influence functions independent of production weights and gradients.
    cal = np.array([[94,2,3,1],[1,96,2,1],[2,0,97,1],[1,4,1,94]])/100
    f = np.array([[37,21,23,19],[31,14,47,8],[25,33,9,33],[41,7,12,40],[50,31,12,7]])/100
    data = np.vstack([cal, f, f[::-1]])
    for j, r in enumerate(m.radii()):
        point = vc.wc_points(data)[j]
        roots = np.linalg.eigvalsh(m.heh(r).matrix())
        sub = np.vstack([cal, data[4+5*j:9+5*j]])

        def observables(freq: np.ndarray, energy: np.ndarray = roots) -> np.ndarray:
            p = np.linalg.solve(freq[:4].T, freq[4:].T).T
            a,b,c = p[:3] @ energy-energy[0]
            z,x = p[3:] @ [1.,-1.,-1.,1.]
            return np.array([(19*a+2*b-5*c)/16, z, x, z-x, (15*a-10*b+3*c)/8, a,b,c])

        expected = observables(sub)
        actual = [point.error,point.zz,point.xx,point.zz-point.xx,point.quadratic,*point.scales]
        assert np.max(abs(expected-actual)) < 1e-12
        assert abs(point.raw_error-(sub[4] @ roots-roots[0])) < 1e-12
        var = np.zeros(4)
        for i, n in enumerate((4096,512,512,512,10240,1536,5120,512,2304)):
            for k in range(4):
                dx = np.zeros_like(sub)
                dx[i] = 1e-5*(np.eye(4)[k]-sub[i])
                d = (observables(sub+dx)-observables(sub-dx))[:4]/2e-5
                var += sub[i,k]*d*d/(n-1)
        assert np.max(abs(np.sqrt(var)-[point.sem,point.zz_sem,point.xx_sem,point.witness_sem])) < 2e-10


def test_wc_preflight(capsys: pytest.CaptureFixture[str]) -> None:
    from importlib import import_module
    from types import SimpleNamespace

    pytest.importorskip("qiskit_ibm_runtime")
    pytest.importorskip("qiskit_aer")
    pf = import_module("scripts.heh_preflight")
    assert not pf.demo(False)
    log = capsys.readouterr().out
    assert "model hits" in log and "HOLD" in log and "stale" in log and "T1 T2" in log
    assert not pf.demo(True)
    worse = capsys.readouterr().out
    assert "model hits" in worse and "HOLD" in worse and "readout q136" in worse and "cz(136, 143)" in worse
    assert "model population scores" in worse and log.split("model population scores")[-1].split("HOLD")[0] != (
        worse.split("model population scores")[-1].split("HOLD")[0])
    broken = SimpleNamespace(name="ibm_fez", properties=lambda refresh: None)
    assert not pf.preflight("ibm_fez", SimpleNamespace(backend=lambda name: broken))
    assert "calibration or model unavailable" in capsys.readouterr().out


def test_wc_service_guard(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    from importlib import import_module
    from types import SimpleNamespace

    pf = import_module("scripts.heh_preflight")
    pins = {"qiskit": "2.6.3", "qiskit-aer": "0.18.4", "qiskit-ibm-runtime": "0.53.0", "numpy": "2.3.5"}
    monkeypatch.setattr(pf, "version", pins.__getitem__)  # CI has no qiskit; test the service guard only
    calls: list[str] = []

    def unavailable(name: str) -> None:
        calls.append(name)
        raise RuntimeError("private provider message")

    service = SimpleNamespace(backend=unavailable)
    assert not pf.preflight("ibm_fez", service, timing=(2, 360., 2.), cap_verified=True)
    log = capsys.readouterr().out
    assert "HOLD" in log and ">=20 s" in log and "private provider message" not in log
    assert "RuntimeError" in log and calls == ["ibm_fez"]


def test_wc_model_inputs() -> None:
    pytest.importorskip("qiskit")
    from qiskit import QuantumCircuit

    s = vc.wc_plan()[4]
    v = QuantumCircuit(2, 2, name=s.name)
    v.ry(s.theta, 0)
    v.cx(0,1)
    for q in (0,1):
        v.ry(2*m.heh(s.r_a).phi, q)
    v.barrier()
    # Swapping excited labels keeps the ground return probability equal to 1.
    v.unitary(vc.analysis_basis(m.heh(s.r_a))[[0,2,1,3]], [0,1])
    v.measure([0,1],[0,1])
    with pytest.raises(ValueError, match="ideal mismatch"):
        vc._check_wc(s, v, None)
    bad = np.full((14,4), .25)
    bad[2,1] = np.nan
    with pytest.raises(ValueError):
        vc.wc_predict(bad)


def test_wc_compile_and_ideal_channels_without_aer(capsys: pytest.CaptureFixture[str]) -> None:
    """Native-free path (qiskit core only, as in CI): compile, ideal populations, shot floor."""
    pytest.importorskip("qiskit")
    from types import SimpleNamespace

    from qiskit.providers.fake_provider import GenericBackendV2

    from simtheory.quantum import h2_draft as tc

    backend = GenericBackendV2(num_qubits=max(tc.PAIR) + 1, basis_gates=["cz", "rz", "sx", "x", "id"], seed=1)
    isa = vc.compile_wc(backend.target, verbose=True)
    assert len(isa) == len(vc.wc_plan()) == 14
    assert len(vc.compile_vc(backend.target)) == len(vc.plan())
    clean = SimpleNamespace(_default_quantum_errors=[], _default_readout_error=None,
                            _local_readout_errors={}, _local_quantum_errors={})
    probs = vc.channel_probs(isa, clean, mask=0)
    assert probs.shape == (14, 4) and np.allclose(probs.sum(axis=1), 1)
    with pytest.raises(ValueError):
        vc.channel_probs(isa, clean, mask=8)
    hits, lo, hi = vc.wc_predict(probs)
    assert 0 <= lo <= hi <= 1 and 0 <= hits <= 4096
    points = vc.wc_points(probs)
    assert len(points) == 2
    vc.ideal_limits()
    out = capsys.readouterr().out
    assert "combined ideal lower bound on shots (science only) 523474" in out


def test_wc_replay_verifies_synthetic_evidence(tmp_path: Path) -> None:
    """Replay checks words, counts, scores and block-covariance SEMs; a one-count edit is caught."""
    pytest.importorskip("qiskit")
    from types import SimpleNamespace

    from qiskit.providers.fake_provider import GenericBackendV2

    from simtheory.quantum import h2_draft as tc

    backend = GenericBackendV2(num_qubits=max(tc.PAIR) + 1, basis_gates=["cz", "rz", "sx", "x", "id"], seed=1)
    clean = SimpleNamespace(_default_quantum_errors=[], _default_readout_error=None,
                            _local_readout_errors={}, _local_quantum_errors={})
    pop = 0.95 * vc.channel_probs(vc.compile_wc(backend.target), clean, mask=0) + 0.0125
    rng = np.random.default_rng(5)
    codes = np.array([[48, 48], [48, 49], [49, 48], [49, 49]], dtype=np.uint8)
    with (tmp_path/"memory.txt").open("wb") as mem, (tmp_path/"counts.txt").open("wb") as cnt, (
            tmp_path/"scores.txt").open("wb") as sc:
        for i in range(512):
            hist = []
            for s, p in zip(vc.wc_plan(), pop, strict=True):
                w = rng.choice(4, size=s.shots, p=p)
                prefix = f"{i} {s.name} ".encode()
                mem.write(prefix + codes[w].tobytes() + b"\n")
                n = np.bincount(w, minlength=4)
                cnt.write(prefix + (" ".join(map(str, n)) + "\n").encode())
                hist.append(tc.Histogram(s.name, dict(zip(tc.WORDS, map(int, n), strict=True))))
            job = vc.wc_score(tuple(hist))
            sc.write(f"{i} {job!r} {vc.wc_failures(job)}\n".encode())
    vc.wc_replay(tmp_path)
    lines = (tmp_path/"counts.txt").read_bytes().split(b"\n")
    head, last = lines[0].rsplit(b" ", 1)
    lines[0] = head + b" " + str(int(last) + 1).encode()
    (tmp_path/"counts.txt").write_bytes(b"\n".join(lines))
    with pytest.raises(ValueError, match="counts mismatch"):
        vc.wc_replay(tmp_path)
