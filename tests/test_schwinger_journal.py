"""Exercise the real hardware orchestration with a stub sampler, local files and an unused test ID."""

import json
import multiprocessing
import os
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as V

TEST = dict(V.PREREG_V2, id="schwinger-test-only", status="FROZEN test")


def install_fake(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from experiments import schwinger_run as run

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("QISKIT_IBM_TOKEN", raising=False)
    root = tmp_path / "attempts"
    monkeypatch.setattr(run, "ATTEMPTS", root, raising=False)
    device = NS(name="ibm_test")
    software = {**TEST["software"], "repo_commit": "1" * 40, "qiskit_aer": "test", "python": "3"}
    f = NS(run=run, sent=0, connects=0, fetched=[], sizes=[18, 18, 18], on_send=lambda: None,
           journal=root / (TEST["id"] + ".json"), software=software)
    f.launch = lambda out="one.jsonl", p=TEST: run.run_hardware(p, out)
    f.read = lambda: json.loads(f.journal.read_text())

    def send(circuits, shots):
        assert len(circuits) == 18 and shots == TEST["shots"]
        f.sent += 1
        job = str(f.sent)
        f.on_send()
        return NS(job_id=lambda: job)

    def fetch(job):
        f.fetched.append(job)
        pub = NS(join_data=lambda: NS(get_counts=lambda: {"0101": TEST["shots"]}))
        return NS(status=lambda: getattr(f, "status", "DONE"), result=lambda: [pub] * f.sizes[int(job) - 1])

    def connect():
        f.connects += 1
        return NS(backend=lambda name: device, job=fetch)

    def sampler(mode):
        assert mode is device
        return NS(options=NS(dynamical_decoupling=NS(), twirling=NS()), run=send)

    monkeypatch.setitem(sys.modules, "qiskit_ibm_runtime", NS(SamplerV2=sampler))
    monkeypatch.setattr(run, "connect", connect)
    monkeypatch.setattr(run, "pick_device", lambda *a: (device, [[device.name, 0]]))
    monkeypatch.setattr(run, "prepare", lambda *a: ([None] * 18, [], {"circuits": list(range(18))}))
    monkeypatch.setattr(run.hw, "software_info", lambda: software.copy())
    monkeypatch.setattr(run.hw, "calibration_blob", lambda backend: b'{"fake":true}')
    monkeypatch.setattr(run, "records_from", lambda blocks, counts, bk, *a: [{"backend": bk, "counts": counts}])
    monkeypatch.setattr(run, "finish", lambda *a: "FAIL")  # a binding scientific failure
    return f


@pytest.fixture
def fake(monkeypatch, tmp_path):
    return install_fake(monkeypatch, tmp_path)


@pytest.fixture
def windows_slot(fake, monkeypatch):
    if os.name != "nt":
        # Exercise real exclusive creation on POSIX without changing pathlib's host OS.
        # Only Windows provides delete-on-close and the legacy byte-range lock.
        monkeypatch.setattr(fake.run, "os", NS(**(vars(os) | {"name": "nt", "O_TEMPORARY": 0})))
        monkeypatch.setitem(sys.modules, "msvcrt", NS(LK_NBLCK=2, locking=lambda *args: None))
    return fake.journal.with_suffix(".active")


def test_windows_unresolved_slot_blocks_launch_before_provider(fake, windows_slot):
    windows_slot.parent.mkdir()
    windows_slot.write_bytes(b"unknown owner")
    os.utime(windows_slot, (1_000_000_000, 1_000_000_000))  # age alone never permits takeover
    with pytest.raises(SystemExit, match="exclusively lock"):
        fake.launch()
    assert windows_slot.read_bytes() == b"unknown owner"
    assert not fake.journal.exists() and fake.connects == fake.sent == 0


def test_windows_slot_reserved_during_submission(fake, windows_slot):
    def compete():
        with pytest.raises((FileExistsError, PermissionError)), windows_slot.open("xb"):
            pytest.fail("a competitor acquired the journal during submission")

    fake.on_send = compete
    assert fake.launch() == "FAIL" and fake.sent == 1
    if os.name == "nt":
        assert not windows_slot.exists()
    assert fake.journal.with_suffix(".lock").read_bytes() == b"1"


def test_changing_out_and_cwd_cannot_repeat_a_completed_job(fake, tmp_path, monkeypatch):
    assert fake.launch() == "FAIL"
    other = tmp_path / "other"
    other.mkdir()
    monkeypatch.chdir(other)
    with pytest.raises(SystemExit, match="original invocation"):
        fake.launch("two.jsonl")
    assert fake.sent == fake.connects == 1 and not Path("two.jsonl").exists()
    assert fake.read()["attempts"] == [{"job": "1", "state": "DONE"}]


def _launch_owner(tmp_path, entered, release):
    with pytest.MonkeyPatch.context() as patch:
        owner = install_fake(patch, tmp_path)

        def pause():
            entered.set()
            assert release.wait(30)

        owner.on_send = pause
        assert owner.launch() == "FAIL" and owner.sent == 1


@pytest.mark.parametrize("out", ["one.jsonl", "two.jsonl"])
def test_concurrent_launch_cannot_submit(fake, tmp_path, out):
    # A separate interpreter holds the lock inside the fake sampler, after intent is durable.
    ctx = multiprocessing.get_context("spawn")
    entered, release = ctx.Event(), ctx.Event()
    owner = ctx.Process(target=_launch_owner, args=(tmp_path, entered, release))
    owner.start()
    try:
        assert entered.wait(30)
        with pytest.raises(SystemExit, match="exclusively lock"):
            fake.launch(out)
    finally:
        release.set()
        owner.join(30)
        if owner.is_alive():
            owner.terminate()
            owner.join()
    assert owner.exitcode == 0 and fake.sent == fake.connects == 0
    assert Path("one.jsonl").exists() and not Path("two.jsonl").exists()


def test_process_death_releases_lock_but_retains_unknown_intent(fake, tmp_path):
    ctx = multiprocessing.get_context("spawn")
    entered, release = ctx.Event(), ctx.Event()
    owner = ctx.Process(target=_launch_owner, args=(tmp_path, entered, release))
    owner.start()
    try:
        assert entered.wait(30)
    finally:
        owner.terminate()
        owner.join()
    assert not fake.journal.with_suffix(".active").exists()
    with pytest.raises(SystemExit, match="outcome is unknown"):
        fake.launch()
    with pytest.raises(SystemExit, match="original invocation"):
        fake.launch("two.jsonl")
    assert fake.sent == fake.connects == 0


def test_ambiguous_send_blocks_both_paths_until_explicit_reconciliation(fake):
    def lose_reply():
        raise ConnectionError("lost reply")
    fake.on_send = lose_reply
    with pytest.raises(ConnectionError):
        fake.launch()
    with pytest.raises(SystemExit, match="original invocation"):
        fake.launch("two.jsonl")
    with pytest.raises(SystemExit, match="outcome is unknown"):
        fake.launch()
    state = fake.read()
    assert state["attempts"] == [{"job": "", "state": "SUBMITTING"}]
    assert fake.sent == fake.connects == 1
    # An operator confirmed job 1 in the fake provider's log.
    state["attempts"][0].update(state="SUBMITTED", job="1")
    fake.run.save_state(str(fake.journal), state)
    assert fake.launch() == "FAIL"
    assert fake.sent == 1 and fake.fetched == ["1"]


def test_resume_saved_job_after_interrupted_fetch(fake):
    original = fake.fetched

    class Interrupted(list):
        def append(self, job):
            raise KeyboardInterrupt

    fake.fetched = Interrupted()
    with pytest.raises(KeyboardInterrupt):
        fake.launch()
    assert fake.read()["attempts"] == [{"job": "1", "state": "SUBMITTED"}]
    fake.fetched = original
    assert fake.launch("./one.jsonl") == "FAIL"
    assert fake.sent == 1 and fake.fetched == ["1"]


def test_saved_counts_finish_offline_after_output_failure(fake, monkeypatch):
    def interrupt(*args):
        raise OSError("simulated interruption")

    with monkeypatch.context() as patch:
        patch.setattr(R, "dump", interrupt)
        with pytest.raises(OSError, match="simulated interruption"):
            fake.launch()
    assert len(fake.read()["raw"]) == 18
    assert fake.launch() == "FAIL"
    assert fake.sent == fake.connects == 1 and fake.fetched == ["1"]


def test_intent_and_retry_are_durable_before_each_send(fake):
    fake.sizes = [17, 18]
    seen = []
    fake.on_send = lambda: seen.append([a["state"] for a in fake.read()["attempts"]])
    assert fake.launch() == "FAIL"
    assert seen == [["SUBMITTING"], ["DONE_PARTIAL", "SUBMITTING"]]
    state = fake.read()
    assert len(state["partial"]["1"]) == 17 and len(state["raw"]) == 18
    assert R.load("one.jsonl")[0]["backend"]["attempts"] == state["attempts"]


def test_surplus_cannot_be_retried_with_a_different_filename(fake):
    fake.sizes = [19, 18]
    with pytest.raises(SystemExit, match="more than the 18"):
        fake.launch()
    with pytest.raises(SystemExit, match="original invocation"):
        fake.launch("two.jsonl")
    with pytest.raises(SystemExit, match="does not allow a new submission"):
        fake.launch()
    assert fake.sent == 1 and len(fake.read()["oversized"]["1"]) == 19


@pytest.mark.parametrize("damage", ["missing", "truncated", "invalid-state", "calibration", "commit", "registration"])
def test_ambiguous_recovery_stops_before_provider(fake, damage):
    fake.launch()
    Path("one.jsonl").unlink()  # simulate missing publication, never a reason to resubmit
    prereg = TEST.copy()
    if damage == "missing":
        fake.journal.unlink()
    elif damage == "truncated":
        fake.journal.write_text("{")
    elif damage == "invalid-state":
        fake.journal.write_text(json.dumps(dict(fake.read(), attempts=[])))
    elif damage == "calibration":
        Path(R.calibration_path("one.jsonl")).unlink()
    elif damage == "commit":
        fake.software["repo_commit"] = "2" * 40
    else:
        prereg["shots"] += 1
    with pytest.raises(SystemExit, match="journal|original invocation"):
        fake.launch(p=prereg)
    assert fake.sent == fake.connects == 1


@pytest.mark.parametrize("name", ["one.jsonl.state.json", "one.calibration.json.gz", "one.jsonl.partial"])
def test_unclaimed_sidecar_is_never_overwritten(fake, name):
    Path(name).write_bytes(b"evidence")
    with pytest.raises(SystemExit, match="reconcile"):
        fake.launch()
    assert Path(name).read_bytes() == b"evidence"
    assert fake.connects == 0


def test_nonhex_commit_cannot_authorize_a_run(fake):
    fake.software["repo_commit"] = "x" * 40
    with pytest.raises(SystemExit, match="clean commit"):
        fake.launch()
    assert fake.connects == 0


@pytest.mark.parametrize("response", ["ERROR", "CANCELLED", 17, 19])
def test_retrieval_cannot_reopen_a_binding_done(fake, response):
    # Re-fetch a known completed job whose saved counts went missing. No new attempts are permitted.
    state = {"attempts": [{"job": "1", "state": "DONE"}], "raw": None}
    if isinstance(response, str):
        fake.status = response
    else:
        fake.sizes[0] = response
    service = fake.run.connect()

    def forbidden():
        pytest.fail("a binding DONE was reopened for submission")

    with pytest.raises(SystemExit, match="binding DONE"):
        fake.run.drive(state, lambda st: None, forbidden, service.job, 18)
    assert state["attempts"] == [{"job": "1", "state": "DONE"}]
    assert fake.fetched == ["1"]


@pytest.mark.parametrize("source", ["src", "experiments"])
def test_output_cannot_dirty_sources_and_block_recovery(fake, source, tmp_path, monkeypatch):
    monkeypatch.setattr(fake.run, "ROOT", tmp_path, raising=False)
    with pytest.raises(SystemExit, match="clean restart"):
        fake.launch(f"{source}/x.jsonl")
    assert not fake.connects
