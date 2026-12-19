"""One QRG6-HW/0.2 height. Only --hardware with all consent flags can submit."""
from __future__ import annotations

import argparse
import importlib
import io
import os
import sys
import time
from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import Any

from simtheory.ledger import H
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6 as r
from simtheory.quantum import qblock_registration6_hw as hw
from simtheory.quantum.qblock_beacon import BeaconDescriptor

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
RESULT_FILE = "result.json"
SEED = 20261218


def qpu_budget(policy: hw.HardwarePolicy, milliseconds_per_shot: float = 1.0) -> float:
    circuits = max(6, policy.horizon) * policy.max_attempts
    total = circuits * (policy.shots * milliseconds_per_shot / 1000 + 0.5)
    hw.need(milliseconds_per_shot > 0 and total <= 60, "C6H-BUDGET")
    return float(total)


def save(path: Path, raw: bytes) -> None:
    try:
        with path.open("xb") as f:
            hw.need(f.write(raw) == len(raw), hw.JOURNAL)
            f.flush()
            os.fsync(f.fileno())
    except FileExistsError as exc:
        raise hw.Reject(hw.ATTEMPT, "no overwrite") from exc


def _save_result(outdir: Path, result: hw.Event) -> None:
    save(outdir / RESULT_FILE, hw.encode(result))


def _pulse(i: int) -> bytes:
    from hashlib import sha512
    return sha512(b"QRG6-HW-LOCAL-TEST" + i.to_bytes(8, "little")).digest()


def _clock(i: int) -> int:
    return 60 * i


def _dry_bundle() -> tuple[hw.Event, dict[int, Any], hw.HardwareRegistry]:
    from qiskit import qpy, transpile
    from qiskit_ibm_runtime.fake_provider import FakeFez

    from experiments.qblock_freeze_circuits import schwinger_prepared

    def dump(qc: Any) -> bytes:
        stream = io.BytesIO()
        qpy.dump(qc, stream)
        return stream.getvalue()

    backend = FakeFez()
    circuits = {b: schwinger_prepared(b) for b in q.NEUTRAL}
    isa = {b: transpile(qc, backend, optimization_level=1, seed_transpiler=11) for b, qc in circuits.items()}
    logical = {str(b): dump(qc).hex() for b, qc in circuits.items()}
    executed = {str(b): dump(qc).hex() for b, qc in isa.items()}
    p = hw.HardwarePolicy(b"F" * 32, 1, "fake_fez", tuple(
        (b, sha256(bytes.fromhex(executed[str(b)])).digest()) for b in q.NEUTRAL), version=2)
    m = q.Manifest(tuple((b, b, H(q.P_LOGICAL, bytes.fromhex(logical[str(b)]))) for b in q.NEUTRAL))
    g = q.Genesis(b"D" * 32, m.digest(), b"R" * 32)
    desc = BeaconDescriptor(2, 0, 9999999999, b"D" * 64, 2**2047 + 1).to_bytes()
    reg = r.Registration(p.experiment_id, H(b"st-qb-c6-beacon", desc), g.hash(),
                         1000, 1, 1, 999, _pulse(999), p.digest())
    pub = hw.make_test_publication(reg, p, 60000, _clock)
    bundle = dict(profile="TEST ONLY", registration=reg.to_bytes().hex(), genesis=g.to_bytes().hex(),
                  manifest=m.to_bytes().hex(), descriptor=desc.hex(), policy=p.to_bytes().hex(),
                  ots=pub.ots.hex(), header_path=pub.block_header_path.hex(), pub6=pub.pub6.hex(),
                  rekor=pub.rekor.hex(), tsa=pub.tsa.hex(), logical_qpy=logical, transpiled_qpy=executed)
    return bundle, isa, hw.HardwareRegistry(desc, _pulse, _clock, lambda _: "AVAILABLE",
                                            hw.TestOtsVerifier(60000), test_mode=True)


def _init_bundle(bundle: hw.Event, authority: hw.HardwareRegistry) -> hw.HardwareChain:
    def field(key: str) -> bytes:
        return bytes.fromhex(bundle[key])

    raw = field("policy")
    proof = hw.PublicationBundle(field("ots"), field("header_path"), field("pub6"), field("rekor"), field("tsa"))
    return authority.open(field("registration"), field("genesis"), field("manifest"), field("descriptor"),
                          raw, hw.HardwarePolicy.from_bytes(raw), proof)


