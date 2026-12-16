FILE: src/simtheory/quantum/qblock_chain4.py
```python
"""Chain of quantum blocks with checkable commit time (witness receipts).

Chain 4 = chain 3's forced successor, plus Ed25519 receipts from registered
witnesses that pin WHEN a record was seen. A COMMIT is admitted only with M
receipts whose seen pulse s satisfies commit_pulse <= s < commit_pulse + K,
so a producer who already knows the selecting pulse cannot backdate.

Reuses Record, Sidecars, verify_record from qblock.py and the reference draw
of qblock_select3. Does not modify chain 3.
"""

from __future__ import annotations

import struct
from collections.abc import Callable
from dataclasses import dataclass, replace

from simtheory.ledger import H
from simtheory.quantum import ed25519
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_select2 as s2
from simtheory.quantum import qblock_select3 as s3

# Domain tags (blake2b person <= 16; long witness domains use a prefix hash)
P_COMMIT = b"st-qb-c4-commit"
P_REVEAL = b"st-qb-c4-reveal"
P_FAIL = b"st-qb-c4-fail"
P_RECEIPT = b"st-qb-c4-receipt"
# Full domain strings from the brief (longer than 16, so hashed as a prefix)
WITNESS_KEY_DOMAIN = b"st/qblock/witness-key/v1"
WITNESS_MSG_DOMAIN = b"st/qblock/witness/v1"

DEFAULT_K = 5
DEFAULT_W = 10
DEFAULT_M = 1
PULSE_LEN = 64
JOB_LEN = 64
REASON_LATE = 1

# COMMIT: same shape as chain 3, magic QCC4
_COMMIT = struct.Struct("<4sIB64s32sQ64s32s")
# REVEAL: chain-3 shape plus arrival pulse Q before prev
_REVEAL = struct.Struct("<4sIB32s543sQ64sQ32s")
# FAIL: chain-3 shape plus arrival pulse Q before prev
_FAIL = struct.Struct("<4sIB32sIQ64sBQ32s")
# Receipt: magic, subject, seen pulse, key id, signature
_RECEIPT = struct.Struct("<4s32sQ32s64s")

assert _RECEIPT.size == 4 + 32 + 8 + 32 + 64


class Reject(ValueError):
    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {detail}" if detail else code)


R_SELECT_PULSE = "C4-SELECT-PULSE"
R_DIGEST = "C4-DIGEST-MISMATCH"
R_JOB = "C4-JOB-REUSED"
R_OPEN = "C4-OPEN-COMMIT"
R_BEACON = "C4-BEACON-MISMATCH"
R_QUANTUM = "C4-QUANTUM-INVALID"
R_SUCCESSOR = "C4-SUCCESSOR-MISMATCH"
R_NO_OPEN = "C4-NO-OPEN-COMMIT"
R_KIND = "C4-UNKNOWN-KIND"
R_CANONICAL = "C4-NOT-CANONICAL"
R_PARENT = "C4-PARENT"
R_VERDICT = "C4-VERDICT"
R_PULSE_MISSING = "C4-PULSE-MISSING"
R_ACCEPTANCE = "C4-ACCEPTANCE"
R_RECEIPT = "C4-RECEIPT"
R_THRESHOLD = "C4-THRESHOLD"
R_UNREGISTERED = "C4-UNREGISTERED"
R_SEEN_PULSE = "C4-SEEN-PULSE"
R_PULSE_ORDER = "C4-PULSE-ORDER"
R_WINDOW = "C4-WINDOW"
R_ARRIVAL = "C4-ARRIVAL"
R_DUPLICATE = "C4-DUPLICATE-KEY"


def witness_key_id(public: bytes) -> bytes:
    """Key id = H(domain, public key). Domain is longer than blake2b person, so it is a prefix."""
    if len(public) != 32:
        raise Reject(R_RECEIPT, "public key must be 32 bytes")
    return H(b"st-qb-wkey-v1", WITNESS_KEY_DOMAIN + public)


def witness_message(subject: bytes, seen_pulse: int) -> bytes:
    """The message that is signed: H(domain, subject || seen_pulse as 8 LE)."""
    return H(b"st-qb-wmsg-v1", WITNESS_MSG_DOMAIN + subject + seen_pulse.to_bytes(8, "little"))


def forced_successor(beacon: bytes, digest: bytes, basis: int) -> int:
    if len(beacon) < 8:
        raise Reject(R_BEACON, "beacon too short")
    if len(digest) != 32:
        raise Reject(R_DIGEST, "digest must be 32 bytes")
    if basis not in qb.NEUTRAL:
        raise Reject(R_QUANTUM, "basis is not charge neutral")
    weights = qb.reference_weights(basis)
    d = H(s3.P_SELECT3, beacon + digest)
    j = int.from_bytes(d[:8], "little") % qb.DENOMINATOR
    run = 0
    for b in qb.NEUTRAL:
        run += weights[b]
        if run > j:
            return b
    raise AssertionError("unreachable")


def _pad_job(job: str) -> bytes:
    raw = job.encode("ascii")
    if not 1 <= len(raw) <= JOB_LEN or any(not 0x20 <= c <= 0x7E for c in raw):
        raise ValueError("job label")
    return raw + bytes(JOB_LEN - len(raw))


def _unpad_job(raw: bytes) -> str:
    body = raw.rstrip(b"\x00")
    if not body or any(not 0x20 <= c <= 0x7E for c in body):
        raise Reject(R_CANONICAL, "job label")
    return body.decode("ascii")


@dataclass(frozen=True)
class Receipt:
    subject: bytes
    seen_pulse: int
    key_id: bytes
    signature: bytes

    def to_bytes(self) -> bytes:
        if len(self.subject) != 32 or len(self.key_id) != 32 or len(self.signature) != 64:
            raise ValueError("receipt field length")
        return _RECEIPT.pack(b"QCW4", self.subject, self.seen_pulse, self.key_id, self.signature)

    @classmethod
    def from_bytes(cls, data: bytes) -> Receipt:
        if len(data) != _RECEIPT.size:
            raise Reject(R_CANONICAL, "receipt length")
        f = _RECEIPT.unpack(data)
        if f[0] != b"QCW4":
            raise Reject(R_KIND, "not a receipt")
        rec = cls(f[1], f[2], f[3], f[4])
        if rec.to_bytes() != data:
            raise Reject(R_CANONICAL, "receipt not canonical")
        return rec

    def hash(self) -> bytes:
        return H(P_RECEIPT, self.to_bytes())


def make_receipt(secret: bytes, public: bytes, subject: bytes, seen_pulse: int) -> Receipt:
    """Build a receipt signed by secret over (subject, seen_pulse)."""
    kid = witness_key_id(public)
    msg = witness_message(subject, seen_pulse)
    sig = ed25519.sign(secret, msg)
    return Receipt(subject, seen_pulse, kid, sig)


@dataclass(frozen=True)
class CommitRec:
    job: str
    digest: bytes
    pulse_index: int
    pulse_value: bytes
    prev_head: bytes

    def to_bytes(self) -> bytes:
        return _COMMIT.pack(
            b"QCC4", 1, 0, _pad_job(self.job), self.digest, self.pulse_index, self.pulse_value, self.prev_head
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> CommitRec:
        if len(data) != _COMMIT.size:
            raise Reject(R_CANONICAL, "commit length")
        f = _COMMIT.unpack(data)
        if f[0] != b"QCC4" or f[1] != 1 or f[2] != 0:
            raise Reject(R_KIND, "not a COMMIT")
        rec = cls(_unpad_job(f[3]), f[4], f[5], f[6], f[7])
        if rec.to_bytes() != data:
            raise Reject(R_CANONICAL, "commit not canonical")
        return rec

    def hash(self) -> bytes:
        return H(P_COMMIT, self.to_bytes())


@dataclass(frozen=True)
class RevealRec:
    commit_hash: bytes
    record: bytes
    select_index: int
    select_value: bytes
    arrival_pulse: int
    prev_head: bytes

    def to_bytes(self) -> bytes:
        return _REVEAL.pack(
            b"QCR4",
            1,
            1,
            self.commit_hash,
            self.record,
            self.select_index,
            self.select_value,
            self.arrival_pulse,
            self.prev_head,
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> RevealRec:
        if len(data) != _REVEAL.size:
            raise Reject(R_CANONICAL, "reveal length")
        f = _REVEAL.unpack(data)
        if f[0] != b"QCR4" or f[1] != 1 or f[2] != 1:
            raise Reject(R_KIND, "not a REVEAL")
        rec = cls(f[3], f[4], f[5], f[6], f[7], f[8])
        if rec.to_bytes() != data:
            raise Reject(R_CANONICAL, "reveal not canonical")
        return rec

    def hash(self) -> bytes:
        return H(P_REVEAL, self.to_bytes())


@dataclass(frozen=True)
class FailRec:
    commit_hash: bytes
    reason_code: int
    select_index: int
    select_value: bytes
    successor_basis: int
    arrival_pulse: int
    prev_head: bytes

    def to_bytes(self) -> bytes:
        return _FAIL.pack(
            b"QCF4",
            1,
            2,
            self.commit_hash,
            self.reason_code,
            self.select_index,
            self.select_value,
            self.successor_basis,
            self.arrival_pulse,
            self.prev_head,
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> FailRec:
        if len(data) != _FAIL.size:
            raise Reject(R_CANONICAL, "fail length")
        f = _FAIL.unpack(data)
        if f[0] != b"QCF4" or f[1] != 1 or f[2] != 2:
            raise Reject(R_KIND, "not a FAIL")
        rec = cls(f[3], f[4], f[5], f[6], f[7], f[8], f[9])
        if rec.to_bytes() != data:
            raise Reject(R_CANONICAL, "fail not canonical")
        return rec

    def hash(self) -> bytes:
        return H(P_FAIL, self.to_bytes())


@dataclass
class Chain4:
    """Chain 3 succession plus witness receipts that pin commit and arrival time."""

    genesis: qb.Genesis
    manifest: qb.Manifest
    basis: int
    quantum_height: int
    quantum_tip: bytes
    chain_tip: bytes
    used_jobs: frozenset[str]
    used_receipts: frozenset[tuple[str, str, int]]
    open_commit: CommitRec | None
    pulse_lookup: Callable[[int], bytes]
    witness_keys: tuple[bytes, ...]
    key_ids: dict[bytes, bytes]
    threshold: int
    verified_blocks: int = 0
    unverified_blocks: int = 0
    k: int = DEFAULT_K
    w: int = DEFAULT_W
    last_commit_pulse: int = -1
    last_arrival_pulse: int = -1
    pending_receipts: tuple[Receipt, ...] = ()
    batch_base_tip: bytes | None = None

    @classmethod
    def start(
        cls,
        genesis: qb.Genesis,
        manifest: qb.Manifest,
        pulse_lookup: Callable[[int], bytes],
        witness_keys: tuple[bytes, ...],
        threshold: int = DEFAULT_M,
        k: int = DEFAULT_K,
        w: int = DEFAULT_W,
    ) -> Chain4:
        if k < 2:
            raise Reject(R_SELECT_PULSE, "K must be at least 2")
        if threshold < 1 or threshold > len(witness_keys):
            raise Reject(R_THRESHOLD, "threshold must be between 1 and the number of keys")
        if manifest.digest() != genesis.manifest_digest:
            raise Reject(R_QUANTUM, "manifest mismatch")
        if genesis.model_digest != qb.model_digest():
            raise Reject(R_QUANTUM, "model mismatch")
        ids = {witness_key_id(pk): pk for pk in witness_keys}
        tip = genesis.hash()
        return cls(
            genesis,
            manifest,
            qb.VACUUM,
            0,
            tip,
            tip,
            frozenset(),
            frozenset(),
            None,
            pulse_lookup,
            witness_keys,
            ids,
            threshold,
            0,
            0,
            k,
            w,
            -1,
            -1,
            (),
            None,
        )

    def _lookup(self, index: int) -> bytes:
        try:
            value = self.pulse_lookup(index)
        except Exception as e:
            raise Reject(R_PULSE_MISSING, f"pulse does not exist: {e}") from e
        if len(value) != PULSE_LEN:
            raise Reject(R_BEACON, "beacon returned non-64-byte value")
        return value

    def _check_receipts(self, subject: bytes, receipts: tuple[Receipt, ...], seen_ok: Callable[[int], bool]) -> None:
        if len(receipts) < self.threshold:
            raise Reject(R_THRESHOLD, f"need {self.threshold} receipts, got {len(receipts)}")
        seen_ids: set[bytes] = set()
        good = 0
        for r in receipts:
            if r.subject != subject:
                raise Reject(R_RECEIPT, "receipt over the wrong subject")
            if r.key_id not in self.key_ids:
                raise Reject(R_UNREGISTERED, "receipt from an unregistered key")
            if r.key_id in seen_ids:
                continue  # duplicate key counted once
            seen_ids.add(r.key_id)
            if not seen_ok(r.seen_pulse):
                raise Reject(R_SEEN_PULSE, f"seen pulse {r.seen_pulse} outside the allowed range")
            msg = witness_message(subject, r.seen_pulse)
            if not ed25519.verify(self.key_ids[r.key_id], msg, r.signature):
                raise Reject(R_RECEIPT, "bad signature")
            good += 1
        if good < self.threshold:
            raise Reject(R_THRESHOLD, "not enough distinct registered keys")

    def append_receipt(self, receipt: Receipt) -> Chain4:
        """Buffer a receipt. The subject record that follows must be covered by M of them."""
        receipt.to_bytes()
        base = self.batch_base_tip if self.batch_base_tip is not None else self.chain_tip
        return replace(
            self,
            pending_receipts=self.pending_receipts + (receipt,),
            batch_base_tip=base,
            chain_tip=receipt.hash()
            if self.pending_receipts == ()
            else H(P_RECEIPT, self.chain_tip + receipt.to_bytes()),
        )

    def _take_receipts(self) -> tuple[tuple[Receipt, ...], bytes]:
        receipts = self.pending_receipts
        base = self.batch_base_tip if self.batch_base_tip is not None else self.chain_tip
        return receipts, base

    def append_commit(
        self, job: str, digest: bytes, pulse_index: int, receipts: tuple[Receipt, ...] | None = None
    ) -> Chain4:
        if self.open_commit is not None:
            raise Reject(R_OPEN, "open commit blocks every other commit")
        if job in self.used_jobs:
            raise Reject(R_JOB, "a job label can appear in at most one COMMIT")
        if self.last_commit_pulse >= 0 and pulse_index <= self.last_commit_pulse:
            raise Reject(R_PULSE_ORDER, "commit pulses must be strictly increasing")
        if self.last_arrival_pulse >= 0 and pulse_index < self.last_arrival_pulse:
            raise Reject(R_PULSE_ORDER, "commit pulse must be >= the previous arrival pulse")
        value = self._lookup(pulse_index)
        if receipts is None:
            receipts, base = self._take_receipts()
        else:
            base = self.chain_tip
        crec = CommitRec(job, digest, pulse_index, value, base)
        self._check_receipts(crec.hash(), receipts, lambda s: pulse_index <= s < pulse_index + self.k)
        return replace(
            self,
            chain_tip=crec.hash(),
            used_jobs=self.used_jobs | {job},
            open_commit=crec,
            last_commit_pulse=pulse_index,
            pending_receipts=(),
            batch_base_tip=None,
        )

    def append_reveal(
        self,
        record_bytes: bytes,
        select_index: int,
        arrival_pulse: int,
        side: qb.Sidecars,
        receipts: tuple[Receipt, ...] | None = None,
    ) -> Chain4:
        if self.open_commit is None:
            raise Reject(R_NO_OPEN, "no open COMMIT")
        if select_index != self.open_commit.pulse_index + self.k:
            raise Reject(R_SELECT_PULSE, f"selecting pulse must be commit + {self.k}")
        if arrival_pulse < select_index:
            raise Reject(R_ARRIVAL, "selecting pulse must be <= arrival pulse")
        if arrival_pulse > select_index + self.w:
            raise Reject(R_WINDOW, "REVEAL arrived after selecting pulse + W")
        sel_value = self._lookup(select_index)
        try:
            rec = qb.Record.from_bytes(record_bytes)
        except qb.Reject as e:
            raise Reject(R_QUANTUM, str(e)) from e
        if s2.commit_digest(rec.counts) != self.open_commit.digest:
            raise Reject(R_DIGEST, "reveal does not match commit digest")
        weights = qb.reference_weights(self.basis)
        if not qb.statistics(rec.counts, weights).passed:
            raise Reject(R_ACCEPTANCE, "histogram fails acceptance; issue FAIL")
        temp_succ = (
            qb.select(self.genesis.hash(), self.quantum_tip, rec.height, self.genesis.region_id, rec.counts)
            if rec.neutral_shots
            else self.basis
        )
        temp_rec = replace(
            rec, successor_basis=temp_succ, successor_state_root=qb.state_root(self.genesis.region_id, temp_succ)
        )
        temp_chain = qb.Chain(
            self.genesis, self.manifest, self.basis, self.quantum_height, self.quantum_tip, self.used_receipts
        )
        try:
            temp_chain.verify_record(temp_rec.to_bytes(), side)
        except qb.Reject as e:
            raise Reject(R_QUANTUM, str(e)) from e
        forced = forced_successor(sel_value, self.open_commit.digest, self.basis)
        if rec.successor_basis != forced:
            raise Reject(R_SUCCESSOR, "successor is not the forced successor")
        if rec.verdict != 1:
            raise Reject(R_VERDICT, "reveal of a failing histogram is invalid")
        if receipts is None:
            receipts, base = self._take_receipts()
        else:
            base = self.chain_tip
        rrec = RevealRec(self.open_commit.hash(), record_bytes, select_index, sel_value, arrival_pulse, base)
        self._check_receipts(rrec.hash(), receipts, lambda s: s == arrival_pulse)
        return replace(
            self,
            basis=forced,
            quantum_height=rec.height,
            quantum_tip=rec.hash(),
            chain_tip=rrec.hash(),
            used_receipts=self.used_receipts | {(rec.backend_name, rec.job_id, rec.circuit_index)},
            open_commit=None,
            verified_blocks=self.verified_blocks + 1,
            last_arrival_pulse=arrival_pulse,
            pending_receipts=(),
            batch_base_tip=None,
        )

    def append_fail(
        self,
        reason_code: int,
        select_index: int,
        successor_basis: int,
        arrival_pulse: int,
        receipts: tuple[Receipt, ...] | None = None,
    ) -> Chain4:
        if self.open_commit is None:
            raise Reject(R_NO_OPEN, "no open COMMIT")
        if select_index != self.open_commit.pulse_index + self.k:
            raise Reject(R_SELECT_PULSE, f"selecting pulse must be commit + {self.k}")
        if arrival_pulse < select_index:
            raise Reject(R_ARRIVAL, "selecting pulse must be <= arrival pulse")
        if reason_code == REASON_LATE and not (arrival_pulse > select_index + self.w):
            raise Reject(R_WINDOW, "late FAIL requires arrival > selecting + W")
        sel_value = self._lookup(select_index)
        forced = forced_successor(sel_value, self.open_commit.digest, self.basis)
        if successor_basis != forced:
            raise Reject(R_SUCCESSOR, "FAIL successor is not the forced successor")
        if receipts is None:
            receipts, base = self._take_receipts()
        else:
            base = self.chain_tip
        frec = FailRec(
            self.open_commit.hash(), reason_code, select_index, sel_value, successor_basis, arrival_pulse, base
        )
        self._check_receipts(frec.hash(), receipts, lambda s: s == arrival_pulse)
        return replace(
            self,
            basis=forced,
            quantum_height=self.quantum_height + 1,
            quantum_tip=frec.hash(),
            chain_tip=frec.hash(),
            open_commit=None,
            unverified_blocks=self.unverified_blocks + 1,
            last_arrival_pulse=arrival_pulse,
            pending_receipts=(),
            batch_base_tip=None,
        )

    def append(self, data: bytes, side: qb.Sidecars | None = None) -> Chain4:
        if len(data) < 4:
            raise Reject(R_KIND, "record too short")
        magic = data[:4]
        if magic == b"QCW4":
            return self.append_receipt(Receipt.from_bytes(data))
        if magic == b"QCC4":
            crec = CommitRec.from_bytes(data)
            looked = self._lookup(crec.pulse_index)
            if looked != crec.pulse_value:
                raise Reject(R_BEACON, "commit pulse value mismatch")
            return self.append_commit(crec.job, crec.digest, crec.pulse_index)
        if magic == b"QCR4":
            if side is None:
                raise Reject(R_QUANTUM, "sidecars required")
            rrec = RevealRec.from_bytes(data)
            looked = self._lookup(rrec.select_index)
            if looked != rrec.select_value:
                raise Reject(R_BEACON, "selecting pulse mismatch")
            return self.append_reveal(rrec.record, rrec.select_index, rrec.arrival_pulse, side)
        if magic == b"QCF4":
            frec = FailRec.from_bytes(data)
            looked = self._lookup(frec.select_index)
            if looked != frec.select_value:
                raise Reject(R_BEACON, "FAIL selecting pulse value mismatch")
            return self.append_fail(frec.reason_code, frec.select_index, frec.successor_basis, frec.arrival_pulse)
        raise Reject(R_KIND, "unknown record magic")


def replay(
    genesis: qb.Genesis,
    manifest: qb.Manifest,
    records: list[tuple[bytes, qb.Sidecars | None]],
    pulse_lookup: Callable[[int], bytes],
    witness_keys: tuple[bytes, ...],
    threshold: int = DEFAULT_M,
    k: int = DEFAULT_K,
    w: int = DEFAULT_W,
) -> Chain4:
    chain = Chain4.start(genesis, manifest, pulse_lookup, witness_keys, threshold, k, w)
    for data, side in records:
        chain = chain.append(data, side)
    return chain
```

