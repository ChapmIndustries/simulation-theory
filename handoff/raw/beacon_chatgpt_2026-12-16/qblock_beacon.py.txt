"""Offline NIST v2 deployed-wire profile; no network or certificate discovery.

The caller supplies an independently approved descriptor AND registered ID.
RSA verifies pulse origin under its pinned key, not publication time,
entropy quality, certificate-path validity, or completeness of an archive.
"""
from __future__ import annotations

import json
import re
import struct
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha512
from hmac import compare_digest
from pathlib import Path
from types import MappingProxyType
from typing import cast

from simtheory.ledger import H
from simtheory.quantum.qblock_chain5 import (
    BeaconAuthError,
    BeaconConflict,
    PulseMissing,
)

P_BEACON6 = b"st-qb-c6-beacon"
BASE = "https://beacon.nist.gov/beacon/2.0"
LINKS = ("previous", "hour", "day", "month", "year")
U64_MAX = 2**64 - 1
MAX_FILE = 64 * 1024 * 1024
_SHA512_DI = bytes.fromhex("3051300d060960864801650304020305000440")
_DESC = struct.Struct("<4sIQQQ64sH")
_FIELDS = {
    "uri", "version", "cipherSuite", "period", "certificateId",
    "chainIndex", "pulseIndex", "timeStamp", "localRandomValue",
    "external", "listValues", "precommitmentValue", "statusCode",
    "signatureValue", "outputValue",
}


def _uint(x: object, bits: int) -> int:
    if type(x) is not int or not 0 <= x < 2**bits:
        raise BeaconAuthError("not an unsigned integer")
    return x


def _hex(x: object, size: int | None = None) -> bytes:
    if not isinstance(x, str) or not re.fullmatch(r"(?:[0-9a-fA-F]{2})+", x):
        raise BeaconAuthError("invalid hex")
    if size is not None and len(x) != 2 * size:
        raise BeaconAuthError("incorrect hex length")
    return bytes.fromhex(x)


def _obj(x: object, keys: set[str]) -> dict[str, object]:
    if not isinstance(x, dict) or set(x) != keys:
        raise BeaconAuthError("unexpected object fields")
    return cast(dict[str, object], x)


def _array(x: object) -> list[object]:
    if not isinstance(x, list):
        raise BeaconAuthError("not an array")
    return cast(list[object], x)


def _no_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise BeaconAuthError("duplicate JSON key")
        result[key] = value
    return result


def _frame(value: bytes) -> bytes:
    return len(value).to_bytes(4, "big") + value


