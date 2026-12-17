All four source files below are from the original tested delivery against commit `8eb93f4abc0af35e049b00bfa21d96cc57fc1406`. I verified the archived files' SHA-256 hashes against the original execution record.

FILE: src/simtheory/quantum/qblock_registration6.py

```python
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
```

FILE: tests/test_qblock_registration6.py

```python
"""Synthetic authorities and a separate historical NIST replay."""

from dataclasses import FrozenInstanceError, replace
from hashlib import blake2b

import pytest

from experiments import qblock_registered_nist_demo as demo
from simtheory.ledger import H
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6 as r
from simtheory.quantum.qblock_beacon import BeaconDescriptor

D = BeaconDescriptor(2, 0, 99, b"d" * 64, 2**2047 + 1).to_bytes()
E = b"e" * 32


def pulse(i):
    return blake2b(i.to_bytes(8, "little"), person=b"fake-nist").digest()


def fixture(mod=r, lookup=pulse, manifest=None, bounds=(1, 2, 2, 3, 4, 5), desc=D, **kw):
    g, m = demo.setup()
    if manifest is not None:
        m = manifest
        g = replace(g, manifest_digest=m.digest())
    p = mod.ExperimentPolicy(kw.get("experiment_id", E), kw.get("horizon", 2))
    reg = replace(
        mod.Registration(E, H(b"st-qb-c6-beacon", desc), g.hash(), 1000, 1, 2, 999, pulse(999), p.digest()), **kw
    )
    event = mod.PublicationEvidence(b"L" * 32, bounds).to_bytes(reg)
    return mod.MemoryRegistry(D, lookup, [event]), [
        reg.to_bytes(),
        g.to_bytes(),
        m.to_bytes(),
        desc,
        p.to_bytes(),
        event,
    ]


def fail(s, reason=0):
    h = s.chain.quantum_height + 1
    i = s.chain.sel(h)
    return c.FailRec(
        s.chain.chain_tip, h, i, pulse(i), reason, c.forced_successor5(pulse(i), s.chain.basis, h)
    ).to_bytes()


def outcome(fn):
    try:
        fn()
    except c.Reject as exc:
        return exc.code
    return "accepted"


def test_nist():
    data = demo.build()
    assert len(data["records"]) == 6
    for i, expected in enumerate(data["states"]):
        s = demo.replay(dict(data, records=data["records"][:i]))
        assert s.status == "retrospective" and demo.snapshot(s) == expected
        assert s.denominator == (i, 0, 6 - i)
    assert s.identity[1].hex() == "6c1e4dd9ad5069da9fded74a6c4da28f2283fad73d864934ecf0843c903beddc"


def test_identity():
    book, a = fixture()
    s = book.open(*a)
    assert len(a[0]) == 232 and s.identity[0] == H(b"st-qb-c6-reg", a[0])
    assert book.open(*a).identity == s.identity
    with pytest.raises(FrozenInstanceError):
        s.registration = replace(s.registration, horizon=5)
    with pytest.raises(TypeError):
        replace(s, registration=replace(s.registration, horizon=5))
    with pytest.raises(TypeError):
        r.RegisteredChain6()
    _, b = fixture(horizon=3)
    assert outcome(lambda: book.open(*b)) == "C6-REG-DUPLICATE"
    other, b = fixture(experiment_id=b"X" * 32)
    t = other.open(*b)
    assert s.identity != t.identity and s.identity[1] == t.identity[1]
    assert t.append_fail().identity != s.append_fail().identity
    for value in (999, b"", r.RETRO, b[5]):
        assert outcome(lambda value=value: book.open(*a[:5], value)) == r.PUB
    with pytest.raises(c.Reject, match="provisional only"):
        book.open(*a[:5])


def test_order():
    calls = []
    book, a = fixture(lookup=lambda i: calls.append(i), genesis_hash=bytes(32), stride=0, anchor_value=bytes(64))
    assert outcome(lambda book=book, a=a: book.open(*a)) == "C6-REG-GENESIS"
    for k in (1, 2):
        args = a.copy()
        args[k] = b""
        assert outcome(lambda args=args: book.open(*args)) == c.R_GENESIS
    assert not calls
    book, a = fixture(start_pulse=c.U64_MAX - 2)
    assert book.open(*a).append_fail().append_fail().denominator == (0, 2, 0)
    for n in (c.U64_MAX - 1, c.U64_MAX):
        book, a = fixture(start_pulse=n, lookup=lambda i: calls.append(i))
        assert outcome(lambda book=book, a=a: book.open(*a)) == "C6-REG-SCHEDULE"
    assert not calls
    reg = r.Registration.from_bytes(a[0])
    for kw in (dict(stride=True), dict(anchor_value=bytearray(64)), dict(horizon=-1), dict(start_pulse=2**64)):
        assert outcome(lambda kw=kw: replace(reg, **kw).to_bytes()) == r.FORMAT
    for bad in (a[0][:-1], a[0] + b"x", bytearray(a[0]), b"QRG5" + a[0][4:], a[0][:4] + bytes(4) + a[0][8:]):
        assert outcome(lambda bad=bad: r.Registration.from_bytes(bad)) == r.FORMAT


@pytest.mark.parametrize(
    "error,code",
    [
        (IndexError, c.R_BEACON_ERROR),
        (c.BeaconAuthError, r.ANCHOR),
        (c.PulseMissing, r.ANCHOR),
        (c.BeaconConflict, c.R_BEACON_CONFLICT),
    ],
)
def test_anchor(error, code):
    def broken(i):
        raise error()

    book, a = fixture(lookup=broken)
    assert outcome(lambda book=book, a=a: book.open(*a)) == code


@pytest.mark.parametrize("wire", [True, False])
def test_conflict(wire):
    calls = []

    def lookup(i):
        calls.append(i)
        if len(calls) == 2:
            raise c.BeaconConflict()
        return pulse(i)

    book, a = fixture(lookup=lookup)
    s = book.open(*a)
    for fn in (
        lambda: s.append(fail(s)) if wire else s.append_fail(),
        s.append_fail,
        lambda book=book, a=a: book.open(*a),
    ):
        assert outcome(fn) == c.R_BEACON_CONFLICT
    assert calls == [999, 1001] and s.denominator == (0, 0, 2)


def test_horizon():
    calls = []
    book, a = fixture(lookup=lambda i: calls.append(i) or pulse(i), horizon=1)
    s = book.open(*a)
    assert outcome(lambda: s.append_reveal(b"", None)) == c.R_FORMAT
    assert outcome(lambda: s.append_fail(True)) == c.R_REASON
    assert calls == [999]
    t = s.append_fail()
    assert outcome(lambda: t.append(b"")) == c.R_FORMAT
    assert outcome(lambda: t.append(fail(s))) == c.R_HEIGHT
    assert outcome(lambda: t.append(fail(t))) == "C6-HORIZON"
    assert outcome(lambda: t.append_reveal(bytes(543), None)) == "C6-HORIZON"
    assert outcome(t.append_fail) == "C6-HORIZON"
    assert calls == [999, 1001]
    assert outcome(lambda: c.forced_successor5(bytes(64), 5, 2**64)) == c.R_HEIGHT


def test_manifest_and_attempts():
    _, m = demo.setup()
    entries = list(m.circuits)
    book, a = fixture(manifest=q.Manifest(entries))
    s = book.open(*a)
    entries.clear()
    assert s.chain.manifest == m
    for bad in (
        q.Manifest(()),
        q.Manifest(m.circuits[:-1]),
        q.Manifest(m.circuits, 1),
        q.Manifest(m.circuits + ((99, 5, bytes(32)),)),
    ):
        b, args = fixture(manifest=bad)
        assert outcome(lambda b=b, args=args: b.open(*args)) == r.POLICY
    row = demo.reveal(s, pulse(1001))
    rec = c.RevealRec.from_bytes(row[0]).record
    side = q.Sidecars(*row[1:])
    for bad in ("text", bytearray(side.logical)):
        assert outcome(lambda bad=bad: s.append_reveal(rec, replace(side, logical=bad))) == c.R_SIDECAR
    assert outcome(lambda: s.append_reveal(rec, replace(side, logical=b"changed"))) == c.R_QUANTUM
    assert outcome(lambda: s.append_fail(7)) == c.R_REASON
    assert outcome(lambda: s.append(fail(s, 7))) == c.R_REASON
    assert outcome(lambda: s.append(fail(s, 7), side)) == c.R_SIDECAR
    for kw in (dict(job_id="retry"), dict(backend_name="device")):
        badrec = replace(q.Record.from_bytes(rec), **kw).to_bytes()
        assert outcome(lambda badrec=badrec: s.append_reveal(badrec, side)) == "C6-ATTEMPT"
    t = s.append_reveal(rec, side)
    assert outcome(s.append_fail) == "C6-ATTEMPT"
    assert t.denominator == (1, 0, 1)
    assert r.replay_registered(book, *a, [row, (fail(t),)]).denominator == (1, 1, 0)


def test_zero_support():
    book, a = fixture(lookup=lambda i: pulse(1028) if i == 1001 else pulse(i))
    s = book.open(*a)
    counts = (0, 0, 0, 722, 0, 718, 969, 0, 0, 969, 718, 0, 0, 0, 0, 0)
    row = demo.reveal(s, pulse(1028), counts)
    side = q.Sidecars(*row[1:])
    assert s.chain.append(row[0], side).basis == 12
    assert outcome(lambda: s.append(row[0], side)) == "C6-ATTEMPT"


def test_steering():
    book, a = fixture()
    s = book.open(*a)
    for start in range(1001, 1017):
        _, args = fixture(start_pulse=start)
        assert outcome(lambda args=args: book.open(*args)) == "C6-REG-DUPLICATE"
    row = demo.reveal(s, pulse(1001))
    t = s.append(row[0], q.Sidecars(*row[1:]))
    fresh, args = fixture()
    u = fresh.open(*args).append_fail()
    assert t.chain.basis == u.chain.basis
    assert t.append_fail().chain.basis == u.append_fail().chain.basis
    assert outcome(lambda: t.append(fail(s))) == c.R_HEIGHT
    assert outcome(lambda: s.append(fail(s))) == "C6-ATTEMPT"
    assert u.denominator == (0, 1, 1)


def test_complete_log():
    calls = []
    book, a = fixture(lookup=lambda i: calls.append(i) or pulse(i), horizon=3)
    s = book.open(*a)
    row = demo.reveal(s, pulse(1001))
    rec = c.RevealRec.from_bytes(row[0]).record
    t = s.append_reveal(rec, q.Sidecars(*row[1:])).append_fail()
    assert calls == [999, 1001, 1002]
    assert [t.attempt(i) for i in range(1, 4)] == ["FIRST_PASS", "OMITTED", "NOT_ADMITTED"]
    assert t.denominator == (1, 1, 1)
    assert book.census() == {E: s.identity[0]}
    assert t.chain.chain_tip == H(c.P_FAIL5, fail(s.append(row[0], q.Sidecars(*row[1:]))))
    assert calls == [999, 1001, 1002, 1001]


def test_publication_and_precedence():
    for bounds in ((1, 3, 2, 4, 5, 6), (1, 2, 2, 5, 4, 6), (1, 2, 2, 4, 4, 4), (1, 2, 6, 7, 4, 5)):
        book, a = fixture(bounds=bounds)
        assert outcome(lambda book=book, a=a: book.open(*a)) == "C6-REG-PROSPECTIVE"
    book, a = fixture()
    assert outcome(lambda: book.open(a[0], a[1], a[2], D + b"x", b"x")) == r.BEACON
    assert outcome(lambda: book.open(*a[:4], b"x")) == r.POLICY
    assert outcome(lambda: book.open(*a[:5], a[5][:-1] + b"x")) == r.PUB
    s = book.open(*a)
    bad = replace(c.FailRec.from_bytes(fail(s, 7)), successor_basis=99)
    assert outcome(lambda: s.append(bad.to_bytes())) == c.R_REASON
    assert outcome(lambda: s.append(replace(bad, select_index=999).to_bytes())) == c.R_SELECT
    assert outcome(lambda: s.append(a[0])) == c.R_KIND
    assert s.denominator == (0, 0, 2)


def test_anchor_latch_and_lookup_error():
    calls = []

    def lookup(i):
        calls.append(i)
        if len(calls) == 1:
            raise c.BeaconConflict()
        return pulse(i)

    book, a = fixture(lookup=lookup)
    for _ in range(2):
        assert outcome(lambda: book.open(*a)) == c.R_BEACON_CONFLICT
    assert calls == [999]

    def broken(i):
        if i != 999:
            raise IndexError()
        return pulse(i)

    book, a = fixture(lookup=broken)
    assert outcome(book.open(*a).append_fail) == c.R_BEACON_ERROR
```

