"""The Schwinger runner: the hardware audit fails closed and the retry rule never resubmits on a doubt.

Needs qiskit (skipped otherwise; CI runs it in the quantum job). No network, no account: jobs are fakes.
"""

import copy
import importlib.util
import sys
from pathlib import Path

import pytest

pytest.importorskip("qiskit")
pytest.importorskip("qiskit_aer")
pytest.importorskip("qiskit_ibm_runtime")

from simtheory.quantum import record as R  # noqa: E402
from simtheory.quantum import schwinger_v1 as V  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("schwinger_run", ROOT / "experiments" / "schwinger_run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

TORINO = ROOT / "runs" / "quantum" / "2026-12-13_schwinger_v1_fake_torino.jsonl"


def reseal(records, prereg):
    man = R.blake(R.canonical(V.manifest(prereg, records[0]["backend"]["name"], V.manifest_entries(records))))
    parent = None
    for r in records:
        r["backend"]["manifest_blake2b"] = man
        r["parent"] = parent
        r["record_hash"] = R.record_hash(r)
        parent = r["record_hash"]
    return records


def test_committed_records_pass_the_hardware_audit():
    records = R.load(str(TORINO))
    assert run.hardware_audit(records, records[0]["prereg"]) == []
    assert run.check(str(TORINO)) == "PASS"


def test_substituted_circuit_with_every_hash_recomputed_fails_the_hardware_audit():
    """ChatGPT P1-SCHW-R2-01: the registered gate list is kept, the transpiled text is another tick's."""
    records = R.load(str(TORINO))
    prereg = records[0]["prereg"]
    forged = copy.deepcopy(records)
    for key in ("transpiled_qasm3", "transpiled_qasm3_blake2b", "physical_qubits"):
        forged[0]["circuit"][key] = records[1]["circuit"][key]
    forged[0]["readout"] = copy.deepcopy(records[1]["readout"])
    reseal(forged, prereg)
    assert V.verify(forged, prereg) == []                 # the pure-Python checker cannot see it, and says so
    problems = run.hardware_audit(forged, prereg)
    assert len(problems) == 1 and "tick 2: transpiled circuit differs" in problems[0]
    assert run.finish(forged, prereg, None, "test") == "INVALID"


def test_unparseable_or_wrong_stored_text_fails_closed():
    records = R.load(str(TORINO))
    prereg = records[0]["prereg"]
    for field, block in (("logical_qasm3", "circuit"), ("all1_qasm3", "readout")):
        bad = copy.deepcopy(records)
        bad[2][block][field] = "OPENQASM 3.0;\nthis is not a circuit;\n"
        assert any("could not be audited" in p for p in run.hardware_audit(bad, prereg))
    bad = copy.deepcopy(records)
    bad[3]["readout"]["all1_qasm3"] = bad[3]["readout"]["all0_qasm3"]     # an all-1 circuit that prepares all 0
    assert any("all-1 readout circuit differs" in p for p in run.hardware_audit(bad, prereg))
    del bad[0]["readout"]["all0_qasm3"]
    assert any("record incomplete" in p for p in run.hardware_audit(bad, prereg))


# -- the retry rule ----------------------------------------------------------------------------------
class Pub:
    def join_data(self):
        return self

    def get_counts(self):
        return {"0101": 1}


class Job:
    def __init__(self, jid, script, n=18):
        self.jid, self.script, self.n = jid, list(script), n

    def job_id(self):
        return self.jid

    def status(self):
        step = self.script.pop(0) if len(self.script) > 1 else self.script[0]
        if step == "NET":
            raise ConnectionError("network down")
        return step

    def result(self):
        return [Pub()] * self.n


class Provider:
    def __init__(self, scripts, sizes=None):
        self.jobs = {f"job{i}": Job(f"job{i}", sc, (sizes or {}).get(i, 18)) for i, sc in enumerate(scripts)}
        self.submitted = 0

    lose_response = False                             # the provider takes the job but the reply never arrives

    def prepare(self):
        def send():
            self.submitted += 1
            if self.lose_response:
                raise ConnectionError("response lost")
            return self.jobs[f"job{self.submitted - 1}"]
        return send

    def fetch(self, jid):
        return self.jobs[jid]


def drive(provider, state=None):
    state = {"attempts": [], "raw": None} if state is None else state
    saves = []
    counts = run.drive(state, lambda st: saves.append(copy.deepcopy(st)), provider.prepare, provider.fetch, 18,
                       sleep=lambda s: None, log=lambda m: None)
    return counts, state, saves


def test_network_errors_and_waiting_never_cause_a_second_submission():
    provider = Provider([["QUEUED", "NET", "RUNNING", "NET", "NET", "RUNNING", "DONE"]])
    counts, state, saves = drive(provider)
    assert provider.submitted == 1 and len(counts) == 18
    assert state["attempts"] == [{"job": "job0", "state": "DONE"}]
    assert saves[0]["attempts"] == [{"job": "", "state": "SUBMITTING"}]          # intent on disk before the call
    assert saves[1]["attempts"] == [{"job": "job0", "state": "SUBMITTED"}]       # id on disk before waiting
    assert saves[-1]["raw"] == counts                                             # raw counts on disk at return


def test_a_job_that_cannot_be_resolved_stops_without_submitting():
    provider = Provider([["NET"]])
    state = {"attempts": [], "raw": None}
    with pytest.raises(SystemExit, match="could not be resolved"):
        drive(provider, state)
    assert provider.submitted == 1 and state["attempts"] == [{"job": "job0", "state": "SUBMITTED"}]
    provider.jobs["job0"].script = ["RUNNING", "DONE"]                            # later: the same command resumes it
    counts, state, _ = drive(provider, state)
    assert provider.submitted == 1 and state["attempts"] == [{"job": "job0", "state": "DONE"}]


def test_provider_error_cancel_and_partial_result_allow_a_resubmission_up_to_three():
    provider = Provider([["RUNNING", "ERROR"], ["DONE"], ["QUEUED", "DONE"]], sizes={1: 7})
    counts, state, _ = drive(provider)
    assert provider.submitted == 3 and len(counts) == 18
    assert [a["state"] for a in state["attempts"]] == ["ERROR", "DONE_PARTIAL", "DONE"]
    assert len(state["partial"]["job1"]) == 7                                     # the partial result is kept
    provider = Provider([["CANCELLED"], ["ERROR"], ["ERROR"], ["DONE"]])
    with pytest.raises(SystemExit, match="3 submissions without a full result"):
        drive(provider)
    assert provider.submitted == 3


def test_a_submission_whose_outcome_is_unknown_blocks_every_later_submission():
    """ChatGPT P1-SCHW-R3-01: the provider accepts the job, the reply is lost before the id is known."""
    provider = Provider([["DONE"], ["DONE"]])
    provider.lose_response = True
    state = {"attempts": [], "raw": None}
    saves = []
    with pytest.raises(ConnectionError):
        run.drive(state, lambda st: saves.append(copy.deepcopy(st)), provider.prepare, provider.fetch, 18,
                  sleep=lambda s: None, log=lambda m: None)
    assert provider.submitted == 1 and saves[-1]["attempts"] == [{"job": "", "state": "SUBMITTING"}]
    provider.lose_response = False
    for _ in range(3):                                    # restarting never submits again
        with pytest.raises(SystemExit, match="outcome is unknown"):
            drive(provider, copy.deepcopy(saves[-1]))
    assert provider.submitted == 1
    found = copy.deepcopy(saves[-1])                      # a person found the job in the provider's list
    found["attempts"][0].update(job="job0", state="SUBMITTED")
    counts, found, _ = drive(provider, found)
    assert provider.submitted == 1 and found["attempts"] == [{"job": "job0", "state": "DONE"}] and len(counts) == 18


def test_a_refusal_before_the_provider_is_called_leaves_no_open_intent():
    provider = Provider([["DONE"]])
    state = {"attempts": [], "raw": None}

    def refuse():
        sys.exit("manifest cannot be reproduced")
    with pytest.raises(SystemExit, match="manifest"):
        run.drive(state, lambda st: None, refuse, provider.fetch, 18, sleep=lambda s: None, log=lambda m: None)
    assert state["attempts"] == [] and provider.submitted == 0


def test_a_result_already_on_disk_is_finished_without_submitting():
    """ChatGPT P2-SCHW-R3-01: crash after the raw counts were saved, before the records were written."""
    provider = Provider([["DONE"]])
    counts, state, saves = drive(provider)
    again, state2, saves2 = drive(provider, copy.deepcopy(saves[-1]))
    assert again == counts and provider.submitted == 1 and saves2 == []
    lost = copy.deepcopy(saves[-1])                       # DONE recorded but the counts are missing: same job again
    lost["raw"] = None
    again, lost, _ = drive(provider, lost)
    assert again == counts and provider.submitted == 1 and lost["attempts"] == [{"job": "job0", "state": "DONE"}]


def test_an_inconsistent_log_or_an_unknown_state_is_never_followed_by_a_submission():
    provider = Provider([["DONE"]])
    with pytest.raises(SystemExit, match="inconsistent"):
        drive(provider, {"attempts": [{"job": "a", "state": "DONE"}, {"job": "b", "state": "ERROR"}], "raw": None})
    with pytest.raises(SystemExit, match="does not allow a new submission"):
        drive(provider, {"attempts": [{"job": "old", "state": "LOST"}], "raw": None})
    assert provider.submitted == 0
    odd = Provider([["PAUSED"]])                                                  # a state the rule does not name
    with pytest.raises(SystemExit, match="could not be resolved"):
        drive(odd)
    assert odd.submitted == 1


def test_hardware_is_refused_while_the_registration_is_a_candidate_and_without_an_output_file(tmp_path):
    with pytest.raises(SystemExit, match="is closed"):
        run.run_hardware(V.PREREG, str(tmp_path / "x.jsonl"))       # v1: used once on hardware, closed
    with pytest.raises(SystemExit, match="is closed"):
        run.run_hardware(V.PREREG_V2, str(tmp_path / "x.jsonl"))    # v2: used once on hardware, closed
    open_id = dict(V.PREREG_V2, id="schwinger-n4-test")             # an unused id exercises the remaining guards
    with pytest.raises(SystemExit, match="not frozen"):
        run.run_hardware(dict(open_id, status="DRAFT test"), str(tmp_path / "x.jsonl"))
    frozen = open_id
    with pytest.raises(SystemExit, match="needs --out"):
        run.run_hardware(frozen, None)
    (tmp_path / "x.jsonl").write_text("done")
    with pytest.raises(SystemExit, match="never overwritten"):
        run.run_hardware(frozen, str(tmp_path / "x.jsonl"))


def test_hardware_refuses_a_device_without_calibration_data(tmp_path, monkeypatch):
    """Codex review of PR 104: an empty calibration blob must stop the run before any submission."""
    monkeypatch.setattr(run, "ATTEMPTS", tmp_path / "attempts")

    class B:
        name = "ibm_fez"
    monkeypatch.setattr(run.hw, "software_info", lambda: {"python": "3", "qiskit": "2.6.3", "qiskit_aer": "x",
                        "qiskit_ibm_runtime": "0.52.1", "repo_commit": "a" * 40})
    monkeypatch.setattr(run, "connect", lambda: object())
    monkeypatch.setattr(run, "pick_device", lambda service, exclude=(): (B(), [["ibm_fez", 0]]))
    monkeypatch.setattr(run, "prepare", lambda backend, prereg: ([], [], {"circuits": []}))
    monkeypatch.setattr(run.hw, "calibration_blob", lambda backend: b"{}")
    frozen = dict(V.PREREG_V2, id="schwinger-n4-test", status="FROZEN test")
    with pytest.raises(SystemExit, match="no calibration data"):
        run.run_hardware(frozen, str(tmp_path / "x.jsonl"))
    assert not (tmp_path / "x.jsonl.state.json").exists()


# -- review QG (ChatGPT, 2026-12-24): retry boundary, overwrite refusal, explicit registration, INVALID exit ----
@pytest.mark.parametrize("size, submissions, final", [(17, 2, "DONE"), (18, 1, "DONE")])
def test_retry_boundary_17_and_18(size, submissions, final):
    provider = Provider([["DONE"], ["DONE"]], sizes={0: size})
    counts, state, _ = drive(provider)
    assert provider.submitted == submissions and len(counts) == 18
    assert state["attempts"][-1]["state"] == final


def test_an_oversized_result_stops_without_a_new_submission_and_is_kept():
    provider = Provider([["DONE"], ["DONE"]], sizes={0: 19})
    state = {"attempts": [], "raw": None}
    with pytest.raises(SystemExit, match="more than the 18 submitted"):
        drive(provider, state)
    assert provider.submitted == 1
    assert state["attempts"] == [{"job": "job0", "state": "DONE_OVERSIZED"}]
    assert len(state["oversized"]["job0"]) == 19
    with pytest.raises(SystemExit, match="does not allow a new submission"):   # a restart refuses as well
        drive(provider, state)
    assert provider.submitted == 1


def test_snapshot_output_never_overwrites_stored_records(tmp_path, monkeypatch):
    out = tmp_path / "x.jsonl"
    out.write_text("sentinel")
    monkeypatch.setattr(run, "prepare", lambda b, p: ([], [], {}))
    monkeypatch.setattr(run.hw, "sample", lambda *a: ([], "fake"))
    monkeypatch.setattr(run, "records_from", lambda *a: [])
    with pytest.raises(SystemExit, match="never overwritten"):
        run.run_snapshot("fake_fez", dict(V.PREREG_V2), str(out))
    assert out.read_text() == "sentinel"


def test_check_with_an_explicit_other_registration_is_invalid():
    path = str(ROOT / "runs" / "quantum" / "2026-12-23_schwinger_v1_ibm.jsonl")
    assert run.check(path, dict(V.PREREG_V2)) == "INVALID"


def test_malformed_records_are_invalid_not_a_crash():
    path = str(ROOT / "runs" / "quantum" / "2026-12-23_schwinger_v1_ibm.jsonl")
    rows = R.load(path)
    del rows[0]["result"]
    assert run.finish(rows, rows[0]["prereg"], None, "test") == "INVALID"


def test_main_exits_nonzero_on_an_invalid_run(monkeypatch):
    monkeypatch.setattr(run, "run_snapshot", lambda *a: "INVALID")
    monkeypatch.setattr(sys, "argv", ["schwinger_run.py", "--backend", "fake_fez"])
    with pytest.raises(SystemExit, match="INVALID"):
        run.main()
    monkeypatch.setattr(run, "run_snapshot", lambda *a: "FAIL")
    run.main()                                            # a valid FAIL is a result, not an error