def frozen(state: hw.HardwareChain, bundle: hw.Event) -> tuple[bytes, bytes]:
    logical, executed = bundle["logical_qpy"], bundle["transpiled_qpy"]
    hw.need(set(logical) == set(executed) == set(map(str, q.NEUTRAL)), hw.CIRCUIT)
    for b, digest in state.policy.transpiled_sha256:
        hw.need(sha256(bytes.fromhex(executed[str(b)])).digest() == digest, hw.CIRCUIT)
        entry = state.chain.manifest.circuit(b)
        hw.need(entry == (b, H(q.P_LOGICAL, bytes.fromhex(logical[str(b)]))), hw.CIRCUIT)
    key = str(state.chain.basis)
    return bytes.fromhex(logical[key]), bytes.fromhex(executed[key])


def load_qpy(raw: bytes) -> Any:
    from qiskit import qpy
    circuits = qpy.load(io.BytesIO(raw))
    hw.need(len(circuits) == 1, hw.CIRCUIT)
    return circuits[0]


def fake(logical: bytes, executed: bytes) -> tuple[str, bytes]:
    try:
        from qiskit_aer import AerSimulator
        from qiskit_ibm_runtime.fake_provider import FakeFez
    except ImportError:
        from qiskit.quantum_info import Statevector
        state = Statevector.from_instruction(load_qpy(logical).remove_final_measurements(inplace=False))
        state.seed(SEED)
        words = state.sample_memory(q.SHOTS)
        job = "FAKEFEZ_IDEAL_SEED20261218"
    else:
        sim = AerSimulator.from_backend(FakeFez(), method="matrix_product_state")
        task = sim.run(load_qpy(executed), shots=q.SHOTS, seed_simulator=SEED, memory=True)
        job = str(task.job_id())
        words = task.result().get_memory()
    samples = [hex(int(w, 2)) for w in words]
    return job, hw.encode({"results": [{"data": {"c": {"samples": samples}}}]})


def submit(executed: bytes, p: hw.HardwarePolicy, out: Path) -> tuple[str, Any]:
    from qiskit import qasm3
    from qiskit_ibm_runtime import QiskitRuntimeService
    service: Any = QiskitRuntimeService()
    backend = service.backend(p.backend_name)
    hw.need(backend.name == p.backend_name and not backend.configuration().simulator, hw.BACKEND)
    session = backend._api_client._session
    hw.need(session.base_url in ("https://quantum.cloud.ibm.com/api/v1",
                                 "https://eu-de.quantum.cloud.ibm.com/api/v1"), hw.BACKEND)
    qc = load_qpy(executed)
    hw.need([(x.name, x.size) for x in qc.cregs] == [("c", 4)] and qc.num_clbits == 4, hw.CIRCUIT)
    payload = dict(program_id="sampler", backend=p.backend_name, private=False,
                   params=dict(pubs=[[qasm3.dumps(qc), None, p.shots]], support_qiskit=False, version=2))
    body = hw.encode(payload)
    save(out / "request.json", body)
    # A single vanilla POST, no SDK retry or redirect on ambiguous acceptance.
    response = importlib.import_module("requests").post(
        session.base_url + "/jobs", auth=session.auth, headers={"Content-Type": "application/json",
        "IBM-API-Version": "2024-01-01"}, data=body, timeout=p.timeout_seconds, allow_redirects=False)
    hw.need(200 <= response.status_code < 300, hw.JOB)
    job = hw.parse(response.content, hw.JOB)["id"]
    hw.need(type(job) is str and hw.JOB_ID.fullmatch(job) is not None, hw.JOB)
    return str(job), service


class ProviderTerminal(Exception):
    """The provider reports the job ended without results (ERROR or CANCELLED).

    Not a Reject: the runner must record RESULT outcome ERROR and save result.json so that the
    attempt is closed honestly and --resume can finish it (Codex P2 on PR 82)."""


TERMINAL_FAILURE = ("ERROR", "CANCELLED")


def _status_name(status: Any) -> str:
    return str(getattr(status, "name", status)).upper()


def fetch(service: Any, job_id: str, p: hw.HardwarePolicy, out: Path, start: int) -> tuple[bytes, hw.Event]:
    job = service.job(job_id)
    job.wait_for_final_state(timeout=max(1, start + p.timeout_seconds - time.time()))
    job = service.job(job_id)
    status = _status_name(job.status())
    if status in TERMINAL_FAILURE:
        raise ProviderTerminal(status)
    hw.need(job.job_id() == job_id and job.backend().name == p.backend_name and job.private is False
            and status == "DONE", hw.PROVIDER)
    info = job._api_client.job_get(job_id, exclude_params=True)
    hw.need(info["id"] == job_id and info["backend"] == p.backend_name
            and info.get("private", False) is False, hw.PROVIDER)
    api = job._api_client._api.program_job(job_id)
    res = api.session.get(api.get_url("results"), headers={"Accept-Encoding": "identity"},
                          allow_redirects=False, timeout=p.timeout_seconds)
    hw.need(res.status_code == 200 and res.headers.get("Content-Encoding", "identity") == "identity", hw.PROVIDER)
    raw = bytes(res.content)
    save(out / "results.raw.json", raw)
    metrics = job.metrics()
    save(out / "metrics.json", hw.encode(metrics))
    stamps, usage = metrics["timestamps"], metrics["usage"]
    hw.need(usage.get("status") != "pending", hw.PROVIDER)
    seconds = usage.get("quantum_seconds", usage.get("qpu_charge_time_seconds"))
    record = dict(job_id=job.job_id(), backend=job.backend().name, private=job.private,
                  calibration_id=info["calibration_id"], created=stamps["created"], running=stamps["running"],
                  finished=stamps["finished"], quantum_seconds=seconds)
    return raw, record


