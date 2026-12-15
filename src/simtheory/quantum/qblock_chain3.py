"""Chain of quantum blocks under selection rule 3 with forced successor on both REVEAL and FAIL.

Registration A chain 3. The successor is a pure function of (selecting pulse value,
committed digest, current basis). A REVEAL whose histogram passes acceptance applies
that successor and is VERIFIED. A FAIL applies the same successor, advances the
quantum state, and is UNVERIFIED. Withdrawing therefore gains nothing: the draw has
already happened and is recorded.

Reuses Record, Sidecars, verify_record and the strict encoder from qblock.py, and
the reference-draw of qblock_select3, without modifying either module.

Layouts match chain 2 except magic and domain strings are chain-3 ones, and the
FAIL record carries the selecting pulse and the forced successor.
"""

from __future__ import annotations

import struct
from collections.abc import Callable
from dataclasses import dataclass, replace

from simtheory.ledger import H
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_select2 as s2
from simtheory.quantum import qblock_select3 as s3

# Domain separation tags (blake2b person <= 16 bytes)
P_COMMIT = b"st-qb-c3-commit"
P_REVEAL = b"st-qb-c3-reveal"
P_FAIL = b"st-qb-c3-fail"

# Defaults
DEFAULT_K = 5
assert DEFAULT_K >= 2
PULSE_LEN = 64
JOB_LEN = 64

# Fixed layouts (COMMIT and REVEAL identical in shape to chain 2; FAIL extended)
# COMMIT: magic4 + ver4 + kind1 + job64 + digest32 + pulse_idx8 + pulse_val64 + prev32
_COMMIT = struct.Struct("<4sIB64s32sQ64s32s")
# REVEAL: magic4 + ver4 + kind1 + commit_hash32 + record543 + sel_idx8 + sel_val64 + prev32
_REVEAL = struct.Struct("<4sIB32s543sQ64s32s")
# FAIL: magic4 + ver4 + kind1 + commit_hash32 + reason4 + sel_idx8 + sel_val64 + succ1 + prev32
_FAIL = struct.Struct("<4sIB32sIQ64sB32s")

assert _COMMIT.size == 4 + 4 + 1 + 64 + 32 + 8 + 64 + 32
assert _REVEAL.size == 4 + 4 + 1 + 32 + 543 + 8 + 64 + 32
assert _FAIL.size == 150
assert _FAIL.size == 4 + 4 + 1 + 32 + 4 + 8 + 64 + 1 + 32


