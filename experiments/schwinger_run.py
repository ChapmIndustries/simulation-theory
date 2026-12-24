"""The Schwinger run under registration v1 (simtheory.quantum.schwinger_v1): snapshots now, hardware once frozen.

  fake_fez | fake_torino   Aer noise model built from an IBM calibration snapshot. A dry run; never to be read
                           as hardware. Works while the registration is still a candidate.
  ibm                      One job on the device the registered rule selects (fewest pending jobs among the
                           operational Heron r2+ devices the account can reach, ties by name), through
                           qiskit-ibm-runtime SamplerV2 with twirling and dynamical decoupling switched off.
                           Refused unless the registration is FROZEN, the source tree is a clean commit, the
                           software versions are the registered ones and --out names a file that does not exist.
                           Needs QISKIT_IBM_TOKEN in the environment; the token is read from there only and
                           never written anywhere.

Order of events on hardware, each written to disk before the next (the state file <out>.state.json):
  1. the 18 transpiled circuits are audited (noiseless output equal to the contract within 1e-9) and written
     with their hashes and measurement mappings: the manifest;
  2. the intent to submit is written, the job is submitted, and its id is written at once. If the script dies
     between those two, the outcome of the submission is unknown and nothing is submitted again until a person
     has checked the provider's job list;
  3. the script waits for that job. A network or retrieval error is never a reason to submit again: the same
     job is fetched again. A new submission happens only after the provider reports ERROR or CANCELLED, or
     DONE with fewer than 18 results, and at most 3 times in total. The script never cancels a job;
  4. the raw counts are written, and only then evaluated; the records are written whatever the verdict.
A restarted script resumes from the state file: an open job is waited for, a result already on disk is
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
import math
import os
import sys
import time
import warnings
from fractions import Fraction
from typing import Any

from qiskit import QuantumCircuit, qasm3, transpile
from qiskit.quantum_info import Statevector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk_hardware_run as whr  # noqa: E402  (snapshot backends, calibration and software helpers)

from simtheory.quantum import record as R  # noqa: E402
from simtheory.quantum import schwinger_circuit as sc  # noqa: E402
from simtheory.quantum import schwinger_record as SR  # noqa: E402
from simtheory.quantum import schwinger_v1 as V  # noqa: E402

warnings.filterwarnings("ignore")
POLL_SECONDS = 20
RETRIEVALS = 30
WAITING = ("INITIALIZING", "QUEUED", "RUNNING")


def ideal_distribution(tc: QuantumCircuit) -> dict[int, float]:
    """Noiseless outcome distribution of a measured circuit, by classical bit, using only the qubits it touches."""
    skip = ("barrier", "delay")
    active = sorted({tc.find_bit(q).index for inst in tc.data for q in inst.qubits if inst.operation.name not in skip})
    pos = {q: i for i, q in enumerate(active)}
    small = QuantumCircuit(len(active))
    measured: dict[int, int] = {}                       # classical bit -> position in the small circuit
    for inst in tc.data:
        name = inst.operation.name
        if name in skip:
            continue
        qs = [pos[tc.find_bit(q).index] for q in inst.qubits]
        if name == "measure":
            measured[tc.find_bit(inst.clbits[0]).index] = qs[0]
        elif any(q in measured.values() for q in qs):
            raise ValueError("gate after a measurement: not a circuit this audit understands")
        else:
            small.append(inst.operation, qs)
    probs = Statevector.from_instruction(small).probabilities()
    out: dict[int, float] = {}
    for idx, p in enumerate(probs):
        z = sum(((idx >> q) & 1) << c for c, q in measured.items())
        out[z] = out.get(z, 0.0) + float(p)
    return out


def distance(tc: QuantumCircuit, target: dict[int, Any]) -> float:
    """Largest difference between a circuit's noiseless output and a target distribution."""
    got = ideal_distribution(tc)
    worst = max(abs(got.get(z, 0.0) - float(target.get(z, 0))) for z in set(got) | set(target))
    return worst if math.isfinite(worst) else math.inf


def audit(tc: QuantumCircuit, tick: int, prereg: dict[str, Any]) -> float:
    return distance(tc, SR.targets(tick, prereg)[0])


