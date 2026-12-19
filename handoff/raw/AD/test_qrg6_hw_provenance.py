"""Offline controls. No network or production trust roots."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from typing import Any

import pytest

from experiments import qblock_hardware_run as run
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6_hw as hw
from tests import test_qblock_registration6_hw as old


def specimen() -> hw.Event:
    case: hw.Event = old.specimen()
    p = replace(case["policy"], version=2)
    reg = replace(case["reg"], policy_digest=p.digest())
    case.update(policy=p, reg=reg, proof=hw.make_test_publication(reg, p, 60000, old.clock))
    events = case["events"]
    events[0]["registration"] = reg.hash().hex()
    events[1]["at"], events[3]["at"] = 60001, 60004
    outer = c.RevealRec.from_bytes(case["outer"])
    rec = q.Record.from_bytes(outer.record)
    samples = [hex(i) for i, n in enumerate(rec.counts) for _ in range(n)]
    raw = hw.encode({"results": [{"data": {"c": {"samples": samples}}}]}) + b"\n"
    meta = dict(job_id=old.JOB_ID, backend=p.backend_name, private=False, calibration_id="cal-1",
                created="1970-01-01T16:40:01Z", running="1970-01-01T16:40:02Z",
                finished="1970-01-01T16:40:03Z", quantum_seconds=1.0,
                raw_sha256=sha256(raw).hexdigest(), parser="ibm-c/1")
    events.insert(3, dict(kind="PROVIDER", height=1, attempt=1, record=meta, raw_hex=raw.hex()))
    case["side"] = replace(case["side"], calibration=hw.encode(meta))
    rebuild(case, rec.counts)
    return case


def rebuild(case: hw.Event, counts: tuple[int, ...]) -> None:
    outer = c.RevealRec.from_bytes(case["outer"])
    rec = q.Record.from_bytes(outer.record)
    core = q.Chain.start(case["genesis"], case["manifest"])
    new = core.build(counts, rec.backend_name, rec.job_id, rec.input_basis, case["side"])
    new = replace(new, successor_basis=rec.successor_basis, successor_state_root=rec.successor_state_root)
    case["outer"] = replace(outer, record=new.to_bytes()).to_bytes()
    case["events"][-1] = hw.close_event(1, "REVEAL", case["outer"], [old.JOB_ID])


def load(case: hw.Event) -> hw.HardwareChain:
    x = deepcopy(case)
    book = hw.HardwareRegistry(x["descriptor"], old.pulse, old.clock, x["status"], x["verifier"],
                               test_mode=True, rekor=x.get("log"), audit=lambda msg, sig: sha256(msg).digest() == sig)
    state = book.open(x["reg"].to_bytes(), x["genesis"].to_bytes(), x["manifest"].to_bytes(),
                      x["descriptor"], x["policy"].to_bytes(), x["policy"], x["proof"])
    return state.append(x["outer"], x["side"], old.serialize_journal(x), x.get("audit"))


def refused(case: hw.Event, code: str) -> None:
    with pytest.raises(c.Reject) as caught:
        load(case)
    assert caught.value.code == code


def test_a9_post_run_histogram_editing() -> None:
    case = specimen()
    assert load(case).denominator == (1, 0, 1)
    counts = list(q.Record.from_bytes(c.RevealRec.from_bytes(case["outer"]).record).counts)
    counts[3] -= 1
    counts[4] += 1
    assert q.statistics(tuple(counts), q.reference_weights(q.VACUUM)).passed
    before = deepcopy(case["events"][3])
    rebuild(case, tuple(counts))
    assert before == case["events"][3]
    refused(case, hw.PROVIDER)


@pytest.mark.parametrize("key,value", [
    ("private", 0), ("private", True), ("calibration_id", ""), ("job_id", "other"),
    ("backend", "ibm_fez"), ("quantum_seconds", True), ("running", "1970-01-01T16:40:04Z"),
    ("created", "1970-01-01T16:39:59Z"), ("parser", "new"), ("raw_sha256", "f" * 64),
])
def test_provider(key: str, value: object) -> None:
    case = specimen()
    assert load(case).denominator == (1, 0, 1)
    meta = case["events"][3]["record"]
    meta[key] = value
    case["side"] = replace(case["side"], calibration=hw.encode(meta))
    rebuild(case, q.Record.from_bytes(c.RevealRec.from_bytes(case["outer"]).record).counts)
    refused(case, hw.PROVIDER)


@pytest.mark.parametrize("attack", ["missing", "whitespace", "late", "discard"])
def test_record(attack: str) -> None:
    case = specimen()
    assert load(case).denominator == (1, 0, 1)
    events = case["events"]
    if attack == "missing":
        events.pop(3)
    elif attack == "whitespace":
        events[3]["raw_hex"] += "20"
    elif attack == "late":
        events[3], events[4] = events[4], events[3]
    else:
        old.change_fail(case)
        events[4]["outcome"] = "FAIL"
    refused(case, hw.PROVIDER)


@pytest.mark.parametrize("attack", ["tsa", "entry", "late", "boolean"])
def test_dual(attack: str) -> None:
    case = specimen()
    assert load(case).denominator == (1, 0, 1)
    if attack == "tsa":
        case["proof"] = replace(case["proof"], tsa=b"other")
    elif attack == "entry":
        case["proof"] = replace(case["proof"], rekor=b"")
    else:
        case["log"] = lambda *_: True if attack == "boolean" else 60060
    refused(case, hw.DUAL)


def test_optional_auditor() -> None:
    x = specimen()
    assert load(x).denominator == (1, 0, 1)
    msg = b"QHW2-AUDIT\0" + x["reg"].hash() + sha256(x["outer"]).digest() + sha256(old.serialize_journal(x)).digest()
    x["audit"] = sha256(msg).digest()
    assert load(x).denominator == (1, 0, 1)
    x["audit"] = b"wrong"
    refused(x, hw.AUDITOR)


def test_optional_noise() -> None:
    x = specimen()

    def evaluate(model: Any) -> str:
        assert load(x).denominator == (1, 0, 1)
        rec = q.Record.from_bytes(c.RevealRec.from_bytes(x["outer"]).record)
        return str(hw.noise_flag(rec.counts, rec.input_basis, "cal-1", deepcopy(model)))

    assert evaluate(None) == "UNASSESSED"
    bins = q.Record.from_bytes(c.RevealRec.from_bytes(x["outer"]).record).counts
    assert evaluate(("cal-1", bins)) == "CLEAR"
    assert evaluate(("cal-2", bins)) == hw.NOISE
    assert evaluate(("cal-1", (4096,) + (0,) * 15)) == hw.NOISE


def test_resume(tmp_path: Path) -> None:
    def replay(edit: bool) -> hw.HardwareChain:
        x = specimen()
        out = tmp_path / str(edit)
        journal = hw.JournalFile(out / "attempts.jsonl", x["reg"].hash())
        for e in x["events"][1:-1]:
            journal.append(e)
        ev = x["events"][3]
        run.save(out / "provider.json", hw.encode(ev["record"]))
        run.save(out / "results.raw.json", bytes.fromhex(ev["raw_hex"]))
        bins = list(hw.derive_counts(bytes.fromhex(ev["raw_hex"])))
        if edit:
            bins[3] -= 1
            bins[4] += 1
        run._save_result(out, dict(height=1, basis=q.VACUUM, job_id=old.JOB_ID,
                                   outcome="PASS", hardware=False, counts=bins))
        bundle = dict(logical_qpy={str(b): bytes([b]).hex() for b in q.NEUTRAL},
                      transpiled_qpy={str(b): (b"executed-" + bytes([b])).hex() for b in q.NEUTRAL})
        return run._resume(old._runner_state(x, False), bundle, out, hardware=False)

    assert replay(False).denominator == (1, 0, 1)
    with pytest.raises(c.Reject) as err:
        replay(True)
    assert err.value.code == hw.PROVIDER
    assert b'"kind":"CLOSE"' not in (tmp_path / "True" / "attempts.jsonl").read_bytes()


def test_ibm_bytes(tmp_path: Path) -> None:
    from unittest.mock import Mock

    case = specimen()
    meta = case["events"][3]["record"]
    raw = bytes.fromhex(case["events"][3]["raw_hex"])
    service = Mock()
    job = service.job.return_value
    job.job_id.return_value = old.JOB_ID
    job.backend.return_value.name = "fake_fez"
    job.private = False
    job.status.return_value = "DONE"
    job._api_client.job_get.return_value = dict(id=old.JOB_ID, backend="fake_fez", calibration_id="cal-1")
    job.metrics.return_value = dict(timestamps=meta, usage=dict(qpu_charge_time_seconds=1))
    response = job._api_client._api.program_job.return_value.session.get.return_value
    response.status_code, response.content, response.headers = 200, raw, {}
    body, record = run.fetch(service, old.JOB_ID, case["policy"], tmp_path, 60001)
    assert body == raw == (tmp_path / "results.raw.json").read_bytes()
    assert record["calibration_id"] == "cal-1" and record["quantum_seconds"] == 1
    job.result.assert_not_called()
    job.private = True
    with pytest.raises(c.Reject) as err:
        run.fetch(service, old.JOB_ID, case["policy"], tmp_path, 60001)
    assert err.value.code == hw.PROVIDER
