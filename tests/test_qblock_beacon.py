"""Synthetic signed chains; the deliberately public test key is NOT NIST."""
from __future__ import annotations

import json
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from hashlib import sha512
from pathlib import Path
from typing import Any

from simtheory.quantum import qblock as qb
from simtheory.quantum.qblock_beacon import (
    BeaconAdapter,
    BeaconDescriptor,
    verify_signature,
)
from simtheory.quantum.qblock_chain5 import (
    BeaconAuthError,
    BeaconConflict,
    Chain5,
    PulseMissing,
    Reject,
)

# Test-only 2048-bit RSA key generated once with OpenSSL; never authorize it.
N = int(
    "be5dc0b2f6378869b7c0819b71bbb363ff2e62c9a2bcf98719640c56781863102"
    "de61f20a87419cb30a92fa36e216dfb3c59467b636c7d51bf41acf62837f34685"
    "1433d979901c1adb66aa76104a923667ee448be6f3cb8bcb08a70a51fe980fedc"
    "305306cbf6d0a781902fa51416c577b250091ee83920bdc7b8f44709357664803"
    "ea513b865a0b686c7ee53580da809af0f2822424fbe2cbc6820233e4827ed4bb"
    "26f70c3d9b5423e5349c406d2f0bf9cb73825a121e79f01ead68ce25d6e63cd"
    "93528b2f6a574ccd09f11f3176b786c9f85f3b5047f9d6a66877683a6429f918"
    "2553298799a2ff8c5153d5389bce5bc8d34f8467bb06dfb141859b2540607", 16
)
D = int(
    "0cfb9fe194ae034a127a1f5cbcff5f5713576dba244e5d796edf798188fda730ba"
    "7d7016d47fdcf27a9fe8dbd3bafbee05b06dcd57ae88e0a9935b7ad7de8c301"
    "70b627aace5565ef4efa5f218f8bcfe70e6864e41193a9c8ee37c2dbc01d6a"
    "512a94cabb3322afb37cd9ce260b37e58e29df104cfa84b14c8cf1add740cd87"
    "02d60e78b92cdbf7697d5e7d2861bfc9aed7061b9a919a2b1026c05191eb524"
    "48b9de00efa33828cfd259ab52c7a94d671fe96b8303aa31aa188e397acd4bfba"
    "cdd07bad08762f0622e2cd43fd0e78e0ba4f697390fae6c27aff98f0feb080ca"
    "6357adf3274ca588bd387c64bb2f0e1108949a82c67b22d61f3c08c391f64e461", 16
)
# Opaque synthetic certificate bytes. No certificate identity claim.
CERT = b"SYNTHETIC TEST ONLY"
DESC = BeaconDescriptor(77, 1700000000, 1800000000, sha512(CERT).digest(), N)
START = datetime(2026, 1, 1, 12, 58, tzinfo=UTC)
ZERO = "00" * 64
BASE = "https://beacon.nist.gov/beacon/2.0/chain/77/pulse/"


def sign(message: bytes) -> bytes:
    di = bytes.fromhex("3051300d060960864801650304020305000440") + sha512(message).digest()
    em = b"\x00\x01" + b"\xff" * (253 - len(di)) + b"\x00" + di
    return pow(int.from_bytes(em, "big"), D, N).to_bytes(256, "big")


def signed(p: dict[str, Any], override: bytes | None = None) -> dict[str, Any]:
    # Independent serializer rather than importing the verifier's internals.
    def frame(v: bytes) -> bytes:
        return len(v).to_bytes(4, "big") + v

    def hexfield(v: str) -> bytes:
        return frame(bytes.fromhex(v))

    z = (
        frame(p["uri"].encode()) + frame(p["version"].encode())
        + p["cipherSuite"].to_bytes(4, "big") + p["period"].to_bytes(4, "big")
        + hexfield(p["certificateId"]) + p["chainIndex"].to_bytes(8, "big")
        + p["pulseIndex"].to_bytes(8, "big") + frame(p["timeStamp"].encode())
        + hexfield(p["localRandomValue"]) + hexfield(p["external"]["sourceId"])
        + p["external"]["statusCode"].to_bytes(4, "big")
        + hexfield(p["external"]["value"])
        + b"".join(hexfield(r["value"]) for r in p["listValues"])
        + hexfield(p["precommitmentValue"]) + p["statusCode"].to_bytes(4, "big")
    )
    signature = sign(z) if override is None else override
    p["signatureValue"] = signature.hex()
    p["outputValue"] = sha512(z + signature).hexdigest()
    return p


