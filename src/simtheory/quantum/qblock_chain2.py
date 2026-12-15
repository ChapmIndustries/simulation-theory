"""Chain of quantum blocks under selection rule 2 (commit-then-reveal sandwich).

Reuses Record, Sidecars, verify_record and the strict encoder from qblock.py, and
commit_digest / select2 from qblock_select2.py, without modifying either module.

Three record kinds with fixed-width little-endian encodings and domain-separated
hashes:

- COMMIT: job label, histogram digest, pulse index and 64-byte output of the
  latest beacon pulse known at commit time, previous chain head.
- REVEAL: full measurement Record plus pulse index and output of the selecting
  pulse (must be commit_pulse + K).
- FAIL: closes a commit whose reveal did not arrive within the window or was
  invalid. Advances the chain head but not the quantum ledger state.

Beacon values are obtained through an injected lookup pulse_index -> 64 bytes.
"""

from __future__ import annotations

import struct
from collections.abc import Callable
from dataclasses import dataclass, replace

from simtheory.ledger import H
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_select2 as s2

# Domain separation tags (blake2b person <= 16 bytes)
P_COMMIT = b"st-qb-c2-commit"
P_REVEAL = b"st-qb-c2-reveal"
P_FAIL = b"st-qb-c2-fail"

# Manifest constants
K = 2
assert K >= 2
WINDOW = 10
PULSE_LEN = 64
JOB_LEN = 64

# Fixed layouts
# COMMIT: magic4 + ver4 + kind1 + job64 + digest32 + pulse_idx8 + pulse_val64 + prev32
_COMMIT = struct.Struct("<4sIB64s32sQ64s32s")
# REVEAL: magic4 + ver4 + kind1 + commit_hash32 + record543 + sel_idx8 + sel_val64 + prev32
_REVEAL = struct.Struct("<4sIB32s543sQ64s32s")
# FAIL: magic4 + ver4 + kind1 + commit_hash32 + reason_code4 + prev32
_FAIL = struct.Struct("<4sIB32sI32s")

assert _COMMIT.size == 4 + 4 + 1 + 64 + 32 + 8 + 64 + 32
assert _REVEAL.size == 4 + 4 + 1 + 32 + 543 + 8 + 64 + 32
assert _FAIL.size == 4 + 4 + 1 + 32 + 4 + 32


