"""Attack tests for QRG6-HW/0.2 (third round). Retargeted N1-N9 + new attacks on QHW2 specimens.

Written by Grok. Uses specimen() and load patterns from tests/test_qrg6_hw_provenance.py.
Every attack confirms an honest control admits, then mutates and expects a specific Reject.
Survivors marked @pytest.mark.xfail(strict=True, reason=...).
"""
from __future__ import annotations

import copy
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
from tests.test_qrg6_hw_provenance import specimen, rebuild


def control_and_mutate(mutator):
    """Confirm control admits, return mutant after mutation."""
    ctrl = specimen()
    assert load(ctrl).denominator == (1, 0, 1)
    mut = copy.deepcopy(ctrl)
    mutator(mut)
    return mut


def load(case: dict[str, Any]) -> hw.HardwareChain:
    """Admission loader supporting optional policy_bytes and log/audit overrides."""
    x = copy.deepcopy(case)
    book = hw.HardwareRegistry(
        x["descriptor"], old.pulse, old.clock, x["status"], x["verifier"],
        test_mode=True, rekor=x.get("log"), audit=lambda msg, sig: sha256(msg).digest() == sig
    )
    policy_bytes = x.get("policy_bytes", x["policy"].to_bytes())
    state = book.open(
        x["reg"].to_bytes(), x["genesis"].to_bytes(), x["manifest"].to_bytes(),
        x["descriptor"], policy_bytes, x["policy"], x["proof"]
    )
    return state.append(x["outer"], x["side"], old.serialize_journal(x), x.get("audit"))


def expect_reject(case: dict[str, Any], code: str) -> None:
    with pytest.raises(c.Reject) as err:
        load(case)
    assert err.value.code == code, f"expected {code}, got {err.value.code}: {err.value}"


# Events: 0=BEGIN, 1=INTENT, 2=SUBMITTED, 3=PROVIDER, 4=RESULT, 5=CLOSE

def test_n1_fail_close_hides_submitted_job():
    def mutator(case):
        outer = c.RevealRec.from_bytes(case["outer"])
        fail = c.FailRec(outer.prev_head, outer.height, outer.select_index, outer.select_value,
                         0, c.forced_successor5(outer.select_value, q.VACUUM, 1))
        case["outer"] = fail.to_bytes()
        case["side"] = None
        case["events"][4]["outcome"] = "FAIL"
        case["events"][-1] = hw.close_event(1, "FAIL", case["outer"], [])
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)


def test_n2_intent_after_submitted():
    def mutator(case):
        intent = case["events"].pop(1)
        case["events"].insert(2, intent)
    expect_reject(control_and_mutate(mutator), hw.ATTEMPT)


def test_n3_timeout_measured_from_wrong_event():
    def mutator(case):
        case["events"][4]["at"] = case["events"][1]["at"] + case["policy"].timeout_seconds + 10
    expect_reject(control_and_mutate(mutator), hw.TIMEOUT)


def test_n4_two_close_events_same_height():
    def mutator(case):
        case["events"].append(copy.deepcopy(case["events"][-1]))
    expect_reject(control_and_mutate(mutator), hw.CLOSE)


def test_n5_job_id_reused_from_another_height():
    def mutator(case):
        prior = {"kind": "SUBMITTED", "height": 2, "attempt": 1, "job_id": old.JOB_ID}
        case["events"].insert(1, prior)
    expect_reject(control_and_mutate(mutator), hw.JOURNAL)


def test_n6_backend_name_case_or_whitespace():
    def mutator(case):
        raw = bytearray(case["policy"].to_bytes())
        for i in range(len(raw)):
            if 97 <= raw[i] <= 122:
                raw[i] -= 32
                break
        case["policy_bytes"] = bytes(raw)
    expect_reject(control_and_mutate(mutator), hw.POLICY)


def test_n7_policy_max_attempts_zero_or_256():
    def mutator(case):
        import struct
        raw = bytearray(case["policy"].to_bytes())
        struct.pack_into("<H", raw, 48, 0)
        case["policy_bytes"] = bytes(raw)
    expect_reject(control_and_mutate(mutator), hw.POLICY)


def test_n8_verifier_callback_raises():
    def mutator(case):
        def raising(*_a, **_k):
            raise RuntimeError("verifier boom")
        case["verifier"] = raising
    expect_reject(control_and_mutate(mutator), hw.PUBLICATION)


def test_n9_journal_intent_after_submitted_cross_height():
    def mutator(case):
        early = copy.deepcopy(case["events"][-1])
        early["height"] = 2
        case["events"].insert(1, early)
    expect_reject(control_and_mutate(mutator), hw.JOURNAL)


@pytest.mark.xfail(strict=True, reason="coherent replacement of raw response + counts + statistics + closure admitted")
def test_new1_coherent_raw_counts_stats_closure():
    def mutator(case):
        outer = c.RevealRec.from_bytes(case["outer"])
        rec = q.Record.from_bytes(outer.record)
        counts = list(rec.counts)
        counts[3] -= 1
        counts[5] += 1
        samples = [hex(i) for i, n in enumerate(counts) for _ in range(n)]
        raw = hw.encode({"results": [{"data": {"c": {"samples": samples}}}]}) + b"\n"
        meta = case["events"][3]["record"]
        meta["raw_sha256"] = sha256(raw).hexdigest()
        case["events"][3]["raw_hex"] = raw.hex()
        case["side"] = replace(case["side"], calibration=hw.encode(meta))
        rebuild(case, tuple(counts))
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)


