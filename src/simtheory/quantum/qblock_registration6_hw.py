"""QRG6-HW/0.1: offline hardware-shaped admission, not provider attestation.

QRG6 synthetic admission and chain-5 wire formats are deliberately untouched.
The verifier and beacon/clock callbacks are trust inputs, not producer claims.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import struct
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from threading import RLock
from typing import Protocol, cast

from simtheory.ledger import H
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6 as r
from simtheory.quantum.qblock_beacon import BeaconDescriptor

POLICY = "C6H-POLICY"
REGISTRATION = "C6H-REGISTRATION"
BEACON = "C6H-BEACON"
PUBLICATION = "C6H-PUBLICATION"
PROSPECTIVE = "C6H-PROSPECTIVE"
JOURNAL = "C6H-JOURNAL"
ATTEMPT = "C6H-ATTEMPT"
CLOSE = "C6H-CLOSE"
BACKEND = "C6H-BACKEND"
JOB = "C6H-JOB"
CIRCUIT = "C6H-CIRCUIT"
SHOTS = "C6H-SHOTS"
TIMEOUT = "C6H-TIMEOUT"
PENDING = "C6H-PENDING"
UNRESOLVED = "C6H-UNRESOLVED"
PULSE = "C6H-PULSE"
Reject = c.Reject
_ZERO = "00" * 32
_JOB = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")
_BACKEND = re.compile(r"[a-z][a-z0-9_]{2,63}\Z")
_PREFIX = b"st-qb-c6h-log"


def need(ok: bool, code: str, detail: str = "") -> None:
    if not ok:
        raise Reject(code, detail)


def _u(x: object, maximum: int) -> bool:
    return type(x) is int and 0 <= x <= maximum


def _hex32(value: object) -> bool:
    return type(value) is str and re.fullmatch("[0-9a-f]{64}", value) is not None


def _json(data: object) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for key, value in pairs:
        need(key not in out, JOURNAL, "duplicate JSON member")
        out[key] = value
    return out


@dataclass(frozen=True, slots=True)
class HardwarePolicy:
    """Canonical policy bytes committed by the *original* QRG6 Registration.policy_digest."""

    experiment_id: bytes
    horizon: int
    backend_name: str
    transpiled_sha256: tuple[tuple[int, bytes], ...]
    shots: int = q.SHOTS
    max_attempts: int = 1
    timeout_seconds: int = 1800

    def to_bytes(self) -> bytes:
        need(type(self.experiment_id) is bytes and len(self.experiment_id) == 32 and any(self.experiment_id), POLICY)
        need(_u(self.horizon, c.U64_MAX) and self.horizon > 0, POLICY)
        need(type(self.backend_name) is str and _BACKEND.fullmatch(self.backend_name) is not None
             and self.backend_name != "synthetic", POLICY)
        need(_u(self.shots, c.U32_MAX) and self.shots == q.SHOTS, POLICY, "chain-5 fixes shots=4096")
        need(_u(self.max_attempts, 255) and self.max_attempts > 0, POLICY)
        need(_u(self.timeout_seconds, c.U32_MAX) and self.timeout_seconds > 0, POLICY)
        need(type(self.transpiled_sha256) is tuple and len(self.transpiled_sha256) == len(q.NEUTRAL), POLICY)
        basis_seen: list[int] = []
        raw = bytearray(b"QHW1" + struct.pack("<32sQIHI", self.experiment_id, self.horizon,
                                              self.shots, self.max_attempts, self.timeout_seconds))
        backend = self.backend_name.encode("ascii")
        raw += bytes([len(backend)]) + backend
        for entry in self.transpiled_sha256:
            need(type(entry) is tuple and len(entry) == 2, POLICY)
            basis, digest = entry
            need(type(basis) is int and type(digest) is bytes and len(digest) == 32, POLICY)
            basis_seen.append(basis)
            raw += bytes([basis]) + digest
        need(tuple(basis_seen) == q.NEUTRAL, POLICY, "all six neutral bases in canonical order")
        return bytes(raw)

    @classmethod
    def from_bytes(cls, raw: bytes) -> HardwarePolicy:
        need(type(raw) is bytes and raw.startswith(b"QHW1") and len(raw) >= 55, POLICY)
        try:
            eid, horizon, shots, maximum, timeout = struct.unpack_from("<32sQIHI", raw, 4)
            length = raw[54]
            need(3 <= length <= 64 and len(raw) == 55 + length + 33 * len(q.NEUTRAL), POLICY)
            backend = raw[55:55 + length].decode("ascii")
            offset = 55 + length
            entries = tuple((raw[offset + 33 * i], raw[offset + 33 * i + 1:offset + 33 * (i + 1)])
                            for i in range(len(q.NEUTRAL)))
            policy = cls(eid, horizon, backend, entries, shots, maximum, timeout)
            need(policy.to_bytes() == raw, POLICY)
            return policy
        except (UnicodeError, struct.error, IndexError) as exc:
            raise Reject(POLICY, "invalid hardware policy encoding") from exc

    def digest(self) -> bytes:
        return H(b"st-qb-c6-policy", self.to_bytes())


class OtsVerifier(Protocol):
    """Trusted offline Bitcoin/OTS verifier. Return conservative inclusion upper-bound Unix seconds.

    Implementation must verify exact 32-byte *source file* payload, .ots operation chain,
    Bitcoin Merkle inclusion, header chain/PoW and independently pinned chain tip.
    """

    def verify(self, registration_hash: bytes, ots: bytes, headers: bytes) -> int: ...


@dataclass(frozen=True, slots=True)
class TestOtsVerifier:
    """Deterministic, clearly non-Bitcoin test double. Refused in hardware mode."""

    upper_bound: int

    def verify(self, registration_hash: bytes, ots: bytes, headers: bytes) -> int:
        need(ots == b"TEST-OTS/1:" + registration_hash and headers == b"TEST-HEADERS/1", PUBLICATION)
        need(_u(self.upper_bound, c.U64_MAX), PUBLICATION)
        return self.upper_bound


@dataclass(frozen=True, slots=True)
class PublicationBundle:
    ots: bytes
    block_header_path: bytes
    pub6: bytes


def publication_event(
    registration: r.Registration,
    policy: HardwarePolicy,
    proof: PublicationBundle,
    verifier: OtsVerifier,
    pulse_time: Callable[[int], int],
) -> bytes:
    need(type(proof.ots) is bytes and type(proof.block_header_path) is bytes and type(proof.pub6) is bytes,
         PUBLICATION)
    need(bool(proof.ots) and bool(proof.block_header_path), PUBLICATION)
    try:
        upper = verifier.verify(registration.hash(), proof.ots, proof.block_header_path)
    except Reject:
        raise
    except Exception as exc:
        raise Reject(PUBLICATION, "offline verifier failure") from exc
    need(_u(upper, c.U64_MAX), PUBLICATION)
    try:
        before = pulse_time(registration.anchor_index)
        first = pulse_time(registration.start_pulse + registration.stride)
        last = pulse_time(registration.start_pulse + registration.stride * policy.horizon)
    except Exception as exc:
        raise Reject(PUBLICATION, "trusted pulse clock unavailable") from exc
    need(all(_u(t, c.U64_MAX) for t in (before, first, last)), PUBLICATION)
    need(before <= upper < first <= last, PROSPECTIVE, "Bitcoin inclusion bound must precede first pulse")
    log_id = H(b"st-qb-c6h-ots", registration.hash() + hashlib.sha256(proof.ots).digest()
               + hashlib.sha256(proof.block_header_path).digest())
    expected = r.PublicationEvidence(log_id, (upper, upper, upper, upper, first, last)).to_bytes(registration)
    need(proof.pub6 == expected, PUBLICATION, "PUB6 bytes disagree with verified OTS evidence")
    r.check_publication(registration, proof.pub6, frozenset({expected}))
    return expected


def make_test_publication(
    reg: r.Registration, policy: HardwarePolicy, upper_bound: int, clock: Callable[[int], int]
) -> PublicationBundle:
    """Test bundles must never be used for --hardware."""
    ots = b"TEST-OTS/1:" + reg.hash()
    headers = b"TEST-HEADERS/1"
    stub = PublicationBundle(ots, headers, b"")
    log_id = H(b"st-qb-c6h-ots", reg.hash() + hashlib.sha256(ots).digest() + hashlib.sha256(headers).digest())
    first = clock(reg.start_pulse + reg.stride)
    last = clock(reg.start_pulse + reg.stride * policy.horizon)
    pub = r.PublicationEvidence(log_id, (upper_bound,) * 4 + (first, last)).to_bytes(reg)
    result = PublicationBundle(stub.ots, stub.block_header_path, pub)
    publication_event(reg, policy, result, TestOtsVerifier(upper_bound), clock)
    return result


def journal_events(blob: bytes, registration_hash: bytes) -> list[dict[str, object]]:
    """Validate *entire* canonical newline-delimited, locally hash-chained event journal."""
    need(type(blob) is bytes and blob.endswith(b"\n") and bool(blob), JOURNAL)
    need(type(registration_hash) is bytes and len(registration_hash) == 32, JOURNAL)
    previous = _ZERO
    events: list[dict[str, object]] = []
    for line_number, line in enumerate(blob.splitlines()):
        try:
            parsed = json.loads(line, object_pairs_hook=_unique)
        except (ValueError, UnicodeError, TypeError) as exc:
            raise Reject(JOURNAL, f"bad JSON at {line_number}") from exc
        need(type(parsed) is dict, JOURNAL)
        obj = cast(dict[str, object], parsed)
        need(set(obj) == {"seq", "prev", "hash", "event"}, JOURNAL)
        need(obj["seq"] == line_number and type(obj["seq"]) is int, JOURNAL)
        need(obj["prev"] == previous and _hex32(obj["hash"]), JOURNAL)
        need(type(obj["event"]) is dict, JOURNAL)
        payload = cast(dict[str, object], obj["event"])
        digest = H(_PREFIX, bytes.fromhex(previous) + _json(payload)).hex()
        need(obj["hash"] == digest and line == _json(obj), JOURNAL, "hash or canonical serialization")
        previous = digest
        events.append(payload)
    need(bool(events) and events[0] == {"kind": "BEGIN", "registration": registration_hash.hex()}, JOURNAL)
    return events


def journal_add(blob: bytes, registration_hash: bytes, payload: dict[str, object]) -> bytes:
    """Pure journal append used by JournalFile and reproducible adversarial tests."""
    if blob:
        previous_events = journal_events(blob, registration_hash)
        seq = len(previous_events)
        last = cast(dict[str, object], json.loads(blob.splitlines()[-1]))
        previous = cast(str, last["hash"])
    else:
        need(payload == {"kind": "BEGIN", "registration": registration_hash.hex()}, JOURNAL)
        seq, previous = 0, _ZERO
    obj: dict[str, object] = {
        "seq": seq, "prev": previous,
        "hash": H(_PREFIX, bytes.fromhex(previous) + _json(payload)).hex(), "event": payload,
    }
    return blob + _json(obj) + b"\n"


class JournalFile:
    """One-writer durable append. Caller MUST provide external single-writer exclusion."""

    def __init__(self, path: Path, registration_hash: bytes) -> None:
        self.path = path
        self.registration_hash = registration_hash
        if path.exists():
            journal_events(path.read_bytes(), registration_hash)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            self.append({"kind": "BEGIN", "registration": registration_hash.hex()})

    def read(self) -> bytes:
        return self.path.read_bytes() if self.path.exists() else b""

    def append(self, payload: dict[str, object]) -> None:
        previous = self.read()
        new_blob = journal_add(previous, self.registration_hash, payload)
        # This code never silently overwrites existing bytes. The first fsync before
        # network submission is mandatory; a crash before receipt forbids retry.
        flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT
        fd = os.open(self.path, flags, 0o600)
        try:
            need(os.fstat(fd).st_size == len(previous), JOURNAL, "concurrent journal write")
            pending = memoryview(new_blob)[len(previous):]
            while pending:
                wrote = os.write(fd, pending)
                need(wrote > 0, JOURNAL, "short journal write")
                pending = pending[wrote:]
            os.fsync(fd)
        finally:
            os.close(fd)


def check_attempts(
    events: list[dict[str, object]], height: int, policy: HardwarePolicy,
    outer: bytes, rec: q.Record | None,
) -> None:
    """Every receipt on journal is exposed in CLOSE; no silent replacement or select-best."""
    intents: dict[int, dict[str, object]] = {}
    submitted: dict[int, str] = {}
    results: dict[int, dict[str, object]] = {}
    close: dict[str, object] | None = None
    prior_closed: set[int] = set()
    seen_jobs: set[str] = set()
    for event in events[1:]:
        kind = event.get("kind")
        h = cast(int, event.get("height"))
        need(type(h) is int and 1 <= h <= policy.horizon, JOURNAL)
        # Heights close in order, and no event may name a height other than the lowest open one
        # (Grok N5/N9, 2026-12-18: foreign-height SUBMITTED/CLOSE before height 1 were tolerated).
        need(h in prior_closed or h == len(prior_closed) + 1, JOURNAL,
             "journal event for a height that is neither closed nor the open one")
        n = cast(int, event.get("attempt"))
        if kind == "INTENT":
            need(h not in prior_closed and type(n) is int and 1 <= n <= policy.max_attempts, ATTEMPT)
            need(n not in intents if h == height else True, ATTEMPT)
            need(type(event.get("at")) is int and cast(int, event["at"]) >= 0, JOURNAL)
            if h == height:
                need(event.get("backend") == policy.backend_name and event.get("shots") == policy.shots, ATTEMPT)
                need(event.get("basis") in q.NEUTRAL, ATTEMPT)
                basis = cast(int, event["basis"])
                expected_digest = dict(policy.transpiled_sha256)[basis].hex()
                need(event.get("circuit_sha256") == expected_digest, ATTEMPT)
                intents[n] = event
        elif kind == "SUBMITTED":
            need(type(n) is int and type(event.get("job_id")) is str, JOURNAL)
            job = cast(str, event["job_id"])
            need(_JOB.fullmatch(job) is not None, JOB)
            need(job not in seen_jobs, ATTEMPT, "job ID already used in this journal")
            seen_jobs.add(job)
            need(h not in prior_closed, ATTEMPT)
            if h == height:
                need(n in intents and n not in submitted and job not in submitted.values(), ATTEMPT)
                submitted[n] = job
        elif kind == "RESULT":
            need(type(n) is int and event.get("outcome") in ("PASS", "FAIL", "TIMEOUT", "ERROR"), JOURNAL)
            need(type(event.get("at")) is int and cast(int, event["at"]) >= 0, JOURNAL)
            need(h not in prior_closed, ATTEMPT)
            if h == height:
                need(n in submitted and n not in results, ATTEMPT)
                results[n] = event
                elapsed = cast(int, event["at"]) - cast(int, intents[n]["at"])
                # A RESULT stamped before its INTENT is impossible for an honest runner (Codex P2, PR 79).
                need(elapsed >= 0, TIMEOUT, "RESULT time precedes INTENT time")
                need(elapsed <= policy.timeout_seconds
                     or event.get("outcome") in ("TIMEOUT", "ERROR"), TIMEOUT)
        elif kind == "CLOSE":
            need(type(event.get("jobs")) is list and type(event.get("outer_sha256")) is str, JOURNAL)
            need(h not in prior_closed and set(event) == {"kind", "height", "jobs", "outer_sha256", "result"}, CLOSE)
            prior_closed.add(h)
            if h == height:
                need(close is None, CLOSE)
                close = event
        else:
            raise Reject(JOURNAL, "unknown journal event")
    need(close is not None, CLOSE, "no closure of this height")
    assert close is not None  # narrowed for mypy; need() above already refused None
    kind = "REVEAL" if rec is not None else "FAIL"
    need(close["result"] == kind and close["outer_sha256"] == hashlib.sha256(outer).hexdigest(), CLOSE)
    need(close["jobs"] == [submitted[n] for n in sorted(submitted)], CLOSE, "every job ID must be disclosed")
    need(len(intents) <= policy.max_attempts and list(sorted(intents)) == list(range(1, len(intents) + 1)), ATTEMPT)
    need(set(submitted).issubset(intents) and set(results).issubset(submitted), ATTEMPT)
    if rec is not None:
        need(len(intents) == len(submitted) == len(results) == 1, ATTEMPT,
             "v0.1 REVEAL requires exactly one completed first attempt; multi-attempt results are FAIL")
        need(results[1]["outcome"] == "PASS", ATTEMPT)
        need(rec.job_id == submitted[1], JOB, "provider receipt must match the persisted submission")
        need(rec.input_basis == intents[1]["basis"], ATTEMPT)
    else:
        need(all(e["outcome"] != "PASS" for e in results.values()), ATTEMPT,
             "cannot discard a passing result and choose FAIL")


class HardwareRegistry:
    """Trusted verifier environment. Does NOT use QRG6's synthetic-only MemoryRegistry."""

    def __init__(
        self, descriptor: bytes, lookup: Callable[[int], bytes],
        clock: Callable[[int], int], pulse_status: Callable[[int], str],
        ots_verifier: OtsVerifier, *, test_mode: bool = False,
    ) -> None:
        self.descriptor = descriptor
        self.lookup = lookup
        self.clock = clock
        self.pulse_status = pulse_status
        self.ots_verifier = ots_verifier
        self.test_mode = test_mode
        self._ids: dict[bytes, bytes] = {}
        self._log: dict[tuple[bytes, int], bytes] = {}
        self._blocked: set[bytes] = set()
        self._lock = RLock()

    def open(
        self, raw: bytes, genesis: bytes, manifest: bytes,
        descriptor: bytes, policy_bytes: bytes, policy: HardwarePolicy,
        publication: PublicationBundle,
    ) -> HardwareChain:
        reg = r.Registration.from_bytes(raw)
        need(type(policy_bytes) is bytes and policy_bytes == policy.to_bytes()
             and policy.digest() == reg.policy_digest, POLICY)
        need(policy.horizon == reg.horizon and policy.experiment_id == reg.experiment_id, POLICY)
        need(reg.stride > 0 and 0 < reg.horizon <= (c.U64_MAX - reg.start_pulse) // reg.stride,
             REGISTRATION)
        g, m = r.inputs(genesis, manifest)
        need(g.hash() == reg.genesis_hash, REGISTRATION)
        need(m.shots == q.SHOTS and sorted(b for _, b, _ in m.circuits) == list(q.NEUTRAL), POLICY)
        need(type(descriptor) is bytes and descriptor == self.descriptor and
             H(b"st-qb-c6-beacon", descriptor) == reg.beacon_id, BEACON)
        try:
            BeaconDescriptor.from_bytes(descriptor)
        except c.BeaconAuthError as exc:
            raise Reject(BEACON) from exc
        need(reg.anchor_index < reg.start_pulse + reg.stride, REGISTRATION)
        core = c.Chain5.start(g, m, self.lookup, reg.start_pulse, reg.stride)
        try:
            need(core._resolve(reg.anchor_index) == reg.anchor_value, BEACON)
        except Reject as exc:
            if exc.code == c.R_BEACON_CONFLICT:
                self._blocked.add(reg.hash())
            raise Reject(BEACON) from exc
        need(self.test_mode or not isinstance(self.ots_verifier, TestOtsVerifier), PUBLICATION,
             "test OTS cannot authorize real hardware")
        need(self.test_mode or not policy.backend_name.startswith("fake_"), BACKEND,
             "fake backend cannot be admitted as IBM hardware")
        publication_event(reg, policy, publication, self.ots_verifier, self.clock)
        with self._lock:
            need(reg.hash() not in self._blocked, BEACON)
            self._ids.setdefault(reg.experiment_id, reg.hash())
            need(self._ids[reg.experiment_id] == reg.hash(), REGISTRATION, "experiment_id reused")
        return HardwareChain(self, reg, policy, core)

    def check(self, reg: r.Registration) -> None:
        with self._lock:
            need(self._ids.get(reg.experiment_id) == reg.hash(), REGISTRATION)
            need(reg.hash() not in self._blocked, BEACON)

    def close(self, reg: r.Registration, height: int, data: bytes) -> None:
        with self._lock:
            self.check(reg)
            key = (reg.hash(), height)
            self._log.setdefault(key, data)
            need(self._log[key] == data, CLOSE, "conflicting closure")


