"""Offline QRG6-HW/0.2. QHW1 is reserved for legacy test vectors."""
from __future__ import annotations

import json
import math
import os
import re
import struct
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from threading import RLock
from typing import Any, Protocol, cast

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
PROVIDER = "C6H-PROVIDER-RECORD"
DUAL = "C6H-DUAL-ANCHOR"
AUDITOR = "C6H-AUDITOR"
NOISE = "C6H-NOISE-GATE"
Reject = c.Reject
Event = dict[str, Any]
Clock = Callable[[int], int]
VerifyLog = Callable[[bytes, bytes, bytes], int]
VerifyAudit = Callable[[bytes, bytes], bool]
JOB_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
HEADER = struct.Struct("<4s32sQIHIB")


def need(ok: bool, code: str, detail: str = "") -> None:
    if not ok:
        raise Reject(code, detail)


def uint(x: object, limit: int = c.U64_MAX) -> bool:
    return type(x) is int and 0 <= x <= limit


def encode(x: object) -> bytes:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def parse(raw: bytes, code: str) -> Event:
    def unique(pairs: list[tuple[str, object]]) -> Event:
        result = dict(pairs)
        need(len(result) == len(pairs), code)
        return result

    try:
        obj = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
        need(type(obj) is dict, code)
        encode(obj)
        return cast(Event, obj)
    except (ValueError, RecursionError, TypeError) as exc:
        raise Reject(code, "invalid JSON") from exc


@dataclass(frozen=True, slots=True)
class HardwarePolicy:
    experiment_id: bytes
    horizon: int
    backend_name: str
    transpiled_sha256: tuple[tuple[int, bytes], ...]
    shots: int = q.SHOTS
    max_attempts: int = 1
    timeout_seconds: int = 1800
    version: int = 1

    def to_bytes(self) -> bytes:
        eid, name = self.experiment_id, self.backend_name
        need(type(eid) is bytes and len(eid) == 32 and any(eid), POLICY)
        need(uint(self.version, 2) and self.version > 0, POLICY)
        need(uint(self.horizon) and self.horizon > 0, POLICY)
        need(type(name) is str and re.fullmatch("[a-z][a-z0-9_]{2,63}", name) is not None
             and name != "synthetic", POLICY)
        need(uint(self.shots) and self.shots == q.SHOTS, POLICY)
        need(uint(self.max_attempts, 255) and self.max_attempts > 0, POLICY)
        need(uint(self.timeout_seconds, c.U32_MAX) and self.timeout_seconds > 0, POLICY)
        entries = self.transpiled_sha256
        need(type(entries) is tuple and len(entries) == len(q.NEUTRAL), POLICY)
        raw = HEADER.pack(f"QHW{self.version}".encode(), eid, self.horizon, self.shots,
                          self.max_attempts, self.timeout_seconds, len(name)) + name.encode()
        for b, pair in zip(q.NEUTRAL, entries, strict=True):
            need(type(pair) is tuple and len(pair) == 2, POLICY)
            k, digest = pair
            need(type(k) is int and k == b and type(digest) is bytes and len(digest) == 32, POLICY)
            raw += bytes([b]) + digest
        return raw

    @classmethod
    def from_bytes(cls, raw: bytes) -> HardwarePolicy:
        need(type(raw) is bytes and len(raw) >= HEADER.size, POLICY)
        magic, eid, h, s, n, t, size = HEADER.unpack_from(raw)
        end = HEADER.size + size
        need(magic in (b"QHW1", b"QHW2") and len(raw) == end + 33 * len(q.NEUTRAL), POLICY)
        need(raw[HEADER.size:end].isascii(), POLICY)
        entries = tuple(struct.iter_unpack("<B32s", raw[end:]))
        p = cls(eid, h, raw[HEADER.size:end].decode(), entries, s, n, t, int(magic[-1:]))
        need(p.to_bytes() == raw, POLICY)
        return p

    def digest(self) -> bytes:
        return H(b"st-qb-c6-policy", self.to_bytes())


class OtsVerifier(Protocol):
    def verify(self, registration_hash: bytes, ots: bytes, headers: bytes) -> int:
        raise NotImplementedError


