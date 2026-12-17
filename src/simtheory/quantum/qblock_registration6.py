"""QRG6 reference validator. Trusted registry, synthetic jobs only, no hardware clearance."""

from __future__ import annotations

import struct
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from threading import RLock
from typing import Protocol

from simtheory.ledger import H
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum.qblock_beacon import BeaconDescriptor

WIRE = struct.Struct("<4sI32s32s32sQQQQ64s32s")
EVENT = struct.Struct("<4s32s32s32s32s32s6Q")
FORMAT = "C6-REG-FORMAT"
POLICY = "C6-REG-POLICY"
PUB = "C6-REG-PUBLICATION"
BEACON = "C6-REG-BEACON"
ANCHOR = "C6-REG-ANCHOR"
RETRO = b"RETROSPECTIVE: pulses already public, no prospective claim"
Reject = c.Reject


def require(ok: bool, code: str, detail: str = "") -> None:
    if not ok:
        raise Reject(code, detail)


@dataclass(frozen=True, slots=True)
class Registration:
    experiment_id: bytes
    beacon_id: bytes
    genesis_hash: bytes
    start_pulse: int
    stride: int
    horizon: int
    anchor_index: int
    anchor_value: bytes
    policy_digest: bytes

    def to_bytes(self) -> bytes:
        ids = self.experiment_id, self.beacon_id, self.genesis_hash
        nums = self.start_pulse, self.stride, self.horizon, self.anchor_index
        require(all(type(x) is bytes and len(x) == 32 for x in (*ids, self.policy_digest)), FORMAT)
        require(type(self.anchor_value) is bytes and len(self.anchor_value) == 64, FORMAT)
        require(all(type(n) is int and 0 <= n <= c.U64_MAX for n in nums), FORMAT)
        return WIRE.pack(b"QRG6", 1, *ids, *nums, self.anchor_value, self.policy_digest)

    @classmethod
    def from_bytes(cls, raw: bytes) -> Registration:
        require(type(raw) is bytes and len(raw) == WIRE.size, FORMAT)
        r = cls(*WIRE.unpack(raw)[2:])
        require(r.to_bytes() == raw, FORMAT)
        return r

    def hash(self) -> bytes:
        return H(b"st-qb-c6-reg", self.to_bytes())


@dataclass(frozen=True)
class ExperimentPolicy:
    """One fixed profile. Each slot has one deterministic synthetic result or ordinary omission."""

    experiment_id: bytes
    horizon: int

    def to_bytes(self) -> bytes:
        return (
            b"SYN6/v1 QRG6/0.6.1 replay only; synthetic backend; QBM1 logical; "
            b"no transpilation; qblock acceptance; seed=registration_hash||LE64(height); "
            b"one job per height; no retries; FAIL 0=omitted; no timing or provider claims; "
            b"registry logs all closures; report full horizon including missing; no withdrawal;"
            + struct.pack("<32sQI", self.experiment_id, self.horizon, q.SHOTS)
        )

    def digest(self) -> bytes:
        return H(b"st-qb-c6-policy", self.to_bytes())


@dataclass(frozen=True)
class PublicationEvidence:
    """Synthetic public log attestation. Trust comes from independent exact inclusion, never these bytes."""

    log_id: bytes
    bounds: tuple[int, int, int, int, int, int]

    def to_bytes(self, r: Registration) -> bytes:
        require(type(self.log_id) is bytes and len(self.log_id) == 32, PUB)
        require(len(self.bounds) == 6 and all(type(n) is int and 0 <= n <= c.U64_MAX for n in self.bounds), PUB)
        return EVENT.pack(b"PUB6", self.log_id, r.experiment_id, r.hash(), r.beacon_id, r.policy_digest, *self.bounds)


def check_publication(r: Registration, proof: bytes, trusted: frozenset[bytes]) -> None:
    require(type(proof) is bytes and len(proof) == EVENT.size and proof in trusted, PUB, "provisional only")
    fields = EVENT.unpack(proof)
    a, b, d, e, f, g = fields[6:]
    require(PublicationEvidence(fields[1], (a, b, d, e, f, g)).to_bytes(r) == proof, PUB)
    require(a <= b <= d <= e < f <= g, "C6-REG-PROSPECTIVE")


def inputs(genesis: bytes, manifest: bytes) -> tuple[q.Genesis, q.Manifest]:
    require(type(genesis) is bytes and type(manifest) is bytes and len(manifest) >= 12, c.R_GENESIS)
    g = q.Genesis(genesis[8:40], genesis[72:104], genesis[104:136], genesis[40:72])
    shots, n = struct.unpack_from("<II", manifest, 4)
    require(len(manifest) == 12 + 37 * n, c.R_GENESIS)
    m = q.Manifest(tuple(struct.iter_unpack("<IB32s", manifest[12:])), shots)
    try:
        require(g.to_bytes() == genesis and m.to_bytes() == manifest, c.R_GENESIS)
    except ValueError as exc:
        raise Reject(c.R_GENESIS) from exc
    return g, m