FILE: tests/test_qblock_registration6_mutants.py

```python
"""Each mutation has one exact observable result. Exceptions outside Reject propagate."""

import importlib.util
import inspect
import sys

import pytest
from test_qblock_registration6 import D, demo, fail, fixture, outcome, pulse, q, r

A = "accepted"
S = "C6-REG-SCHEDULE"
O = "C6-REG-PROSPECTIVE"
CASES = [
    ("r.to_bytes() == raw", "True", "magic", r.FORMAT, A),
    ("type(raw) is bytes", "True", "mutable", r.FORMAT, A),
    ("type(n) is int and 0 <= n <= c.U64_MAX for n in nums", "0 <= n <= c.U64_MAX for n in nums", "bool", r.FORMAT, A),
    ("any(r.experiment_id)", "True", "zero", "C6-REG-ID", A),
    ("g.hash() == r.genesis_hash", "True", "order", "C6-REG-GENESIS", S),
    ("0 < r.horizon", "0 <= r.horizon", "empty", S, A),
    ("r.stride > 0", "r.stride > 1", "normal", A, S),
    ("r.horizon <= (c.U64_MAX", "1 <= (c.U64_MAX", "overflow", S, A),
    ("r.horizon <= (c.U64_MAX", "r.horizon < (c.U64_MAX", "edge", A, S),
    ('H(b"st-qb-c6-beacon", descriptor) == r.beacon_id', "True", "beacon", r.BEACON, A),
    ('H(b"st-qb-c6-policy", policy) == r.policy_digest', "True", "policy", r.POLICY, A),
    ("descriptor == self._descriptor", "True", "trust", r.BEACON, A),
    ("policy == ExperimentPolicy(r.experiment_id, r.horizon).to_bytes()", "True", "unsupported", r.POLICY, A),
    ("r.anchor_index < r.start_pulse", "r.anchor_index <= r.start_pulse", "anchor", r.ANCHOR, A),
    ("value == r.anchor_value", "True", "value", r.ANCHOR, A),
    ("proof in trusted", "True", "untrusted", r.PUB, A),
    ("b <= d", "b < d", "normal", A, O),
    ("e < f", "e <= f", "equal", O, A),
    ("e < f", "e and f", "late", O, A),
    ("b <= d", "b and d", "early", O, A),
    ("m.shots == q.SHOTS", "True", "shots", r.POLICY, A),
    ("== list(q.NEUTRAL)", "!= []", "short", r.POLICY, A),
    ("self._ids.setdefault", "self._ids.__setitem__", "duplicate", "C6-REG-DUPLICATE", r.PUB),
    ("h <= self.registration.horizon", "True", "wire", "C6-HORIZON", A),
    ("h <= self.registration.horizon", "True", "typed", "C6-HORIZON", "C5-RECORD"),
    ("outer.height == self.chain.quantum_height + 1", "True", "height", "C5-HEIGHT", "C6-HORIZON"),
    ("len(record) == c.RECORD_LEN", "True", "builder", "C5-FORMAT", "C6-HORIZON"),
    (
        "reason_code == 0, c.R_REASON)\n        return self._build",
        "reason_code >= 0, c.R_REASON)\n        return self._build",
        "reason",
        "C5-REASON",
        A,
    ),
    ("self._log.setdefault((r.hash(), height), data) == data", "True", "fork", "C6-ATTEMPT", A),
    ("self._blocked.add(r.hash())", "pass", "retry", "C5-BEACON-CONFLICT", A),
    ("rec.job_id == str(h)", "True", "job", "C6-ATTEMPT", A),
]


def probe(m, name):
    from dataclasses import replace

    from simtheory.quantum import qblock_chain5 as c

    _, man = demo.setup()
    kwargs = dict(
        zero=dict(experiment_id=bytes(32)),
        order=dict(genesis_hash=bytes(32), stride=0),
        empty=dict(horizon=0),
        overflow=dict(start_pulse=c.U64_MAX - 1),
        edge=dict(start_pulse=c.U64_MAX - 2),
        beacon=dict(beacon_id=bytes(32)),
        policy=dict(policy_digest=bytes(32)),
        trust=dict(desc=D[:32] + b"x" + D[33:]),
        unsupported=dict(policy_digest=q.H(b"st-qb-c6-policy", b"x")),
        anchor=dict(anchor_index=1001, anchor_value=pulse(1001)),
        value=dict(anchor_value=bytes(64)),
        equal=dict(bounds=(1, 2, 2, 4, 4, 5)),
        late=dict(bounds=(1, 2, 2, 5, 4, 6)),
        early=dict(bounds=(1, 3, 2, 3, 4, 5)),
        shots=dict(manifest=q.Manifest(man.circuits, 1)),
        short=dict(manifest=q.Manifest(man.circuits[:-1])),
    )
    calls = []

    def lookup(i):
        calls.append(i)
        if name == "retry" and len(calls) == 2:
            raise c.BeaconConflict()
        return pulse(i)

    book, a = fixture(m, lookup, **kwargs.get(name, {}))
    if name == "magic":
        a[0] = b"QRG5" + a[0][4:]
    if name == "mutable":
        a[0] = bytearray(a[0])
    if name == "bool":
        return replace(m.Registration.from_bytes(a[0]), stride=True).to_bytes()
    if name == "unsupported":
        a[4] = b"x"
    if name == "untrusted":
        book = m.MemoryRegistry(D, pulse)
    s = book.open(*a)
    if name == "duplicate":
        return book.open(*fixture(m, horizon=3)[1])
    if name == "retry":
        assert outcome(s.append_fail) == c.R_BEACON_CONFLICT
        return s.append_fail()
    if name == "reason":
        return s.append_fail(7)
    if name in ("job", "fork"):
        row = demo.reveal(s, pulse(1001))
        rec = q.Record.from_bytes(c.RevealRec.from_bytes(row[0]).record)
        if name == "job":
            rec = replace(rec, job_id="2")
        else:
            s.append_fail()
        return s.append_reveal(rec.to_bytes(), q.Sidecars(*row[1:]))
    if name in ("wire", "height", "typed", "builder"):
        t = s.append_fail().append_fail()
        if name in ("wire", "height"):
            return t.append(fail(t if name == "wire" else s))
        return t.append_reveal(b"" if name == "builder" else bytes(543), q.Sidecars(b"", b"", b""))


def load_copy(path, source):
    path.write_text(source)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    try:
        spec.loader.exec_module(module)
    finally:
        del sys.modules[path.stem]
    return module


@pytest.mark.parametrize("before,after,name,good,bad", CASES)
def test_mutation(tmp_path, before, after, name, good, bad):
    src = inspect.getsource(r)
    assert src.count(before) == 1 and good != bad
    assert outcome(lambda: probe(r, name)) == good
    control = load_copy(tmp_path / "control.py", src)
    assert outcome(lambda: probe(control, name)) == good
    mutant = load_copy(tmp_path / "mutant.py", src.replace(before, after))
    assert outcome(lambda: probe(mutant, name)) == bad
```