@dataclass(frozen=True, slots=True)
class HardwareChain:
    registry: HardwareRegistry
    registration: r.Registration
    policy: HardwarePolicy
    chain: c.Chain5

    @property
    def denominator(self) -> tuple[int, int, int]:
        return (self.chain.verified_blocks, self.chain.unverified_blocks,
                self.registration.horizon - self.chain.quantum_height)

    @property
    def identity(self) -> tuple[bytes, bytes]:
        return self.registration.hash(), self.chain.chain_tip

    def append(self, data: bytes, side: q.Sidecars | None, journal: bytes) -> HardwareChain:
        self.registry.check(self.registration)
        h = self.chain.quantum_height + 1
        need(h <= self.registration.horizon, REGISTRATION, "horizon exceeded")
        need(type(data) is bytes and len(data) >= 4, c.R_FORMAT)
        outer: c.RevealRec | c.FailRec
        rec: q.Record | None
        if data[:4] == b"QCR5":
            outer = c.RevealRec.from_bytes(data)
            if not isinstance(side, q.Sidecars) or type(side) is not q.Sidecars:
                raise Reject(c.R_SIDECAR)
            rec = q.Record.from_bytes(outer.record)
            need(rec.backend_name == self.policy.backend_name, BACKEND)
            need(_JOB.fullmatch(rec.job_id) is not None, JOB)
            need(rec.shots == self.policy.shots and sum(rec.counts) == self.policy.shots, SHOTS)
            need(rec.circuit_index == self.chain.basis, CIRCUIT, "circuit must match parent basis")
            digest = hashlib.sha256(side.executed).digest()
            need(digest == dict(self.policy.transpiled_sha256)[self.chain.basis], CIRCUIT)
            need(rec.executed_circuit_digest == H(q.P_EXECUTED, side.executed), CIRCUIT)
        elif data[:4] == b"QCF5":
            outer = c.FailRec.from_bytes(data)
            need(side is None, c.R_SIDECAR)
            need(outer.reason_code == 0, c.R_REASON)
            rec = None
        else:
            raise Reject(c.R_KIND)
        need(outer.height == h, c.R_HEIGHT)
        events = journal_events(journal, self.registration.hash())
        check_attempts(events, h, self.policy, data, rec)
        try:
            nxt = self.chain.append(data, side)
        except Reject as exc:
            if exc.code == c.R_BEACON_CONFLICT:
                self.registry._blocked.add(self.registration.hash())
            if exc.code == c.R_PULSE_MISSING:
                status = self.registry.pulse_status(self.chain.sel(h))
                if status == "PENDING":
                    raise Reject(PENDING, "authenticated pulse has not appeared") from exc
                if status == "UNRESOLVED":
                    self.registry._blocked.add(self.registration.hash())
                    raise Reject(UNRESOLVED, "authenticated beacon declares a permanent gap") from exc
                raise Reject(PULSE, "pulse absent, status not authenticated") from exc
            raise
        self.registry.close(self.registration, h, data)
        return HardwareChain(self.registry, self.registration, self.policy, nxt)


def close_event(height: int, result: str, outer: bytes, jobs: list[str]) -> dict[str, object]:
    need(result in ("REVEAL", "FAIL"), CLOSE)
    return {"kind": "CLOSE", "height": height, "result": result,
            "outer_sha256": hashlib.sha256(outer).hexdigest(), "jobs": jobs}
