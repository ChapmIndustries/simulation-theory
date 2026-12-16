"""The beacon adapter against twenty real NIST Randomness Beacon pulses.

The fixture holds pulses 2066072 to 2066091 of chain 2 with the certificate
that signed them. The adapter checks every RSA signature, output hash and
link offline. This shows the verifier works on real data. It does not show
that a block was committed before its pulse was published.
"""
from __future__ import annotations

import copy
import json
from hashlib import sha512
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
    return BeaconDescriptor(2, DATA["not_before"], DATA["not_after"], sha512(DER).digest(), n)


def adapter(tmp_path: Path, pulses: list[dict[str, Any]],
            desc: BeaconDescriptor | None = None) -> BeaconAdapter:
    d = desc or descriptor()
    path = tmp_path / "evidence.json"
    path.write_text(json.dumps({"version": 1, "beacon_id": d.beacon_id().hex(),
                                "certificate_der": DER.hex(), "pulses": pulses}))
    return BeaconAdapter(path, d, d.beacon_id(), FIRST)


def flipped(value: str) -> str:
    return value[:10] + ("0" if value[10] != "0" else "1") + value[11:]


def test_certificate_is_the_one_the_pulses_name() -> None:
    assert len(DATA["pulses"]) == 20
    assert {p["certificateId"] for p in DATA["pulses"]} == {sha512(DER).hexdigest()}
    assert int(DATA["modulus_hex"], 16).bit_length() == 4096


def test_all_twenty_real_pulses_verify(tmp_path: Path) -> None:
    a = adapter(tmp_path, DATA["pulses"])
    for p in DATA["pulses"]:
        assert a(p["pulseIndex"]) == bytes.fromhex(p["outputValue"])


@pytest.mark.parametrize("field", ["localRandomValue", "outputValue", "signatureValue",
                                   "precommitmentValue", "timeStamp"])
def test_a_changed_field_is_refused(tmp_path: Path, field: str) -> None:
    pulses = copy.deepcopy(DATA["pulses"])
    old = pulses[5][field]
    pulses[5][field] = old.replace(":15:", ":16:") if field == "timeStamp" else flipped(old)
    assert pulses[5][field] != old
    with pytest.raises(BeaconAuthError):
        a = adapter(tmp_path, pulses)
        a(FIRST + 5)


def test_a_wrong_key_is_refused(tmp_path: Path) -> None:
    wrong = descriptor(int(DATA["modulus_hex"], 16) + 2)
    with pytest.raises(BeaconAuthError):
        a = adapter(tmp_path, DATA["pulses"], wrong)
        a(FIRST)


def test_a_gap_in_the_evidence_is_a_missing_pulse(tmp_path: Path) -> None:
    pulses = copy.deepcopy(DATA["pulses"])
    del pulses[7]
    with pytest.raises(PulseMissing):
        a = adapter(tmp_path, pulses)
        a(FIRST + 8)