def hardware_audit(records: list[dict[str, Any]], prereg: dict[str, Any]) -> list[str]:
    """Simulate every stored circuit again. Returns problems (empty = every circuit is what the record says).

    Fails closed: a text that does not parse, an output that is not finite, or a difference above 1e-9 is a
    problem. Checked per record: the stored logical text and the stored transpiled text both give the
    contract's distribution for that tick; the two readout circuits give all zeros and all ones.
    """
    limit, problems = float(V.AUDIT_LIMIT), []
    sites = prereg["sites"]
    for r in records:
        tag = f"tick {r.get('ticks')}"
        try:
            q = SR.targets(r["ticks"], prereg)[0]
            checks = [("logical circuit", r["circuit"]["logical_qasm3"], q),
                      ("transpiled circuit", r["circuit"]["transpiled_qasm3"], q),
                      ("all-0 readout circuit", r["readout"]["all0_qasm3"], {0: 1}),
                      ("all-1 readout circuit", r["readout"]["all1_qasm3"], {(1 << sites) - 1: 1})]
        except (KeyError, TypeError) as exc:
            problems.append(f"{tag}: record incomplete ({exc!r})")
            continue
        for what, text, target in checks:
            try:
                worst = distance(qasm3.loads(text), target)
            except Exception as exc:  # noqa: BLE001 - anything that stops the audit is a failed audit
                problems.append(f"{tag}: {what} could not be audited ({type(exc).__name__})")
                continue
            if not worst <= limit:
                problems.append(f"{tag}: {what} differs from what the record says by {worst:.2e}")
    return problems


# -- preparing the 18 circuits -------------------------------------------------------------------------
def prepare(backend: Any, prereg: dict[str, Any]) -> tuple[list[QuantumCircuit], list[dict[str, Any]], dict[str, Any]]:
    """Transpile and audit. Returns the 18 circuits in manifest order, per-tick record blocks, and the manifest."""
    comp, params, sites = prereg["compile"], SR.params_of(prereg), prereg["sites"]
    science, readout, blocks = [], [], []
    for t in prereg["ticks"]:
        logical = sc.circuit_from_gates(V.logical_gates(t, prereg), params.sites, params.triple)
        tc = transpile(logical, backend, optimization_level=comp["optimization_level"],
                       seed_transpiler=comp["seed_transpiler"])
        worst = audit(tc, t, prereg)
        if not worst <= float(V.AUDIT_LIMIT):
            sys.exit(f"tick {t}: the transpiled circuit differs from the contract by {worst:.2e}; nothing was submitted")
        lq, tq = qasm3.dumps(logical), qasm3.dumps(tc)
        phys = V.measure_map(tq, sites)                 # from the measurement instructions actually emitted
        if phys is None:
            sys.exit(f"tick {t}: cannot read the measured qubits from the transpiled circuit; nothing was submitted")
        ro: dict[str, Any] = {"physical_qubits": phys}
        for fill in (0, 1):
            qc = QuantumCircuit(sites, sites, name=f"readout_{fill}")
            if fill:
                qc.x(range(sites))
            qc.measure(range(sites), range(sites))
            rc = transpile(qc, backend, initial_layout=phys, optimization_level=0)
            text = qasm3.dumps(rc)
            if V.measure_map(text, sites) != phys or not distance(rc, {((1 << sites) - 1) * fill: 1}) <= float(V.AUDIT_LIMIT):
                sys.exit(f"tick {t}: readout circuit {fill} is not on the science circuit's qubits; nothing was submitted")
            readout.append(rc)
            ro[f"all{fill}_qasm3"], ro[f"all{fill}_qasm3_blake2b"] = text, R.blake(text.encode())
        science.append(tc)
        blocks.append({"tick": t, "readout": ro, "circuit": {
            "logical_qasm3": lq, "logical_qasm3_blake2b": R.blake(lq.encode()),
            "transpiled_qasm3": tq, "transpiled_qasm3_blake2b": R.blake(tq.encode()),
            "two_qubit_gates": sum(v for k, v in tc.count_ops().items() if k in ("cz", "ecr", "cx")),
            "depth": tc.depth(), "physical_qubits": phys,
            "seed_transpiler": comp["seed_transpiler"], "optimization_level": comp["optimization_level"],
            "audit_max_abs_diff": R.frac(Fraction(worst).limit_denominator(10 ** 15))}})
    entries = [["science", b["tick"], b["circuit"]["transpiled_qasm3_blake2b"], b["circuit"]["physical_qubits"]]
               for b in blocks]
    for b in blocks:
        for fill in ("all0", "all1"):
            entries.append([fill, b["tick"], b["readout"][f"{fill}_qasm3_blake2b"], b["readout"]["physical_qubits"]])
    return science + readout, blocks, V.manifest(prereg, backend.name, entries)


def records_from(blocks: list[dict[str, Any]], counts: list[dict[str, int]], backend: dict[str, Any],
                 software: dict[str, str], prereg: dict[str, Any]) -> list[dict[str, Any]]:
    n = len(blocks)
    records: list[dict[str, Any]] = []
    parent = None
    for i, b in enumerate(blocks):
        ro = dict(b["readout"], all0=dict(sorted(counts[n + 2 * i].items())), all1=dict(sorted(counts[n + 2 * i + 1].items())))
        rec = V.build(b["tick"], counts[i], backend, b["circuit"], ro, parent, prereg, software)
        records.append(rec)
        parent = rec["record_hash"]
    return records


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
             if whr.heron_r2_plus(b) and b.name not in exclude]
    if not found:
        sys.exit("no eligible device is available: the run is postponed and nothing was submitted")
    eligible = sorted([[b.name, n] for b, n in found])
    name = min((n, nm) for nm, n in eligible)[1]
    return next(b for b, _ in found if b.name == name), eligible


