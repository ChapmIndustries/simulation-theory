"""Quantum blocks: records re-verify from their counts alone, with no qiskit and no numpy."""

import copy
import gzip
from fractions import Fraction
from pathlib import Path

import pytest

from simtheory.quantum import record as R

RUNS = Path(__file__).resolve().parents[1] / "runs" / "quantum"


def test_splitmix64_reference_vector():
    # Standard SplitMix64 from state 0: first output 0xe220a8397b1dcdaf, second 0x6e789e6aa1b965f4.
    assert R.splitmix64(0, 0) == 0xE220A8397B1DCDAF
    assert R.splitmix64(0, 1) == 0x6E789E6AA1B965F4


def test_exact_targets():
    q, c = R.quantum_target(3, "L"), R.classical_target(3)
    assert sum(q.values()) == 1 and sum(c.values()) == 1
    assert c == {0: Fraction(1, 8), 1: Fraction(3, 8), 2: Fraction(3, 8), 3: Fraction(1, 8)}
    assert R.tv_exact(q, c) == Fraction(1, 4)
    assert R.tv_exact(R.quantum_target(3, "sym"), c) == 0   # why the symmetric start needs t >= 4
    assert R.tv_exact(R.quantum_target(7, "L"), R.classical_target(7)) == Fraction(15, 32)


def test_y_counts_drops_coin_bit():
    assert R.y_counts({"0 11": 5, "011": 2, "1010": 3}) == {1: 7, 5: 3}


def test_ideal_counts_pass_classical_counts_fail():
    pre = dict(R.PREREG, bootstrap=50, shots=512)
    for target, want in ((R.quantum_target(5, "L"), True), (R.classical_target(5), False)):
        counts = {y: int(p * 512) for y, p in target.items()}
        counts[2] += 512 - sum(counts.values())
        assert R.evaluate(counts, 5, "L", pre)["pass"] is want


def test_bootstrap_is_deterministic():
    pre = dict(R.PREREG, bootstrap=30)
    counts = {0: 40, 1: 200, 2: 60, 3: 100}
    assert R.evaluate(counts, 3, "L", pre) == R.evaluate(dict(counts), 3, "L", pre)


@pytest.fixture(scope="module")
def fez():
    return R.load(str(RUNS / "2026-12-12_fake_fez.jsonl"))


def calib(name):
    with gzip.open(RUNS / f"2026-12-12_{name}.calibration.json.gz") as f:
        return f.read()


def test_committed_dry_run_verifies_in_full(fez):
    assert R.verify(fez, calibration=calib("fake_fez")) == []
    assert R.run_verdict(fez)
    assert fez[0]["backend"]["kind"] == "fake-snapshot"   # a dry run, never to be read as hardware


def test_second_backend_verifies_in_full():
    tor = R.load(str(RUNS / "2026-12-12_fake_torino.jsonl"))
    assert R.verify(tor, calibration=calib("fake_torino")) == []
    assert R.run_verdict(tor)


def test_wrong_calibration_file_is_caught(fez):
    assert any("calibration file" in p for p in R.verify(fez, recompute=False, calibration=calib("fake_torino")))


def test_each_record_has_its_own_readout_and_circuit_text(fez):
    layouts = {len(r["circuit"]["physical_qubits"]) for r in fez}
    assert layouts == {3, 4}                     # t = 3 uses 3 qubits, t >= 4 four
    for r in fez:
        assert r["readout"]["physical_qubits"] == r["circuit"]["physical_qubits"]
        assert "OPENQASM 3" in r["circuit"]["transpiled_qasm3"]
        assert r["software"]["qiskit"]


@pytest.mark.parametrize("field,value", [("start", "sym"), ("encoding", "steps"), ("contract", "X")])
def test_record_level_parameters_must_match_prereg(fez, field, value):
    bad = copy.deepcopy(fez)
    bad[0][field] = value
    bad[0]["record_hash"] = R.record_hash(bad[0])
    assert any("differs from the pre-registration" in p for p in R.verify(bad, recompute=False))


def test_mixed_backends_and_bad_schemas_are_caught(fez):
    bad = copy.deepcopy(fez)
    bad[1]["backend"] = dict(bad[1]["backend"], job="other-job")
    bad[2]["raw_counts"] = {"12x": 8192}
    bad[3]["circuit"] = dict(bad[3]["circuit"], transpiled_qasm3="OPENQASM 3.0; // edited")
    bad[4]["readout"] = fez[0]["readout"]
    probs = " ".join(R.verify(bad, recompute=False))
    for want in ("differs within the run", "bit strings", "transpiled circuit text", "readout calibration"):
        assert want in probs


def test_logical_circuits_are_the_contract_circuits(fez):
    qasm3 = pytest.importorskip("qiskit.qasm3")
    from simtheory.quantum import walk_circuit as wc
    for r in fez:
        qc = wc.walk_circuit_steps(r["ticks"], start="L", measure=True, grow=True)
        assert qasm3.dumps(qc) == r["circuit"]["logical_qasm3"]


def test_tampered_counts_are_caught(fez):
    bad = copy.deepcopy(fez)
    r = bad[2]
    k = max(r["raw_counts"], key=r["raw_counts"].get)
    r["raw_counts"][k] -= 400
    other = min(r["raw_counts"], key=r["raw_counts"].get)
    r["raw_counts"][other] += 400
    assert "record hash mismatch" in " ".join(R.verify(bad, recompute=False))
    r["record_hash"] = R.record_hash(r)          # forger re-hashes the record ...
    assert "parent link broken" in " ".join(R.verify(bad, recompute=False))   # ... the chain breaks
    want = R.evaluate(R.y_counts(r["raw_counts"]), r["ticks"], r["start"], r["prereg"])
    assert want != r["result"]                   # ... and the stored verdict no longer follows


