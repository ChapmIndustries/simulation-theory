"""Schwinger runner. Both v1 and v2 are closed on hardware. DRAFT v3 is local only.

  --registration v3 --backend fake_fez --out NEW.jsonl
      One local Aer job with the original 18 circuits and four CZ probes per physical pair.
      Use --check NEW.jsonl to reconstruct the whole batch against the pinned snapshot.
      No hardware path or shortened run for v3. The hardware journal below describes v1/v2.

  fake_fez | fake_torino   Aer noise model built from an IBM calibration snapshot. A dry run; never to be read
                           as hardware. Works while the registration is still a candidate.
  ibm                      One job on the device the registered rule selects (fewest pending jobs among the
                           operational Heron r2+ devices the account can reach, ties by name), through
                           qiskit-ibm-runtime SamplerV2 with twirling and dynamical decoupling switched off.
                           Refused unless the registration is FROZEN, the source tree is a clean commit, the
                           software versions are the registered ones and --out names a file that does not exist.
                           Needs QISKIT_IBM_TOKEN in the environment; the token is read from there only and
                           never written anywhere.

One registration has one authoritative journal in this checkout, runs/quantum/.attempts/<id>.json.
Always use the original checkout and --out. Preserve the journal, its .lock and the calibration together.
On Windows, a launch also reserves <id>.active by exclusive creation on the local filesystem.
Windows removes it on last close, including after process termination. Never break a live lock or
infer ownership from age. If a file remains, stop all launchers, verify that no owner remains and
reconcile the journal with the provider before removing only the orphaned .active file.
Independent copies of the checkout cannot coordinate. Never start another copy to recover a job.
Before upgrading, reconcile any legacy <out>.state.json with the provider. Both historical IDs are closed.
Order of events, each written to disk before the next:
  1. the 18 transpiled circuits are audited (noiseless output equal to the contract within 1e-9) and written
     with their hashes and measurement mappings: the manifest;
  2. the intent to submit is written, the job is submitted, and its id is written at once. If the script dies
     between those two, the outcome of the submission is unknown and nothing is submitted again until a person
     has checked the provider's job list;
  3. the script waits for that job. A network or retrieval error is never a reason to submit again: the same
     job is fetched again. A new submission happens only after the provider reports ERROR or CANCELLED, or
     DONE with fewer than 18 results, and at most 3 times in total. The script never cancels a job;
  4. the raw counts are written, and only then evaluated; the records are written whatever the verdict.
A restarted script resumes from the journal: an open job is waited for, a result already on disk is
finished without submitting anything. A finished run is never overwritten.

Usage: python experiments/schwinger_run.py --backend fake_fez|fake_torino|ibm [--out runs/quantum/x.jsonl] [--quick]
       python experiments/schwinger_run.py --check runs/quantum/x.jsonl
           the hardware audit: accept(), then every stored circuit is simulated again; exits 1 on any problem
       --quick: 2048 shots on a snapshot, nothing written; for tests.
Needs qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import sys
import tempfile
import time
import warnings
import zlib
from collections.abc import Iterator
from contextlib import contextmanager, nullcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as V
from simtheory.quantum import schwinger_v3 as V3
from simtheory.quantum.schwinger_hw import (  # noqa: F401  (re-exported for tests and the noise runner)
    audit,
    distance,
    hardware_audit,
    ideal_distribution,
    prepare,
    records_from,
    save_state,
    sync_directory,
)
from simtheory.quantum.snapshot import preflight_snapshot, write_snapshot

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
ATTEMPTS = ROOT / "runs" / "quantum" / ".attempts"
POLL_SECONDS = 20
RETRIEVALS = 30
WAITING = ("INITIALIZING", "QUEUED", "RUNNING")
REGISTRATIONS = {**V.REGISTRATIONS, "v3": V3.PREREG_V3}


# -- preparing the 18 circuits -------------------------------------------------------------------------
# -- hardware: selection, submission, waiting, with every step on disk -----------------------------------
def connect() -> Any:
    from qiskit_ibm_runtime import QiskitRuntimeService
    token = os.environ.get("QISKIT_IBM_TOKEN")
    if not token:
        sys.exit("set QISKIT_IBM_TOKEN to your IBM Quantum API key; nothing was submitted")
    kw: dict[str, Any] = {"channel": "ibm_quantum_platform", "token": token}
    if os.environ.get("QISKIT_IBM_INSTANCE"):
        kw["instance"] = os.environ["QISKIT_IBM_INSTANCE"]
    return QiskitRuntimeService(**kw)


def pick_device(service: Any, exclude: list[str] | tuple[str, ...] = ()) -> tuple[Any, list[list[Any]]]:
    """The registered selection rule. Returns the backend and the list [name, pending jobs] it was chosen from."""
    found = [(b, int(b.status().pending_jobs)) for b in service.backends(operational=True, simulator=False)
             if hw.heron_r2_plus(b) and b.name not in exclude]
    if not found:
        sys.exit("no eligible device is available: the run is postponed and nothing was submitted")
    eligible = sorted([[b.name, n] for b, n in found])
    name = min((n, nm) for nm, n in eligible)[1]
    return next(b for b, _ in found if b.name == name), eligible


def job_state(job: Any) -> str:
    s = job.status()
    return str(getattr(s, "name", s)).upper()


def drive(state: dict[str, Any], save: Any, prepare_submission: Any, fetch: Any, expected: int,
          sleep: Any = time.sleep, log: Any = print) -> list[dict[str, int]]:
    """The registered retry rule as a state machine over state["attempts"]. Returns the full counts.

    prepare_submission() does every check that can refuse (and may exit) and returns send(); send() -> job is
    the one call that reaches the provider. fetch(job_id) -> job. A job offers job_id(), status() and result()
    (a sequence whose items give counts through .join_data().get_counts()). Every change of state["attempts"]
    is saved before anything else happens:

      SUBMITTING    written BEFORE send(). If the script dies or send() raises, it is not known whether the
                    provider took the job, so nothing is ever submitted again until a person has looked at the
                    provider's job list and edited the journal (the exit message says how).
      SUBMITTED     the job id is known; wait for that job, whatever the network does.
      ERROR, CANCELLED, DONE_PARTIAL   provider-confirmed ends that allow a new submission (3 in total).
      DONE_OVERSIZED  DONE with more results than circuits: kept, the script stops, no new submission.
      DONE          full result; raw counts saved with it. A restart returns the saved counts and submits nothing.
    """
    attempts: list[dict[str, str]] = state["attempts"]
    while True:
        if any(a["state"] == "SUBMITTING" for a in attempts):
            sys.exit("a submission was started and its outcome is unknown (state SUBMITTING). Nothing is submitted. "
                     "Look at the provider's job list for this account: if a job was created at that time, put its "
                     "id in the journal and set the state to SUBMITTED. Delete the entry only on positive "
                     "confirmation from the provider that no job was created; a job that is merely not listed yet "
                     "is not confirmation. Record which of the two you did in the run note.")
        done = [a for a in attempts if a["state"] == "DONE"]
        if done:
            if done[-1] is not attempts[-1] or len(done) > 1:
                sys.exit(f"attempt log is inconsistent, nothing is submitted: {attempts}")
            raw = state.get("raw")
            if isinstance(raw, list) and len(raw) == expected:
                return raw                                # finish a run whose result is already on disk
        # A DONE with missing counts is still binding. Only retrieve it, never demote it.
        open_ = done or [a for a in attempts if a["state"] == "SUBMITTED"]
        if not open_:
            if any(a["state"] not in V.RETRY_STATES for a in attempts):
                sys.exit(f"attempt log has a state that does not allow a new submission: {attempts}")
            if len(attempts) >= V.MAX_SUBMISSIONS:
                sys.exit(f"{V.MAX_SUBMISSIONS} submissions without a full result; publish this log: {attempts}")
            send = prepare_submission()                   # may refuse; the provider has not been called yet
            attempts.append({"job": "", "state": "SUBMITTING"})
            save(state)                                   # the intent is on disk before the provider is called
            job = send()                                  # if this raises, SUBMITTING stays and the script stops
            attempts[-1].update(job=str(job.job_id()), state="SUBMITTED")
            save(state)                                   # the job id is on disk before anything else
            log(f"submitted job {attempts[-1]['job']}; waiting (this script never cancels a job)")
            continue
        cur = open_[-1]
        failures = 0
        while True:                                       # wait for this job, whatever the network does
            try:
                job = fetch(cur["job"])
                status = job_state(job)
                if status in WAITING:
                    sleep(POLL_SECONDS)
                    continue
                if status in ("ERROR", "CANCELLED"):
                    if done:
                        sys.exit(f"job {cur['job']}: {status} contradicts the binding DONE; reconcile, no retry")
                    cur["state"] = status
                    break
                if status != "DONE":
                    raise RuntimeError(f"unknown job state {status}")
                out = job.result()
                counts = [dict(pub.join_data().get_counts()) for pub in out]
            except Exception as exc:  # noqa: BLE001 - never a reason to submit again: fetch the same job again
                failures += 1
                log(f"job {cur['job']}: {type(exc).__name__} while waiting or retrieving ({failures}); same job again")
                if failures >= RETRIEVALS:
                    sys.exit(f"job {cur['job']} could not be resolved after {failures} tries; nothing new was "
                             "submitted. Run the same command again later to resume this job.")
                sleep(POLL_SECONDS)
                continue
            if done and len(counts) != expected:
                state.setdefault("conflicting", {})[cur["job"]] = counts
                save(state)
                sys.exit(f"job {cur['job']}: {len(counts)} results contradict the binding DONE; reconcile, no retry")
            if len(counts) > expected:                    # outside the registered retry conditions: stop
                cur["state"] = "DONE_OVERSIZED"
                state.setdefault("oversized", {})[cur["job"]] = counts
                save(state)
                sys.exit(f"job {cur['job']} returned {len(counts)} results, more than the {expected} submitted; "
                         "the registration allows no new submission for this case. The counts are kept in the "
                         "journal; nothing is submitted. Investigate and publish this log.")
            if len(counts) < expected:
                cur["state"] = "DONE_PARTIAL"
                state.setdefault("partial", {})[cur["job"]] = counts
                break
            cur["state"] = "DONE"
            state["raw"] = counts
            save(state)                                   # raw counts are on disk before they are evaluated
            return counts
        save(state)
        log(f"job {cur['job']} ended as {cur['state']}: a new submission of the same circuits is allowed")


@contextmanager
def _windows_reservation(path: Path) -> Iterator[None]:
    """Keep a separate, temporary name reserved for the entire journal operation."""
    if os.name != "nt":
        yield
        return
    slot = path.with_suffix(".active")
    try:
        fd = os.open(slot, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_TEMPORARY, 0o600)
    except OSError as exc:
        raise SystemExit(f"cannot exclusively lock {path} via {slot} ({exc}). Check for an active launch "
                         "and reconcile any orphan before retrying.") from exc
    try:
        yield
    finally:
        os.close(fd)  # Delete on last close. Never unlink a possible successor by name.


# Lock a stable file, never the inode replaced by save_state. Closing the descriptor releases
# ownership even on process death. A nonempty lock file remembers that a journal must exist.
@contextmanager
def _journal(registration: str) -> Iterator[Path]:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", registration):
        sys.exit("unsafe registration id")
    ATTEMPTS.mkdir(parents=True, exist_ok=True)
    sync_directory(ATTEMPTS.parent)
    path = ATTEMPTS / f"{registration}.json"
    with _windows_reservation(path), path.with_suffix(".lock").open("a+b") as lock:
        lock.seek(0)
        try:
            if os.name == "nt":
                # Keep coordinating with older runners that only took the byte-range lock.
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise SystemExit(f"cannot exclusively lock {path} (another launch may be active)") from exc
        if path.is_symlink() or (lock.read(1) and not path.is_file()):
            sys.exit(f"missing or ambiguous journal {path}; reconcile with the provider before proceeding")
        if not os.fstat(lock.fileno()).st_size:
            lock.write(b"1")
            lock.flush()
            os.fsync(lock.fileno())
            try:
                yield path
            finally:
                # A refusal before reserving the journal made no submission.
                if not os.path.lexists(path):
                    lock.truncate(0)
        else:
            yield path


def _resume(path: Path, binding: dict[str, Any], expected: int) -> dict[str, Any]:
    """Refuse ambiguous history before contacting the provider or considering a retry."""
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(state, dict) or any(state.get(k) != v for k, v in binding.items()):
            sys.exit(f"{path} belongs to another output, registration or commit; use the original invocation")
        log = state["attempts"]
        if (not isinstance(log, list) or len(log) > V.MAX_SUBMISSIONS
                or any(a["state"] not in V.RETRY_STATES for a in log[:-1])
                or any(not isinstance(a["job"], str) or (not a["job"] and a["state"] != "SUBMITTING") for a in log)
                or len({a["job"] for a in log}) != len(log)
                or (state["raw"] is not None and (not log or log[-1]["state"] != "DONE"))
                or len(state["manifest"]["circuits"]) != expected
                or R.blake(R.canonical(state["manifest"])) != state["backend"]["manifest_blake2b"]):
            raise ValueError("inconsistent attempt log or manifest")
        with gzip.open(R.calibration_path(binding["output"])) as gz:
            if R.blake(gz.read()) != state["backend"]["calibration_blake2b"]:
                raise ValueError("calibration mismatch")
    except (OSError, EOFError, zlib.error, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"cannot resume journal {path}: {exc}; reconcile before running again") from exc
    print(f"resuming from {path}: attempts so far {log}")
    return state


def _refuse_v3_hardware(prereg: dict[str, Any]) -> None:
    if prereg["id"] == V3.PREREG_V3["id"] or "probe" in prereg:
        sys.exit("v3 is snapshot-only, even after a status edit: no hardware submission path")


def run_hardware(prereg: dict[str, Any], out_path: str | None) -> str:
    if V.closed(prereg):
        sys.exit(f"registration {prereg['id']} is closed ({V.CLOSED[prereg['id']]}); a further hardware job "
                 "needs a new registration with a new id")
    if not V.frozen(prereg):
        sys.exit("the registration is not frozen: hardware submission is refused")
    _refuse_v3_hardware(prereg)
    if not out_path:
        sys.exit("a hardware run needs --out: the result is written whatever it shows")
    if os.path.lexists(out_path):
        sys.exit(f"{out_path} exists: a finished run is never overwritten or repeated")
    out = Path(out_path).resolve()
    if any(out.is_relative_to(ROOT / folder) for folder in ("src", "experiments")):
        sys.exit("choose --out outside src and experiments so writing a calibration cannot block a clean restart")
    if out.is_relative_to(ATTEMPTS.resolve()):
        sys.exit("the journal directory is reserved for registration state")
    software = hw.software_info()
    if not re.fullmatch(r"[0-9a-f]{40}", software.get("repo_commit", "")):
        sys.exit("hardware runs need a clean commit of the repository (git status must be clean)")
    wrong = {k: software.get(k) for k, v in prereg["software"].items() if software.get(k) != v}
    if wrong:
        sys.exit(f"registered software versions are {prereg['software']}; this environment has {wrong}")
    with _journal(prereg["id"]) as journal:
        return _run_locked(prereg, str(out), software, journal)


def _run_locked(prereg: dict[str, Any], out_path: str, software: dict[str, str], journal: Path) -> str:
    _refuse_v3_hardware(prereg)
    if os.path.lexists(out_path):
        sys.exit(f"{out_path} exists: a finished run is never overwritten or repeated")
    expected = 3 * len(prereg["ticks"])
    cal_path = R.calibration_path(out_path)
    binding = {"output": out_path, "prereg_hash": R.blake(R.canonical(prereg)), "software": software}
    service = backend = None
    if os.path.lexists(journal):
        state = _resume(journal, binding, expected)
    else:
        if any(os.path.lexists(p) for p in (out_path + ".state.json", out_path + ".partial", cal_path)):
            sys.exit("pre-existing state or calibration: reconcile the earlier run before any submission")
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        service = connect()
        backend, eligible = pick_device(service, prereg.get("exclude", []))
        _, blocks, man = prepare(backend, prereg)
        calib = hw.calibration_blob(backend)
        if calib == b"{}":
            sys.exit(f"{backend.name} reported no calibration data: a hardware record needs it; nothing was submitted")
        if len(man["circuits"]) != expected:
            sys.exit("unexpected manifest size; nothing was submitted")
        state = {**binding, "manifest": man, "blocks": blocks, "attempts": [], "raw": None,
                 "backend": {"name": backend.name, "kind": "hardware", "eligible": eligible,
                             "pending_jobs": dict(eligible)[backend.name],
                             "calibration_blake2b": R.blake(calib), "manifest_blake2b": R.blake(R.canonical(man))}}
        # Exclusive reservation, including against a directory entry created after preflight.
        with journal.open("xb"):
            pass
        with open(cal_path, "xb") as raw:
            with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
                gz.write(calib)
            raw.flush()
            os.fsync(raw.fileno())
        sync_directory(Path(cal_path).parent)
        save_state(str(journal), state)
        print(f"manifest of {expected} circuits written to {journal}; device {backend.name} chosen from {eligible}")

    def provider() -> Any:
        nonlocal service
        if service is None:
            service = connect()
        return service

    def prepare_submission() -> Any:
        from qiskit_ibm_runtime import SamplerV2
        nonlocal backend
        if backend is None:
            backend = provider().backend(state["backend"]["name"])
        circuits, _, man = prepare(backend, prereg)
        if len(circuits) != expected or R.blake(R.canonical(man)) != state["backend"]["manifest_blake2b"]:
            sys.exit("the circuits can no longer be reproduced exactly as in the manifest (the device's calibration "
                     "changed); nothing was submitted. The registered rule allows only an unchanged resubmission.")
        sampler = SamplerV2(mode=backend)
        sampler.options.dynamical_decoupling.enable = False
        sampler.options.twirling.enable_gates = False
        sampler.options.twirling.enable_measure = False
        return lambda: sampler.run(circuits, shots=prereg["shots"])

    counts = drive(state, lambda st: save_state(str(journal), st), prepare_submission,
                   lambda job: provider().job(job), expected)
    bk = dict(state["backend"], job=state["attempts"][-1]["job"], attempts=state["attempts"],
              retrieved_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    records = records_from(state["blocks"], counts, bk, software, prereg)
    with tempfile.TemporaryDirectory(dir=os.path.dirname(out_path)) as stage:
        tmp_path = os.path.join(stage, "records.jsonl")
        R.dump(records, tmp_path)
        with open(tmp_path, "r+b") as f:
            os.fsync(f.fileno())
        os.link(tmp_path, out_path)                       # publish exclusively, never replace a competing file
    sync_directory(Path(out_path).parent)
    print(f"records: {out_path}; calibration: {cal_path}; journal: {journal}")
    with gzip.open(cal_path) as gz:
        calib = gz.read()
    return finish(records, prereg, calib, "hardware")


def _sample_v3(backend: Any, circuits: list[Any], shots: int, log: Any) -> tuple[list[dict[str, int]], str]:
    """One local job. Keep the provider's actual result length, even if it exceeds the plan."""
    from qiskit_aer import AerSimulator

    sim = AerSimulator.from_backend(backend, seed_simulator=hw.SEED_SIMULATOR)
    job = sim.run(circuits, shots=shots)
    jid = "aer-local:" + str(job.job_id())
    log({"job": jid})
    result = job.result()
    counts = [dict(result.get_counts(i)) for i in range(len(result.results))]
    log({"raw": counts, "success": bool(result.success)})
    if not result.success:
        raise ValueError("unsuccessful Aer job")
    return counts, jid