class Reject(ValueError):
    """Chain-2 rule violation. The message begins with a machine-readable code."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        msg = f"{code}: {detail}" if detail else code
        super().__init__(msg)


# Rule codes
R_SELECT_PULSE = "C2-SELECT-PULSE"
R_DIGEST = "C2-DIGEST-MISMATCH"
R_JOB = "C2-JOB-REUSED"
R_OPEN = "C2-OPEN-COMMIT"
R_WINDOW = "C2-WINDOW-EXCEEDED"
R_BEACON = "C2-BEACON-MISMATCH"
R_QUANTUM = "C2-QUANTUM-INVALID"
R_SUCCESSOR = "C2-SUCCESSOR-MISMATCH"
R_PULSE_VALUE = "C2-PULSE-VALUE"
R_NO_OPEN = "C2-NO-OPEN-COMMIT"
R_KIND = "C2-UNKNOWN-KIND"
R_CANONICAL = "C2-NOT-CANONICAL"
R_HEIGHT = "C2-HEIGHT"
R_PARENT = "C2-PARENT"
R_USED = "C2-RECEIPT-USED"
R_VERDICT = "C2-VERDICT"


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
            b"QCC2", 1, 0, _pad_job(self.job), self.digest,
            self.pulse_index, self.pulse_value, self.prev_head)

    @classmethod
    def from_bytes(cls, data: bytes) -> CommitRec:
        if type(data) is not bytes or len(data) != _COMMIT.size:
            raise Reject(R_CANONICAL, f"commit is exactly {_COMMIT.size} bytes")
        f = _COMMIT.unpack(data)
        if f[0] != b"QCC2" or f[1] != 1 or f[2] != 0:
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
    record: bytes          # canonical qb.Record bytes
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
            b"QCR2", 1, 1, self.commit_hash, self.record,
            self.select_index, self.select_value, self.prev_head)

    @classmethod
    def from_bytes(cls, data: bytes) -> RevealRec:
        if type(data) is not bytes or len(data) != _REVEAL.size:
            raise Reject(R_CANONICAL, f"reveal is exactly {_REVEAL.size} bytes")
        f = _REVEAL.unpack(data)
        if f[0] != b"QCR2" or f[1] != 1 or f[2] != 1:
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
    prev_head: bytes

    def to_bytes(self) -> bytes:
        if type(self.reason_code) is not int or not 0 <= self.reason_code <= qb.U32_MAX:
            raise ValueError("reason code")
        if type(self.commit_hash) is not bytes or len(self.commit_hash) != 32:
            raise ValueError("commit hash")
        if type(self.prev_head) is not bytes or len(self.prev_head) != 32:
            raise ValueError("prev head")
        return _FAIL.pack(b"QCF2", 1, 2, self.commit_hash, self.reason_code, self.prev_head)

    @classmethod
    def from_bytes(cls, data: bytes) -> FailRec:
        if type(data) is not bytes or len(data) != _FAIL.size:
            raise Reject(R_CANONICAL, f"fail is exactly {_FAIL.size} bytes")
        f = _FAIL.unpack(data)
        if f[0] != b"QCF2" or f[1] != 1 or f[2] != 2:
            raise Reject(R_KIND, "not a FAIL record")
        rec = cls(f[3], f[4], f[5])
        if rec.to_bytes() != data:
            raise Reject(R_CANONICAL, "fail not canonical")
        return rec

    def hash(self) -> bytes:
        return H(P_FAIL, self.to_bytes())


def witness_statement(commit_bytes: bytes) -> str:
    """Exactly what an outside timestamp witness must attest for this commit."""
    crec = CommitRec.from_bytes(commit_bytes)
    p = crec.pulse_index
    return (
        f"The outside timestamp witness must attest that the commit "
        f"(job={crec.job!r}, digest={crec.digest.hex()}, "
        f"naming pulse {p}) was published and publicly available "
        f"strictly before the issuance of beacon pulse {p + K}. "
        f"Commit bytes: {commit_bytes.hex()}"
    )


@dataclass
class Chain2:
    """State of a selection-rule-2 quantum chain."""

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
    k: int = K
    window: int = WINDOW

    @classmethod
    def start(cls, genesis: qb.Genesis, manifest: qb.Manifest,
              pulse_lookup: Callable[[int], bytes]) -> Chain2:
        if manifest.digest() != genesis.manifest_digest:
            raise Reject(R_QUANTUM, "manifest mismatch")
        if genesis.model_digest != qb.model_digest():
            raise Reject(R_QUANTUM, "model mismatch")
        tip = genesis.hash()
        return cls(genesis, manifest, qb.VACUUM, 0, tip, tip,
                   frozenset(), frozenset(), None, pulse_lookup)

    def _check_window(self, current_pulse: int) -> None:
        if self.open_commit is not None and current_pulse > self.open_commit.pulse_index + self.window:
            raise Reject(R_WINDOW, "unrevealed commit older than the window")

    def append_commit(self, job: str, digest: bytes, pulse_index: int) -> Chain2:
        """Append a COMMIT. Requires no open commit and that the pulse value matches the beacon."""
        if self.open_commit is not None:
            raise Reject(R_OPEN, "COMMIT must be followed by its REVEAL or FAIL before any other COMMIT")
        if job in self.used_jobs:
            raise Reject(R_JOB, "a job label can appear in at most one COMMIT")
        self._check_window(pulse_index)
        try:
            value = self.pulse_lookup(pulse_index)
        except Exception as e:
            raise Reject(R_BEACON, f"beacon lookup failed: {e}") from e
        if type(value) is not bytes or len(value) != PULSE_LEN:
            raise Reject(R_BEACON, "beacon returned non-64-byte value")
        crec = CommitRec(job, digest, pulse_index, value, self.chain_tip)
        crec.to_bytes()  # ensure canonical
        return replace(
            self,
            chain_tip=crec.hash(),
            used_jobs=self.used_jobs | {job},
            open_commit=crec,
        )

    def append_reveal(self, record_bytes: bytes, select_index: int, side: qb.Sidecars) -> Chain2:
        """Append a REVEAL for the open commit. Advances quantum state only on success."""
        if self.open_commit is None:
            raise Reject(R_NO_OPEN, "no open COMMIT to reveal")
        self._check_window(select_index)
        if select_index != self.open_commit.pulse_index + self.k:
            raise Reject(R_SELECT_PULSE,
                         f"selecting pulse index must be exactly commit pulse index + {self.k}")
        try:
            sel_value = self.pulse_lookup(select_index)
        except Exception as e:
            raise Reject(R_BEACON, f"beacon lookup failed: {e}") from e
        if type(sel_value) is not bytes or len(sel_value) != PULSE_LEN:
            raise Reject(R_BEACON, "beacon returned non-64-byte value")
        # Decode and check the embedded Record against quantum rules, using the
        # old selection temporarily so that verify_record can be reused.
        try:
            rec = qb.Record.from_bytes(record_bytes)
        except qb.Reject as e:
            raise Reject(R_QUANTUM, str(e)) from e
        if s2.commit_digest(rec.counts) != self.open_commit.digest:
            raise Reject(R_DIGEST, "a reveal must match its commit digest")
        # Temporary record whose successor matches the v0.1 select, so verify_record
        # checks every other invariant.
        temp_succ = qb.select(self.genesis.hash(), self.quantum_tip, rec.height,
                              self.genesis.region_id, rec.counts) if rec.neutral_shots else self.basis
        temp_rec = replace(rec, successor_basis=temp_succ,
                           successor_state_root=qb.state_root(self.genesis.region_id, temp_succ))
        temp_chain = qb.Chain(
            self.genesis, self.manifest, self.basis, self.quantum_height,
            self.quantum_tip, self.used_receipts)
        try:
            temp_chain.verify_record(temp_rec.to_bytes(), side)
        except qb.Reject as e:
            raise Reject(R_QUANTUM, str(e)) from e
        # Now check the real successor under rule 2.
        try:
            real_succ = s2.select2(sel_value, self.open_commit.digest, rec.counts)
        except s2.Reject as e:
            raise Reject(R_QUANTUM, str(e)) from e
        if rec.successor_basis != real_succ or rec.successor_state_root != qb.state_root(
                self.genesis.region_id, real_succ):
            raise Reject(R_SUCCESSOR, "successor is not the one select2 produces")
        if rec.verdict != 1:
            raise Reject(R_VERDICT, "reveal of a FAIL-verdict histogram is invalid; issue FAIL")
        if rec.counts[rec.successor_basis] <= 0:
            raise Reject(R_QUANTUM, "selected state was never measured")
        # Build the reveal record
        rrec = RevealRec(self.open_commit.hash(), record_bytes, select_index, sel_value, self.chain_tip)
        new_receipts = self.used_receipts | {(rec.backend_name, rec.job_id, rec.circuit_index)}
        return replace(
            self,
            basis=rec.successor_basis,
            quantum_height=rec.height,
            quantum_tip=rec.hash(),
            chain_tip=rrec.hash(),
            used_receipts=new_receipts,
            open_commit=None,
        )

    def append_fail(self, reason_code: int) -> Chain2:
        """Close the open commit with a FAIL. Advances head, not ledger state."""
        if self.open_commit is None:
            raise Reject(R_NO_OPEN, "no open COMMIT to fail")
        # A FAIL is always allowed to close, even past the window.
        frec = FailRec(self.open_commit.hash(), reason_code, self.chain_tip)
        return replace(
            self,
            chain_tip=frec.hash(),
            open_commit=None,
        )

    def append(self, data: bytes, side: qb.Sidecars | None = None) -> Chain2:
        """Dispatch on the first four bytes. side is required for REVEAL."""
        if len(data) < 4:
            raise Reject(R_KIND, "record too short")
        magic = data[:4]
        if magic == b"QCC2":
            crec = CommitRec.from_bytes(data)
            if crec.prev_head != self.chain_tip:
                raise Reject(R_PARENT, "wrong previous chain head")
            try:
                looked = self.pulse_lookup(crec.pulse_index)
            except Exception as e:
                raise Reject(R_BEACON, f"beacon lookup failed: {e}") from e
            if looked != crec.pulse_value:
                raise Reject(R_BEACON, "commit pulse value does not match beacon")
            return self.append_commit(crec.job, crec.digest, crec.pulse_index)
        if magic == b"QCR2":
            if side is None:
                raise Reject(R_QUANTUM, "sidecars required for reveal")
            rrec = RevealRec.from_bytes(data)
            if rrec.prev_head != self.chain_tip:
                raise Reject(R_PARENT, "wrong previous chain head")
            if self.open_commit is None or rrec.commit_hash != self.open_commit.hash():
                raise Reject(R_NO_OPEN, "reveal does not match the open commit")
            try:
                looked = self.pulse_lookup(rrec.select_index)
            except Exception as e:
                raise Reject(R_BEACON, f"beacon lookup failed: {e}") from e
            if looked != rrec.select_value:
                raise Reject(R_BEACON, "selecting pulse value does not match beacon")
            return self.append_reveal(rrec.record, rrec.select_index, side)
        if magic == b"QCF2":
            frec = FailRec.from_bytes(data)
            if frec.prev_head != self.chain_tip:
                raise Reject(R_PARENT, "wrong previous chain head")
            if self.open_commit is None or frec.commit_hash != self.open_commit.hash():
                raise Reject(R_NO_OPEN, "fail does not match the open commit")
            return self.append_fail(frec.reason_code)
        raise Reject(R_KIND, "unknown record magic")


def replay(genesis: qb.Genesis, manifest: qb.Manifest,
           records: list[tuple[bytes, qb.Sidecars | None]],
           pulse_lookup: Callable[[int], bytes]) -> Chain2:
    """Replay a sequence of (record_bytes, optional_sidecars) from genesis."""
    chain = Chain2.start(genesis, manifest, pulse_lookup)
    for data, side in records:
        chain = chain.append(data, side)
    return chain