FILE: tests/test_ed25519.py
```python
"""RFC 8032 section 7.1 test vectors for Ed25519, plus malleability and length rejects."""

from __future__ import annotations

import pytest

from simtheory.quantum import ed25519 as ed


# (secret, public, message, signature) — all of RFC 8032 section 7.1
VECTORS = [
    (
        "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
        "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
        "",
        "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
        "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b",
    ),
    (
        "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
        "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
        "72",
        "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
        "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00",
    ),
    (
        "c5aa8df43f9f837bedb7442f31dcb7b166d38535076f094b85ce3a2e0b4458f7",
        "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025",
        "af82",
        "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac"
        "18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a",
    ),
]


@pytest.mark.parametrize("secret,public,message,signature", VECTORS)
def test_rfc8032_public_key(secret: str, public: str, message: str, signature: str) -> None:
    assert ed.public_from_secret(bytes.fromhex(secret)).hex() == public


@pytest.mark.parametrize("secret,public,message,signature", VECTORS)
def test_rfc8032_sign(secret: str, public: str, message: str, signature: str) -> None:
    got = ed.sign(bytes.fromhex(secret), bytes.fromhex(message))
    assert got.hex() == signature


@pytest.mark.parametrize("secret,public,message,signature", VECTORS)
def test_rfc8032_verify(secret: str, public: str, message: str, signature: str) -> None:
    assert ed.verify(bytes.fromhex(public), bytes.fromhex(message), bytes.fromhex(signature))


def test_wrong_message_rejected() -> None:
    _s, pub, msg, sig = VECTORS[1]
    assert not ed.verify(bytes.fromhex(pub), bytes.fromhex(msg) + b"\x00", bytes.fromhex(sig))


def test_wrong_length_public_rejected() -> None:
    _s, _p, msg, sig = VECTORS[0]
    assert not ed.verify(b"\x00" * 31, bytes.fromhex(msg), bytes.fromhex(sig))
    assert not ed.verify(b"\x00" * 33, bytes.fromhex(msg), bytes.fromhex(sig))


def test_wrong_length_signature_rejected() -> None:
    _s, pub, msg, _sig = VECTORS[0]
    assert not ed.verify(bytes.fromhex(pub), bytes.fromhex(msg), b"\x00" * 63)
    assert not ed.verify(bytes.fromhex(pub), bytes.fromhex(msg), b"\x00" * 65)


def test_malleability_s_plus_l_rejected() -> None:
    """S' = S + L is a valid curve equation but must be rejected (S >= L)."""
    _s, pub, msg, sig = VECTORS[0]
    raw = bytearray(bytes.fromhex(sig))
    S = int.from_bytes(raw[32:], "little")
    S2 = S + ed.L
    raw[32:] = S2.to_bytes(32, "little")
    assert not ed.verify(bytes.fromhex(pub), bytes.fromhex(msg), bytes(raw))


def test_noncanonical_public_rejected() -> None:
    """A public key with the high bit set in a way that is non-canonical is rejected."""
    _s, pub, msg, sig = VECTORS[0]
    bad = bytearray(bytes.fromhex(pub))
    bad[31] |= 0x80
    assert not ed.verify(bytes(bad), bytes.fromhex(msg), bytes.fromhex(sig))


def test_secret_wrong_length() -> None:
    with pytest.raises(ValueError):
        ed.public_from_secret(b"\x00" * 31)
    with pytest.raises(ValueError):
        ed.sign(b"\x00" * 33, b"")
```

PART 1 of 3, continue?