def save_state(path: str, state: dict[str, Any]) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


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
                    provider's job list and edited the state file (the exit message says how).
      SUBMITTED     the job id is known; wait for that job, whatever the network does.
      ERROR, CANCELLED, DONE_PARTIAL   provider-confirmed ends that allow a new submission (3 in total).
      DONE          full result; raw counts saved with it. A restart returns the saved counts and submits nothing.
    """
    attempts: list[dict[str, str]] = state["attempts"]
    while True:
        if any(a["state"] == "SUBMITTING" for a in attempts):
            sys.exit("a submission was started and its outcome is unknown (state SUBMITTING). Nothing is submitted. "
                     "Look at the provider's job list for this account: if a job was created at that time, put its "
                     "id in the state file and set the state to SUBMITTED. Delete the entry only on positive "
                     "confirmation from the provider that no job was created; a job that is merely not listed yet "
                     "is not confirmation. Record which of the two you did in the run note.")
        done = [a for a in attempts if a["state"] == "DONE"]
        if done:
            if done[-1] is not attempts[-1] or len(done) > 1:
                sys.exit(f"attempt log is inconsistent, nothing is submitted: {attempts}")
            raw = state.get("raw")
            if isinstance(raw, list) and len(raw) == expected:
                return raw                                # finish a run whose result is already on disk
            done[-1]["state"] = "SUBMITTED"               # counts missing: retrieve the same job again
        open_ = [a for a in attempts if a["state"] == "SUBMITTED"]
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
            if len(counts) != expected:
                cur["state"] = "DONE_PARTIAL"
                state.setdefault("partial", {})[cur["job"]] = counts
                break
            cur["state"] = "DONE"
            state["raw"] = counts
            save(state)                                   # raw counts are on disk before they are evaluated
            return counts
        save(state)
        log(f"job {cur['job']} ended as {cur['state']}: a new submission of the same circuits is allowed")


def run_hardware(prereg: dict[str, Any], out_path: str | None) -> str:
    if V.closed(prereg):
        sys.exit(f"registration {prereg['id']} is closed ({V.CLOSED[prereg['id']]}); a further hardware job "
                 "needs a new registration with a new id")
    if not V.frozen(prereg):
        sys.exit("the registration is not frozen: hardware submission is refused")
    if not out_path:
        sys.exit("a hardware run needs --out: the result is written whatever it shows")
    if os.path.exists(out_path):
        sys.exit(f"{out_path} exists: a finished run is never overwritten or repeated")
    software = whr.software_info()
    if len(software["repo_commit"]) != 40:
        sys.exit("hardware runs need a clean commit of the repository (git status must be clean)")
    wrong = {k: software.get(k) for k, v in prereg["software"].items() if software.get(k) != v}
    if wrong:
        sys.exit(f"registered software versions are {prereg['software']}; this environment has {wrong}")
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    state_path = out_path + ".state.json"
    service = connect()
    if os.path.exists(state_path):
        with open(state_path) as f:
            state = json.load(f)
        if state["prereg_hash"] != R.blake(R.canonical(prereg)) or state["software"] != software:
            sys.exit("the state file belongs to another registration or commit; resolve it by hand, nothing was submitted")
        backend = service.backend(state["backend"]["name"])
        print(f"resuming from {state_path}: attempts so far {state['attempts']}")
    else:
        backend, eligible = pick_device(service, prereg.get("exclude", []))
        circuits, blocks, man = prepare(backend, prereg)
        calib = whr.calibration_blob(backend)
        if calib == b"{}":
            sys.exit(f"{backend.name} reported no calibration data: a hardware record needs it; nothing was submitted")
        with gzip.GzipFile(R.calibration_path(out_path), "wb", mtime=0) as gz:
            gz.write(calib)
        state = {"prereg_hash": R.blake(R.canonical(prereg)), "software": software, "manifest": man, "blocks": blocks,
                 "attempts": [], "raw": None,
                 "backend": {"name": backend.name, "kind": "hardware", "eligible": eligible,
                             "pending_jobs": dict((nm, n) for nm, n in eligible)[backend.name],
                             "calibration_blake2b": R.blake(calib), "manifest_blake2b": R.blake(R.canonical(man))}}
        save_state(state_path, state)                     # the manifest is on disk before any submission
        print(f"manifest of 18 circuits written to {state_path}; device {backend.name} chosen from {eligible}")

    def prepare_submission() -> Any:
        from qiskit_ibm_runtime import SamplerV2
        circuits, _, man = prepare(backend, prereg)       # same seed and settings: must reproduce the manifest
        if R.blake(R.canonical(man)) != state["backend"]["manifest_blake2b"]:
            sys.exit("the circuits can no longer be reproduced exactly as in the manifest (the device's calibration "
                     "changed); nothing was submitted. The registered rule allows only an unchanged resubmission.")
        sampler = SamplerV2(mode=backend)
        sampler.options.dynamical_decoupling.enable = False
        sampler.options.twirling.enable_gates = False
        sampler.options.twirling.enable_measure = False
        return lambda: sampler.run(circuits, shots=prereg["shots"])

    counts = drive(state, lambda st: save_state(state_path, st), prepare_submission, service.job,
                   len(state["manifest"]["circuits"]))
    bk = dict(state["backend"], job=state["attempts"][-1]["job"], attempts=state["attempts"],
              retrieved_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    records = records_from(state["blocks"], counts, bk, software, prereg)
    tmp_path = out_path + ".partial"
    R.dump(records, tmp_path)                             # written before it is evaluated or printed
    with open(tmp_path, "rb") as f:
        os.fsync(f.fileno())
    os.replace(tmp_path, out_path)                        # an interrupted write leaves no truncated result file
    print(f"records: {out_path}; calibration: {R.calibration_path(out_path)}; state: {state_path}")
    with gzip.open(R.calibration_path(out_path)) as gz:
        calib = gz.read()
    return finish(records, prereg, calib, "hardware")


def run_snapshot(name: str, prereg: dict[str, Any], out_path: str | None) -> str:
    backend, kind = whr.get_backend(name)
    if kind != "fake-snapshot":
        sys.exit("use --backend ibm for hardware")
    circuits, blocks, man = prepare(backend, prereg)
    calib = whr.calibration_blob(backend)
    counts, job = whr.sample(backend, kind, circuits, prereg["shots"])
    bk = {"name": backend.name, "kind": kind, "job": job, "attempts": [{"job": job, "state": "DONE"}],
          "calibration_blake2b": R.blake(calib), "pending_jobs": 0, "eligible": [],
          "manifest_blake2b": R.blake(R.canonical(man)),
          "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    records = records_from(blocks, counts, bk, whr.software_info(), prereg)
    if out_path:
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        R.dump(records, out_path)
        with gzip.GzipFile(R.calibration_path(out_path), "wb", mtime=0) as gz:
            gz.write(calib)
        print(f"records: {out_path}; calibration: {R.calibration_path(out_path)}")
    return finish(records, prereg, calib, "DRY RUN on a calibration snapshot, not hardware")


def finish(records: list[dict[str, Any]], prereg: dict[str, Any], calib: bytes | None, label: str) -> str:
    report(records, prereg)
    verdict, problems = V.accept(records, prereg, calibration=calib)
    audit_problems = hardware_audit(records, prereg)
    if audit_problems:
        verdict, problems = "INVALID", problems + audit_problems
    print(f"run verdict ({label}; registration '{prereg['id']}'): {verdict}" + (f"; problems: {problems}" if problems else ""))
    return verdict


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
    records = R.load(path)
    prereg = records[0]["prereg"] if prereg is None and records else prereg
    known = [{k: v for k, v in p.items() if k != "status"} for p in V.REGISTRATIONS.values()]
    if prereg is None or {k: v for k, v in prereg.items() if k != "status"} not in known:
        print("audit: INVALID; the records are not under this registration")
        return "INVALID"
    cal_path = R.calibration_path(path)
    calib = gzip.open(cal_path).read() if os.path.exists(cal_path) else None
    verdict = finish(records, prereg, calib, "audit of stored records")
    print(f"audit: {verdict} ({len(records)} records, 4 stored circuits each simulated again)")
    return verdict


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="fake_fez")
    ap.add_argument("--out", default=None)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--check", default=None, metavar="RECORDS")
    ap.add_argument("--registration", choices=tuple(V.REGISTRATIONS), default="v2",
                    help="v2 (default): schwinger-n4-v2, the open draft; v1: closed after its one hardware run")
    args = ap.parse_args()
    prereg = dict(V.REGISTRATIONS[args.registration])
    print(f"registration {prereg['id']}, hash {R.blake(R.canonical(prereg))}")
    if args.check:
        sys.exit(1 if check(args.check) == "INVALID" else 0)
    if args.quick:
        if args.backend == "ibm":
            sys.exit("--quick is for snapshots only")
        prereg.update(shots=2048, id=prereg["id"] + "-quick")
        args.out = None
    if args.backend == "ibm":
        run_hardware(prereg, args.out)
    else:
        run_snapshot(args.backend, prereg, args.out)


if __name__ == "__main__":
    main()
