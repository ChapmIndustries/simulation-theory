"""Offline mutations for docs/THREAT_MODEL_QuantumRecords.md. Never write to runs/."""

import gzip
from copy import deepcopy
from pathlib import Path

import pytest

from simtheory.quantum import momentum_record as M
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as S

ROOT = Path(__file__).resolve().parents[1]


def load(stem):
    path = str(ROOT / "runs" / "quantum" / (stem + ".jsonl"))
    with gzip.open(R.calibration_path(path)) as blob:
        return R.load(path), blob.read()


def rechain(rows, *, manifest=False):
    if manifest:
        device = rows[0]["backend"]["name"]
        plan = S.manifest(S.PREREG, device, S.manifest_entries(rows))
        digest = R.blake(R.canonical(plan))
        for row in rows:
            row["backend"]["manifest_blake2b"] = digest
    parent = None
    for row in rows:
        row["parent"] = parent
        row["record_hash"] = parent = R.record_hash(row)


class Unreported(AssertionError):
    """Only an undetected change can count as an expected failure."""


def gap(reason):
    return pytest.mark.xfail(strict=True, raises=Unreported, reason=reason)


def test_replication():
    rows, cal = load("2026-12-13_ibm_kingston")
    assert R.verify_replication(rows, cal) == []
    assert R.run_verdict(rows)
    for row in rows:
        row["backend"]["job"] = R.REPLICATION["first_run"]["job"]
    rechain(rows)
    errors = R.verify_replication(rows, cal)
    assert len(errors) == len(rows) and all("first run's job" in e for e in errors)


def test_walk_flag():
    rows, cal = load("2026-12-13_walk_momentum_ibm")
    assert M.verify(rows, M.PREREG, calibration=cal) == []
    assert not M.run_verdict(rows)
    rows[0]["result"]["pass"] = True
    rechain(rows)
    assert M.run_verdict(rows)
    assert M.verify(rows, M.PREREG, calibration=cal) == [
        "record 0 (t=2): result does not follow from the counts"
    ]


@pytest.fixture(scope="module")
def momentum():
    rows, cal = load("2026-12-14_walk_momentum_v2_ibm")
    assert M.verify(rows, M.PREREG_V2, calibration=cal) == []
    assert M.run_verdict(rows)
    return rows, cal


def test_phase(momentum):
    rows, cal = deepcopy(momentum)
    for row in rows:
        row["phase_check"]["result"][0]["ideal_outcome"] += 1
    rechain(rows)
    errors = M.verify(rows, M.PREREG_V2, calibration=cal)
    assert len(errors) == len(rows) and all("phase check result does not follow from its counts" in e for e in errors)


def test_excluded(momentum):
    rows, cal = deepcopy(momentum)
    for row in rows:
        row["backend"]["name"] = "ibm_kingston"
    rechain(rows)
    errors = M.verify(rows, M.PREREG_V2, calibration=cal)
    assert len(errors) == len(rows) and all("ibm_kingston is excluded" in e for e in errors)


def test_reuse(momentum):
    rows, cal = deepcopy(momentum)
    for row in rows:
        row["backend"]["job"] = M.V1_HARDWARE["job"]
    rechain(rows)
    errors = M.verify(rows, M.PREREG_V2, calibration=cal)
    assert len(errors) == len(rows) and all("job belongs to another registration" in e for e in errors)


@gap("Momentum verification hashes the text but does not simulate it")
def test_walk_text(momentum):
    rows, cal = deepcopy(momentum)
    a, b = rows[0]["circuit"], rows[1]["circuit"]
    assert a["transpiled_qasm3"] != b["transpiled_qasm3"]
    for key in ("transpiled_qasm3", "transpiled_qasm3_blake2b"):
        a[key] = b[key]
    rechain(rows)
    if not M.verify(rows, M.PREREG_V2, calibration=cal):
        assert M.run_verdict(rows)
        raise Unreported("Momentum PASS with another tick's circuit")


@pytest.fixture
def run():
    rows, cal = load("2026-12-23_schwinger_v1_ibm")
    assert S.accept(rows, S.PREREG, cal) == ("FAIL", [])
    assert [r["ticks"] for r in rows if not r["result"]["pass"]] == [4]
    return rows, cal