FILE: experiments/qblock_registered_nist_demo.py

```python
"""Retrospective NIST replay. No evidence of prospective publication or hardware."""

import json
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from simtheory.ledger import H
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6 as r
from simtheory.quantum.qblock_beacon import BeaconAdapter, BeaconDescriptor

DIR = Path(__file__).parent / "golden"
FIRST = 2066072
PIN = bytes.fromhex("ae2fc7e88420a17f75bb9dc7a6ae5312ce8409b2816600bae536317ae6a7953b")


def setup() -> tuple[q.Genesis, q.Manifest]:
    m = q.Manifest(tuple((b, b, H(q.P_LOGICAL, bytes([b]))) for b in q.NEUTRAL))
    return q.Genesis(b"s" * 32, m.digest(), b"r" * 32), m


def reveal(state: r.RegisteredChain6, pulse: bytes, counts: tuple[int, ...] | None = None) -> tuple[bytes, ...]:
    s = state.chain
    h = s.quantum_height + 1
    side = q.Sidecars(bytes([s.basis]), b"executed", b"calibration")
    inner = q.Chain(s.genesis, s.manifest, s.basis, h - 1, s.quantum_tip, s.used)
    if counts is None:
        counts = q.synthetic_counts(s.basis, state.identity[0] + h.to_bytes(8, "little"))
    rec = inner.build(counts, "synthetic", str(h), s.basis, side)
    b = c.forced_successor5(pulse, s.basis, h)
    rec = replace(rec, successor_basis=b, successor_state_root=q.state_root(s.genesis.region_id, b))
    return (
        c.RevealRec(s.chain_tip, h, s.sel(h), pulse, rec.to_bytes()).to_bytes(),
        side.logical,
        side.executed,
        side.calibration,
    )


def snapshot(state: r.RegisteredChain6) -> dict[str, Any]:
    s = state.chain
    return dict(
        height=s.quantum_height,
        basis=s.basis,
        registration_hash=state.identity[0].hex(),
        outer=s.chain_tip.hex(),
        inner=s.quantum_tip.hex(),
        used=sorted(s.used),
        verified_unverified_missing=state.denominator,
        history=s.history,
    )


def authority(desc: BeaconDescriptor, archive: dict[str, Any]) -> r.MemoryRegistry:
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "archive.json"
        path.write_text(json.dumps(archive))
        adapter = BeaconAdapter(path, desc, PIN, FIRST)
    return r.MemoryRegistry(desc.to_bytes(), adapter, retrospective=True)


def build() -> dict[str, Any]:
    data = json.loads((DIR / "nist_beacon_chain2_pulses_2066072_2066091.json").read_bytes())
    desc = BeaconDescriptor(
        2,
        data["not_before"],
        data["not_after"],
        bytes.fromhex(data["pulses"][0]["certificateId"]),
        int(data["modulus_hex"], 16),
    )
    archive = dict(
        version=1, beacon_id=desc.beacon_id().hex(), certificate_der=data["certificate_der_hex"], pulses=data["pulses"]
    )
    g, m = setup()
    p = r.ExperimentPolicy(b"N" * 32, 6)
    values = [bytes.fromhex(x["outputValue"]) for x in data["pulses"]]
    reg = r.Registration(p.experiment_id, desc.beacon_id(), g.hash(), FIRST, 1, 6, FIRST, values[0], p.digest())
    args = (reg.to_bytes(), g.to_bytes(), m.to_bytes(), desc.to_bytes(), p.to_bytes(), r.RETRO)
    state = authority(desc, archive).open(*args)
    states = [snapshot(state)]
    rows = []
    for h in range(1, 7):
        row = reveal(state, values[h])
        state = state.append(row[0], q.Sidecars(*row[1:]))
        states.append(snapshot(state))
        rows.append([x.hex() for x in row])
    names = ("registration", "genesis", "manifest", "descriptor", "policy", "evidence")
    return dict(
        status="retrospective synthetic histograms; pulses already public",
        archive=archive,
        wire={k: v.hex() for k, v in zip(names, args, strict=True)},
        states=states,
        records=rows,
        order=["outer", "logical", "executed", "calibration"],
        domains=[
            "st-qb-c6-reg",
            "st-qb-c6-beacon",
            "st-qb-c6-policy",
            c.P_START5.decode(),
            c.P_SELECT5.decode(),
            c.P_REVEAL5.decode(),
            c.P_FAIL5.decode(),
            q.P_GENESIS.decode(),
            q.P_BLOCK.decode(),
            q.P_MANIFEST.decode(),
        ],
    )


def replay(data: dict[str, Any]) -> r.RegisteredChain6:
    w = data["wire"]
    desc = BeaconDescriptor.from_bytes(bytes.fromhex(w["descriptor"]))
    args = tuple(
        bytes.fromhex(w[k]) for k in ("registration", "genesis", "manifest", "descriptor", "policy", "evidence")
    )
    rows = [tuple(bytes.fromhex(v) for v in row) for row in data["records"]]
    return r.replay_registered(
        authority(desc, data["archive"]), args[0], args[1], args[2], args[3], args[4], args[5], rows
    )


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DIR / "qblock_registered_nist6.json"
    path.write_text(json.dumps(build(), indent=2) + "\n")
    result = json.loads(path.read_bytes())
    assert json.loads(json.dumps(snapshot(replay(result)))) == result["states"][-1]
    print(result["status"])
    for item in result["states"]:
        print(item["height"], item["outer"], item["inner"])
```

