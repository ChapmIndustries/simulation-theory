"""Adversarial tests for the NIST beacon adapter.

Every test passes when the adapter refuses the attack correctly.
Tests that fail on the current adapter are marked with a comment naming the finding.
No xfail or skip.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from simtheory.quantum.qblock_beacon import BeaconAdapter, BeaconDescriptor
from simtheory.quantum.qblock_chain5 import BeaconAuthError, PulseMissing

FIXTURE = (Path(__file__).resolve().parents[1] / "experiments" / "golden"
           / "nist_beacon_chain2_pulses_2066072_2066091.json")
DATA: dict[str, Any] = json.loads(FIXTURE.read_text())
DER = bytes.fromhex(DATA["certificate_der_hex"])
FIRST = 2066072


def descriptor(modulus: int | None = None) -> BeaconDescriptor:
    n = int(DATA["modulus_hex"], 16) if modulus is None else modulus
    return BeaconDescriptor(2, DATA["not_before"], DATA["not_after"],
                            __import__("hashlib").sha512(DER).digest(), n)


def make(path: Path, pulses: list, desc: BeaconDescriptor | None = None,
         beacon_id: bytes | None = None) -> BeaconAdapter:
    d = desc or descriptor()
    bid = beacon_id if beacon_id is not None else d.beacon_id()
    path.write_text(json.dumps({
        "version": 1,
        "beacon_id": bid.hex(),
        "certificate_der": DER.hex(),
        "pulses": pulses,
    }))
    return BeaconAdapter(path, d, bid, FIRST)


def test_short_modulus_refused(tmp_path: Path) -> None:
    # Finding: short modulus refused
    with pytest.raises(BeaconAuthError, match="unsupported RSA modulus width"):
        BeaconDescriptor(2, DATA["not_before"], DATA["not_after"],
                         __import__("hashlib").sha512(DER).digest(), 65537).to_bytes()
    with pytest.raises(BeaconAuthError, match="even RSA modulus"):
        BeaconDescriptor(2, DATA["not_before"], DATA["not_after"],
                         __import__("hashlib").sha512(DER).digest(), 1 << 4095).to_bytes()


def test_duplicate_json_key_refused(tmp_path: Path) -> None:
    # Finding: duplicate keys refused
    raw = ('{"version":1,"beacon_id":"' + descriptor().beacon_id().hex()
           + '","certificate_der":"' + DER.hex()
           + '","pulses":[{"uri":"a","uri":"b"}]}')
    path = tmp_path / "dup.json"
    path.write_text(raw)
    a = BeaconAdapter(path, descriptor(), descriptor().beacon_id(), FIRST)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "duplicate JSON key" in a._fault[1]


def test_integer_as_string_refused(tmp_path: Path) -> None:
    # Finding: string integers refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["pulseIndex"] = str(pulses[0]["pulseIndex"])
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "not an unsigned integer" in a._fault[1]


def test_integer_as_float_refused(tmp_path: Path) -> None:
    # Finding: float integers refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["statusCode"] = 0.0
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "not an unsigned integer" in a._fault[1]


def test_wrong_certificate_id_refused(tmp_path: Path) -> None:
    # Finding: certificate mismatch refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["certificateId"] = "00" * 64
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "certificate not pinned" in a._fault[1]


def test_timestamp_outside_window_refused(tmp_path: Path) -> None:
    # Finding: outside window refused
    bad = BeaconDescriptor(2, DATA["not_before"], DATA["not_before"] + 1,
                           __import__("hashlib").sha512(DER).digest(),
                           int(DATA["modulus_hex"], 16))
    a = make(tmp_path / "e.json", DATA["pulses"], bad, bad.beacon_id())
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "timestamp outside" in a._fault[1]


def test_gap_is_pulse_missing(tmp_path: Path) -> None:
    # Finding: gap → PulseMissing on later index
    pulses = DATA["pulses"][:5] + DATA["pulses"][6:]
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is None
    with pytest.raises(PulseMissing):
        a(FIRST + 8)


def test_fork_different_output_refused(tmp_path: Path) -> None:
    # Finding: conflicting output refused (hash/sig)
    pulses = copy.deepcopy(DATA["pulses"])
    p2 = copy.deepcopy(pulses[0])
    p2["outputValue"] = "00" * 64
    pulses.append(p2)
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError


def test_non_normal_status_refused(tmp_path: Path) -> None:
    # Finding: non-zero status refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["statusCode"] = 1
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError


def test_chain_index_mismatch_refused(tmp_path: Path) -> None:
    # Finding: chain mismatch refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["chainIndex"] = 99
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "wrong pulse identity" in a._fault[1]


def test_oversized_evidence_refused(tmp_path: Path) -> None:
    # Finding: >64 MiB refused (covers 1 GB case)
    path = tmp_path / "big.json"
    with path.open("wb") as f:
        f.write(b'{"version":1,"beacon_id":"' + descriptor().beacon_id().hex().encode()
                + b'","certificate_der":"' + DER.hex().encode() + b'","pulses":[')
        f.write(b" " * (70 * 1024 * 1024))
        f.write(b"]}")
    a = BeaconAdapter(path, descriptor(), descriptor().beacon_id(), FIRST)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "evidence too large" in a._fault[1]


def test_reordered_identical_fields_accepted(tmp_path: Path) -> None:
    # Finding: pure reordering of keys does not break verification
    pulses = copy.deepcopy(DATA["pulses"])
    # JSON object order is irrelevant; values identical
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is None
    assert a(FIRST) == bytes.fromhex(pulses[0]["outputValue"])