def _submit_one(state: hw.HardwareChain, bundle: hw.Event, outdir: Path, *, hardware: bool) -> hw.HardwareChain:
    p, b = state.policy, state.chain.basis
    hw.need(state.chain.quantum_height == 0 and p.version == 2 and hardware != state.registry.test_mode, hw.ATTEMPT)
    state.registry.check(state.registration)
    print(f"Estimated QPU budget {qpu_budget(p):.3f}s")
    logical, executed = frozen(state, bundle)
    outdir.mkdir(parents=True, exist_ok=True)
    journal = hw.JournalFile(outdir / "attempts.jsonl", state.registration.hash())
    hw.need(len(hw.journal_events(journal.read(), state.registration.hash())) == 1, hw.ATTEMPT)
    save(outdir / "registration_bundle.json", hw.encode(bundle))
    start = int(time.time())
    hw.need(start >= state.bound, hw.PROSPECTIVE)
    journal.append(dict(kind="INTENT", height=1, attempt=1, at=start, backend=p.backend_name,
                        basis=b, shots=p.shots, circuit_sha256=sha256(executed).hexdigest()))
    job = ""
    counts = None
    outcome = "ERROR"
    try:
        if hardware:
            job, service = submit(executed, p, outdir)
        else:
            job, raw = fake(logical, executed)
    except Exception as exc:
        print("Unresolved INTENT", type(exc).__name__, file=sys.stderr)
    if job:
        journal.append(dict(kind="SUBMITTED", height=1, attempt=1, job_id=job))
        try:
            if hardware:
                raw, meta = fetch(service, job, p, outdir, start)
            else:
                save(outdir / "results.raw.json", raw)
                stamp = datetime.fromtimestamp(start, UTC).isoformat()
                meta = dict(job_id=job, backend=p.backend_name, private=False, calibration_id="TEST-ONLY",
                            created=stamp, running=stamp, finished=stamp, quantum_seconds=1)
        except hw.Reject:
            raise
        except Exception as exc:  # includes ProviderTerminal: recorded as ERROR (or TIMEOUT), never dropped
            print("Provider evidence unavailable", type(exc).__name__, exc, file=sys.stderr)
            at = int(time.time())
            if at - start > p.timeout_seconds:
                outcome = "TIMEOUT"
        else:
            meta.update(raw_sha256=sha256(raw).hexdigest(), parser="ibm-c/1")
            save(outdir / "provider.json", hw.encode(meta))
            event = dict(kind="PROVIDER", height=1, attempt=1, record=meta, raw_hex=raw.hex())
            journal.append(event)
            at = int(time.time())
            counts = hw.provider(event, job, p, start, at)
            passed = q.statistics(counts, q.reference_weights(b)).passed
            outcome = "TIMEOUT" if at - start > p.timeout_seconds else ("PASS" if passed else "FAIL")
        journal.append(dict(kind="RESULT", height=1, attempt=1, at=at, outcome=outcome))
    _save_result(outdir, dict(height=1, basis=b, job_id=job, outcome=outcome, counts=counts, hardware=hardware))
    return _resume(state, bundle, outdir, hardware=hardware)


def _evidence(path: Path, code: str) -> bytes:
    """Read a saved evidence file; a missing one (crash window) is a Reject, not a raw OSError."""
    try:
        return path.read_bytes()
    except FileNotFoundError:
        raise hw.Reject(code, f"saved evidence missing: {path.name}") from None


