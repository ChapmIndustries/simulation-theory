"""QRG6-HW/0.1 one-height runner. --dry-run never contacts IBM.

--hardware needs a prospectively published frozen bundle AND an independently
reviewed trust module. It refuses submission unless --allow-submit is explicit.
The trust module is a verifier-side dependency and cannot be replaced with a
producer-supplied timestamp. QRG6 synthetic admission is never called.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import io
import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

# Allow `python experiments/qblock_hardware_run.py` from a checkout (imports experiments.*).
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from typing import Any, cast

from simtheory.ledger import H
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6 as r
from simtheory.quantum import qblock_registration6_hw as hw
from simtheory.quantum.qblock_beacon import BeaconDescriptor

SEED_TRANSPILER = 11
SEED_SIMULATOR = 20261218
MAX_QPU_SECONDS = 60.0
# Conservative planning floor, NOT an assertion about billed actual QPU time.
MILLISECONDS_PER_SHOT = 1.0
FIXED_CIRCUIT_SECONDS = 0.5


def qpu_budget(policy: hw.HardwarePolicy, milliseconds_per_shot: float = MILLISECONDS_PER_SHOT) -> float:
    circuits = max(len(policy.transpiled_sha256), policy.horizon) * policy.max_attempts
    estimate = policy.shots * circuits * milliseconds_per_shot / 1000 + circuits * FIXED_CIRCUIT_SECONDS
    if estimate > MAX_QPU_SECONDS:
        raise hw.Reject("C6H-BUDGET", f"estimated {estimate:.3f}s > 60s; do not submit")
    return estimate


def _qpy(circuit: Any) -> bytes:
    from qiskit import qpy
    stream = io.BytesIO()
    qpy.dump(circuit, stream)
    return stream.getvalue()


def _from_qpy(raw: bytes) -> Any:
    from qiskit import qpy
    circuits = qpy.load(io.BytesIO(raw))
    if len(circuits) != 1:
        raise hw.Reject(hw.CIRCUIT, "QPY bundle must contain exactly one circuit")
    return circuits[0]


def _counts(counts: dict[str, int], shots: int) -> tuple[int, ...]:
    bins = [0] * 16
    for label, count in counts.items():
        word = label.replace(" ", "")
        if len(word) != 4 or any(bit not in "01" for bit in word):
            raise hw.Reject(hw.SHOTS, "not a four-bit measurement")
        if type(count) is not int or count < 0:
            raise hw.Reject(hw.SHOTS)
        bins[int(word, 2)] += count
    if sum(bins) != shots:
        raise hw.Reject(hw.SHOTS, "provider returned a partial histogram")
    return tuple(bins)


def _pulse(index: int) -> bytes:
    """Dry-run-only deterministic unauthenticated pulse; NEVER use on hardware."""
    return hashlib.sha512(b"QRG6-HW-LOCAL-TEST" + index.to_bytes(8, "little")).digest()


def _clock(index: int) -> int:
    """Dry-run-only schedule: a clock arithmetic fixture, NOT a public beacon."""
    return 60 * index


def _dry_bundle() -> tuple[dict[str, object], dict[int, Any], hw.HardwareRegistry]:
    from qiskit import transpile
    from qiskit_ibm_runtime.fake_provider import FakeFez
    from experiments.qblock_freeze_circuits import schwinger_prepared

    backend = FakeFez()
    logical: dict[int, bytes] = {}
    executed: dict[int, bytes] = {}
    transpiled: dict[int, Any] = {}
    for basis in q.NEUTRAL:
        qc = schwinger_prepared(basis)
        logical[basis] = _qpy(qc)
        tc = transpile(qc, backend, optimization_level=1, seed_transpiler=SEED_TRANSPILER)
        executed[basis] = _qpy(tc)
        transpiled[basis] = tc
    policy = hw.HardwarePolicy(b"F" * 32, 1, "fake_fez", tuple(
        (basis, hashlib.sha256(executed[basis]).digest()) for basis in q.NEUTRAL
    ))
    manifest = q.Manifest(tuple((basis, basis, H(q.P_LOGICAL, logical[basis])) for basis in q.NEUTRAL))
    genesis = q.Genesis(b"D" * 32, manifest.digest(), b"R" * 32)
    desc = BeaconDescriptor(2, 0, 9999999999, b"D" * 64, 2**2047 + 1).to_bytes()
    reg = r.Registration(policy.experiment_id, H(b"st-qb-c6-beacon", desc),
                         genesis.hash(), 1000, 1, 1, 999, _pulse(999), policy.digest())
    publication = hw.make_test_publication(reg, policy, 60000, _clock)
    bundle: dict[str, object] = {
        "profile": "QRG6-HW/0.1 TEST ONLY: FakeFez, fake OTS and fake beacon",
        "registration": reg.to_bytes().hex(), "genesis": genesis.to_bytes().hex(),
        "manifest": manifest.to_bytes().hex(), "descriptor": desc.hex(),
        "policy": policy.to_bytes().hex(), "ots": publication.ots.hex(),
        "header_path": publication.block_header_path.hex(), "pub6": publication.pub6.hex(),
        "logical_qpy": {str(i): logical[i].hex() for i in q.NEUTRAL},
        "transpiled_qpy": {str(i): executed[i].hex() for i in q.NEUTRAL},
    }
    authority = hw.HardwareRegistry(desc, _pulse, _clock, lambda _: "AVAILABLE",
                                    hw.TestOtsVerifier(60000), test_mode=True)
    return bundle, transpiled, authority


def _hex_field(bundle: dict[str, object], key: str) -> bytes:
    value = bundle.get(key)
    if not isinstance(value, str):
        raise hw.Reject(hw.REGISTRATION, f"bundle field {key} missing")
    try:
        return bytes.fromhex(value)
    except ValueError as exc:
        raise hw.Reject(hw.REGISTRATION, f"bundle field {key} not hex") from exc


def _init_bundle(bundle: dict[str, object], authority: hw.HardwareRegistry) -> hw.HardwareChain:
    reg_raw = _hex_field(bundle, "registration")
    policy_bytes = _hex_field(bundle, "policy")
    policy = hw.HardwarePolicy.from_bytes(policy_bytes)
    proof = hw.PublicationBundle(_hex_field(bundle, "ots"), _hex_field(bundle, "header_path"),
                                 _hex_field(bundle, "pub6"))
    return authority.open(reg_raw, _hex_field(bundle, "genesis"), _hex_field(bundle, "manifest"),
                          _hex_field(bundle, "descriptor"), policy_bytes, policy, proof)


def _read_map(bundle: dict[str, object], key: str) -> dict[int, bytes]:
    value = bundle.get(key)
    if not isinstance(value, dict):
        raise hw.Reject(hw.CIRCUIT, f"missing {key}")
    result: dict[int, bytes] = {}
    for basis in q.NEUTRAL:
        hex_value = value.get(str(basis))
        if not isinstance(hex_value, str):
            raise hw.Reject(hw.CIRCUIT, f"missing {key}[{basis}]")
        try:
            result[basis] = bytes.fromhex(hex_value)
        except ValueError as exc:
            raise hw.Reject(hw.CIRCUIT, f"bad {key}[{basis}]") from exc
    if set(value) != {str(b) for b in q.NEUTRAL}:
        raise hw.Reject(hw.CIRCUIT, f"unexpected {key} entry")
    return result


def _run_fake(logical: Any, transpiled: Any, shots: int) -> tuple[str, dict[str, int]]:
    """Prefer FakeFez calibration noise; ideal sampler fallback still checks frozen FakeFez QPY."""
    try:
        from qiskit_aer import AerSimulator
        from qiskit_ibm_runtime.fake_provider import FakeFez
        simulator = AerSimulator.from_backend(FakeFez(), method="matrix_product_state")
        job = simulator.run(transpiled, shots=shots, seed_simulator=SEED_SIMULATOR)
        result = job.result()
        hist = cast(dict[str, int], result.get_counts())
        return str(job.job_id()), hist
    except ImportError:
        from qiskit.quantum_info import Statevector
        state = Statevector.from_instruction(logical.remove_final_measurements(inplace=False))
        state.seed(SEED_SIMULATOR)
        sampled = state.sample_counts(shots=shots)
        # numpy integer counts would be refused by _counts(); convert exactly.
        return "FAKEFEZ_IDEAL_SEED20261218", {str(k): int(v) for k, v in sampled.items()}


def _run_ibm(transpiled: Any, shots: int, backend_name: str) -> tuple[str, Any]:
    """Start one IBM job; caller must have fsynced INTENT BEFORE invoking this."""
    from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
    service = QiskitRuntimeService()  # existing account only; no token in this program
    backend = service.backend(backend_name)
    if backend.name != backend_name:
        raise hw.Reject(hw.BACKEND, "provider returned another backend")
    sampler = SamplerV2(mode=backend)
    job = sampler.run([transpiled], shots=shots)
    return str(job.job_id()), job


def _ibm_counts(job: Any, timeout: int) -> dict[str, int]:
    results = job.result(timeout=timeout)
    return cast(dict[str, int], results[0].data.c.get_counts())


RESULT_FILE = "result.json"


def _submit_one(
    state: hw.HardwareChain, bundle: dict[str, object], outdir: Path, *, hardware: bool,
) -> hw.HardwareChain:
    if state.chain.quantum_height != 0:
        raise hw.Reject(hw.ATTEMPT, "this runner only handles registered height 1")
    policy = state.policy
    estimate = qpu_budget(policy)
    logical = _read_map(bundle, "logical_qpy")
    executed = _read_map(bundle, "transpiled_qpy")
    manifest = state.chain.manifest
    for basis in q.NEUTRAL:
        if hashlib.sha256(executed[basis]).digest() != dict(policy.transpiled_sha256)[basis]:
            raise hw.Reject(hw.CIRCUIT, "frozen transpiled QPY digest mismatch")
        entry = manifest.circuit(basis)
        if entry is None or entry != (basis, H(q.P_LOGICAL, logical[basis])):
            raise hw.Reject(hw.CIRCUIT, "frozen logical QPY digest mismatch")
    h, basis = 1, state.chain.basis
    outdir.mkdir(parents=True, exist_ok=True)
    journal = hw.JournalFile(outdir / "attempts.jsonl", state.registration.hash())
    if len(hw.journal_events(journal.read(), state.registration.hash())) != 1:
        raise hw.Reject(hw.ATTEMPT, "pre-existing attempt: NO AUTOMATIC RESUBMISSION")
    (outdir / "registration_bundle.json").write_text(
        json.dumps(bundle, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"budget: {estimate:.3f}s estimated for {len(q.NEUTRAL)} registered circuits * {policy.shots} shots")
    side = q.Sidecars(logical[basis], executed[basis],
                      json.dumps({"mode": "IBM Runtime" if hardware else "FakeFez local test",
                                  "backend": policy.backend_name}, sort_keys=True).encode("ascii"))
    timestamp = int(time.time())
    journal.append({"kind": "INTENT", "height": h, "attempt": 1, "at": timestamp,
                    "backend": policy.backend_name, "basis": basis, "shots": policy.shots,
                    "circuit_sha256": hashlib.sha256(executed[basis]).hexdigest()})
    job_id = ""
    counts: tuple[int, ...] | None = None
    outcome = "ERROR"
    try:
        if hardware:
            job_id, job = _run_ibm(_from_qpy(executed[basis]), policy.shots, policy.backend_name)
            # Provider gives job_id *after* submission; crash here leaves unresolved INTENT.
            journal.append({"kind": "SUBMITTED", "height": h, "attempt": 1, "job_id": job_id})
            counts = _counts(_ibm_counts(job, policy.timeout_seconds), policy.shots)
        else:
            job_id, raw_counts = _run_fake(_from_qpy(logical[basis]), _from_qpy(executed[basis]), policy.shots)
            journal.append({"kind": "SUBMITTED", "height": h, "attempt": 1, "job_id": job_id})
            counts = _counts(raw_counts, policy.shots)
        if int(time.time()) - timestamp > policy.timeout_seconds:
            outcome = "TIMEOUT"
            counts = None
        elif counts is not None:
            outcome = "PASS" if q.statistics(counts, q.reference_weights(basis)).passed else "FAIL"
    except Exception as exc:
        # No resubmission, even when the job ID is unknown. Intent remains in FAIL audit.
        print(f"attempt failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        outcome = "ERROR"
    if job_id:
        journal.append({"kind": "RESULT", "height": h, "attempt": 1, "at": int(time.time()),
                        "outcome": outcome})
    # Persist the paid result BEFORE the pulse lookup: a PENDING pulse must not lose it (Codex P2, PR 79).
    _save_result(outdir, {"height": h, "basis": basis, "job_id": job_id, "outcome": outcome,
                          "counts": list(counts) if counts is not None else None, "hardware": hardware})
    return _close(state, outdir, journal, side, hardware=hardware)


def _save_result(outdir: Path, result: dict[str, object]) -> None:
    path = outdir / RESULT_FILE
    if path.exists():
        raise hw.Reject(hw.ATTEMPT, "saved result already exists: NO OVERWRITE")
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        handle.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def _load_result(outdir: Path, events: list[dict[str, object]]) -> dict[str, object]:
    """Read the saved result and check it against the journal's own SUBMITTED/RESULT events."""
    data = json.loads((outdir / RESULT_FILE).read_text(encoding="utf-8"))
    if type(data) is not dict or set(data) != {"height", "basis", "job_id", "outcome", "counts", "hardware"}:
        raise hw.Reject(hw.JOURNAL, "saved result malformed")
    kinds = [e.get("kind") for e in events]
    if "CLOSE" in kinds:
        raise hw.Reject(hw.CLOSE, "height already closed: nothing to resume")
    jobs = [e.get("job_id") for e in events if e.get("kind") == "SUBMITTED"]
    outcomes = [e.get("outcome") for e in events if e.get("kind") == "RESULT"]
    if data["job_id"]:
        if jobs != [data["job_id"]] or outcomes != [data["outcome"]]:
            raise hw.Reject(hw.JOURNAL, "saved result disagrees with journal")
    elif jobs or outcomes:
        raise hw.Reject(hw.JOURNAL, "saved result disagrees with journal")
    return cast(dict[str, object], data)