@pytest.mark.parametrize("malform", [
    "duplicate_key", "crlf", "bom", "extra_field", "samples_int", "oor_sample", "wrong_shots",
])
def test_new2_malformed_provider_json(malform: str):
    def mutator(case):
        import json
        ev = case["events"][3]
        raw = bytes.fromhex(ev["raw_hex"])
        if malform == "duplicate_key":
            raw = raw.replace(b'"results"', b'"results","results"', 1)
        elif malform == "crlf":
            raw = raw.replace(b"\n", b"\r\n")
        elif malform == "bom":
            raw = b"\xef\xbb\xbf" + raw
        elif malform == "extra_field":
            meta = ev["record"]
            meta["extra"] = "bad"
            case["side"] = replace(case["side"], calibration=hw.encode(meta))
            return
        elif malform == "samples_int":
            data = json.loads(raw)
            samples = data["results"][0]["data"]["c"]["samples"]
            data["results"][0]["data"]["c"]["samples"] = [int(s, 16) for s in samples]
            raw = hw.encode(data) + b"\n"
        elif malform == "oor_sample":
            data = json.loads(raw)
            data["results"][0]["data"]["c"]["samples"][0] = "0x10"
            raw = hw.encode(data) + b"\n"
        elif malform == "wrong_shots":
            data = json.loads(raw)
            data["results"][0]["data"]["c"]["samples"].append("0x0")
            raw = hw.encode(data) + b"\n"
        ev["raw_hex"] = raw.hex()
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)


def test_new3_anchor_callback_lies():
    def mutator(case):
        case["log"] = lambda *_: 999999
    expect_reject(control_and_mutate(mutator), hw.DUAL)


def test_new4_one_anchor_missing():
    def mutator(case):
        case["proof"] = replace(case["proof"], rekor=b"")
    expect_reject(control_and_mutate(mutator), hw.DUAL)


def test_new5_journal_events_after_close():
    """Same-height INTENT after CLOSE. (Grok's original appended a height-2 INTENT,
    which is a legitimate next-height event, so it was not an attack; Claude retargeted it.)"""
    def mutator(case):
        extra = copy.deepcopy(case["events"][1])
        extra["attempt"] = 2
        case["events"].append(extra)
    expect_reject(control_and_mutate(mutator), hw.ATTEMPT)


def test_new6_error_timeout_while_response_exists():
    def mutator(case):
        case["events"][4]["outcome"] = "TIMEOUT"
        outer = c.RevealRec.from_bytes(case["outer"])
        fail = c.FailRec(outer.prev_head, outer.height, outer.select_index, outer.select_value,
                         0, c.forced_successor5(outer.select_value, q.VACUUM, 1))
        case["outer"] = fail.to_bytes()
        case["side"] = None
        case["events"][-1] = hw.close_event(1, "FAIL", case["outer"], [old.JOB_ID])
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)


def test_new7_resume_swapped_provider_json(tmp_path: Path):
    def replay(swap: bool) -> hw.HardwareChain:
        x = specimen()
        out = tmp_path / ("swap" if swap else "ok")
        journal = hw.JournalFile(out / "attempts.jsonl", x["reg"].hash())
        for e in x["events"][1:-1]:
            journal.append(e)
        ev = x["events"][3]
        meta = ev["record"]
        if swap:
            meta = dict(meta)
            meta["job_id"] = "OTHERJOB0000000001"
        run.save(out / "provider.json", hw.encode(meta))
        run.save(out / "results.raw.json", bytes.fromhex(ev["raw_hex"]))
        bins = list(hw.derive_counts(bytes.fromhex(ev["raw_hex"])))
        run._save_result(out, dict(height=1, basis=q.VACUUM, job_id=old.JOB_ID,
                                   outcome="PASS", hardware=False, counts=bins))
        bundle = dict(logical_qpy={str(b): bytes([b]).hex() for b in q.NEUTRAL},
                      transpiled_qpy={str(b): (b"executed-" + bytes([b])).hex() for b in q.NEUTRAL})
        return run._resume(old._runner_state(x, False), bundle, out, hardware=False)

    assert replay(False).denominator == (1, 0, 1)
    with pytest.raises(c.Reject) as err:
        replay(True)
    assert err.value.code == hw.PROVIDER


def test_new8_job_id_reuse_across_registrations():
    def mutator(case):
        case["events"][0]["registration"] = "0" * 64
    expect_reject(control_and_mutate(mutator), hw.JOURNAL)


def test_new9_noncanonical_samples_whitespace():
    """Extra whitespace in raw samples JSON. (Grok's original replaced "0x0", which the
    specimen does not contain, so the mutant was the unchanged control; Claude fixed it.)"""
    def mutator(case):
        raw = bytes.fromhex(case["events"][3]["raw_hex"])
        assert b'"0x3"' in raw
        raw = raw.replace(b'"0x3"', b'"0x3" ', 1)
        case["events"][3]["raw_hex"] = raw.hex()
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)
