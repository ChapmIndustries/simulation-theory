"""WE-AB-1. Integer predictions, phase-sensitive circuit tests and local evidence attacks."""

from __future__ import annotations

import gzip
import math
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest

from experiments import walk_aharonov_bohm as tc
from experiments import walk_gauge_hardware as cli
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import EMPTY, GaugeWalk, Links
from simtheory.quantum import gauge_walk_hw as g
from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R

P = g.PREREG
N = P["shots"]
RUNS = Path(__file__).resolve().parents[1] / "runs" / "quantum"
JSONL = str(RUNS / "2026-12-25_walk_gauge_fake_fez.jsonl")
GZ = str(RUNS / "2026-12-12_fake_fez.calibration.json.gz")


def test_draft_and_design():
    assert P["status"] == "DRAFT" and P["id"] == "WE-AB-1"
    assert R.blake(R.canonical(P)) == g.DRAFT_HASH == "e2f30aa255762b823dd59c0ccf2a3534cc45f5f862d48e34a4769e30a98e175e"
    assert P["ticks"] == [1, 2, 3] and P["walk_tick"] == 9
    assert [g.target(i) for i in P["ticks"]] == [(4, 0, 4), (0, 4, 4), (4, 4, 8)]
    assert N == 8192 and P["bootstrap"] == 1000
    assert 6 * math.exp(-2 * N * float(Fraction(P["radius"]))**2) < 0.00855
    assert R.PREREG["id"] == "hwalk-steps-grow-L-v2"
    with pytest.raises(ValueError):
        g.target(True)
    with pytest.raises(ValueError):
        g.walk(4, False)


@pytest.mark.parametrize("f", range(4))
@pytest.mark.parametrize("single", [False, True])
def test_all_phases_against_original_schedule(f, single):
    links = Links.from_em(tc.snapshot(f))
    assert g.loop(links) == g.loop(links.gauge(tc.CHI)) == f
    coin = ((1, 0), (1, 0), ZERO, ZERO) if single else tc.INPUTS["X"]
    ref = GaugeWalk.start(links, {tc.START: coin})
    for i, layer in enumerate(tc.SCHEDULE, 1):
        ref = ref.step(layer)
        if i == 1:
            assert len(ref.cells) == (1 if single else 2)
    assert g.walk(f, single) == ref
    if not single:
        assert (ref.site_weight(tc.PLUS), ref.site_weight(tc.MINUS), ref.denominator) == tc.predictions()["X", f]
    else:
        assert ref.probability(tc.PLUS) == ref.probability(tc.MINUS) == Fraction(1, 2)


@pytest.mark.parametrize("f", range(4))
def test_full_amplitudes_and_phase_sign(f):
    pytest.importorskip("qiskit")
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    for single in (False, True):
        w = g.walk(f, single)
        a, b = w.cells.get(tc.PLUS, EMPTY)[0], w.cells.get(tc.MINUS, EMPTY)[1]
        target = Statevector([complex(*x) / math.sqrt(w.denominator) for x in (a, b)])
        circuit = g.fringe(w.links, single).remove_final_measurements(inplace=False)
        assert circuit.num_qubits == 1
        assert Statevector.from_instruction(circuit).equiv(target)
    # Zero and pi alone cannot expose a reversed phase convention. Probe Y at odd f too.
    qc = QuantumCircuit(1)
    qc.rx(math.pi / 2, 0)
    qc.compose(g.fringe(w.links, False).remove_final_measurements(inplace=False), inplace=True)
    plus, minus, d = tc.predictions()["Y", f]
    assert Statevector.from_instruction(qc).probabilities() == pytest.approx([plus / d, minus / d], abs=1e-12)


def test_independent_binary_bootstrap_replay():
    """Vectorized audit of the 24,576,000 draws, without calling the record engine."""
    np = pytest.importorskip("numpy")
    rows, _ = cli.load(JSONL, GZ)
    for case_id, (row, ideal_zeros) in enumerate(zip(rows, (8192, 0, 4096), strict=True), 1):
        errors: list[int] = []
        for first in range(0, 1000, 20):
            # The draw is a zero iff the top 13 bits are below the observed zero count.
            i = np.arange(1 + first * N, 1 + (first + 20) * N, dtype=np.uint64)
            z = i * np.uint64(0x9E3779B97F4A7C15) + np.uint64(20261225 + case_id)
            z = (z ^ (z >> 30)) * np.uint64(0xBF58476D1CE4E5B9)
            z = (z ^ (z >> 27)) * np.uint64(0x94D049BB133111EB)
            draws = ((z ^ (z >> 31)) >> 51).reshape(20, N)
            zeros = (draws < row["raw_counts"]["0"]).sum(axis=1)
            errors.extend(abs(int(k) - ideal_zeros) for k in zeros)
        assert Fraction(sorted(errors)[994], N) == Fraction(row["result"]["upper"])