def test_changed_preregistration_is_caught(fez):
    bad = copy.deepcopy(fez)
    for r in bad:
        r["prereg"] = dict(r["prereg"], ratio="9/10")
        r["prereg_hash"] = R.blake(R.canonical(r["prereg"]))
    assert any("frozen pre-registration" in p for p in R.verify(bad, recompute=False))


def test_run_verdict_rule():
    def recs(passes):
        return [{"ticks": t, "prereg": R.PREREG, "result": {"pass": p}} for t, p in zip(R.PREREG["ticks"], passes)]
    assert R.run_verdict(recs([True, True, True, True, False]))
    assert not R.run_verdict(recs([False, True, True, True, True]))
    assert not R.run_verdict(recs([True, True, True, False, False]))
    assert not R.run_verdict([])


@pytest.mark.parametrize("out, want", [
    ("runs/q/2026-12-12_fez.jsonl", "runs/q/2026-12-12_fez.calibration.json.gz"),
    ("/tmp/records", "/tmp/records.calibration.json.gz"),           # no suffix: must not be the records file
    ("/tmp/run.jsonl.d/records.txt", "/tmp/run.jsonl.d/records.txt.calibration.json.gz"),  # ".jsonl" in a directory
    ("a.jsonl.jsonl", "a.jsonl.calibration.json.gz"),
])
def test_calibration_path_never_equals_the_records_path(out, want):
    assert R.calibration_path(out) == want != out


# -- replication 1 (registered before any hardware time on a second device) --------------------
def test_replication_leaves_the_frozen_preregistration_untouched():
    assert R.prereg_hash().startswith(R.REPLICATION["of_prereg_hash"])
    assert R.REPLICATION["of_prereg"] == R.PREREG["id"]
    first = R.load(str(RUNS / "2026-12-12_ibm_fez.jsonl"))
    assert first[-1]["record_hash"] == R.REPLICATION["first_run"]["final_record_hash"]
    assert first[0]["backend"]["job"] == R.REPLICATION["first_run"]["job"]
    assert first[0]["backend"]["name"] in R.REPLICATION["exclude_devices"]


def test_first_run_cannot_pass_as_its_own_replication():
    first = R.load(str(RUNS / "2026-12-12_ibm_fez.jsonl"))
    assert R.verify(first) == []
    probs = " ".join(R.verify_replication(first))
    for want in ("excluded by the replication rule", "first run's job", "do not carry the registered replication"):
        assert want in probs


def test_snapshot_cannot_pass_as_a_replication(fez):
    assert any("must be a hardware run" in p for p in R.verify_replication(fez))


def _relabel(records, **backend):
    out, parent = [], None
    for r in copy.deepcopy(records):
        r["backend"] = dict(r["backend"], **backend)
        r["parent"] = parent
        r["record_hash"] = parent = R.record_hash(r)
        out.append(r)
    return out


def test_replication_check_accepts_only_the_registered_shape(fez):
    tag = {"id": R.REPLICATION["id"], "hash": R.replication_hash()}
    good = _relabel(fez, kind="hardware", name="ibm_other", job="job-2", replication=tag)
    assert R.verify_replication(good) == []
    assert R.verify_replication(_relabel(good, name="ibm_fez"))
    assert R.verify_replication(_relabel(good, replication=dict(tag, hash="0" * 64)))
    assert R.verify_replication(_relabel(good, job=R.REPLICATION["first_run"]["job"]))
    for field in ("name", "job"):                # an unnamed device or job proves nothing (Codex review of PR #42)
        for blank in (None, ""):
            assert any("missing" in p for p in R.verify_replication(_relabel(good, **{field: blank})))


def test_device_rule_skips_excluded_devices(capsys):
    import importlib.util
    import types
    pytest.importorskip("qiskit")
    path = Path(__file__).resolve().parents[1] / "experiments" / "walk_hardware_run.py"
    spec = importlib.util.spec_from_file_location("walk_hardware_run", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    def dev(name, pending, family="Heron", revision="2"):
        return types.SimpleNamespace(name=name, processor_type={"family": family, "revision": revision},
                                     status=lambda: types.SimpleNamespace(pending_jobs=pending))
    devs = [dev("ibm_fez", 0), dev("ibm_kingston", 7), dev("ibm_marrakesh", 3), dev("ibm_old", 0, "Eagle", "3")]
    assert mod.pick_device(devs).name == "ibm_fez"
    assert mod.pick_device(devs, ("ibm_fez",)).name == "ibm_marrakesh"
    with pytest.raises(SystemExit):
        mod.pick_device(devs[:1], ("ibm_fez",))


def test_committed_replication_run_verifies_in_full():
    k = R.load(str(RUNS / "2026-12-13_ibm_kingston.jsonl"))
    with gzip.open(RUNS / "2026-12-13_ibm_kingston.calibration.json.gz") as f:
        assert R.verify_replication(k, calibration=f.read()) == []
    assert R.run_verdict(k) and all(r["result"]["pass"] for r in k)
    assert k[0]["backend"]["name"] == "ibm_kingston" and k[0]["backend"]["kind"] == "hardware"
    assert k[0]["software"]["repo_commit"].startswith("56141c9")   # run at the registration commit, clean tree