def _resume(state: hw.HardwareChain, bundle: hw.Event, outdir: Path, *, hardware: bool) -> hw.HardwareChain:
    core, p = state.chain, state.policy
    hw.need(core.quantum_height == 0 and hardware != state.registry.test_mode, hw.ATTEMPT)
    state.registry.check(state.registration)
    b, key = core.basis, state.registration.hash()
    journal = hw.JournalFile(outdir / "attempts.jsonl", key)
    old = journal.read()
    events = hw.journal_events(old, key)
    saved = hw.parse(_evidence(outdir / RESULT_FILE, hw.JOURNAL), hw.JOURNAL)
    hw.need(set(saved) == {"height", "basis", "job_id", "outcome", "counts", "hardware"}, hw.JOURNAL)
    hw.need(all(e["kind"] != "CLOSE" for e in events), hw.CLOSE)
    hw.need(saved["hardware"] is hardware and saved["basis"] == b and saved["height"] == 1, hw.ATTEMPT)
    job, outcome = saved["job_id"], saved["outcome"]
    jobs = [e["job_id"] for e in events if e["kind"] == "SUBMITTED"]
    results = [e for e in events if e["kind"] == "RESULT"]
    hw.need(type(job) is str and jobs == ([job] if job else []) and [e["outcome"] for e in results] == ([outcome] if job else [])
            and (bool(job) or outcome == "ERROR"), hw.JOURNAL)
    logical, executed = frozen(state, bundle)
    counts = saved["counts"]
    calibration = b"legacy test"
    if p.version == 2:
        records = [e for e in events if e["kind"] == "PROVIDER"]
        if records:
            hw.need(len(records) == len(results) == 1, hw.PROVIDER)
            event = records[0]
            calibration = _evidence(outdir / "provider.json", hw.PROVIDER)
            hw.need(calibration == hw.encode(event["record"]) and
                    _evidence(outdir / "results.raw.json", hw.PROVIDER).hex() == event["raw_hex"], hw.PROVIDER)
            bins = hw.provider(event, job, p, events[1]["at"], results[0]["at"])
            hw.need(hw.encode(counts) == hw.encode(bins), hw.PROVIDER)
        else:
            hw.need(counts is None and outcome in ("ERROR", "TIMEOUT"), hw.PROVIDER)
    try:
        pulse = core._resolve(core.sel(1))
    except c.Reject as exc:
        raise state.pulse_error(exc) from exc
    forced = c.forced_successor5(pulse, b, 1)
    side = None
    if outcome == "PASS" and job and counts is not None:
        side = q.Sidecars(logical, executed, calibration)
        inner = q.Chain(core.genesis, core.manifest, b, 0, core.quantum_tip, core.used)
        rec = inner.build(tuple(counts), p.backend_name, job, b, side)
        rec = replace(rec, successor_basis=forced, successor_state_root=q.state_root(core.genesis.region_id, forced))
        outer = c.RevealRec(core.chain_tip, 1, core.sel(1), pulse, rec.to_bytes()).to_bytes()
        kind = "REVEAL"
    else:
        outer = c.FailRec(core.chain_tip, 1, core.sel(1), pulse, 0, forced).to_bytes()
        kind = "FAIL"
    close = hw.close_event(1, kind, outer, jobs)
    candidate = hw.journal_add(old, key, close)
    audit = outdir / "auditor.sig"
    nxt = state.append(outer, side, candidate, audit.read_bytes() if audit.exists() else None)
    hw.need(journal.read() == old, hw.JOURNAL)
    journal.append(close)
    hw.need(journal.read() == candidate, hw.JOURNAL)
    row = dict(kind=kind, outer=outer.hex(), logical=logical.hex() if side else None,
               executed=executed.hex() if side else None, calibration=calibration.hex() if side else None,
               journal_sha256=sha256(candidate).hexdigest(), chain_tip=nxt.chain.chain_tip.hex(),
               job_ids=jobs, test_only=not hardware, noise="UNASSESSED")
    save(outdir / "admission.json", hw.encode(row))
    print(f"{kind} ADMITTED: height=1, denominator={nxt.denominator}, backend={p.backend_name}, test_only={not hardware}")
    return nxt


def main() -> int:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--hardware", action="store_true")
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--trust-module")
    parser.add_argument("--allow-submit", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--outdir", type=Path)
    a = parser.parse_args()
    try:
        if a.hardware:
            hw.need(bool(a.allow_submit and a.bundle and a.trust_module), hw.PUBLICATION)
            out = a.outdir or Path("runs/qrg6_hw_hardware")
            bundle = hw.parse(a.bundle.read_bytes(), hw.REGISTRATION)
            hw.need("TEST ONLY" not in str(bundle.get("profile")), hw.PUBLICATION)
            book = importlib.import_module(a.trust_module).make_authority(bytes.fromhex(bundle["descriptor"]))
            hw.need(type(book) is hw.HardwareRegistry and book.test_mode is False, hw.PUBLICATION)
        else:
            hw.need(not a.allow_submit, hw.ATTEMPT)
            out = a.outdir or Path("runs/qrg6_hw_dry")
            bundle, _, book = _dry_bundle()
            if a.resume:
                bundle = hw.parse((out / "registration_bundle.json").read_bytes(), hw.REGISTRATION)
        state = _init_bundle(bundle, book)
        qpu_budget(state.policy)
        action = _resume if a.resume else _submit_one
        action(state, bundle, out, hardware=a.hardware)
        return 0
    except (ImportError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
