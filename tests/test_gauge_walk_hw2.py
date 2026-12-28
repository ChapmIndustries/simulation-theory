"""WE-AB-2 physics, position coherence, compilation, scoring and offline replay."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import sqrt

import pytest

from experiments import walk_gauge_hardware2 as run
from simtheory.contracts.quantum_walk_gauge import GaugeWalk
from simtheory.quantum import gauge_walk_hw2 as g
from simtheory.quantum.ibm_readonly import Reject, digest, encode


@pytest.mark.parametrize("flux", range(4))
@pytest.mark.parametrize("outside", (False, True))
def test_exact_loop_and_trace(flux, outside):
    em = g.snapshot(flux, outside)
    root = em.state_root()
    state = g.inject(em)
    f = 0 if outside else flux
    assert g.loop(state.links) == f
    assert [g.hops(state.links, t) for t in range(1, 8)] == [(0, 0)] * 4 + [(f, 0), (0, 0), (0, 0)]
    values, den = g.reference(state)
    hits = ((4, 0), (2, 2), (0, 4), (2, 2))[f]
    assert den == sum(values) == 4
    assert (values[12], values[15]) == hits
    traced, den = g.reference(state, tag=True)
    assert den == 4 and [i for i, n in enumerate(traced) if n == 1] == [12, 15, 44, 47]
    assert sum(traced) == den and em.state_root() == root
    assert len(g.POSITION) == len(set(g.POSITION.values())) == 14
    assert set(range(16)) - set(g.POSITION.values()) == {13, 15}


@pytest.mark.parametrize("flux", range(4))
@pytest.mark.parametrize("gauged", (False, True))
def test_every_prefix_matches_integer_amplitudes(flux, gauged):
    qi = pytest.importorskip("qiskit.quantum_info")
    state = g.inject(g.snapshot(flux))
    if gauged:
        chi = tuple(tuple((x * y + 2 * x + y + 1) % 4 for x in range(12)) for y in range(10))
        state = GaugeWalk.start(state.links.gauge(chi), {g.START: g.SOURCE})
    assert g.loop(state.links) == flux
    for t in range(8):
        for tag in ([False, True] if t >= 3 else [False]):
            for x in ([False, True] if t == 3 else [False]):
                qc = g.circuit(state, t, tag=tag, x_basis=x)
                values, d = g.amplitudes(state, t, tag=tag, x_basis=x)
                vector = [complex(*values.get(i, (0, 0))) / sqrt(d) for i in range(64)]
                assert qi.Statevector.from_instruction(qc).equiv(qi.Statevector(vector), atol=1e-10, rtol=0)


@pytest.mark.parametrize("flux", (0, 2))
def test_any_one_position_z_twirl_kills_switch(flux):
    qi = pytest.importorskip("qiskit.quantum_info")
    state = g.inject(g.snapshot(flux))
    full = g.circuit(state)
    cut = len(g.circuit(state, 3).data)
    bare = qi.Statevector.from_instruction(full).probabilities()
    for wire in (g.P0, g.P1, g.P2, g.P3):
        z = full.copy_empty_like()
        z.data = full.data[:cut]
        z.z(wire)
        z.data.extend(full.data[cut:])
        dephased = (bare + qi.Statevector.from_instruction(z).probabilities()) / 2
        assert dephased[12] == pytest.approx(0.5)
        assert dephased[15] == pytest.approx(0.5)


def test_midpoint_is_position_only():
    state = g.inject(g.snapshot(0))
    assert g.amplitudes(state, 3) == ({2: (1, 0), 28: (1, 0)}, 2)
    w, d = g.reference(state, 3, x_basis=True)
    assert d == 32 and w == [4 if i < 32 and i % 2 == 0 and i.bit_count() % 2 == 0 else 0 for i in range(64)]
    tagged, _ = g.reference(state, 3, tag=True, x_basis=True)
    assert sum(n for i, n in enumerate(tagged) if ((i >> 1) & 15).bit_count() % 2 == 0) == 16


@pytest.mark.parametrize("bad", (-1, 4, True, 1.0))
def test_bad_flux(bad):
    with pytest.raises(Reject):
        g.snapshot(bad)


def test_bad_injection_or_snapshot():
    em = g.snapshot(1)
    em.tick = 1
    with pytest.raises(Reject, match="tick"):
        g.inject(em)
    em.tick = 0
    em.ex[2][1] = 4
    with pytest.raises(Reject, match="electric"):
        g.inject(em)
    em.ex[2][1] = 0
    em.bz[1][1] = 4  # invisible modulo 4
    with pytest.raises(Reject, match="incident"):
        g.inject(em)
    em.bz[1][1] = 0
    em.bz[3][8] = 0
    with pytest.raises(ValueError, match="flux"):
        g.inject(em)
    w = g.inject(g.snapshot(0))
    with pytest.raises(Reject, match="injection"):
        g.reference(w.step(g.SCHEDULE[0]))
    with pytest.raises(Reject, match="prefix"):
        g.reference(w, stop=1, tag=True)


def ideal():
    state = g.inject(g.snapshot(0))
    rows = []
    for case in g.CASES:
        if case.readout is not None:
            raw = [0] * 64
            raw[case.readout * 63] = g.SHOTS
        else:
            start = g.inject(g.snapshot(case.flux)) if not case.outside else state
            w, d = g.reference(start, case.stop, tag=case.tag, x_basis=case.x_basis)
            raw = [n * g.SHOTS // d for n in w]
        rows.append(dict(zip(g.BINS, raw, strict=True)))
    return rows


def test_exact_scoring_and_controls():
    rows = ideal()
    result = g.decision("fake_fez", rows)
    assert result["verdict"] == "PASS" and result["C"] == "1" and result["N"] == result["T"] == "0"
    assert Fraction(result["slack"]["gap"]) == Fraction(7, 20)
    for dst, src in ((0, 3), (1, 0), (2, 1), (3, 0), (4, 1), (5, 8), (6, 5), (7, 8), (8, 7)):
        changed = deepcopy(rows)
        changed[dst] = changed[src]
        assert g.decision("fake_fez", changed)["verdict"] == "FAIL"
    # Keep every leaked sample. Renormalizing on the hit pair would incorrectly pass.
    rows[0][g.BINS[12]] -= 1800
    rows[0][g.BINS[13]] += 1800
    assert g.decision("fake_fez", rows)["verdict"] == "FAIL"


def test_strict_margin_equality_fails():
    rows = ideal()
    rows[0][g.BINS[12]], rows[0][g.BINS[0]] = 7168, 1024
    rows[2] = rows[0].copy()
    rows[1][g.BINS[15]], rows[1][g.BINS[12]] = 7168, 1024
    score = g.decision("fake_fez", rows)
    assert score["C"] == "3/4" and score["slack"]["switch"] == "0" and score["verdict"] == "FAIL"
    rows[1][g.BINS[15]] += 1
    rows[1][g.BINS[12]] -= 1
    assert g.decision("fake_fez", rows)["verdict"] == "PASS"


def test_bad_raw_evidence():
    assert g.histogram("000000" * 8192) == ideal()[7]
    for bad in ("", "00000x" * 8192, "1" * 49153):
        with pytest.raises(Reject):
            g.histogram(bad)
    rows = ideal()
    for bad_row in ({"000000": 8192}, dict(rows[0], **{"000000": False}), dict(rows[0], **{"000000": 1})):
        with pytest.raises(Reject):
            g.events([bad_row, *rows[1:]])
    with pytest.raises(Reject):
        g.events(rows[:-1])


def test_offline_only_and_frozen_text(tmp_path, monkeypatch):
    g.registration()
    for args in (["--submit"], ["--backend", "ibm_fez"], ["--backend", "fake_fez"], ["--verify", "x", "--out", "y"]):
        with pytest.raises(SystemExit) as err:
            run.main(args)
        assert err.value.code == 2
    path = tmp_path / "reg"
    path.write_bytes(g.REG_FILE.read_bytes() + b" ")
    monkeypatch.setattr(g, "REG_FILE", path)
    assert run.main(["--dry-run", str(tmp_path / "new")]) == 2
    assert not (tmp_path / "new").exists()


def test_local_replay_rejects_resealed_or_duplicate_data(tmp_path, monkeypatch):
    body = {"schema": "WE-AB-2/local/1", "registration": g.REG, "backend": "fake_fez", "score": "FAIL"}
    packet = {"body": body, "sha256": digest(encode(body))}
    monkeypatch.setattr(run, "rehearse", lambda name: deepcopy(packet))
    dest = tmp_path / "value.json"
    run.save(dest, packet)
    assert run.verify(dest) == packet
    with pytest.raises(FileExistsError):
        run.save(dest, packet)
    for field, value in (("backend", "ibm_fez"), ("registration", "0" * 64), ("score", "PASS")):
        changed = dict(body, **{field: value})
        dest.write_bytes(encode({"body": changed, "sha256": digest(encode(changed))}))
        with pytest.raises(Reject):
            run.verify(dest)
    dest.write_bytes(b'{"body":{},"body":{}}')
    with pytest.raises(Reject):
        run.verify(dest)


def test_compiled_edges_and_timing_guards():
    pytest.importorskip("qiskit")
    case = g.CASES[0]
    qc, weights, d, _ = g.build(case)
    target = {i: Fraction(w, d) for i, w in enumerate(weights)}
    from qiskit import transpile
    native = transpile(qc, basis_gates=["rz", "sx", "x", "cz"], optimization_level=0)
    run.audit(qc, native, case, tuple(range(6)), target)
    with pytest.raises(Reject):
        run.audit(qc, native, case, (1, 0, 2, 3, 4, 5), target)
    broken = native.copy()
    broken.data.pop(next(i for i, inst in enumerate(broken.data) if inst.operation.name == "cz"))
    with pytest.raises(Reject):
        run.audit(qc, broken, case, tuple(range(6)), target)
    with pytest.raises(Reject, match="batch size"):
        run.timing(None, [qc], tuple(range(6)))