class Reject(ValueError):
    """Chain-3 rule violation. The message begins with a machine-readable code."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        msg = f"{code}: {detail}" if detail else code
        super().__init__(msg)


# Rule codes
R_SELECT_PULSE = "C3-SELECT-PULSE"
R_DIGEST = "C3-DIGEST-MISMATCH"
R_JOB = "C3-JOB-REUSED"
R_OPEN = "C3-OPEN-COMMIT"
R_BEACON = "C3-BEACON-MISMATCH"
R_QUANTUM = "C3-QUANTUM-INVALID"
R_SUCCESSOR = "C3-SUCCESSOR-MISMATCH"
R_NO_OPEN = "C3-NO-OPEN-COMMIT"
R_KIND = "C3-UNKNOWN-KIND"
R_CANONICAL = "C3-NOT-CANONICAL"
R_PARENT = "C3-PARENT"
R_VERDICT = "C3-VERDICT"
R_PULSE_MISSING = "C3-PULSE-MISSING"
R_ACCEPTANCE = "C3-ACCEPTANCE"


def forced_successor(beacon: bytes, digest: bytes, basis: int) -> int:
    """Pure function: successor from selecting pulse, committed digest and current basis.

    This is the select3 draw without consulting the counts. Everyone who knows the
    pulse value, the digest and the basis can compute it before any reveal arrives.
    """
    if type(beacon) is not bytes or len(beacon) < 8:
        raise Reject(R_BEACON, "beacon must be at least 8 bytes")
    if type(digest) is not bytes or len(digest) != 32:
        raise Reject(R_DIGEST, "digest must be 32 bytes")
    if basis not in qb.NEUTRAL:
        raise Reject(R_QUANTUM, "basis is not charge neutral")
    weights = qb.reference_weights(basis)
    m = qb.DENOMINATOR
    d = H(s3.P_SELECT3, beacon + digest)
    j = int.from_bytes(d[:8], "little") % m
    run = 0
    for b in qb.NEUTRAL:
        run += weights[b]
        if run > j:
            return b
    raise AssertionError("unreachable")


def _pad_job(job: str) -> bytes:
    raw = job.encode("ascii")
    if not 1 <= len(raw) <= JOB_LEN or any(not 0x20 <= c <= 0x7E for c in raw):
        raise ValueError("job label must be 1 to 64 printable ASCII characters")
    return raw + bytes(JOB_LEN - len(raw))


def _unpad_job(raw: bytes) -> str:
    body = raw.rstrip(b"\x00")
    if not body or any(not 0x20 <= c <= 0x7E for c in body):
        raise Reject(R_CANONICAL, "job label empty or not printable ASCII")
    return body.decode("ascii")


@dataclass(frozen=True)
class CommitRec:
    job: str
    digest: bytes
    pulse_index: int
    pulse_value: bytes
    prev_head: bytes

    def to_bytes(self) -> bytes:
        if type(self.pulse_index) is not int or not 0 <= self.pulse_index <= qb.U64_MAX:
            raise ValueError("pulse index")
        if type(self.pulse_value) is not bytes or len(self.pulse_value) != PULSE_LEN:
            raise ValueError("pulse value must be 64 bytes")
        if type(self.digest) is not bytes or len(self.digest) != 32:
            raise ValueError("digest")
        if type(self.prev_head) is not bytes or len(self.prev_head) != 32:
            raise ValueError("prev head")
        return _COMMIT.pack(
            b"QCC3", 1, 0, _pad_job(self.job), self.digest, self.pulse_index, self.pulse_value, self.prev_head
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> CommitRec:
        if type(data) is not bytes or len(data) != _COMMIT.size:
            raise Reject(R_CANONICAL, f"commit is exactly {_COMMIT.size} bytes")
        f = _COMMIT.unpack(data)
        if f[0] != b"QCC3" or f[1] != 1 or f[2] != 0:
            raise Reject(R_KIND, "not a COMMIT record")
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
    prev_head: bytes

    def to_bytes(self) -> bytes:
        if type(self.select_index) is not int or not 0 <= self.select_index <= qb.U64_MAX:
            raise ValueError("select index")
        if type(self.select_value) is not bytes or len(self.select_value) != PULSE_LEN:
            raise ValueError("select value")
        if type(self.commit_hash) is not bytes or len(self.commit_hash) != 32:
            raise ValueError("commit hash")
        if type(self.record) is not bytes or len(self.record) != qb.RECORD_LENGTH:
            raise ValueError("record")
        if type(self.prev_head) is not bytes or len(self.prev_head) != 32:
            raise ValueError("prev head")
        return _REVEAL.pack(
            b"QCR3", 1, 1, self.commit_hash, self.record, self.select_index, self.select_value, self.prev_head
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> RevealRec:
        if type(data) is not bytes or len(data) != _REVEAL.size:
            raise Reject(R_CANONICAL, f"reveal is exactly {_REVEAL.size} bytes")
        f = _REVEAL.unpack(data)
        if f[0] != b"QCR3" or f[1] != 1 or f[2] != 1:
            raise Reject(R_KIND, "not a REVEAL record")
        rec = cls(f[3], f[4], f[5], f[6], f[7])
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
    prev_head: bytes

    def to_bytes(self) -> bytes:
        if type(self.reason_code) is not int or not 0 <= self.reason_code <= qb.U32_MAX:
            raise ValueError("reason code")
        if type(self.select_index) is not int or not 0 <= self.select_index <= qb.U64_MAX:
            raise ValueError("select index")
        if type(self.select_value) is not bytes or len(self.select_value) != PULSE_LEN:
            raise ValueError("select value")
        if type(self.successor_basis) is not int or not 0 <= self.successor_basis <= 255:
            raise ValueError("successor basis")
        if type(self.commit_hash) is not bytes or len(self.commit_hash) != 32:
            raise ValueError("commit hash")
        if type(self.prev_head) is not bytes or len(self.prev_head) != 32:
            raise ValueError("prev head")
        return _FAIL.pack(
            b"QCF3",
            1,
            2,
            self.commit_hash,
            self.reason_code,
            self.select_index,
            self.select_value,
            self.successor_basis,
            self.prev_head,
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> FailRec:
        if type(data) is not bytes or len(data) != _FAIL.size:
            raise Reject(R_CANONICAL, f"fail is exactly {_FAIL.size} bytes")
        f = _FAIL.unpack(data)
        if f[0] != b"QCF3" or f[1] != 1 or f[2] != 2:
            raise Reject(R_KIND, "not a FAIL record")
        rec = cls(f[3], f[4], f[5], f[6], f[7], f[8])
        if rec.to_bytes() != data:
            raise Reject(R_CANONICAL, "fail not canonical")
        return rec

    def hash(self) -> bytes:
        return H(P_FAIL, self.to_bytes())


def witness_statement(commit_bytes: bytes, k: int = DEFAULT_K) -> str:
    """Exactly what an outside timestamp witness must attest for this commit."""
    crec = CommitRec.from_bytes(commit_bytes)
    p = crec.pulse_index
    return (
        f"The outside timestamp witness must attest that the commit "
        f"(job={crec.job!r}, digest={crec.digest.hex()}, "
        f"naming pulse {p}) was published and publicly available "
        f"strictly before the issuance of beacon pulse {p + k}. "
        f"Commit bytes: {commit_bytes.hex()}"
    )


@dataclass
class Chain3:
    """State of a selection-rule-3 quantum chain with forced successor on FAIL."""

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
    verified_blocks: int = 0
    unverified_blocks: int = 0
    k: int = DEFAULT_K

    @classmethod
    def start(
        cls, genesis: qb.Genesis, manifest: qb.Manifest, pulse_lookup: Callable[[int], bytes], k: int = DEFAULT_K
    ) -> Chain3:
        if k < 2:
            raise Reject(R_SELECT_PULSE, "K must be at least 2")
        if manifest.digest() != genesis.manifest_digest:
            raise Reject(R_QUANTUM, "manifest mismatch")
        if genesis.model_digest != qb.model_digest():
            raise Reject(R_QUANTUM, "model mismatch")
        tip = genesis.hash()
        return cls(genesis, manifest, qb.VACUUM, 0, tip, tip, frozenset(), frozenset(), None, pulse_lookup, 0, 0, k)

    def _lookup(self, index: int) -> bytes:
        try:
            value = self.pulse_lookup(index)
        except Exception as e:
            raise Reject(R_PULSE_MISSING, f"selecting pulse does not exist: {e}") from e
        if type(value) is not bytes or len(value) != PULSE_LEN:
            raise Reject(R_BEACON, "beacon returned non-64-byte value")
        return value

    def append_commit(self, job: str, digest: bytes, pulse_index: int) -> Chain3:
        """Append a COMMIT. An open commit blocks every other commit."""
        if self.open_commit is not None:
            raise Reject(R_OPEN, "COMMIT must be followed by its REVEAL or FAIL before any other COMMIT")
        if job in self.used_jobs:
            raise Reject(R_JOB, "a job label can appear in at most one COMMIT")
        value = self._lookup(pulse_index)
        crec = CommitRec(job, digest, pulse_index, value, self.chain_tip)
        crec.to_bytes()
        return replace(
            self,
            chain_tip=crec.hash(),
            used_jobs=self.used_jobs | {job},
            open_commit=crec,
        )

    def append_reveal(self, record_bytes: bytes, select_index: int, side: qb.Sidecars) -> Chain3:
        """Append a REVEAL. Passing histogram applies the forced successor and is VERIFIED."""
        if self.open_commit is None:
            raise Reject(R_NO_OPEN, "no open COMMIT to reveal")
        if select_index != self.open_commit.pulse_index + self.k:
            raise Reject(R_SELECT_PULSE, f"selecting pulse index must be exactly commit pulse index + {self.k}")
        sel_value = self._lookup(select_index)
        try:
            rec = qb.Record.from_bytes(record_bytes)
        except qb.Reject as e:
            raise Reject(R_QUANTUM, str(e)) from e
        if s2.commit_digest(rec.counts) != self.open_commit.digest:
            raise Reject(R_DIGEST, "a reveal must match its commit digest")
        weights = qb.reference_weights(self.basis)
        st = qb.statistics(rec.counts, weights)
        if not st.passed:
            raise Reject(R_ACCEPTANCE, "histogram fails acceptance; issue FAIL")
        # Temporary record whose successor matches the v0.1 select, so verify_record
        # checks every invariant except the rule-3 successor and the measured-once rule.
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
        if rec.successor_basis != forced or rec.successor_state_root != qb.state_root(self.genesis.region_id, forced):
            raise Reject(R_SUCCESSOR, "successor is not the forced successor")
        if rec.verdict != 1:
            raise Reject(R_VERDICT, "reveal of a FAIL-verdict histogram is invalid; issue FAIL")
        rrec = RevealRec(self.open_commit.hash(), record_bytes, select_index, sel_value, self.chain_tip)
        new_receipts = self.used_receipts | {(rec.backend_name, rec.job_id, rec.circuit_index)}
        return replace(
            self,
            basis=forced,
            quantum_height=rec.height,
            quantum_tip=rec.hash(),
            chain_tip=rrec.hash(),
            used_receipts=new_receipts,
            open_commit=None,
            verified_blocks=self.verified_blocks + 1,
        )

    def append_fail(self, reason_code: int, select_index: int, successor_basis: int) -> Chain3:
        """Close the open commit with a FAIL that APPLIES the forced successor.

        Advances quantum height and tip. Marks the block UNVERIFIED. The successor
        must equal forced_successor of the selecting pulse; a wrong successor is rejected.
        The selecting pulse must already exist.
        """
        if self.open_commit is None:
            raise Reject(R_NO_OPEN, "no open COMMIT to fail")
        if select_index != self.open_commit.pulse_index + self.k:
            raise Reject(R_SELECT_PULSE, f"selecting pulse index must be exactly commit pulse index + {self.k}")
        sel_value = self._lookup(select_index)
        forced = forced_successor(sel_value, self.open_commit.digest, self.basis)
        if successor_basis != forced:
            raise Reject(R_SUCCESSOR, "FAIL successor is not the forced successor")
        frec = FailRec(self.open_commit.hash(), reason_code, select_index, sel_value, successor_basis, self.chain_tip)
        return replace(
            self,
            basis=forced,
            quantum_height=self.quantum_height + 1,
            quantum_tip=frec.hash(),
            chain_tip=frec.hash(),
            open_commit=None,
            unverified_blocks=self.unverified_blocks + 1,
        )

    def append(self, data: bytes, side: qb.Sidecars | None = None) -> Chain3:
        """Dispatch on the first four bytes. side is required for REVEAL."""
        if len(data) < 4:
            raise Reject(R_KIND, "record too short")
        magic = data[:4]
        if magic == b"QCC3":
            crec = CommitRec.from_bytes(data)
            if crec.prev_head != self.chain_tip:
                raise Reject(R_PARENT, "wrong previous chain head")
            looked = self._lookup(crec.pulse_index)
            if looked != crec.pulse_value:
                raise Reject(R_BEACON, "commit pulse value does not match beacon")
            return self.append_commit(crec.job, crec.digest, crec.pulse_index)
        if magic == b"QCR3":
            if side is None:
                raise Reject(R_QUANTUM, "sidecars required for reveal")
            rrec = RevealRec.from_bytes(data)
            if rrec.prev_head != self.chain_tip:
                raise Reject(R_PARENT, "wrong previous chain head")
            if self.open_commit is None or rrec.commit_hash != self.open_commit.hash():
                raise Reject(R_NO_OPEN, "reveal does not match the open commit")
            looked = self._lookup(rrec.select_index)
            if looked != rrec.select_value:
                raise Reject(R_BEACON, "selecting pulse value does not match beacon")
            return self.append_reveal(rrec.record, rrec.select_index, side)
        if magic == b"QCF3":
            frec = FailRec.from_bytes(data)
            if frec.prev_head != self.chain_tip:
                raise Reject(R_PARENT, "wrong previous chain head")
            if self.open_commit is None or frec.commit_hash != self.open_commit.hash():
                raise Reject(R_NO_OPEN, "fail does not match the open commit")
            looked = self._lookup(frec.select_index)
            if looked != frec.select_value:
                raise Reject(R_BEACON, "selecting pulse value does not match beacon")
            return self.append_fail(frec.reason_code, frec.select_index, frec.successor_basis)
        raise Reject(R_KIND, "unknown record magic")


def replay(
    genesis: qb.Genesis,
    manifest: qb.Manifest,
    records: list[tuple[bytes, qb.Sidecars | None]],
    pulse_lookup: Callable[[int], bytes],
    k: int = DEFAULT_K,
) -> Chain3:
    """Replay a sequence of (record_bytes, optional_sidecars) from genesis."""
    chain = Chain3.start(genesis, manifest, pulse_lookup, k)
    for data, side in records:
        chain = chain.append(data, side)
    return chain