class Registry(Protocol):
    """Trusted environment supplied by verifier, never reconstructed from producer claims."""

    def open(
        self, raw: bytes, genesis: bytes, manifest: bytes, descriptor: bytes, policy: bytes, proof: bytes = b""
    ) -> RegisteredChain6: ...
    def active(self, r: Registration) -> None: ...
    def suspend(self, r: Registration) -> None: ...
    def close(self, r: Registration, height: int, data: bytes) -> None: ...


class MemoryRegistry:
    """Single process authority. Pin descriptor and corresponding lookup together out of band."""

    def __init__(
        self,
        descriptor: bytes,
        lookup: Callable[[int], bytes],
        events: Iterable[bytes] = (),
        *,
        retrospective: bool = False,
    ):
        require(type(descriptor) is bytes, BEACON)
        self._descriptor = descriptor
        self._lookup = lookup
        self._events = frozenset(events)
        self._retro = retrospective
        self._ids: dict[bytes, bytes] = {}
        self._blocked: set[bytes] = set()
        self._log: dict[tuple[bytes, int], bytes] = {}
        self._lock = RLock()

    def census(self) -> dict[bytes, bytes]:
        """All reserved identities, including provisional registrations."""
        with self._lock:
            return self._ids.copy()

    def active(self, r: Registration) -> None:
        with self._lock:
            require(r.hash() not in self._blocked, c.R_BEACON_CONFLICT)
            require(self._ids.get(r.experiment_id) == r.hash(), "C6-REG-DUPLICATE")

    def suspend(self, r: Registration) -> None:
        with self._lock:
            self._blocked.add(r.hash())

    def close(self, r: Registration, height: int, data: bytes) -> None:
        with self._lock:
            self.active(r)
            require(self._log.setdefault((r.hash(), height), data) == data, "C6-ATTEMPT")

    def open(
        self, raw: bytes, genesis: bytes, manifest: bytes, descriptor: bytes, policy: bytes, proof: bytes = b""
    ) -> RegisteredChain6:
        r = Registration.from_bytes(raw)
        require(any(r.experiment_id), "C6-REG-ID")
        g, m = inputs(genesis, manifest)
        core = c.Chain5.start(g, m, self._lookup, 0, 1)
        require(g.hash() == r.genesis_hash, "C6-REG-GENESIS")
        require(r.stride > 0 and 0 < r.horizon <= (c.U64_MAX - r.start_pulse) // r.stride, "C6-REG-SCHEDULE")
        require(type(descriptor) is bytes and H(b"st-qb-c6-beacon", descriptor) == r.beacon_id, BEACON)
        require(type(policy) is bytes and H(b"st-qb-c6-policy", policy) == r.policy_digest, POLICY)
        require(descriptor == self._descriptor, BEACON)
        try:
            BeaconDescriptor.from_bytes(descriptor)
        except c.BeaconAuthError as exc:
            raise Reject(BEACON) from exc
        require(policy == ExperimentPolicy(r.experiment_id, r.horizon).to_bytes(), POLICY)
        require(r.anchor_index < r.start_pulse + r.stride, ANCHOR)
        core = c.Chain5.start(g, m, self._lookup, r.start_pulse, r.stride)
        with self._lock:
            require(r.hash() not in self._blocked, c.R_BEACON_CONFLICT)
            try:
                value = core._resolve(r.anchor_index)
            except Reject as exc:
                if exc.code == c.R_BEACON_CONFLICT:
                    self.suspend(r)
                    raise
                if exc.code == c.R_BEACON_ERROR:
                    raise
                raise Reject(ANCHOR) from exc
            require(value == r.anchor_value, ANCHOR)
            self._ids.setdefault(r.experiment_id, r.hash())
            self.active(r)
            if self._retro:
                require(type(proof) is bytes and proof == RETRO, PUB, "provisional only")
            else:
                check_publication(r, proof, self._events)
            require(sorted(b for _, b, _ in m.circuits) == list(q.NEUTRAL) and m.shots == q.SHOTS, POLICY)
            return _state(self, r, core, "retrospective" if self._retro else "synthetic")


def _state(registry: Registry, r: Registration, core: c.Chain5, status: str) -> RegisteredChain6:
    obj = object.__new__(RegisteredChain6)
    for name, value in zip(("registry", "registration", "chain", "status"), (registry, r, core, status), strict=True):
        object.__setattr__(obj, name, value)
    return obj


@dataclass(frozen=True, slots=True, init=False)
class RegisteredChain6:
    registry: Registry
    registration: Registration
    chain: c.Chain5
    status: str

    def __init__(self) -> None:
        raise TypeError("use Registry.open")

    @property
    def identity(self) -> tuple[bytes, bytes]:
        return self.registration.hash(), self.chain.chain_tip

    @property
    def denominator(self) -> tuple[int, int, int]:
        s = self.chain
        return s.verified_blocks, s.unverified_blocks, self.registration.horizon - s.quantum_height

    def attempt(self, height: int) -> str:
        """Synthetic profile has no unobserved provider submissions or retries."""
        require(type(height) is int and 1 <= height <= self.registration.horizon, c.R_HEIGHT)
        if height > self.chain.quantum_height:
            return "NOT_ADMITTED"
        return "FIRST_PASS" if self.chain.history[height - 1][2] else "OMITTED"

    def _next(self) -> int:
        self.registry.active(self.registration)
        h = self.chain.quantum_height + 1
        require(h <= c.U64_MAX, c.R_OVERFLOW)
        require(h <= self.registration.horizon, "C6-HORIZON")
        return h

    def _pulse(self, i: int) -> bytes:
        try:
            return self.chain._resolve(i)
        except Reject as exc:
            if exc.code == c.R_BEACON_CONFLICT:
                self.registry.suspend(self.registration)
            raise

    def append_fail(self, reason_code: int = 0) -> RegisteredChain6:
        require(type(reason_code) is int and reason_code == 0, c.R_REASON)
        return self._build(None, None)

    def append_reveal(self, record: bytes, side: q.Sidecars) -> RegisteredChain6:
        require(type(record) is bytes and len(record) == c.RECORD_LEN, c.R_FORMAT)
        return self._build(record, side)

    def _build(self, record: bytes | None, side: q.Sidecars | None) -> RegisteredChain6:
        h = self._next()
        i = self.chain.sel(h)
        p = self._pulse(i)
        head = self.chain.chain_tip
        if record is None:
            data = c.FailRec(head, h, i, p, 0, c.forced_successor5(p, self.chain.basis, h)).to_bytes()
        else:
            data = c.RevealRec(head, h, i, p, record).to_bytes()
        return self._apply(data, side, p)

    def append(self, data: bytes, side: q.Sidecars | None = None) -> RegisteredChain6:
        require(type(data) is bytes and len(data) >= 4, c.R_FORMAT)
        require(data[:4] in (b"QCF5", b"QCR5"), c.R_KIND)
        outer = c.FailRec.from_bytes(data) if data[:4] == b"QCF5" else c.RevealRec.from_bytes(data)
        require(self.chain.quantum_height < c.U64_MAX, c.R_OVERFLOW)
        require(outer.height == self.chain.quantum_height + 1, c.R_HEIGHT)
        self._next()
        return self._apply(data, side, None)

    def _apply(self, data: bytes, side: q.Sidecars | None, pulse: bytes | None) -> RegisteredChain6:
        try:
            nxt = self.chain._admit(data, side, pulse)
        except Reject as exc:
            if exc.code == c.R_BEACON_CONFLICT:
                self.registry.suspend(self.registration)
            if exc.code == c.R_SUCCESSOR and data[:4] == b"QCF5":
                require(c.FailRec.from_bytes(data).reason_code == 0, c.R_REASON)
            raise
        h = nxt.quantum_height
        if data[:4] == b"QCF5":
            require(c.FailRec.from_bytes(data).reason_code == 0, c.R_REASON)
        else:
            rec = q.Record.from_bytes(c.RevealRec.from_bytes(data).record)
            seed = self.registration.hash() + h.to_bytes(8, "little")
            require(
                rec.backend_name == "synthetic"
                and rec.job_id == str(h)
                and rec.counts == q.synthetic_counts(self.chain.basis, seed),
                "C6-ATTEMPT",
            )
        self.registry.close(self.registration, h, data)
        return _state(self.registry, self.registration, nxt, self.status)


def replay_registered(
    registry: Registry,
    raw: bytes,
    genesis: bytes,
    manifest: bytes,
    descriptor: bytes,
    policy: bytes,
    proof: bytes,
    records: Iterable[tuple[bytes, ...]],
) -> RegisteredChain6:
    state = registry.open(raw, genesis, manifest, descriptor, policy, proof)
    for row in records:
        require(type(row) is tuple and len(row) in (1, 4), c.R_SIDECAR)
        side = None if len(row) == 1 else q.Sidecars(row[1], row[2], row[3])
        state = state.append(row[0], side)
    return state