@dataclass(frozen=True, slots=True)
class TestOtsVerifier:
    upper_bound: int

    def verify(self, registration_hash: bytes, ots: bytes, headers: bytes) -> int:
        need(ots == b"TEST-OTS/1:" + registration_hash and headers == b"TEST-HEADERS/1", PUBLICATION)
        return self.upper_bound

    def log(self, digest: bytes, entry: bytes, token: bytes) -> int:
        need(entry == b"TEST-REKOR2:" + digest and token == b"TEST-TSA:" + entry, DUAL)
        return self.upper_bound


@dataclass(frozen=True, slots=True)
class PublicationBundle:
    ots: bytes
    block_header_path: bytes
    pub6: bytes
    rekor: bytes = b""
    tsa: bytes = b""


def verify_publication(reg: r.Registration, p: HardwarePolicy, proof: PublicationBundle,
                verifier: OtsVerifier, clock: Clock, log: VerifyLog | None) -> tuple[bytes, int]:
    digest = reg.hash()
    parts = [proof.ots, proof.block_header_path]
    need(all(type(x) is bytes and x for x in parts), PUBLICATION)
    try:
        t = verifier.verify(digest, *parts)
        start = clock(reg.anchor_index)
        first = clock(reg.start_pulse + reg.stride)
        last = clock(reg.start_pulse + reg.stride * p.horizon)
    except Exception as exc:
        raise Reject(PUBLICATION) from exc
    need(all(uint(x) for x in (start, first, last, t)), PUBLICATION)
    need(start <= t < first <= last, PROSPECTIVE)
    domain = b"st-qb-c6h-ots"
    if p.version == 2:
        if log is None:
            raise Reject(DUAL)
        parts.extend((proof.rekor, proof.tsa))
        need(all(type(x) is bytes and x for x in parts), DUAL)
        try:
            u = log(digest, proof.rekor, proof.tsa)
        except Exception as exc:
            raise Reject(DUAL) from exc
        need(uint(u) and start <= u < first, DUAL)
        t = max(t, u)
        domain = b"st-qb-c6h-dual"
    log_id = H(domain, digest + b"".join(sha256(x).digest() for x in parts))
    return r.PublicationEvidence(log_id, (t, t, t, t, first, last)).to_bytes(reg), t


def make_test_publication(reg: r.Registration, policy: HardwarePolicy, upper_bound: int,
                          clock: Clock) -> PublicationBundle:
    v = TestOtsVerifier(upper_bound)
    entry = b"TEST-REKOR2:" + reg.hash()
    proof = PublicationBundle(b"TEST-OTS/1:" + reg.hash(), b"TEST-HEADERS/1", b"", entry, b"TEST-TSA:" + entry)
    return replace(proof, pub6=verify_publication(reg, policy, proof, v, clock, v.log)[0])


def derive_counts(raw: bytes) -> tuple[int, ...]:
    """IBM plain Sampler JSON, one scalar PUB, register c, unsigned four-bit words."""
    need(type(raw) is bytes and 0 < len(raw) <= 4194304, PROVIDER)
    pubs: Any = parse(raw, PROVIDER).get("results")
    need(type(pubs) is list and len(pubs) == 1 and type(pubs[0]) is dict, PROVIDER)
    data = pubs[0].get("data")
    need(type(data) is dict and set(data) == {"c"} and type(data["c"]) is dict, PROVIDER)
    reg = data["c"]
    samples = reg.get("samples")
    need(type(samples) is list and len(samples) == q.SHOTS, PROVIDER)
    need(type(reg.get("num_bits", 4)) is int and reg.get("num_bits", 4) == 4, PROVIDER)
    bins = [0] * 16
    for x in samples:
        need(type(x) is str and re.fullmatch("0x0?[0-9a-fA-F]", x) is not None, PROVIDER)
        bins[int(x, 16)] += 1
    return tuple(bins)


def instant(x: object) -> int:
    if type(x) is not str:
        raise Reject(PROVIDER)
    m = re.fullmatch(r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:\.([0-9]{1,9}))?(?:Z|\+00:00)", x)
    if not m:
        raise Reject(PROVIDER)
    try:
        dt = datetime.fromisoformat(m[1] + "+00:00")
        return int(dt.timestamp()) * 10**9 + int((m[2] or "").ljust(9, "0"))
    except (ValueError, OverflowError, OSError) as exc:
        raise Reject(PROVIDER) from exc


