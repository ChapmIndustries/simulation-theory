"""QRG6-HW mutations: each mutant is paired with an identical-loader control."""
from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from experiments import qblock_registered_nist_demo as demo
from simtheory.ledger import H
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6 as r
from simtheory.quantum import qblock_registration6_hw as hw
from simtheory.quantum.qblock_beacon import BeaconDescriptor

DESC = BeaconDescriptor(2, 0, 999999999, b"d" * 64, 2**2047 + 1).to_bytes()
JOB_ID = "FAKEFEZ0000000001"


def pulse(index: int) -> bytes:
    return hashlib.sha512(b"QRG6-HW-TEST" + index.to_bytes(8, "little")).digest()


def clock(index: int) -> int:
    return index * 60


def bytes_copy(x: bytes) -> bytes:
    return bytes(bytearray(x))


def specimen() -> dict[str, Any]:
    genesis, manifest = demo.setup()
    policy = hw.HardwarePolicy(
        b"H" * 32, 2, "fake_fez",
        tuple((basis, hashlib.sha256(b"executed-" + bytes([basis])).digest()) for basis in q.NEUTRAL),
    )
    reg = r.Registration(policy.experiment_id, H(b"st-qb-c6-beacon", DESC), genesis.hash(),
                         1000, 1, 2, 999, pulse(999), policy.digest())
    proof = hw.make_test_publication(reg, policy, 60000, clock)
    core = c.Chain5.start(genesis, manifest, pulse, reg.start_pulse, reg.stride)
    h = 1
    side = q.Sidecars(bytes([core.basis]), b"executed-" + bytes([core.basis]), b"calibration-test-only")
    inner = q.Chain(genesis, manifest, core.basis, 0, core.quantum_tip, core.used)
    counts = q.synthetic_counts(core.basis, b"TEST SHOTS - NOT A PROVIDER RECEIPT")
    rec = inner.build(counts, "fake_fez", JOB_ID, core.basis, side)
    successor = c.forced_successor5(pulse(core.sel(h)), core.basis, h)
    rec = replace(rec, successor_basis=successor,
                  successor_state_root=q.state_root(genesis.region_id, successor))
    outer = c.RevealRec(core.chain_tip, h, core.sel(h), pulse(core.sel(h)), rec.to_bytes()).to_bytes()
    events: list[dict[str, object]] = [
        {"kind": "BEGIN", "registration": reg.hash().hex()},
        {"kind": "INTENT", "height": 1, "attempt": 1, "at": 1000,
         "backend": policy.backend_name, "basis": core.basis, "shots": policy.shots,
         "circuit_sha256": dict(policy.transpiled_sha256)[core.basis].hex()},
        {"kind": "SUBMITTED", "height": 1, "attempt": 1, "job_id": JOB_ID},
        {"kind": "RESULT", "height": 1, "attempt": 1, "at": 1001, "outcome": "PASS"},
        hw.close_event(1, "REVEAL", outer, [JOB_ID]),
    ]
    return dict(reg=reg, genesis=genesis, manifest=manifest, policy=policy, proof=proof,
                descriptor=DESC, outer=outer, side=side, events=events, lookup=pulse,
                status=lambda index: "AVAILABLE", verifier=hw.TestOtsVerifier(60000), test_mode=True)


def serialize_journal(case: dict[str, Any]) -> bytes:
    raw = b""
    for event in case["events"]:
        raw = hw.journal_add(raw, case["reg"].hash(), event)
    return raw


def admission(case: dict[str, Any]) -> hw.HardwareChain:
    book = hw.HardwareRegistry(case["descriptor"], case["lookup"], clock,
                               case["status"], case["verifier"], test_mode=case["test_mode"])
    state = book.open(case["reg"].to_bytes(), case["genesis"].to_bytes(),
                      case["manifest"].to_bytes(), case["descriptor"],
                      case.get("policy_bytes", case["policy"].to_bytes()), case["policy"], case["proof"])
    return state.append(bytes_copy(case["outer"]), case["side"],
                        case.get("journal_bytes", serialize_journal(case)))