FILE: experiments/golden/qblock_registered_nist6.json

**Size:** 98,637 bytes (96.33 KiB). Exceeds the requested 60 KB limit.

**SHA-256:** `0a39694a66262debfbe284a43f7df6ac59ddca5adba4b54bdc86886ca948b8b6`

Regenerate from the repository root with `PYTHONPATH=src python experiments/qblock_registered_nist_demo.py`.

The generated file includes the historical NIST archive, registration, descriptor, policy, retrospective evidence marker, genesis, manifest, all six records with their sidecars, and all seven state snapshots including genesis.

### Finding table

| Finding | Status in this delivery | Evidence |
|---|---|---|
| P0-C5R-01 | Closed for QRG6 reference profile | test_identity, test_mutation beacon, policy, trust, unsupported |
| P0-C5R-02 | Closed on byte ingress and inherited core | test_manifest_and_attempts |
| P1-C5R-03 | Closed | test_horizon, test_manifest_and_attempts |
| P1-C5R-04 | Closed on registered builders | test_horizon, test_complete_log |
| P1-C5R-05 | Closed | test_order, test_mutation empty, overflow, edge |
| P1-C5R-06 | Closed within one authority. Global deployment open | test_order, test_identity, test_steering |
| P1-C5R-07 | Closed for malformed inputs and adapter classifications tested | test_anchor, test_anchor_latch_and_lookup_error, test_order |
| P0-C5R-08 | Synthetic inclusion and suspension closed. Production publication and durable quarantine open | test_conflict, test_publication_and_precedence, test_anchor_latch_and_lookup_error |
| P0-C5R-09 | Reference policy and denominator closed. Provider accounting open | test_manifest_and_attempts, test_complete_log, test_zero_support |
| P1-C5R-10 | Open for full Q5/Q6 conformance and independent verification. New replay and 31 exact mutations covered | test_nist, test_mutation, test_zero_support |
| P1-C5R-11 | Open for the full statistical experiments. Deterministic paired trajectories, reclosure and conflicting schedules covered | test_steering |
| P2-C5-12 | Closed for the requested manifest gate | test_manifest_and_attempts, test_mutation shots, short |

### Original source SHA-256 checksums

For Claude to verify the files after copying, these are the hashes of the original tested UTF-8 files with LF endings and a final newline.

| File | SHA-256 |
|---|---|
| qblock_registration6.py | `a1c39d863dc343adc0e49470bfd6bd7e58c89333a56c60282b07583c4ed33540` |
| test_qblock_registration6.py | `c768cb0203ed18ed6a57297a882001c6fd2b2f99ac69c60884e1e27cbed3bc9c` |
| test_qblock_registration6_mutants.py | `7b4505ff2a2f55239c2b81317a81ce2be6ffe09b8c589f66f503180f05073a15` |
| qblock_registered_nist_demo.py | `9bea43901a4968626eefa108be986ea2360e9447585e37496ba1ce1ea5988bc1` |

Original acceptance run: **47 passed, 1 warning, 31/31 mutants killed, Ruff passed, strict mypy passed on both implementation and demo.**

The historical NIST replay remains explicitly retrospective. Production publication authentication, persistent registry enforcement, and provider-authenticated hardware attempt accounting remain open.