def provider(event: Event, job: str, p: HardwarePolicy, begin: int, end: int) -> tuple[int, ...]:
    meta: Any = event.get("record")
    need(type(meta) is dict and set(meta) == {
        "job_id", "backend", "private", "calibration_id", "created", "running", "finished",
        "quantum_seconds", "raw_sha256", "parser"
    }, PROVIDER)
    need(meta["job_id"] == job and meta["backend"] == p.backend_name and meta["private"] is False, PROVIDER)
    cal = meta["calibration_id"]
    need(type(cal) is str and 0 < len(cal) <= 256 and cal.strip() == cal and cal.isprintable(), PROVIDER)
    seconds = meta["quantum_seconds"]
    need(type(seconds) in (int, float) and 0 < seconds < math.inf, PROVIDER)
    a, b, d = (instant(meta[k]) for k in ("created", "running", "finished"))
    need(begin * 10**9 <= a <= b <= d < (end + 1) * 10**9, PROVIDER)
    wire: Any = event.get("raw_hex")
    need(type(wire) is str and len(wire) <= 8388608, PROVIDER)
    try:
        raw = bytes.fromhex(wire)
    except ValueError as exc:
        raise Reject(PROVIDER) from exc
    need(raw.hex() == wire and meta["parser"] == "ibm-c/1"
         and sha256(raw).hexdigest() == meta["raw_sha256"], PROVIDER)
    return derive_counts(raw)


def noise_flag(counts: tuple[int, ...], basis: int, calibration: str,
               model: tuple[str, tuple[int, ...]] | None) -> str:
    if model is None:
        return "UNASSESSED"
    label, expected = model
    if label != calibration or len(expected) != 16 or not all(uint(x) for x in expected) or not sum(expected):
        return NOISE
    weights = q.reference_weights(basis)

    def distance(w: tuple[int, ...]) -> float:
        return sum(abs(counts[i] / q.SHOTS - n / sum(w)) for i, n in enumerate(w)) / 2

    ideal = distance(tuple(weights.get(i, 0) for i in range(16)))
    noisy = distance(expected)
    return NOISE if noisy > 0.10 or noisy > ideal + 0.03 else "CLEAR"


def line(seq: int, prev: str, event: Event) -> bytes:
    digest = H(b"st-qb-c6h-log", bytes.fromhex(prev) + encode(event)).hex()
    return encode(dict(seq=seq, prev=prev, hash=digest, event=event)) + b"\n"


def journal_events(blob: bytes, registration_hash: bytes) -> list[Event]:
    need(type(blob) is bytes and blob.endswith(b"\n"), JOURNAL)
    need(type(registration_hash) is bytes and len(registration_hash) == 32, JOURNAL)
    events: list[Event] = []
    prev = "00" * 32
    for i, raw in enumerate(blob.split(b"\n")[:-1]):
        obj = parse(raw, JOURNAL)
        event: Any = obj.get("event")
        need(type(event) is dict and line(i, prev, event) == raw + b"\n", JOURNAL)
        events.append(event)
        prev = obj["hash"]
    need(events[0] == dict(kind="BEGIN", registration=registration_hash.hex()), JOURNAL)
    return events


def journal_add(blob: bytes, registration_hash: bytes, payload: Event) -> bytes:
    if not blob:
        need(payload == dict(kind="BEGIN", registration=registration_hash.hex()), JOURNAL)
        return line(0, "00" * 32, payload)
    events = journal_events(blob, registration_hash)
    return blob + line(len(events), parse(blob.splitlines()[-1], JOURNAL)["hash"], payload)


class JournalFile:
    def __init__(self, path: Path, registration_hash: bytes) -> None:
        self.path, self.registration_hash = path, registration_hash
        if path.exists():
            journal_events(self.read(), registration_hash)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            self.append(dict(kind="BEGIN", registration=registration_hash.hex()))

    def read(self) -> bytes:
        return self.path.read_bytes() if self.path.exists() else b""

    def append(self, payload: Event) -> None:
        old = self.read()
        tail = journal_add(old, self.registration_hash, payload)[len(old):]
        fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o600)
        try:
            need(os.fstat(fd).st_size == len(old), JOURNAL)
            while tail:
                n = os.write(fd, tail)
                need(n > 0, JOURNAL)
                tail = tail[n:]
            os.fsync(fd)
        finally:
            os.close(fd)


