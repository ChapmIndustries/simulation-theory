"""Chain of quantum blocks on a beacon schedule (design B).

Chain 5 removes every input the producer can vary from the successor. The
selecting pulse of height h is start_pulse + h * stride, fixed at genesis.
The successor is a function of that pulse value, the current basis and the
height only: no digest, no job label, no previous record hash. A REVEAL and
a FAIL at the same height therefore give the same basis; only the verified
counter differs. Withdrawing, presigning, withholding or grinding a record
cannot move the successor.

Reuses Record, Sidecars, verify_record from qblock.py. Does not modify
chains 3 or 4.
"""

from __future__ import annotations

import struct
from collections.abc import Callable
from dataclasses import dataclass, replace

from simtheory.ledger import H
from simtheory.quantum import qblock as qb

P_START5 = b"st-qb-c5-start"
P_SELECT5 = b"st-qb-c5-select"
P_REVEAL5 = b"st-qb-c5-reveal"
P_FAIL5 = b"st-qb-c5-fail"

PULSE_LEN = 64
RECORD_LEN = qb.RECORD_LENGTH
REASON_ORDINARY = 0

# REVEAL: magic, version, kind, prev_head, height, select_index, select_value, record
_REVEAL = struct.Struct("<4sIB32sQQ64s543s")
# FAIL: magic, version, kind, prev_head, height, select_index, select_value, reason, successor
_FAIL = struct.Struct("<4sIB32sQQ64sII")

assert _REVEAL.size == 4 + 4 + 1 + 32 + 8 + 8 + 64 + 543
assert _FAIL.size == 4 + 4 + 1 + 32 + 8 + 8 + 64 + 4 + 4
assert RECORD_LEN == 543


class Reject(ValueError):
    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {detail}" if detail else code)


R_START = "C5-START"
R_STRIDE = "C5-STRIDE"
R_HEIGHT = "C5-HEIGHT"
R_SELECT = "C5-SELECT-INDEX"
R_BEACON = "C5-BEACON"
R_PULSE_MISSING = "C5-PULSE-MISSING"
R_PARENT = "C5-PARENT"
R_SUCCESSOR = "C5-SUCCESSOR"
R_QUANTUM = "C5-QUANTUM"
R_ACCEPTANCE = "C5-ACCEPTANCE"
R_VERDICT = "C5-VERDICT"
R_USED = "C5-USED"
R_KIND = "C5-UNKNOWN-KIND"
R_CANONICAL = "C5-NOT-CANONICAL"
R_REASON = "C5-REASON"
R_SIDECAR = "C5-SIDECAR"


def sel(start_pulse: int, stride: int, height: int) -> int:
    """Selecting pulse of height h: start_pulse + h * stride. Nothing else."""
    return start_pulse + height * stride


def forced_successor5(pulse_value: bytes, basis: int, height: int) -> int:
    """Successor from the pulse, the basis and the height. No producer input."""
    if len(pulse_value) < 8:
        raise Reject(R_BEACON, "pulse too short")
    if basis not in qb.NEUTRAL:
        raise Reject(R_QUANTUM, "basis is not charge neutral")
    if height < 1:
        raise Reject(R_HEIGHT, "height must be at least 1")
    weights = qb.reference_weights(basis)
    d = H(P_SELECT5, pulse_value + height.to_bytes(8, "little") + basis.to_bytes(4, "little"))
    j = int.from_bytes(d[:8], "little") % qb.DENOMINATOR
    run = 0
    for b in qb.NEUTRAL:
        run += weights[b]
        if run > j:
            return b
    raise AssertionError("unreachable")