def _resume(state: hw.HardwareChain, bundle: dict[str, object], outdir: Path, *,
            hardware: bool) -> hw.HardwareChain:
    """Close height 1 from a saved result once the pulse is available. Never resubmits."""
    if state.chain.quantum_height != 0:
        raise hw.Reject(hw.ATTEMPT, "this runner only handles registered height 1")
    journal = hw.JournalFile(outdir / "attempts.jsonl", state.registration.hash())
    events = hw.journal_events(journal.read(), state.registration.hash())
    result = _load_result(outdir, events)
    if result["hardware"] is not hardware or result["basis"] != state.chain.basis:
        raise hw.Reject(hw.ATTEMPT, "saved result is for another mode or basis")
    logical = _read_map(bundle, "logical_qpy")
    executed = _read_map(bundle, "transpiled_qpy")
    basis = state.chain.basis
    side = q.Sidecars(logical[basis], executed[basis],
                      json.dumps({"mode": "IBM Runtime" if hardware else "FakeFez local test",
                                  "backend": state.policy.backend_name}, sort_keys=True).encode("ascii"))
    return _close(state, outdir, journal, side, hardware=hardware)


def _close(state: hw.HardwareChain, outdir: Path, journal: hw.JournalFile, side: q.Sidecars, *,
           hardware: bool) -> hw.HardwareChain:
    h, basis, policy = 1, state.chain.basis, state.policy
    result = _load_result(outdir, hw.journal_events(journal.read(), state.registration.hash()))
    job_id = cast(str, result["job_id"])
    outcome = result["outcome"]
    raw = result["counts"]
    counts = tuple(cast(list[int], raw)) if raw is not None else None
    try:
        pulse = state.registry.lookup(state.chain.sel(h))
    except (c.PulseMissing, LookupError) as exc:
        status = state.registry.pulse_status(state.chain.sel(h))
        raise hw.Reject(hw.PENDING if status == "PENDING" else hw.PULSE,
                        f"pulse {state.chain.sel(h)} not available ({status}); result saved in "
                        f"{outdir / RESULT_FILE}; rerun with --resume") from exc
    if outcome == "PASS" and counts is not None and job_id:
        core = state.chain
        inner = q.Chain(core.genesis, core.manifest, core.basis,
                        core.quantum_height, core.quantum_tip, core.used)
        rec = inner.build(counts, policy.backend_name, job_id, basis, side)
        forced = c.forced_successor5(pulse, basis, h)
        rec = replace(rec, successor_basis=forced,
                      successor_state_root=q.state_root(core.genesis.region_id, forced))
        outer = c.RevealRec(core.chain_tip, h, core.sel(h), pulse, rec.to_bytes()).to_bytes()
        kind, admitted_side = "REVEAL", side
    else:
        outer = c.FailRec(state.chain.chain_tip, h, state.chain.sel(h), pulse, 0,
                          c.forced_successor5(pulse, basis, h)).to_bytes()
        kind, admitted_side = "FAIL", None
    jobs = [job_id] if job_id else []
    journal.append(hw.close_event(h, kind, outer, jobs))
    state2 = state.append(outer, admitted_side, journal.read())
    row = {"kind": kind, "outer": outer.hex(), "logical": side.logical.hex() if admitted_side else None,
           "executed": side.executed.hex() if admitted_side else None,
           "calibration": side.calibration.hex() if admitted_side else None,
           "journal_sha256": hashlib.sha256(journal.read()).hexdigest(),
           "chain_tip": state2.chain.chain_tip.hex(), "job_ids": jobs,
           "test_only": not hardware}
    (outdir / "admission.json").write_text(json.dumps(row, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"{kind} ADMITTED: height={state2.chain.quantum_height}, denominator={state2.denominator}, "
          f"backend={policy.backend_name}, test_only={not hardware}")
    return state2


def _hardware_bundle_and_authority(path: Path, module_name: str) -> tuple[dict[str, object], hw.HardwareRegistry]:
    # The trust module is installed, reviewed verifier-side code; it is NOT read from bundle JSON.
    # Contract: make_authority(descriptor: bytes) -> HardwareRegistry, with independent
    # authenticated beacon lookup/clock/status and full Bitcoin/OTS verifier.
    data = json.loads(path.read_text(encoding="utf-8"))
    if type(data) is not dict:
        raise hw.Reject(hw.REGISTRATION, "bundle must be object")
    bundle = cast(dict[str, object], data)
    if "TEST ONLY" in str(bundle.get("profile", "")):
        raise hw.Reject(hw.PUBLICATION, "local test bundle cannot authorize IBM")
    trusted_module = importlib.import_module(module_name)
    authority: hw.HardwareRegistry = trusted_module.make_authority(_hex_field(bundle, "descriptor"))
    if not isinstance(authority, hw.HardwareRegistry) or authority.test_mode or \
            isinstance(authority.ots_verifier, hw.TestOtsVerifier):
        raise hw.Reject(hw.PUBLICATION, "independent production verifier required")
    return bundle, authority


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="FakeFez, local test proof; never IBM")
    mode.add_argument("--hardware", action="store_true", help="IBM Runtime; needs frozen public bundle")
    parser.add_argument("--bundle", type=Path, help="prior independently published hardware bundle")
    parser.add_argument("--trust-module", help="installed independent production verifier adapter")
    parser.add_argument("--allow-submit", action="store_true", help="explicit actual IBM submission consent")
    parser.add_argument("--resume", action="store_true",
                        help="close height 1 from the saved result (after a PENDING pulse); never resubmits")
    parser.add_argument("--outdir", type=Path, help="durable journal and admissions; never overwrite attempts")
    args = parser.parse_args()
    try:
        if args.dry_run:
            if args.allow_submit:
                raise hw.Reject(hw.ATTEMPT, "dry run cannot enable live submission")
            bundle, _, authority = _dry_bundle()
            outdir = args.outdir or Path("runs/qrg6_hw_dry")
            if args.resume:
                # QPY bytes are not reproducible across processes: resume from the bundle the run froze.
                bundle = json.loads((outdir / "registration_bundle.json").read_text(encoding="utf-8"))
        else:
            if not args.allow_submit or args.bundle is None or not args.trust_module:
                raise hw.Reject(hw.PUBLICATION,
                                "hardware needs --allow-submit, --bundle, --trust-module")
            bundle, authority = _hardware_bundle_and_authority(args.bundle, args.trust_module)
            outdir = args.outdir or Path("runs/qrg6_hw_hardware")
        state = _init_bundle(bundle, authority)  # verifies OTS prospectivity before ANY submission
        qpu_budget(state.policy)  # bounds all six registered circuits, not merely height 1
        if args.resume:
            _resume(state, bundle, outdir, hardware=args.hardware)
        else:
            _submit_one(state, bundle, outdir, hardware=args.hardware)
        return 0
    except (hw.Reject, ImportError, OSError, ValueError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