def fixture() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for i in range(100, 104):
        prior = out[-1] if out else None
        prev = (i - 1, prior["outputValue"] if prior else "ab" * 64)
        hour = (102, out[2]["outputValue"]) if i == 103 else (90, "cd" * 64)
        targets = [prev, hour, (80, "ef" * 64), (70, "12" * 64), (60, "34" * 64)]
        p = {
            "uri": BASE + str(i), "version": "2.0", "cipherSuite": 0, "period": 60000,
            "certificateId": DESC.certificate_id.hex(), "chainIndex": 77, "pulseIndex": i,
            "timeStamp": (START + timedelta(minutes=i - 100)).strftime("%Y-%m-%dT%H:%M:00.000Z"),
            "localRandomValue": bytes([i]).hex() * 64,
            "precommitmentValue": sha512(bytes([i + 1]) * 64).hexdigest(),
            "external": {"sourceId": ZERO, "statusCode": 0, "value": ZERO},
            "statusCode": 0,
            "listValues": [
                {"type": kind, "uri": BASE + str(j), "value": value}
                for kind, (j, value) in zip(("previous", "hour", "day", "month", "year"), targets)
            ],
        }
        out.append(signed(p))
    return out


class BeaconTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "evidence.json"
        self.pulses = fixture()

    def adapter(self, pulses: list[dict[str, Any]] | None = None,
                **overrides: object) -> BeaconAdapter:
        root: dict[str, object] = {
            "version": 1,
            "beacon_id": DESC.beacon_id().hex(),
            "certificate_der": CERT.hex(),
            "pulses": self.pulses if pulses is None else pulses,
        }
        root.update(overrides)
        self.path.write_text(json.dumps(root), encoding="utf-8")
        return BeaconAdapter(self.path, DESC, DESC.beacon_id(), 100)

    def test_descriptor_and_signature(self) -> None:
        self.assertEqual(DESC, BeaconDescriptor.from_bytes(DESC.to_bytes()))
        self.assertTrue(verify_signature(DESC, b"a", sign(b"a")))
        self.assertFalse(verify_signature(DESC, b"b", sign(b"a")))
        self.assertFalse(verify_signature(DESC, b"a", N.to_bytes(256, "big")))
        self.assertFalse(verify_signature(DESC, b"a", b"\x01"))
        with self.assertRaises(BeaconAuthError):
            BeaconDescriptor.from_bytes(DESC.to_bytes() + b"\x00")

    def test_valid_and_immutable(self) -> None:
        a = self.adapter(list(reversed(self.pulses)) + [self.pulses[0]])
        self.path.unlink()
        for p in self.pulses:
            self.assertEqual(a(p["pulseIndex"]), bytes.fromhex(p["outputValue"]))
        with self.assertRaises(PulseMissing):
            a(104)

    def test_missing_gap(self) -> None:
        a = self.adapter([self.pulses[0], self.pulses[2], self.pulses[3]])
        self.assertEqual(a(100), bytes.fromhex(self.pulses[0]["outputValue"]))
        for index in (101, 102, 103):
            with self.assertRaises(PulseMissing):
                a(index)

    def test_missing_first(self) -> None:
        a = self.adapter(self.pulses[1:])
        with self.assertRaises(PulseMissing):
            a(101)

    def test_tampered_output(self) -> None:
        self.pulses[1]["outputValue"] = ZERO
        with self.assertRaises(BeaconAuthError):
            self.adapter()(100)

    def test_tampered_signed_field(self) -> None:
        self.pulses[1]["localRandomValue"] = ZERO
        with self.assertRaises(BeaconAuthError):
            self.adapter()(101)

    def test_signed_conflict(self) -> None:
        alternative = dict(self.pulses[1], precommitmentValue=ZERO)
        signed(alternative)
        with self.assertRaises(BeaconConflict):
            self.adapter(self.pulses + [alternative])(100)

    def test_unsigned_conflict_is_auth_failure(self) -> None:
        alternative = dict(self.pulses[1], outputValue=ZERO)
        with self.assertRaises(BeaconAuthError):
            self.adapter(self.pulses + [alternative])(100)

    def test_signed_bad_precommit(self) -> None:
        self.pulses[1]["localRandomValue"] = ZERO
        signed(self.pulses[1])
        with self.assertRaises(BeaconAuthError):
            self.adapter(self.pulses[:2])(101)

    def test_signed_bad_previous(self) -> None:
        self.pulses[1]["listValues"][0]["value"] = ZERO
        signed(self.pulses[1])
        with self.assertRaises(BeaconAuthError):
            self.adapter(self.pulses[:2])(101)

    def test_signed_bad_skip_boundary(self) -> None:
        self.pulses[3]["listValues"][1] = {
            "type": "hour", "uri": BASE + "90", "value": "cd" * 64
        }
        signed(self.pulses[3])
        with self.assertRaises(BeaconAuthError):
            self.adapter()(103)

    def test_signed_bad_status(self) -> None:
        self.pulses[0]["statusCode"] = 2
        signed(self.pulses[0])
        with self.assertRaises(BeaconAuthError):
            self.adapter(self.pulses[:1])(100)

    def test_wrong_descriptor_or_certificate(self) -> None:
        self.adapter()
        with self.assertRaises(BeaconAuthError):
            BeaconAdapter(self.path, DESC, bytes(32), 100)(100)
        with self.assertRaises(BeaconAuthError):
            self.adapter(certificate_der="ab")(100)
        with self.assertRaises(BeaconAuthError):
            self.adapter(beacon_id="00" * 32)(100)

    def test_duplicate_json_keys(self) -> None:
        self.adapter()
        raw = self.path.read_text()
        self.path.write_text(raw.replace('"version": 1', '"version": 1, "version": 1', 1))
        with self.assertRaises(BeaconAuthError):
            BeaconAdapter(self.path, DESC, DESC.beacon_id(), 100)(100)

    def test_bad_types(self) -> None:
        self.pulses[0]["pulseIndex"] = True
        with self.assertRaises(BeaconAuthError):
            self.adapter()(100)

    def test_rehashed_forgery(self) -> None:
        signed(self.pulses[0], bytes(256))
        with self.assertRaisesRegex(BeaconAuthError, "invalid RSA signature"):
            self.adapter()(100)

    def test_chain5_mapping(self) -> None:
        manifest = qb.Manifest(())
        genesis = qb.Genesis(bytes(32), manifest.digest(), bytes(32))
        alternative = signed(dict(self.pulses[0], precommitmentValue=ZERO))
        cases = [
            (self.adapter([]), "C5-PULSE-MISSING"),
            (self.adapter([self.pulses[0], alternative]), "C5-BEACON-CONFLICT"),
            (self.adapter(certificate_der="ab"), "C5-BEACON-AUTH"),
        ]
        self.path.unlink()
        cases.append((BeaconAdapter(self.path, DESC, DESC.beacon_id(), 100), "C5-BEACON-ERROR"))
        for adapter, code in cases:
            chain = Chain5.start(genesis, manifest, adapter, 99, 1)
            with self.assertRaises(Reject) as ctx:
                chain.append_fail()
            self.assertEqual(ctx.exception.code, code)
        chain = Chain5.start(genesis, manifest, self.adapter(), 99, 1)
        advanced = chain.append_fail()
        self.assertEqual(advanced.quantum_height, 1)

    def test_missing_file_operational(self) -> None:
        with self.assertRaises(FileNotFoundError):
            BeaconAdapter(self.path, DESC, DESC.beacon_id(), 100)(100)


if __name__ == "__main__":
    unittest.main()