EVENT_KEYS: dict[Any, frozenset[str]] = {
    "INTENT": frozenset({"kind", "height", "attempt", "at", "backend", "basis", "shots", "circuit_sha256"}),
    "SUBMITTED": frozenset({"kind", "height", "attempt", "job_id"}),
    "PROVIDER": frozenset({"kind", "height", "attempt", "record", "raw_hex"}),
    "RESULT": frozenset({"kind", "height", "attempt", "at", "outcome"}),
}


def close_event(height: int, result: str, outer: bytes, jobs: list[str]) -> Event:
    need(result in ("REVEAL", "FAIL"), CLOSE)
    return dict(kind="CLOSE", height=height, result=result, outer_sha256=sha256(outer).hexdigest(), jobs=jobs)


def check_attempts(events: list[Event], height: int, p: HardwarePolicy, outer: bytes,
                   rec: q.Record | None, basis: int, bound: int) -> int:
    closed = 0
    seen: set[str] = set()
    intents: dict[int, Event] = {}
    jobs: dict[int, str] = {}
    evidence: dict[int, Event] = {}
    outcomes: dict[int, str] = {}
    end = 0
    for i, e in enumerate(events[1:], 1):
        k, h = e.get("kind"), cast(int, e.get("height"))
        n = cast(int, e.get("attempt"))
        need(type(h) is int and 1 <= h <= min(closed + 1, p.horizon), JOURNAL)
        need(k in ("INTENT", "SUBMITTED", "PROVIDER", "RESULT", "CLOSE"), JOURNAL)
        need(h > closed, CLOSE if k == "CLOSE" else ATTEMPT)
        if k == "CLOSE":
            closed += 1
            need(type(e.get("jobs")) is list and type(e.get("outer_sha256")) is str, JOURNAL)
            need(set(e) == {"kind", "height", "jobs", "outer_sha256", "result"}, CLOSE)
            if h == height:
                kind = "FAIL" if rec is None else "REVEAL"
                need(e == close_event(h, kind, outer, [jobs[j] for j in sorted(jobs)]), CLOSE)
                end = i + 1
            continue
        need(type(n) is int and 1 <= n <= p.max_attempts, ATTEMPT)
        need(set(e) == EVENT_KEYS[k], ATTEMPT)          # closed key sets (Grok r4 survivor)
        if k in ("INTENT", "RESULT"):
            need(uint(e.get("at")), JOURNAL)
        if k == "SUBMITTED":
            job: Any = e.get("job_id")
            need(type(job) is str, JOURNAL)
            need(JOB_ID.fullmatch(job) is not None and job != "synthetic", JOB)
            need(job not in seen, ATTEMPT)
            seen.add(job)
        if h != height:
            continue
        if k == "INTENT":
            need(n == len(intents) + 1 and e.get("backend") == p.backend_name, ATTEMPT)
            need(type(e.get("shots")) is int and e["shots"] == p.shots, ATTEMPT)
            need(type(e.get("basis")) is int and e["basis"] == basis, ATTEMPT)
            need(e.get("circuit_sha256") == dict(p.transpiled_sha256)[basis].hex(), ATTEMPT)
            need(p.version == 1 or e["at"] >= bound, PROVIDER)
            intents[n] = e
        elif k == "SUBMITTED":
            need(n in intents and n not in jobs, ATTEMPT)
            jobs[n] = e["job_id"]
        elif k == "PROVIDER":
            need(p.version == 2 and n in jobs and n not in evidence and n not in outcomes, PROVIDER)
            evidence[n] = e
        else:
            need(n in jobs and n not in outcomes, ATTEMPT)
            result = e.get("outcome")
            need(result in ("PASS", "FAIL", "TIMEOUT", "ERROR"), JOURNAL)
            start = intents[n]["at"]
            elapsed = e["at"] - start
            need(elapsed >= 0 and (elapsed <= p.timeout_seconds or result in ("TIMEOUT", "ERROR")), TIMEOUT)
            if p.version == 2 and (result in ("PASS", "FAIL") or n in evidence):
                need(n in evidence, PROVIDER)
                counts = provider(evidence[n], jobs[n], p, start, e["at"])
                if rec is not None:
                    need(rec.counts == counts and rec.calibration_digest ==
                         H(q.P_CALIB, encode(evidence[n]["record"])), PROVIDER)
                passed = q.statistics(counts, q.reference_weights(basis)).passed
                expected = "TIMEOUT" if elapsed > p.timeout_seconds else ("PASS" if passed else "FAIL")
                need(result == expected, PROVIDER)
            outcomes[n] = e["outcome"]
    need(end > 0, CLOSE)
    if p.version == 2:
        need(set(jobs) == set(outcomes), ATTEMPT)
    if rec is not None:
        need(len(intents) == len(jobs) == 1 and outcomes == {1: "PASS"}, ATTEMPT)
        need(rec.job_id == jobs[1], JOB)
        need(rec.input_basis == basis, ATTEMPT)
    else:
        need("PASS" not in outcomes.values(), ATTEMPT)
    return end