def test_threshold_strict_and_raw_error_floor(monkeypatch):
    for u, expected in [(Fraction(2, 25), False), (Fraction(2, 25) - Fraction(1, 10**30), True)]:
        monkeypatch.setattr(g, "_upper", lambda *args, u=u: u)
        assert g.score({"0": N}, 1, P)["pass"] is expected
    monkeypatch.setattr(g, "_upper", lambda *args: Fraction(0))
    assert g.score({"0": N}, 1, P)["guarded"] == "1/50"
    assert not g.score({"0": N // 2, "1": N // 2}, 1, P)["pass"]
    assert not g.score({"0": N}, 3, P)["pass"]


@pytest.mark.parametrize("bad", [
    {"00": N}, {"0": N - 1}, {"0": N, "1": 0}, {"1": N - 1, "0": True},
    {"0": N + 1, "1": -1}, {"0": float(N)}, {"2": N}, {}, None,
])
def test_counts_rejected_before_resampling(bad):
    with pytest.raises(ValueError):
        g.score(bad, 1, P)


def forbidden(*args, **kwargs):
    pytest.fail("unexpected backend, sample or overwrite")


def test_no_backend_or_output_on_invalid_cli(tmp_path, monkeypatch):
    monkeypatch.setattr(hw, "get_backend", forbidden)
    out = str(tmp_path / "unused.jsonl")
    for args in (["--backend", "ibm"], ["--backend", "ibm_fez"], ["--backend", "fake_torino"],
                 ["--backend", "fake_fez", "--quick"], ["--backend", "fake_fez", "--calibration", GZ],
                 ["--check", JSONL], ["--backend", "fake_fez", "--check", JSONL]):
        with pytest.raises(SystemExit):
            cli.main([*args, "--out", out])
    assert not list(tmp_path.iterdir())
    Path(R.calibration_path(out)).write_bytes(b"prior")
    with pytest.raises(SystemExit, match="exists"):
        cli.main(["--backend", "fake_fez", "--out", out])
    assert not Path(out).exists() and Path(R.calibration_path(out)).read_bytes() == b"prior"


def test_wrong_backend_kind_and_status_stop_before_sampling(monkeypatch):
    monkeypatch.setattr(hw, "sample", forbidden)
    monkeypatch.setattr(hw, "get_backend", lambda name: (SimpleNamespace(name=name), "hardware"))
    with pytest.raises(ValueError, match="local Fez"):
        g.rehearse()
    monkeypatch.setattr(hw, "get_backend", forbidden)
    monkeypatch.setitem(P, "status", "FROZEN")
    with pytest.raises(ValueError, match="draft hash"):
        g.rehearse()


def rechain(rows):
    parent = None
    for row in rows:
        row["parent"] = parent
        row["record_hash"] = parent = R.record_hash(row)


def invalid(rows, cal):
    verdict, errors = g.accept(rows, cal)
    assert verdict == "INVALID" and errors


def test_structural_mutants(monkeypatch):
    monkeypatch.setattr(hw, "get_backend", forbidden)
    rows, cal = cli.load(JSONL, GZ)
    invalid([], cal)
    invalid(rows[:2], cal)
    invalid(rows + rows[:1], cal)
    invalid(rows, None)
    invalid(rows, cal + b" ")
    for key, value in (("kind", "hardware"), ("name", "ibm_fez"), ("job", "other")):
        copy = deepcopy(rows)
        for row in copy:
            row["backend"][key] = value
        rechain(copy)
        invalid(copy, cal)
    for key, data in (("ticks", True), ("ticks", 2), ("raw_counts", {"0": N - 1, "1": True})):
        copy = deepcopy(rows)
        copy[0][key] = data
        rechain(copy)
        invalid(copy, cal)
    copy = deepcopy(rows)
    for row in copy:
        row["prereg"]["margin"] = "1/2"
        row["prereg_hash"] = R.blake(R.canonical(row["prereg"]))
    rechain(copy)
    invalid(copy, cal)


def test_duplicate_json_key_missing_sidecar_and_swapped_readback(tmp_path, monkeypatch):
    rows, cal = cli.load(JSONL, GZ)
    path = tmp_path / "bad.jsonl"
    path.write_text(Path(JSONL).read_text().replace('{"backend":', '{"shots": 1, "backend":', 1))
    assert cli.main(["--check", str(path), "--calibration", GZ]) == 2
    path.write_bytes(Path(JSONL).read_bytes())
    assert cli.main(["--check", str(path)]) == 2
    monkeypatch.setattr(g, "rehearse", lambda: (rows, cal))
    monkeypatch.setattr(cli, "load", lambda path: (rows[::-1], cal))
    monkeypatch.setattr(cli, "report", forbidden)
    assert cli.main(["--backend", "fake_fez", "--out", str(tmp_path / "swap.jsonl")]) == 2


@pytest.fixture(scope="module")
def snapshot():
    for package in P["software"]:
        pytest.importorskip(package)
    rows, cal = cli.load(JSONL, GZ)
    assert g.accept(rows, cal) == ("PASS", [])
    return rows, cal


def test_audit_without_resampling(snapshot, monkeypatch):
    rows, _ = snapshot
    monkeypatch.setattr(hw, "sample", forbidden)
    assert cli.main(["--check", JSONL, "--calibration", GZ]) == 0
    assert [r["result"]["upper"] for r in rows] == ["33/2048", "71/4096", "73/4096"]
    assert [r["result"]["tv"] for r in rows] == ["105/8192", "57/4096", "41/8192"]
    assert [r["result"]["guarded"] for r in rows] == ["1849/51200", "3823/102400", "3873/102400"]
    assert [r["circuit"]["depth"] for r in rows] == [8, 9, 11]
    assert all(r["circuit"]["two_qubit_gates"] == 0 for r in rows)
    assert all(r["backend"]["manifest_blake2b"] == g.FEZ_MANIFEST for r in rows)
    assert rows[-1]["record_hash"] == "ba8f321091299d2dcb6781ad4b602d686ba62164fcc0b3b68936fd5bf0efd749"


@pytest.mark.parametrize("attack", ["parent", "hash", "qasm", "readout", "wire", "manifest", "result", "flag", "counts"])
def test_invalid_rewritten_evidence(snapshot, attack):
    rows, cal = deepcopy(snapshot)
    row = rows[1]
    if attack == "parent":
        row["parent"] = None
        row["record_hash"] = R.record_hash(row)
        rows[2]["parent"] = row["record_hash"]
        rows[2]["record_hash"] = R.record_hash(rows[2])
    elif attack == "hash":
        row["record_hash"] = "0" * 64
    else:
        if attack == "qasm":
            for k in ("transpiled_qasm3", "transpiled_qasm3_blake2b"):
                row["circuit"][k] = rows[0]["circuit"][k]
        elif attack == "readout":
            row["readout"]["all1"] = {"1": N}
        elif attack == "wire":
            row["circuit"]["physical_qubits"] = row["readout"]["physical_qubits"] = [1]
        elif attack == "manifest":
            for r in rows:
                r["backend"]["manifest_blake2b"] = "0" * 64
        elif attack == "result":
            row["result"]["guarded"] = "0/1"
        elif attack == "flag":
            row["result"]["pass"] = 1  # equal to True in Python but different JSON
        else:
            row["raw_counts"] = {"0": N}
        rechain(rows)
    invalid(rows, cal)


@pytest.mark.parametrize("case, wrong", [(1, "1"), (2, "0"), (3, "0")])
def test_valid_science_failure_and_forged_pass(snapshot, case, wrong):
    rows, cal = deepcopy(snapshot)
    row = rows[case - 1]
    row["raw_counts"] = {wrong: N}
    row["result"] = g.score(row["raw_counts"], case, P)
    assert row["result"]["pass"] is False
    rechain(rows)
    assert g.accept(rows, cal) == ("FAIL", [])
    assert cli.report(rows, cal) == 1
    row["result"]["pass"] = True
    rechain(rows)
    invalid(rows, cal)


def test_real_native_gate_deletions(snapshot):
    device, _, _ = g._snapshot()
    circuits, *_ = g._prepare(device)
    for i, op in ((0, 1), (1, 4), (2, 3)):
        broken = circuits[i].copy()
        del broken.data[op]  # splitter SX, pi Rz, control preparation barrier
        with pytest.raises(ValueError, match="sequence"):
            g._audit_native(broken, P["cases"][i]["name"])
    replacement = circuits[3]
    assert g.distance(replacement, {0: 1}) <= 1e-9
    with pytest.raises(ValueError, match="sequence"):
        g._audit_native(replacement, "X_0")


def test_complete_local_cli_and_exclusive_write(snapshot, tmp_path, monkeypatch):
    out = str(tmp_path / "local.jsonl")
    seen = []
    sample = hw.sample

    def only_local(dev, kind, circuits, shots):
        assert (dev.name, kind, len(circuits), shots) == ("fake_fez", "fake-snapshot", 5, 8192)
        seen.append(kind)
        return sample(dev, kind, circuits, shots)

    monkeypatch.setattr(hw, "sample", only_local)
    assert cli.main(["--backend", "fake_fez", "--out", out]) == 0
    assert seen == ["fake-snapshot"]
    with gzip.open(R.calibration_path(out), "rb") as stream:
        assert stream.read() == snapshot[1]
    with pytest.raises(SystemExit, match="exists"):
        cli.main(["--backend", "fake_fez", "--out", out])
    assert len(seen) == 1