def alter_record(case: dict[str, Any], **kw: Any) -> None:
    outer = c.RevealRec.from_bytes(case["outer"])
    rec = replace(q.Record.from_bytes(outer.record), **kw)
    case["outer"] = replace(outer, record=rec.to_bytes()).to_bytes()
    case["events"][-1] = hw.close_event(1, "REVEAL", case["outer"], [JOB_ID])


def change_fail(case: dict[str, Any]) -> None:
    outer = c.RevealRec.from_bytes(case["outer"])
    fail = c.FailRec(outer.prev_head, outer.height, outer.select_index, outer.select_value,
                     0, c.forced_successor5(outer.select_value, q.VACUUM, 1))
    case["outer"] = fail.to_bytes()
    case["side"] = None
    case["events"][-1] = hw.close_event(1, "FAIL", case["outer"], [JOB_ID])


def mutate(case: dict[str, Any], code: str) -> None:
    if code == hw.POLICY:
        case["policy_bytes"] = b"wrong policy"
    elif code == hw.REGISTRATION:
        case["reg"] = replace(case["reg"], genesis_hash=b"X" * 32)
    elif code == hw.BEACON:
        case["descriptor"] = b"invalid-descriptor"
    elif code == hw.PUBLICATION:
        case["proof"] = replace(case["proof"], ots=b"wrong-ots")
    elif code == hw.PROSPECTIVE:
        case["verifier"] = hw.TestOtsVerifier(60060)
    elif code == hw.JOURNAL:
        case["journal_bytes"] = serialize_journal(case).replace(b'"seq":2', b'"seq":9')
    elif code == hw.ATTEMPT:
        case["events"].insert(2, copy.deepcopy(case["events"][1]))
    elif code == hw.CLOSE:
        case["events"][-1]["jobs"] = []
    elif code == hw.BACKEND:
        alter_record(case, backend_name="ibm_fez")
    elif code == hw.JOB:
        alter_record(case, job_id="FAKEFEZ9999999999")
    elif code == hw.CIRCUIT:
        case["side"] = replace(case["side"], executed=b"changed executed bytes")
    elif code == hw.SHOTS:
        alter_record(case, shots=q.SHOTS - 1)
    elif code == hw.TIMEOUT:
        case["events"][3]["at"] = 999999
    elif code in (hw.PENDING, hw.UNRESOLVED, hw.PULSE):
        def missing(index: int) -> bytes:
            if index == 1001:
                raise c.PulseMissing("authenticated pulse unavailable")
            return pulse(index)
        case["lookup"] = missing
        case["status"] = lambda index: {hw.PENDING: "PENDING", hw.UNRESOLVED: "UNRESOLVED",
                                          hw.PULSE: "UNKNOWN"}[code]
    else:
        raise AssertionError(code)


ALL_HW_CODES = (
    hw.POLICY, hw.REGISTRATION, hw.BEACON, hw.PUBLICATION, hw.PROSPECTIVE,
    hw.JOURNAL, hw.ATTEMPT, hw.CLOSE, hw.BACKEND, hw.JOB, hw.CIRCUIT,
    hw.SHOTS, hw.TIMEOUT, hw.PENDING, hw.UNRESOLVED, hw.PULSE,
)


@pytest.mark.parametrize("rule", ALL_HW_CODES)
def test_one_mutant_per_rule_and_reloaded_control(rule: str) -> None:
    unchanged = specimen()
    # The control is deserialized and checked through admission(), just like the mutant.
    copy_case = copy.deepcopy(unchanged)
    assert admission(copy_case).denominator == (1, 0, 1)
    mutant = copy.deepcopy(unchanged)
    mutate(mutant, rule)
    with pytest.raises(c.Reject) as error:
        admission(mutant)
    assert error.value.code == rule