class HardwareRegistry:
    def __init__(self, descriptor: bytes, lookup: Callable[[int], bytes], clock: Clock,
                 pulse_status: Callable[[int], str], ots_verifier: OtsVerifier, *,
                 test_mode: bool = False, rekor: VerifyLog | None = None,
                 audit: VerifyAudit | None = None) -> None:
        self.descriptor, self.lookup, self.clock = descriptor, lookup, clock
        self.pulse_status, self.ots_verifier = pulse_status, ots_verifier
        self.test_mode, self.rekor, self.audit = test_mode, rekor, audit
        if test_mode and rekor is None and isinstance(ots_verifier, TestOtsVerifier):
            self.rekor = ots_verifier.log
        self._ids: dict[bytes, bytes] = {}
        self._log: dict[tuple[bytes, int], tuple[bytes, bytes]] = {}
        self._blocked: set[bytes] = set()
        self._lock = RLock()

    def open(self, raw: bytes, genesis: bytes, manifest: bytes, descriptor: bytes,
             policy_bytes: bytes, policy: HardwarePolicy, publication: PublicationBundle) -> HardwareChain:
        reg = r.Registration.from_bytes(raw)
        need(type(policy) is HardwarePolicy and type(policy_bytes) is bytes
             and policy.to_bytes() == policy_bytes and policy.digest() == reg.policy_digest, POLICY)
        need(policy.horizon == reg.horizon and policy.experiment_id == reg.experiment_id, POLICY)
        need(reg.stride > 0 and reg.horizon <= (c.U64_MAX - reg.start_pulse) // reg.stride
             and reg.anchor_index < reg.start_pulse + reg.stride, REGISTRATION)
        g, m = r.inputs(genesis, manifest)
        need(g.hash() == reg.genesis_hash, REGISTRATION)
        need(m.shots == q.SHOTS and sorted(b for _, b, _ in m.circuits) == list(q.NEUTRAL), POLICY)
        need(type(descriptor) is bytes and descriptor == self.descriptor
             and H(b"st-qb-c6-beacon", descriptor) == reg.beacon_id, BEACON)
        core = c.Chain5.start(g, m, self.lookup, reg.start_pulse, reg.stride)
        try:
            BeaconDescriptor.from_bytes(descriptor)
            need(core._resolve(reg.anchor_index) == reg.anchor_value, BEACON)
        except (Reject, c.BeaconAuthError) as exc:
            if isinstance(exc, Reject) and exc.code == c.R_BEACON_CONFLICT:
                self._blocked.add(reg.hash())
            raise Reject(BEACON) from exc
        proof = publication
        need(type(proof) is PublicationBundle and type(proof.pub6) is bytes, PUBLICATION)
        if not self.test_mode:
            need(not isinstance(self.ots_verifier, TestOtsVerifier) and policy.version == 2, PUBLICATION)
            need(policy.backend_name.startswith("ibm_"), BACKEND)
            need(not isinstance(getattr(self.rekor, "__self__", None), TestOtsVerifier), DUAL)
            need(all(type(x) is bytes and not x.startswith(b"TEST-")
                     for x in (proof.ots, proof.block_header_path, proof.rekor, proof.tsa)), PUBLICATION)
        expected, bound = verify_publication(reg, policy, proof, self.ots_verifier, self.clock, self.rekor)
        need(expected == proof.pub6, PUBLICATION)
        r.check_publication(reg, proof.pub6, frozenset({expected}))
        with self._lock:
            self._ids.setdefault(reg.experiment_id, reg.hash())
            self.check(reg)
        return HardwareChain(self, reg, policy, core, bound)

    def check(self, reg: r.Registration) -> None:
        with self._lock:
            need(self._ids.get(reg.experiment_id) == reg.hash(), REGISTRATION)
            need(reg.hash() not in self._blocked, BEACON)