def reject(run, message, *, link=True, manifest=False):
    rows, cal = run
    if link:
        rechain(rows, manifest=manifest)
    verdict, errors = S.accept(rows, S.PREREG, cal)
    assert verdict == "INVALID"
    assert errors and all(message in e for e in errors), errors


def require_detection(run, expected="FAIL"):
    rows, cal = run
    rechain(rows)
    verdict, errors = S.accept(rows, S.PREREG, cal)
    if verdict == "INVALID":
        assert errors
        return
    assert (verdict, errors) == (expected, [])
    raise Unreported(f"Expected INVALID, got a clean {verdict}")


def test_digest(run):
    rows, _ = run
    rows[0]["circuit"]["depth"] += 1
    reject(run, "record hash mismatch", link=False)


def test_parent(run):
    rows, _ = run
    last = rows[-1]
    last["parent"] = rows[-3]["record_hash"]
    last["record_hash"] = R.record_hash(last)
    reject(run, "parent link broken", link=False)


def test_splice(run):
    rows, _ = run
    rows[2]["backend"]["job"] = "different-job"
    reject(run, "backend, job or software differs within the run")


def test_flag(run):
    rows, _ = run
    rows[2]["result"].update({"pass_agreement": True, "pass": True})
    assert all(r["result"]["pass"] for r in rows)
    reject(run, "record 2 (t=4): result does not follow from the counts")


def test_width(run):
    rows, _ = run
    counts = rows[2]["raw_counts"]
    counts["101"] = counts.pop("0101")
    reject(run, "raw counts are not 4-bit strings with positive integer counts")


def test_shots(run):
    rows, _ = run
    rows[2]["raw_counts"]["1010"] -= 1
    rows[2]["shots"] -= 1
    reject(run, "shot count wrong")


def move_shots(rows):
    tick = rows[2]
    assert tick["ticks"] == 4
    tick["raw_counts"]["1010"] -= 50
    tick["raw_counts"]["0101"] += 50
    assert sum(tick["raw_counts"].values()) == S.PREREG["shots"]


def test_counts(run):
    rows, _ = run
    move_shots(rows)
    reject(run, "record 2 (t=4): result does not follow from the counts")


def test_registration(run):
    rows, _ = run
    for row in rows:
        row["prereg"]["margin"] = "1/10"
        row["prereg_hash"] = R.blake(R.canonical(row["prereg"]))
    reject(run, "not the expected registration or contract")


def test_missing_tick(run):
    rows, _ = run
    del rows[2]
    assert all(r["result"]["pass"] for r in rows)
    reject(run, "run holds ticks [2, 3, 5, 6, 7]", manifest=True)


def test_gates(run):
    rows, _ = run
    c = rows[0]["circuit"]
    c["logical_gates"].pop()
    c["logical_gates_blake2b"] = R.blake(R.canonical(c["logical_gates"]))
    reject(run, "logical circuit is not the registered circuit for this tick")


def test_text(run):
    rows, _ = run
    rows[0]["circuit"]["logical_qasm3"] = rows[1]["circuit"]["logical_qasm3"]
    reject(run, "logical circuit text missing or does not match its hash")


def test_mapping(run):
    rows, _ = run
    c = rows[0]["circuit"]
    q = c["physical_qubits"][0]
    text = c["transpiled_qasm3"].replace(f"measure ${q};", "measure $0;")
    assert text != c["transpiled_qasm3"]
    c.update(transpiled_qasm3=text, transpiled_qasm3_blake2b=R.blake(text.encode()))
    reject(run, "recorded physical qubits are not the ones", manifest=True)


def test_readout(run):
    rows, _ = run
    rows[0]["readout"]["all1"]["1111"] -= 1
    reject(run, "readout calibration is not for this circuit's physical qubits and shots")


def test_compile(run):
    rows, _ = run
    rows[0]["circuit"]["seed_transpiler"] += 1
    reject(run, "compiled with settings other than the registered ones")


def substitute(rows):
    c, ro = rows[0]["circuit"], rows[0]["readout"]
    c["transpiled_qasm3"] = ro["all0_qasm3"]
    c["transpiled_qasm3_blake2b"] = ro["all0_qasm3_blake2b"]


def test_manifest(run):
    rows, _ = run
    substitute(rows)
    reject(run, "the records do not match the manifest written before submission")