def test_fail_exposes_every_job_and_forces_same_successor() -> None:
    case = specimen()
    original = c.RevealRec.from_bytes(case["outer"])
    original_successor = c.forced_successor5(original.select_value, q.VACUUM, 1)
    change_fail(case)
    case["events"][3]["outcome"] = "FAIL"
    admitted = admission(case)
    assert admitted.chain.basis == original_successor
    assert admitted.denominator == (0, 1, 1)
    assert case["events"][-1]["jobs"] == [JOB_ID]
    mutant = copy.deepcopy(case)
    mutant["events"][-1]["jobs"] = []
    with pytest.raises(c.Reject) as error:
        admission(mutant)
    assert error.value.code == hw.CLOSE


def test_no_provider_credential_claim_and_no_fake_publication_in_hardware() -> None:
    case = specimen()
    case["test_mode"] = False
    with pytest.raises(c.Reject) as error:
        admission(case)
    assert error.value.code == hw.PUBLICATION


def test_chain5_forced_successor_remains_authoritative() -> None:
    case = specimen()
    outer = c.RevealRec.from_bytes(case["outer"])
    rec = q.Record.from_bytes(outer.record)
    candidate = next(b for b in q.NEUTRAL if b != rec.successor_basis)
    alter_record(case, successor_basis=candidate,
                 successor_state_root=q.state_root(case["genesis"].region_id, candidate))
    with pytest.raises(c.Reject) as error:
        admission(case)
    assert error.value.code == c.R_SUCCESSOR


def test_journal_fsync_before_submit(tmp_path: Path) -> None:
    case = specimen()
    file = hw.JournalFile(tmp_path / "attempts.jsonl", case["reg"].hash())
    intent = case["events"][1]
    file.append(intent)
    def pretend_submit() -> str:
        assert b'"kind":"INTENT"' in file.read()
        assert len(hw.journal_events(file.read(), case["reg"].hash())) == 2
        return JOB_ID
    receipt = pretend_submit()
    assert receipt == JOB_ID
    for event in case["events"][2:]:
        file.append(event)
    assert file.read() == serialize_journal(case)
    assert admission(dict(case, journal_bytes=file.read())).denominator == (1, 0, 1)


def test_previous_synthetic_golden_unchanged() -> None:
    golden = Path(__file__).resolve().parents[1] / "experiments/golden/qblock_registered_nist6.json"
    data = json.loads(golden.read_text(encoding="utf-8"))
    state = demo.replay(data)
    assert state.denominator == (6, 0, 0)
    assert json.loads(json.dumps(demo.snapshot(state))) == data["states"][-1]
    assert state.status == "retrospective"


def test_registered_six_circuit_budget_refuses_over_sixty_seconds() -> None:
    from experiments.qblock_hardware_run import qpu_budget
    policy = specimen()["policy"]
    assert qpu_budget(policy) == pytest.approx(27.576)
    with pytest.raises(c.Reject) as error:
        qpu_budget(policy, milliseconds_per_shot=10.0)
    assert error.value.code == "C6H-BUDGET"


def test_policy_decode_mutant_and_control() -> None:
    policy = specimen()["policy"]
    wire = policy.to_bytes()
    assert hw.HardwarePolicy.from_bytes(bytes_copy(wire)) == policy
    with pytest.raises(c.Reject) as error:
        hw.HardwarePolicy.from_bytes(wire[:-1])
    assert error.value.code == hw.POLICY


def test_result_stamped_before_intent_refused_with_control() -> None:
    """Codex P2 on PR 79: a RESULT earlier than its INTENT must not pass the timeout rule."""
    control = specimen()
    assert admission(copy.deepcopy(control)).denominator == (1, 0, 1)
    mutant = copy.deepcopy(control)
    mutant["events"][3]["at"] = mutant["events"][1]["at"] - 1   # PASS, elapsed = -1
    with pytest.raises(c.Reject) as error:
        admission(mutant)
    assert error.value.code == hw.TIMEOUT