@dataclass(frozen=True, slots=True)
class HardwareChain:
    registry: HardwareRegistry
    registration: r.Registration
    policy: HardwarePolicy
    chain: c.Chain5
    bound: int
    prefix: bytes = b""

    @property
    def denominator(self) -> tuple[int, int, int]:
        return (self.chain.verified_blocks, self.chain.unverified_blocks,
                self.registration.horizon - self.chain.quantum_height)

    @property
    def identity(self) -> tuple[bytes, bytes]:
        return self.registration.hash(), self.chain.chain_tip

    def pulse_error(self, exc: c.Reject) -> c.Reject:
        book = self.registry
        if exc.code == c.R_BEACON_CONFLICT:
            book._blocked.add(self.registration.hash())
        if exc.code == c.R_PULSE_MISSING:
            status = book.pulse_status(self.chain.sel(self.chain.quantum_height + 1))
            if status == "UNRESOLVED":
                book._blocked.add(self.registration.hash())
                return Reject(UNRESOLVED)
            return Reject(PENDING if status == "PENDING" else PULSE)
        return exc

    def append(self, data: bytes, side: q.Sidecars | None, journal: bytes,
               audit: bytes | None = None) -> HardwareChain:
        book, p, reg = self.registry, self.policy, self.registration
        book.check(reg)
        h, b = self.chain.quantum_height + 1, self.chain.basis
        need(h <= reg.horizon, REGISTRATION)
        need(type(data) is bytes and len(data) >= 4, c.R_FORMAT)
        rec: q.Record | None = None
        outer: c.RevealRec | c.FailRec
        if data[:4] == b"QCR5":
            outer = c.RevealRec.from_bytes(data)
            if type(side) is not q.Sidecars:
                raise Reject(c.R_SIDECAR)
            rec = q.Record.from_bytes(outer.record)
            need(rec.backend_name == p.backend_name, BACKEND)
            need(JOB_ID.fullmatch(rec.job_id) is not None, JOB)
            need(rec.shots == sum(rec.counts) == p.shots, SHOTS)
            need(rec.circuit_index == b and type(side.executed) is bytes, CIRCUIT)
            need(sha256(side.executed).digest() == dict(p.transpiled_sha256)[b]
                 and rec.executed_circuit_digest == H(q.P_EXECUTED, side.executed), CIRCUIT)
        elif data[:4] == b"QCF5":
            outer = c.FailRec.from_bytes(data)
            need(side is None, c.R_SIDECAR)
            need(outer.reason_code == 0, c.R_REASON)
        else:
            raise Reject(c.R_KIND)
        need(outer.height == h, c.R_HEIGHT)
        events = journal_events(journal, reg.hash())
        need(journal.startswith(self.prefix), JOURNAL)
        n = check_attempts(events, h, p, data, rec, b, self.bound)
        prefix = b"".join(journal.splitlines(True)[:n])
        tip = sha256(prefix).digest()
        if audit is not None:
            message = b"QHW2-AUDIT\0" + reg.hash() + sha256(data).digest() + tip
            try:
                need(p.version == 2 and type(audit) is bytes and bool(audit) and book.audit is not None
                     and book.audit(message, audit) is True, AUDITOR)
            except Exception as exc:
                raise Reject(AUDITOR) from exc
        try:
            nxt = self.chain.append(data, side)
        except Reject as exc:
            raise self.pulse_error(exc) from None
        with book._lock:
            book.check(reg)
            need(book._log.setdefault((reg.hash(), h), (data, tip)) == (data, tip), CLOSE)
        return replace(self, chain=nxt, prefix=prefix)