def test_audit(run, monkeypatch, capsys):
    pytest.importorskip("qiskit")
    pytest.importorskip("qiskit_qasm3_import")
    monkeypatch.syspath_prepend(str(ROOT))
    from experiments import schwinger_run as runner

    rows, cal = run
    assert runner.hardware_audit(rows, S.PREREG) == []
    substitute(rows)
    rechain(rows, manifest=True)
    assert S.accept(rows, S.PREREG, cal) == ("FAIL", [])
    assert runner.finish(rows, S.PREREG, cal, "offline") == "INVALID"
    assert "tick 2: transpiled circuit differs from what the record says" in capsys.readouterr().out


def test_calibration(run):
    rows, _ = run
    _, other = load("2026-12-12_ibm_fez")
    for row in rows:
        row["backend"]["calibration_blake2b"] = R.blake(other)
    reject(run, "calibration file does not match the hash in the records")
    reject((rows, None), "a hardware run verifies only together with its calibration file")


def tie_queues(rows):
    for row in rows:
        b = row["backend"]
        assert b["eligible"] == [["ibm_fez", 11], ["ibm_kingston", 0]]
        b["eligible"][0][1] = 0


def test_queue(run):
    tie_queues(run[0])
    reject(run, "the device is not the one the registered selection rule picks")


def test_retry(run):
    rows, _ = run
    for row in rows:
        row["backend"]["attempts"].insert(0, {"job": "earlier", "state": "DONE"})
    reject(run, "an earlier attempt did not end in a state that allows a new submission")


def test_version(run):
    rows, _ = run
    for row in rows:
        row["software"]["qiskit_ibm_runtime"] = "0.52.0"
    reject(run, "hardware run with software versions other than the registered ones")


def test_dirty(run):
    rows, _ = run
    for row in rows:
        row["software"]["repo_commit"] += "+dirty"
    reject(run, "hardware run from a modified or unknown source tree")


def test_time_format(run):
    rows, _ = run
    for row in rows:
        row["backend"]["retrieved_utc"] = "yesterday"
    reject(run, "retrieval time missing")


def rescore(rows):
    move_shots(rows)
    tick = rows[2]
    tick["result"] = S.evaluate(S.basis_counts(tick["raw_counts"]), 4, S.PREREG)
    assert all(r["result"]["pass"] for r in rows)


@gap("No independent copy of counts received before scoring")
def test_pre_ingest(run):
    rows, _ = run
    rescore(rows)
    require_detection(run, "PASS")


@gap("No provider lookup authenticates the recorded job")
def test_invented_job(run):
    rows, _ = run
    for row in rows:
        b = row["backend"]
        b["job"] = b["attempts"][-1]["job"] = "0" * 20
    require_detection(run)


@gap("The supplied log cannot reveal an omitted completed job")
def test_selective(run):
    rows, _ = run
    rescore(rows)
    for row in rows:
        b = row["backend"]
        b["job"] = "1" * 20
        b["attempts"].append({"job": b["job"], "state": "DONE"})
    reject(run, "an earlier attempt did not end in a state that allows a new submission")
    for row in rows:
        del row["backend"]["attempts"][0]
    require_detection(run, "PASS")


@gap("The calibration digest and the snapshot can be replaced together")
def test_rebound_calibration(run):
    rows, cal = run
    _, other = load("2026-12-12_ibm_fez")
    assert cal != other
    for row in rows:
        row["backend"]["calibration_blake2b"] = R.blake(other)
    require_detection((rows, other))


@gap("No independent list of eligible devices and queue lengths")
def test_hidden_device(run):
    rows, _ = run
    tie_queues(rows)
    reject(run, "the device is not the one the registered selection rule picks")
    for row in rows:
        removed = row["backend"]["eligible"].pop(0)
        assert removed == ["ibm_fez", 0]
    require_detection(run)


@gap("A plausible commit string does not attest to the running code")
def test_source(run):
    rows, _ = run
    for row in rows:
        row["software"]["repo_commit"] = "a" * 40
    require_detection(run)


@gap("Retrieval time has a format check but no trusted clock")
def test_backdate(run):
    rows, _ = run
    for row in rows:
        row["backend"]["retrieved_utc"] = "2000-01-01T00:00:00Z"
    require_detection(run)