def _runner_state(case: dict[str, Any], pending: bool) -> hw.HardwareChain:
    def lookup(index: int) -> bytes:
        if pending and index == 1001:
            raise c.PulseMissing("pulse not yet published")
        return pulse(index)
    book = hw.HardwareRegistry(case["descriptor"], lookup, clock,
                               lambda index: "PENDING" if pending else "AVAILABLE",
                               case["verifier"], test_mode=True)
    return book.open(case["reg"].to_bytes(), case["genesis"].to_bytes(), case["manifest"].to_bytes(),
                     case["descriptor"], case["policy"].to_bytes(), case["policy"], case["proof"])


def _paid_attempt(case: dict[str, Any], outdir: Path) -> tuple[dict[str, object], tuple[int, ...]]:
    """Journal and saved result exactly as the runner leaves them after a paid job, before the pulse."""
    from experiments import qblock_hardware_run as run
    journal = hw.JournalFile(outdir / "attempts.jsonl", case["reg"].hash())
    for event in case["events"][1:4]:
        journal.append(event)
    counts = q.Record.from_bytes(c.RevealRec.from_bytes(case["outer"]).record).counts
    basis = case["events"][1]["basis"]
    run._save_result(outdir, {"height": 1, "basis": basis, "job_id": JOB_ID, "outcome": "PASS",
                              "counts": list(counts), "hardware": False})
    bundle: dict[str, object] = {
        "logical_qpy": {str(b): bytes([b]).hex() for b in q.NEUTRAL},
        "transpiled_qpy": {str(b): (b"executed-" + bytes([b])).hex() for b in q.NEUTRAL},
    }
    return bundle, tuple(counts)


def test_pending_pulse_keeps_paid_result_then_resume_admits(tmp_path: Path) -> None:
    """Codex P2 on PR 79: a PENDING pulse must not lose a paid result; --resume closes it, no resubmit."""
    from experiments import qblock_hardware_run as run
    case = specimen()
    bundle, counts = _paid_attempt(case, tmp_path)
    with pytest.raises(c.Reject) as error:
        run._resume(_runner_state(case, pending=True), bundle, tmp_path, hardware=False)
    assert error.value.code == hw.PENDING
    saved = json.loads((tmp_path / run.RESULT_FILE).read_text(encoding="utf-8"))
    assert saved["counts"] == list(counts) and saved["job_id"] == JOB_ID
    assert b'"kind":"CLOSE"' not in (tmp_path / "attempts.jsonl").read_bytes()
    state = run._resume(_runner_state(case, pending=False), bundle, tmp_path, hardware=False)
    assert state.denominator == (1, 0, 1)
    journal = (tmp_path / "attempts.jsonl").read_bytes()
    assert journal.count(b'"kind":"SUBMITTED"') == 1 and journal.count(b'"kind":"CLOSE"') == 1
    assert json.loads((tmp_path / "admission.json").read_text(encoding="utf-8"))["kind"] == "REVEAL"
    with pytest.raises(c.Reject) as again:                       # closed height: nothing to resume
        run._resume(_runner_state(case, pending=False), bundle, tmp_path, hardware=False)
    assert again.value.code == hw.CLOSE


@pytest.mark.parametrize("field,value", [("job_id", "FAKEFEZ0000000002"), ("outcome", "FAIL")])
def test_resume_refuses_saved_result_that_disagrees_with_journal(tmp_path: Path, field: str,
                                                                  value: str) -> None:
    from experiments import qblock_hardware_run as run
    case = specimen()
    bundle, _ = _paid_attempt(case, tmp_path)
    path = tmp_path / run.RESULT_FILE
    data = json.loads(path.read_text(encoding="utf-8"))
    data[field] = value
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(c.Reject) as error:
        run._resume(_runner_state(case, pending=False), bundle, tmp_path, hardware=False)
    assert error.value.code == hw.JOURNAL


def test_saved_result_never_overwritten(tmp_path: Path) -> None:
    from experiments import qblock_hardware_run as run
    _paid_attempt(specimen(), tmp_path)
    with pytest.raises(c.Reject) as error:
        run._save_result(tmp_path, {"x": 1})
    assert error.value.code == hw.ATTEMPT