def _v3_snapshot(name: str, prereg: dict[str, Any], out_path: str | None) -> str:
    # Guard even direct Python callers before get_backend can read credentials.
    if R.canonical(prereg) != R.canonical(V3.PREREG_V3) or name not in V3.PREREG_V3["snapshot"]["calibrations"]:
        sys.exit("v3 requires the exact registration and a registered fake snapshot")
    backend, kind = hw.get_backend(name)
    if kind != "fake-snapshot" or backend.name != name:
        sys.exit("wrong v3 snapshot")
    calib, software = hw.calibration_blob(backend), hw.software_info()
    software["repo_commit"] = software["repo_commit"] or "unversioned-snapshot"
    try:
        V3.check_snapshot(name, calib, software)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    state = Path(out_path + ".state.jsonl") if out_path else None
    if state:
        if os.path.lexists(state):
            sys.exit(f"{state} exists: snapshot state is never overwritten")
        state.parent.mkdir(parents=True, exist_ok=True)
    circuits, blocks, probes, man = V3.prepare(backend)
    digest = R.blake(R.canonical(man))
    print(f"DRAFT snapshot: {len(circuits)} circuits in one Aer job, manifest {digest}")
    with (state.open("xb") if state else nullcontext()) as journal:
        def log(entry: dict[str, Any]) -> None:
            if journal is not None:
                journal.write(R.canonical(entry) + b"\n")
                journal.flush()
                os.fsync(journal.fileno())

        log({"manifest": man, "blocks": blocks, "probes": probes, "software": software, "prereg": prereg})
        try:
            counts, job = _sample_v3(backend, circuits, prereg["shots"], log)
        except Exception as exc:
            log({"error": type(exc).__name__})
            print(f"INVALID snapshot: {exc}")
            return "INVALID"
    bk = {"name": name, "kind": kind, "job": job, "attempts": [{"job": job, "state": "DONE"}],
          "calibration_blake2b": R.blake(calib), "pending_jobs": 0, "eligible": [],
          "manifest_blake2b": digest, "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        records = V3.records_from(blocks, probes, counts, bk, software)
    except (ValueError, TypeError) as exc:
        print(f"INVALID snapshot: {exc}")
        return "INVALID"
    if out_path:
        write_snapshot(out_path, records, calib)
        print(f"records: {out_path}, calibration: {R.calibration_path(out_path)}")
    return finish(records, prereg, calib, "DRAFT snapshot, local Aer")


def run_snapshot(name: str, prereg: dict[str, Any], out_path: str | None) -> str:
    if out_path is not None:
        preflight_snapshot(out_path)
    if prereg["id"] == V3.PREREG_V3["id"] or "probe" in prereg:
        return _v3_snapshot(name, prereg, out_path)
    backend, kind = hw.get_backend(name)
    if kind != "fake-snapshot":
        sys.exit("use --backend ibm for hardware")
    circuits, blocks, man = prepare(backend, prereg)
    calib = hw.calibration_blob(backend)
    counts, job = hw.sample(backend, kind, circuits, prereg["shots"])
    bk = {"name": backend.name, "kind": kind, "job": job, "attempts": [{"job": job, "state": "DONE"}],
          "calibration_blake2b": R.blake(calib), "pending_jobs": 0, "eligible": [],
          "manifest_blake2b": R.blake(R.canonical(man)),
          "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    records = records_from(blocks, counts, bk, hw.software_info(), prereg)
    if out_path:
        write_snapshot(out_path, records, calib)
        print(f"records: {out_path}; calibration: {R.calibration_path(out_path)}")
    return finish(records, prereg, calib, "DRY RUN on a calibration snapshot, not hardware")


def finish(records: list[dict[str, Any]], prereg: dict[str, Any], calib: bytes | None, label: str) -> str:
    try:
        v3 = prereg["id"] == V3.PREREG_V3["id"]
        if v3:
            if R.canonical(prereg) != R.canonical(V3.PREREG_V3):
                raise ValueError("v3 registration or status mismatch")
            verdict, problems = V3.accept(records, calib)
        else:
            verdict, problems = V.accept(records, prereg, calibration=calib)
        if verdict != "INVALID":
            science = records[:len(prereg["ticks"])] if v3 else records
            audit_problems = hardware_audit(science, prereg)
            if audit_problems:
                verdict, problems = "INVALID", problems + audit_problems
            else:
                report(science, prereg)
                if v3:
                    _report_probes(records[len(science):])
    except (AttributeError, KeyError, TypeError, ValueError, IndexError, ZeroDivisionError) as exc:
        verdict, problems = "INVALID", [f"malformed records: {type(exc).__name__}: {exc}"]
    print(f"run verdict ({label}; registration '{prereg['id']}'): {verdict}" + (f"; problems: {problems}" if problems else ""))
    return verdict


def _report_probes(probes: list[dict[str, Any]]) -> None:
    print("CZ pair, science uses, estimated r, simultaneous interval, band (snapshot only)")
    for r in probes:
        if "estimate" in r:
            c, e = r["circuit"], r["estimate"]
            print(c["pair"], c["science_uses"], e["r"], e["interval"], e["band"])
    result = probes[-1]["reading"]
    print(f"Secondary: {result['band']} ({result['interpretation']})")


def report(records: list[dict[str, Any]], prereg: dict[str, Any]) -> None:
    b = records[0]["backend"]
    print(f"\n-- {b['name']} ({b['kind']}), job {b['job']}, {prereg['shots']} shots per circuit --")
    print("tick  2q gates  kept   discarded  density raw/kept/exact   |dev|    TV to model raw/kept   S        A     B     C")
    for r in records:
        x, c = r["result"], r["circuit"]

        def f(key: str, x: dict[str, Any] = x) -> float:
            return float(Fraction(x[key])) if x[key] is not None else float("nan")
        marks = [{True: "PASS", False: "fail", None: "-"}[x[k]] for k in ("pass_agreement", "pass_field", "pass_distance")]
        print(f"{r['ticks']:4d}  {c['two_qubit_gates']:8d}  {x['kept']:5d}  {f('discard'):9.3f}  "
              f"{f('density_raw'):.3f}/{f('density_kept'):.3f}/{f('density_exact'):.3f}        {f('deviation'):.4f}   "
              f"{f('tv_raw_model'):.3f}/{f('tv_kept_model'):.3f}            {f('stat'):+.4f}  " + "  ".join(f"{m:4s}" for m in marks))


def check(path: str, prereg: dict[str, Any] | None = None) -> str:
    """The hardware audit of a stored run: accept() and a fresh simulation of every stored circuit. Fails closed."""
    try:
        records = R.load(path)
        stored = records[0].get("prereg") if records and isinstance(records[0], dict) else None
        if not isinstance(stored, dict):
            raise ValueError("missing registration")
        cal_path = R.calibration_path(path)
        calib = None
        if os.path.lexists(cal_path):
            with gzip.open(cal_path) as gz:
                calib = gz.read()
    except (OSError, EOFError, zlib.error, ValueError) as exc:
        print(f"audit: INVALID; cannot load records or calibration: {exc}")
        return "INVALID"
    if prereg is not None and \
            {k: v for k, v in stored.items() if k != "status"} != {k: v for k, v in prereg.items() if k != "status"}:
        print(f"audit: INVALID; the records are under {stored.get('id')}, not the selected {prereg['id']}")
        return "INVALID"
    prereg = stored if prereg is None else prereg
    known = [{k: v for k, v in p.items() if k != "status"} for p in REGISTRATIONS.values()]
    if {k: v for k, v in prereg.items() if k != "status"} not in known:
        print("audit: INVALID; the records are not under this registration")
        return "INVALID"
    verdict = finish(records, prereg, calib, "audit of stored records")
    print(f"audit: {verdict} ({len(records)} records)")
    return verdict


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="fake_fez")
    ap.add_argument("--out", default=None)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--check", default=None, metavar="RECORDS")
    ap.add_argument("--registration", choices=tuple(REGISTRATIONS), default=None,
                    help="v2 (default), v1 (both closed), or v3 (DRAFT, full snapshots only). With "
                         "--check, the stored records' own registration is audited unless one is named here")
    args = ap.parse_args()
    if args.check:
        chosen = dict(REGISTRATIONS[args.registration]) if args.registration else None
        if chosen:
            print(f"registration {chosen['id']}, hash {R.blake(R.canonical(chosen))}")
        # exit 1 only for INVALID records: a valid scientific FAIL is a publishable result and exits 0
        sys.exit(1 if check(args.check, chosen) == "INVALID" else 0)
    prereg = dict(REGISTRATIONS[args.registration or "v2"])
    print(f"registration {prereg['id']}, hash {R.blake(R.canonical(prereg))}")
    if args.quick:
        if args.registration == "v3":
            sys.exit("v3 uses the full registered shot count only")
        if args.backend == "ibm":
            sys.exit("--quick is for snapshots only")
        prereg.update(shots=2048, id=prereg["id"] + "-quick")
        args.out = None
    if args.backend == "ibm":
        verdict = run_hardware(prereg, args.out)
    else:
        verdict = run_snapshot(args.backend, prereg, args.out)
    if verdict == "INVALID":                              # FAIL is a valid result (exit 0); INVALID records are not
        sys.exit("run verdict INVALID: the records do not satisfy the registration's own checks")


if __name__ == "__main__":
    main()