@dataclass(frozen=True)
class BeaconDescriptor:
    """Profile BND1: fixed NIST deployment, one pinned RSA key, no rotation."""
    chain_index: int
    not_before: int
    not_after: int
    certificate_id: bytes
    modulus: int

    def to_bytes(self) -> bytes:
        chain = _uint(self.chain_index, 64)
        lo = _uint(self.not_before, 64)
        hi = _uint(self.not_after, 64)
        if chain == 0 or lo > hi:
            raise BeaconAuthError("bad descriptor bounds")
        if type(self.certificate_id) is not bytes or len(self.certificate_id) != 64:
            raise BeaconAuthError("bad certificate fingerprint")
        if type(self.modulus) is not int or self.modulus <= 0 or self.modulus.bit_length() not in (2048, 4096):
            raise BeaconAuthError("unsupported RSA modulus width")
        if self.modulus % 2 == 0:
            raise BeaconAuthError("even RSA modulus")
        n = self.modulus.to_bytes(self.modulus.bit_length() // 8, "big")
        return _DESC.pack(b"BND1", 1, chain, lo, hi, self.certificate_id, len(n)) + n

    @classmethod
    def from_bytes(cls, raw: bytes) -> BeaconDescriptor:
        if type(raw) is not bytes or len(raw) < _DESC.size:
            raise BeaconAuthError("bad descriptor framing")
        magic, version, chain, lo, hi, cert, width = _DESC.unpack_from(raw)
        if magic != b"BND1" or version != 1 or len(raw) != _DESC.size + width:
            raise BeaconAuthError("bad descriptor framing")
        if width not in (256, 512):
            raise BeaconAuthError("bad RSA width")
        desc = cls(chain, lo, hi, cert, int.from_bytes(raw[_DESC.size:], "big"))
        if desc.to_bytes() != raw:
            raise BeaconAuthError("noncanonical descriptor")
        return desc

    def beacon_id(self) -> bytes:
        return H(P_BEACON6, self.to_bytes())


def verify_signature(desc: BeaconDescriptor, message: bytes, signature: bytes) -> bool:
    """Strict RSASSA-PKCS1-v1_5 with SHA-512, public e=65537.

    Checks full EMSA block, not merely its suffix. No X.509 path validation:
    key, DER fingerprint, and bounds are independently approved together.
    No BLS implementation, no trust in producer assertions.
    """
    desc.to_bytes()
    n = desc.modulus
    k = n.bit_length() // 8
    if len(signature) != k:
        return False
    s = int.from_bytes(signature, "big")
    if s >= n:
        return False
    digest_info = _SHA512_DI + sha512(message).digest()
    pad = k - len(digest_info) - 3
    if pad < 8:
        return False
    expected = b"\x00\x01" + b"\xff" * pad + b"\x00" + digest_info
    actual = pow(s, 65537, n).to_bytes(k, "big")
    return compare_digest(actual, expected)


def _uri(chain: int, index: int) -> str:
    return f"{BASE}/chain/{chain}/pulse/{index}"


def _link_index(uri: object, chain: int) -> int:
    if not isinstance(uri, str):
        raise BeaconAuthError("bad link URI")
    m = re.fullmatch(re.escape(f"{BASE}/chain/{chain}/pulse/") + r"([1-9][0-9]{0,19})", uri)
    if m is None:
        raise BeaconAuthError("bad link URI")
    return _uint(int(m.group(1)), 64)


def _timestamp(x: object) -> tuple[str, int]:
    if not isinstance(x, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00\.000Z", x
    ):
        raise BeaconAuthError("bad UTC minute timestamp")
    try:
        dt = datetime.strptime(x, "%Y-%m-%dT%H:%M:00.000Z").replace(tzinfo=UTC)
        return x, int(dt.timestamp())
    except ValueError as exc:
        raise BeaconAuthError("invalid UTC calendar timestamp") from exc


@dataclass(frozen=True)
class _Pulse:
    index: int
    timestamp: str
    seconds: int
    local: bytes
    precommit: bytes
    refs: tuple[tuple[int, bytes], ...]
    status: int
    external_status: int
    external_source: bytes
    external_value: bytes
    output: bytes
    message: bytes
    signature: bytes


def _parse_pulse(x: object, desc: BeaconDescriptor) -> _Pulse:
    p = _obj(x, _FIELDS)
    chain = _uint(p["chainIndex"], 64)
    index = _uint(p["pulseIndex"], 64)
    if chain != desc.chain_index or index < 2 or p["uri"] != _uri(chain, index):
        raise BeaconAuthError("wrong pulse identity")
    if p["version"] != "2.0" or _uint(p["cipherSuite"], 32) != 0:
        raise BeaconAuthError("wrong protocol or cipher")
    if _uint(p["period"], 32) != 60000:
        raise BeaconAuthError("wrong period")
    cert = _hex(p["certificateId"], 64)
    if cert != desc.certificate_id:
        raise BeaconAuthError("certificate not pinned")
    stamp, seconds = _timestamp(p["timeStamp"])
    if not desc.not_before <= seconds <= desc.not_after:
        raise BeaconAuthError("timestamp outside approved key window")
    local = _hex(p["localRandomValue"], 64)
    ext = _obj(p["external"], {"sourceId", "statusCode", "value"})
    source = _hex(ext["sourceId"], 64)
    ext_status = _uint(ext["statusCode"], 32)
    ext_value = _hex(ext["value"], 64)
    links = _array(p["listValues"])
    if len(links) != len(LINKS):
        raise BeaconAuthError("wrong number of links")
    refs: list[tuple[int, bytes]] = []
    for kind, item in zip(LINKS, links, strict=True):
        row = _obj(item, {"uri", "type", "value"})
        if row["type"] != kind:
            raise BeaconAuthError("wrong link type/order")
        target = _link_index(row["uri"], chain)
        if target >= index or (kind == "previous" and target != index - 1):
            raise BeaconAuthError("wrong link target")
        refs.append((target, _hex(row["value"], 64)))
    precommit = _hex(p["precommitmentValue"], 64)
    status = _uint(p["statusCode"], 32)
    message = b"".join((
        _frame(_uri(chain, index).encode("ascii")), _frame(b"2.0"),
        (0).to_bytes(4, "big"), (60000).to_bytes(4, "big"),
        _frame(cert), chain.to_bytes(8, "big"), index.to_bytes(8, "big"),
        _frame(stamp.encode("ascii")), _frame(local), _frame(source),
        ext_status.to_bytes(4, "big"), _frame(ext_value),
        *(_frame(value) for _, value in refs), _frame(precommit),
        status.to_bytes(4, "big"),
    ))
    sig = _hex(p["signatureValue"], desc.modulus.bit_length() // 8)
    output = _hex(p["outputValue"], 64)
    if sha512(message + sig).digest() != output:
        raise BeaconAuthError("output hash mismatch")
    if not verify_signature(desc, message, sig):
        raise BeaconAuthError("invalid RSA signature")
    return _Pulse(index, stamp, seconds, local, precommit, tuple(refs), status,
                  ext_status, source, ext_value, output, message, sig)


def _normal(p: _Pulse) -> None:
    if p.status != 0 or p.external_status != 0 or any(p.external_source + p.external_value):
        raise BeaconAuthError("pulse outside normal-only profile")


def _check_links(pulses: Mapping[int, _Pulse]) -> None:
    """Verify each available adjacent pair; validate reachable skip targets.

    URI/type metadata is not signed; the five ordered hash values are.
    Unknown history before/in gaps of the archive remains unverified.
    """
    for i, p in sorted(pulses.items()):
        _normal(p)
        previous = pulses.get(i - 1)
        if previous is not None:
            if p.seconds - previous.seconds != 60:
                raise BeaconAuthError("non-normal time gap")
            if p.refs[0][1] != previous.output:
                raise BeaconAuthError("previous output mismatch")
            if sha512(p.local).digest() != previous.precommit:
                raise BeaconAuthError("precommitment mismatch")
        for target, value in p.refs:
            linked = pulses.get(target)
            if linked is not None and linked.output != value:
                raise BeaconAuthError("linked output mismatch")
        if previous is None:
            continue
        # If the previous timestamp is on a UTC bucket boundary, normal
        # minute spacing makes it the first pulse of that bucket.
        for j, width in enumerate((13, 10, 7, 4), start=1):
            bucket = previous.timestamp[:width]
            if previous.timestamp[width:] in (
                ":00:00.000Z", "T00:00:00.000Z",
                "-01T00:00:00.000Z", "-01-01T00:00:00.000Z",
            ):
                if p.refs[j] != (previous.index, previous.output):
                    raise BeaconAuthError("wrong boundary skip link")
            earlier = pulses.get(i - 2)
            if earlier is not None and earlier.timestamp[:width] == bucket:
                if p.refs[j] != previous.refs[j]:
                    raise BeaconAuthError("unstable skip link")
            target, _ = p.refs[j]
            linked = pulses.get(target)
            if linked is not None and linked.timestamp[:width] != bucket:
                raise BeaconAuthError("wrong skip bucket")


def _load(path: Path, desc: BeaconDescriptor, expected: bytes,
          first: int) -> dict[int, bytes]:
    if type(expected) is not bytes or len(expected) != 32 or desc.beacon_id() != expected:
        raise BeaconAuthError("descriptor does not match registration")
    if _uint(first, 64) < 2:
        raise BeaconAuthError("invalid first index")
    with path.open("rb") as handle:
        raw = handle.read(MAX_FILE + 1)
    if len(raw) > MAX_FILE:
        raise BeaconAuthError("evidence too large")
    try:
        root = _obj(json.loads(raw.decode("utf-8"), object_pairs_hook=_no_duplicates),
                    {"version", "beacon_id", "certificate_der", "pulses"})
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise BeaconAuthError("malformed evidence JSON") from exc
    if _uint(root["version"], 32) != 1 or _hex(root["beacon_id"], 32) != expected:
        raise BeaconAuthError("evidence descriptor mismatch")
    # DER is pinned by the independent policy, not trusted from the archive.
    if sha512(_hex(root["certificate_der"])).digest() != desc.certificate_id:
        raise BeaconAuthError("certificate DER fingerprint mismatch")
    pulses: dict[int, _Pulse] = {}
    for item in _array(root["pulses"]):
        p = _parse_pulse(item, desc)
        old = pulses.get(p.index)
        if old is not None:
            if old.output != p.output:
                raise BeaconConflict(f"two authenticated outputs at {p.index}")
            if old != p:
                raise BeaconAuthError("inconsistent duplicate metadata")
        pulses[p.index] = p
    _check_links(pulses)
    # A suffix after a missing index is not usable. Extra earlier archival
    # pulses may support link checks but are not returned by this adapter.
    verified: dict[int, bytes] = {}
    i = first
    while i in pulses:
        verified[i] = pulses[i].output
        i += 1
    return verified


@dataclass(frozen=True, init=False)
class BeaconAdapter:
    """Immutable offline snapshot; faults are raised on the lookup path.

    Any known conflict/authentication fault quarantines the entire snapshot.
    A missing file is an operational error, not PulseMissing.
    """
    _values: Mapping[int, bytes]
    _fault: tuple[type[Exception], str] | None

    def __init__(self, path: Path, descriptor: BeaconDescriptor,
                 expected_beacon_id: bytes, first_index: int) -> None:
        fault: tuple[type[Exception], str] | None = None
        try:
            values = _load(path, descriptor, expected_beacon_id, first_index)
        except (BeaconAuthError, BeaconConflict, OSError) as exc:
            values = {}
            fault = (type(exc), str(exc))
        object.__setattr__(self, "_values", MappingProxyType(values))
        object.__setattr__(self, "_fault", fault)

    def __call__(self, index: int) -> bytes:
        if self._fault is not None:
            kind, message = self._fault
            raise kind(message)
        _uint(index, 64)
        try:
            return self._values[index]
        except KeyError as exc:
            raise PulseMissing(f"no verified contiguous evidence for {index}") from exc