@dataclass(frozen=True)
class RevealRec:
    prev_head: bytes
    height: int
    select_index: int
    select_value: bytes
    record: bytes

    def to_bytes(self) -> bytes:
        if len(self.prev_head) != 32 or len(self.select_value) != 64 or len(self.record) != RECORD_LEN:
            raise ValueError("reveal field length")
        return _REVEAL.pack(
            b"QCR5", 1, 1, self.prev_head, self.height, self.select_index, self.select_value, self.record
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> RevealRec:
        if len(data) != _REVEAL.size:
            raise Reject(R_CANONICAL, "reveal length")
        f = _REVEAL.unpack(data)
        if f[0] != b"QCR5" or f[1] != 1 or f[2] != 1:
            raise Reject(R_KIND, "not a REVEAL")
        rec = cls(f[3], f[4], f[5], f[6], f[7])
        if rec.to_bytes() != data:
            raise Reject(R_CANONICAL, "reveal not canonical")
        return rec

    def hash(self) -> bytes:
        return H(P_REVEAL5, self.to_bytes())


@dataclass(frozen=True)
class FailRec:
    prev_head: bytes
    height: int
    select_index: int
    select_value: bytes
    reason_code: int
    successor_basis: int

    def to_bytes(self) -> bytes:
        if len(self.prev_head) != 32 or len(self.select_value) != 64:
            raise ValueError("fail field length")
        return _FAIL.pack(
            b"QCF5",
            1,
            2,
            self.prev_head,
            self.height,
            self.select_index,
            self.select_value,
            self.reason_code,
            self.successor_basis,
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> FailRec:
        if len(data) != _FAIL.size:
            raise Reject(R_CANONICAL, "fail length")
        f = _FAIL.unpack(data)
        if f[0] != b"QCF5" or f[1] != 1 or f[2] != 2:
            raise Reject(R_KIND, "not a FAIL")
        rec = cls(f[3], f[4], f[5], f[6], f[7], f[8])
        if rec.to_bytes() != data:
            raise Reject(R_CANONICAL, "fail not canonical")
        return rec

    def hash(self) -> bytes:
        return H(P_FAIL5, self.to_bytes())


@dataclass
class Chain5:
    """Beacon-scheduled chain. The successor depends on the pulse, the basis and the height."""

    genesis: qb.Genesis
    manifest: qb.Manifest
    basis: int
    quantum_height: int
    quantum_tip: bytes
    chain_tip: bytes
    used: frozenset[tuple[str, str, int]]
    pulse_lookup: Callable[[int], bytes]
    start_pulse: int
    stride: int
    verified_blocks: int = 0
    unverified_blocks: int = 0
    history: tuple[tuple[int, int, bool], ...] = ()

    @classmethod
    def start(
        cls,
        genesis: qb.Genesis,
        manifest: qb.Manifest,
        pulse_lookup: Callable[[int], bytes],
        start_pulse: int,
        stride: int,
    ) -> Chain5:
        if start_pulse < 0:
            raise Reject(R_START, "start_pulse must be >= 0")
        if stride < 1:
            raise Reject(R_STRIDE, "stride must be >= 1")
        if manifest.digest() != genesis.manifest_digest:
            raise Reject(R_QUANTUM, "manifest mismatch")
        if genesis.model_digest != qb.model_digest():
            raise Reject(R_QUANTUM, "model mismatch")
        tip = H(
            P_START5,
            genesis.hash() + start_pulse.to_bytes(8, "little") + stride.to_bytes(8, "little"),
        )
        return cls(
            genesis,
            manifest,
            qb.VACUUM,
            0,
            genesis.hash(),
            tip,
            frozenset(),
            pulse_lookup,
            start_pulse,
            stride,
            0,
            0,
            (),
        )

    def sel(self, height: int) -> int:
        return sel(self.start_pulse, self.stride, height)

    def _lookup(self, index: int) -> bytes:
        try:
            value = self.pulse_lookup(index)
        except Exception as e:
            raise Reject(R_PULSE_MISSING, f"pulse does not exist: {e}") from e
        if len(value) != PULSE_LEN:
            raise Reject(R_BEACON, "beacon returned a value that is not 64 bytes")
        return value

    def trajectory(self) -> list[tuple[int, int, bool]]:
        """(height, basis, verified) for every block, in order."""
        return list(self.history)

    def append_reveal(self, record_bytes: bytes, side: qb.Sidecars) -> Chain5:
        height = self.quantum_height + 1
        select_index = self.sel(height)
        select_value = self._lookup(select_index)
        try:
            rec = qb.Record.from_bytes(record_bytes)
        except qb.Reject as e:
            raise Reject(R_QUANTUM, str(e)) from e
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
        temp_chain = qb.Chain(self.genesis, self.manifest, self.basis, self.quantum_height, self.quantum_tip, self.used)
        try:
            temp_chain.verify_record(temp_rec.to_bytes(), side)
        except qb.Reject as e:
            raise Reject(R_QUANTUM, str(e)) from e
        forced = forced_successor5(select_value, self.basis, height)
        if rec.successor_basis != forced:
            raise Reject(R_SUCCESSOR, "successor is not the forced successor")
        if rec.successor_state_root != qb.state_root(self.genesis.region_id, forced):
            raise Reject(R_SUCCESSOR, "successor state root is not the root of the forced successor")
        if rec.verdict != 1:
            raise Reject(R_VERDICT, "reveal of a failing histogram is invalid")
        if (rec.backend_name, rec.job_id, rec.circuit_index) in self.used:
            raise Reject(R_USED, "provider receipt already consumed")
        rrec = RevealRec(self.chain_tip, height, select_index, select_value, record_bytes)
        return replace(
            self,
            basis=forced,
            quantum_height=height,
            quantum_tip=rec.hash(),
            chain_tip=rrec.hash(),
            used=self.used | {(rec.backend_name, rec.job_id, rec.circuit_index)},
            verified_blocks=self.verified_blocks + 1,
            history=self.history + ((height, forced, True),),
        )

    def append_fail(self, reason_code: int = REASON_ORDINARY) -> Chain5:
        if reason_code != REASON_ORDINARY:
            raise Reject(R_REASON, "reason code must be 0")
        height = self.quantum_height + 1
        select_index = self.sel(height)
        select_value = self._lookup(select_index)
        forced = forced_successor5(select_value, self.basis, height)
        frec = FailRec(self.chain_tip, height, select_index, select_value, reason_code, forced)
        return replace(
            self,
            basis=forced,
            quantum_height=height,
            quantum_tip=frec.hash(),
            chain_tip=frec.hash(),
            unverified_blocks=self.unverified_blocks + 1,
            history=self.history + ((height, forced, False),),
        )

    def append(self, data: bytes, side: qb.Sidecars | None = None) -> Chain5:
        """Byte path: every stored field is compared with the value the chain computes or looks up."""
        if len(data) < 4:
            raise Reject(R_KIND, "record too short")
        magic = data[:4]
        if magic == b"QCR5":
            if side is None:
                raise Reject(R_SIDECAR, "sidecars required")
            rrec = RevealRec.from_bytes(data)
            height = self.quantum_height + 1
            if rrec.height != height:
                raise Reject(R_HEIGHT, "stored height is not quantum_height + 1")
            if rrec.select_index != self.sel(height):
                raise Reject(R_SELECT, "stored select index is not the scheduled pulse")
            looked = self._lookup(rrec.select_index)
            if looked != rrec.select_value:
                raise Reject(R_BEACON, "stored select value differs from the beacon")
            if rrec.prev_head != self.chain_tip:
                raise Reject(R_PARENT, "stored prev_head differs from the chain tip")
            return self.append_reveal(rrec.record, side)
        if magic == b"QCF5":
            frec = FailRec.from_bytes(data)
            height = self.quantum_height + 1
            if frec.height != height:
                raise Reject(R_HEIGHT, "stored height is not quantum_height + 1")
            if frec.select_index != self.sel(height):
                raise Reject(R_SELECT, "stored select index is not the scheduled pulse")
            looked = self._lookup(frec.select_index)
            if looked != frec.select_value:
                raise Reject(R_BEACON, "stored select value differs from the beacon")
            if frec.prev_head != self.chain_tip:
                raise Reject(R_PARENT, "stored prev_head differs from the chain tip")
            if frec.reason_code != REASON_ORDINARY:
                raise Reject(R_REASON, "stored reason code is not 0")
            forced = forced_successor5(looked, self.basis, height)
            if frec.successor_basis != forced:
                raise Reject(R_SUCCESSOR, "stored successor differs from the forced successor")
            return self.append_fail(frec.reason_code)
        raise Reject(R_KIND, "unknown record magic")


def replay(
    genesis: qb.Genesis,
    manifest: qb.Manifest,
    records: list[tuple[bytes, qb.Sidecars | None]],
    pulse_lookup: Callable[[int], bytes],
    start_pulse: int,
    stride: int,
) -> Chain5:
    chain = Chain5.start(genesis, manifest, pulse_lookup, start_pulse, stride)
    for data, side in records:
        chain = chain.append(data, side)
    return chain
