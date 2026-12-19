"""Attack tests for QRG6-HW/0.2 (fourth round). New attacks on qblock_registration6_hw.py.

Written by Grok. Control admits first; survivors marked @pytest.mark.xfail(strict=True).
(Reconstructed by Claude from the Grok chat page text; indentation restored by hand.)
"""
from __future__ import annotations

import copy
from dataclasses import replace
from hashlib import sha256
from typing import Any

import pytest

from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6_hw as hw
from tests import test_qblock_registration6_hw as old
from tests.test_qrg6_hw_provenance import specimen


def control_and_mutate(mutator):
    ctrl = specimen()
    assert load(ctrl).denominator == (1, 0, 1)
    mut = copy.deepcopy(ctrl)
    mutator(mut)
    return mut


def load(case: dict[str, Any]) -> hw.HardwareChain:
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


def test_r4_1_uppercase_sample_hex():
    """Uppercase 0X in sample should be rejected by derive_counts regex."""
    def mutator(case):
        raw = bytes.fromhex(case["events"][3]["raw_hex"])
        raw = raw.replace(b'"0x3"', b'"0X3"', 1)
        case["events"][3]["raw_hex"] = raw.hex()
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)


def test_r4_3_provider_created_too_early():
    """Provider 'created' timestamp before RESULT window."""
    def mutator(case):
        meta = case["events"][3]["record"]
        meta["created"] = "1969-12-31T23:59:59Z"
        case["side"] = replace(case["side"], calibration=hw.encode(meta))
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)


def test_r4_4_job_id_invalid_chars():
    """Job ID with invalid character."""
    def mutator(case):
        case["events"][2]["job_id"] = "bad job!"
    expect_reject(control_and_mutate(mutator), hw.JOB)


def test_r4_5_samples_len_not_shots():
    """Wrong number of samples in provider JSON."""
    def mutator(case):
        raw = bytes.fromhex(case["events"][3]["raw_hex"])
        data = hw.parse(raw[:-1], hw.PROVIDER)
        data["results"][0]["data"]["c"]["samples"].append("0x0")
        new_raw = hw.encode(data) + b"\n"
        case["events"][3]["raw_hex"] = new_raw.hex()
        meta = case["events"][3]["record"]
        meta["raw_sha256"] = sha256(new_raw).hexdigest()
        case["side"] = replace(case["side"], calibration=hw.encode(meta))
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)


def test_r4_6_close_result_says_fail():
    """CLOSE result FAIL while outer is a REVEAL record."""
    def mutator(case):
        case["events"][-1]["result"] = "FAIL"
    expect_reject(control_and_mutate(mutator), hw.CLOSE)


def test_r4_7_negative_elapsed():
    """RESULT timestamp before INTENT."""
    def mutator(case):
        case["events"][4]["at"] = case["events"][1]["at"] - 5
    expect_reject(control_and_mutate(mutator), hw.TIMEOUT)


def test_r4_8_missing_provider_for_pass():
    """Remove PROVIDER event for a PASS result (version 2 requires it)."""
    def mutator(case):
        del case["events"][3]
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)


def test_r4_survivor_extra_intent_field():
    """Survived in Grok's run (extra INTENT key admitted); killed by closed per-kind key sets."""
    def mutator(case):
        case["events"][1]["extra"] = "injected"
    expect_reject(control_and_mutate(mutator), hw.ATTEMPT)


def test_r4_9_raw_hex_non_canonical_length():
    """raw_hex with uppercase letters (non-canonical hex encoding)."""
    def mutator(case):
        wire = case["events"][3]["raw_hex"]
        case["events"][3]["raw_hex"] = wire.upper()
    expect_reject(control_and_mutate(mutator), hw.PROVIDER)
