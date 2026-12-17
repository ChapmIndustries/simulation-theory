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

Admission follows CONTRACT_QuantumBlock v0.6 section 3.0: one fixed order of
checks, one public rejection identifier per rule, exactly ONE beacon lookup
per admission, and the new tip is the hash of the ORIGINAL bytes that were
checked (a record is never rebuilt from a second look at the environment).
The typed builders (append_reveal, append_fail) make the outer bytes from one
lookup and then go through the same byte admission as replay does.

A pulse lookup signals "this pulse does not exist" with LookupError (KeyError
from a table, or PulseMissing). BeaconConflict and BeaconAuthError name the
other two outcomes an authenticated adapter can report. Any other exception is
an operational failure (C5-BEACON-ERROR), never "missing". The lookups used in
this repository are unauthenticated test fixtures: nothing here proves where a
pulse came from.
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
U32_MAX = 2**32 - 1
U64_MAX = 2**64 - 1

# REVEAL: magic, version, kind, prev_head, height, select_index, select_value, record
_REVEAL = struct.Struct("<4sIB32sQQ64s543s")
# FAIL: magic, version, kind, prev_head, height, select_index, select_value, reason, successor
_FAIL = struct.Struct("<4sIB32sQQ64sII")

assert _REVEAL.size == 4 + 4 + 1 + 32 + 8 + 8 + 64 + 543  # 664
assert _FAIL.size == 4 + 4 + 1 + 32 + 8 + 8 + 64 + 4 + 4  # 129
assert RECORD_LEN == 543


class Reject(ValueError):
    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {detail}" if detail else code)


def _canonical_inputs(genesis: qb.Genesis, manifest: qb.Manifest) -> tuple[qb.Genesis, qb.Manifest]:
    """Strictly typed, deeply immutable copies of the two start inputs, or C5-GENESIS."""
    if type(genesis) is not qb.Genesis or type(manifest) is not qb.Manifest:
        raise Reject(R_GENESIS, "start needs a Genesis and a Manifest")
    fields = (genesis.seed, genesis.manifest_digest, genesis.region_id, genesis.model_digest)
    if not all(type(f) is bytes and len(f) == 32 for f in fields):
        raise Reject(R_GENESIS, "genesis fields are 32 bytes each")
    if not _is_uint(manifest.shots, U32_MAX) or type(manifest.circuits) not in (tuple, list):
        raise Reject(R_GENESIS, "manifest shots or circuit list malformed")
    circuits: list[tuple[int, int, bytes]] = []
    for entry in manifest.circuits:
        if type(entry) is not tuple or len(entry) != 3:
            raise Reject(R_GENESIS, "manifest entry malformed")
        index, basis, digest = entry
        if not _is_uint(index, U32_MAX) or not _is_uint(basis, 255) or type(digest) is not bytes:
            raise Reject(R_GENESIS, "manifest entry malformed")
        circuits.append((index, basis, digest))
    frozen = qb.Manifest(tuple(circuits), manifest.shots)
    try:
        frozen.to_bytes()
    except ValueError as e:
        raise Reject(R_GENESIS, str(e)) from e
    return genesis, frozen


class PulseMissing(LookupError):
    """The scheduled pulse does not exist (yet, or ever)."""


class BeaconConflict(Exception):
    """The adapter holds two different authenticated values for one pulse."""


class BeaconAuthError(Exception):
    """The adapter could not authenticate the pulse it was given."""


# Public rejection identifiers (contract v0.6 section 3).
R_GENESIS = "C5-GENESIS"
R_SCHEDULE = "C5-SCHEDULE"
R_FORMAT = "C5-FORMAT"
R_KIND = "C5-KIND"
R_HEIGHT = "C5-HEIGHT"
R_OVERFLOW = "C5-OVERFLOW"
R_PARENT = "C5-PARENT"
R_SELECT = "C5-SELECT-INDEX"
R_PULSE_MISSING = "C5-PULSE-MISSING"
R_BEACON_FORMAT = "C5-BEACON-FORMAT"
R_BEACON_MISMATCH = "C5-BEACON-MISMATCH"
R_BEACON_CONFLICT = "C5-BEACON-CONFLICT"
R_BEACON_AUTH = "C5-BEACON-AUTH"
R_BEACON_ERROR = "C5-BEACON-ERROR"
R_SIDECAR = "C5-SIDECAR"
R_RECORD = "C5-RECORD"
R_JOB_REUSED = "C5-JOB-REUSED"
R_ACCEPTANCE = "C5-ACCEPTANCE"
R_VERDICT = "C5-VERDICT"
R_SUCCESSOR = "C5-SUCCESSOR"
R_SUCCESSOR_ROOT = "C5-SUCCESSOR-ROOT"
R_QUANTUM = "C5-QUANTUM"
R_REASON = "C5-REASON"


def _is_uint(value: object, top: int) -> bool:
    """A real integer (a boolean is refused) in 0..top."""
    return type(value) is int and 0 <= value <= top


def sel(start_pulse: int, stride: int, height: int) -> int:
    """Selecting pulse of height h: start_pulse + h * stride. Nothing else."""
    return start_pulse + height * stride


def forced_successor5(pulse_value: bytes, basis: int, height: int) -> int:
    """Successor from the pulse, the basis and the height. No producer input."""
    if type(pulse_value) is not bytes or len(pulse_value) != PULSE_LEN:
        raise Reject(R_BEACON_FORMAT, "a pulse is exactly 64 bytes")
    if type(basis) is not int or basis not in qb.NEUTRAL:
        raise Reject(R_QUANTUM, "basis is not charge neutral")
    if not _is_uint(height, U64_MAX) or height < 1:
        raise Reject(R_HEIGHT, "height must be an integer from 1 to 2**64 - 1")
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
        for value, size in ((self.prev_head, 32), (self.select_value, PULSE_LEN), (self.record, RECORD_LEN)):
            if type(value) is not bytes or len(value) != size:
                raise Reject(R_FORMAT, "reveal field is not bytes of the exact length")
        if not _is_uint(self.height, U64_MAX) or not _is_uint(self.select_index, U64_MAX):
            raise Reject(R_FORMAT, "reveal integer is not an unsigned 64-bit integer")
        return _REVEAL.pack(
            b"QCR5", 1, 1, self.prev_head, self.height, self.select_index, self.select_value, self.record
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> RevealRec:
        if type(data) is not bytes or len(data) != _REVEAL.size:
            raise Reject(R_FORMAT, "a REVEAL is exactly 664 bytes")
        f = _REVEAL.unpack(data)
        if f[0] != b"QCR5":
            raise Reject(R_KIND, "not a REVEAL")
        if f[1] != 1:
            raise Reject(R_FORMAT, "unsupported REVEAL version")
        if f[2] != 1:
            raise Reject(R_FORMAT, "kind byte is not 1 for a REVEAL")
        rec = cls(f[3], f[4], f[5], f[6], f[7])
        if rec.to_bytes() != data:
            raise Reject(R_FORMAT, "reveal not canonical")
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
        for value, size in ((self.prev_head, 32), (self.select_value, PULSE_LEN)):
            if type(value) is not bytes or len(value) != size:
                raise Reject(R_FORMAT, "fail field is not bytes of the exact length")
        if not _is_uint(self.height, U64_MAX) or not _is_uint(self.select_index, U64_MAX):
            raise Reject(R_FORMAT, "fail integer is not an unsigned 64-bit integer")
        if not _is_uint(self.reason_code, U32_MAX) or not _is_uint(self.successor_basis, U32_MAX):
            raise Reject(R_FORMAT, "fail integer is not an unsigned 32-bit integer")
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
        if type(data) is not bytes or len(data) != _FAIL.size:
            raise Reject(R_FORMAT, "a FAIL is exactly 129 bytes")
        f = _FAIL.unpack(data)
        if f[0] != b"QCF5":
            raise Reject(R_KIND, "not a FAIL")
        if f[1] != 1:
            raise Reject(R_FORMAT, "unsupported FAIL version")
        if f[2] != 2:
            raise Reject(R_FORMAT, "kind byte is not 2 for a FAIL")
        rec = cls(f[3], f[4], f[5], f[6], f[7], f[8])
        if rec.to_bytes() != data:
            raise Reject(R_FORMAT, "fail not canonical")
        return rec

    def hash(self) -> bytes:
        return H(P_FAIL5, self.to_bytes())


@dataclass(frozen=True)
class Chain5:
    """Beacon-scheduled chain. The successor depends on the pulse, the basis and the height.

    Frozen: an admitted state cannot be edited in place; every advance returns a new state.
    """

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
        if not _is_uint(start_pulse, U64_MAX):
            raise Reject(R_SCHEDULE, "start_pulse must be an integer from 0 to 2**64 - 1")
        if not _is_uint(stride, U64_MAX) or stride < 1:
            raise Reject(R_SCHEDULE, "stride must be an integer from 1 to 2**64 - 1")
        # The chain keeps its own deeply immutable copies, so nothing the caller still holds
        # (a list of circuits, a bytearray) can change what was committed after the start.
        genesis, manifest = _canonical_inputs(genesis, manifest)
        if manifest.digest() != genesis.manifest_digest:
            raise Reject(R_GENESIS, "manifest mismatch")
        if genesis.model_digest != qb.model_digest():
            raise Reject(R_GENESIS, "model mismatch")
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

    def _next(self) -> tuple[int, int]:
        """Next height and its scheduled pulse index, refused BEFORE any lookup if either leaves 64 bits."""
        height = self.quantum_height + 1
        if height > U64_MAX:
            raise Reject(R_OVERFLOW, "next height leaves unsigned 64 bits")
        if height > (U64_MAX - self.start_pulse) // self.stride:
            raise Reject(R_OVERFLOW, "scheduled pulse index leaves unsigned 64 bits")
        return height, self.sel(height)

    def _resolve(self, index: int) -> bytes:
        """The one beacon lookup of an admission. Its outcome is typed, never guessed."""
        try:
            value = self.pulse_lookup(index)
        except (PulseMissing, KeyError) as e:
            raise Reject(R_PULSE_MISSING, f"pulse does not exist: {e}") from e
        except BeaconConflict as e:
            raise Reject(R_BEACON_CONFLICT, f"conflicting values for one pulse: {e}") from e
        except BeaconAuthError as e:
            raise Reject(R_BEACON_AUTH, f"pulse not authenticated: {e}") from e
        except Exception as e:
            raise Reject(R_BEACON_ERROR, f"beacon adapter failed: {type(e).__name__}: {e}") from e
        if type(value) is not bytes or len(value) != PULSE_LEN:
            raise Reject(R_BEACON_FORMAT, "beacon value is not exactly 64 bytes")
        return value

    def trajectory(self) -> list[tuple[int, int, bool]]:
        """(height, basis, verified) for every block, in order."""
        return list(self.history)

    def append_reveal(self, record_bytes: bytes, side: qb.Sidecars) -> Chain5:
        """Build the outer REVEAL from ONE lookup, then admit those exact bytes."""
        if type(record_bytes) is not bytes or len(record_bytes) != RECORD_LEN:
            raise Reject(R_RECORD, "embedded record is not 543 bytes")
        height, select_index = self._next()
        pulse = self._resolve(select_index)
        outer = RevealRec(self.chain_tip, height, select_index, pulse, record_bytes).to_bytes()
        return self._admit(outer, side, pulse)

    def append_fail(self, reason_code: int = REASON_ORDINARY) -> Chain5:
        """Build the outer FAIL from ONE lookup, then admit those exact bytes."""
        if not _is_uint(reason_code, U32_MAX):
            raise Reject(R_REASON, "reason code is an unsigned 32-bit integer")
        height, select_index = self._next()
        pulse = self._resolve(select_index)
        forced = forced_successor5(pulse, self.basis, height)
        outer = FailRec(self.chain_tip, height, select_index, pulse, reason_code, forced).to_bytes()
        return self._admit(outer, None, pulse)

    def append(self, data: bytes, side: qb.Sidecars | None = None) -> Chain5:
        """Byte path: every stored field is compared with the value the chain computes or looks up."""
        return self._admit(data, side, None)

    def _admit(self, data: bytes, side: qb.Sidecars | None, resolved: bytes | None) -> Chain5:
        """Section 3.0 in order. `resolved` is the pulse a typed builder already looked up (never twice)."""
        # 1 and 2: input type, magic, exact length, version, kind byte, canonical form
        if type(data) is not bytes or len(data) < 4:
            raise Reject(R_FORMAT, "a record is bytes and starts with a 4-byte magic")
        magic = data[:4]
        outer: RevealRec | FailRec
        if magic == b"QCR5":
            outer = RevealRec.from_bytes(data)
        elif magic == b"QCF5":
            outer = FailRec.from_bytes(data)
        else:
            raise Reject(R_KIND, "unknown record magic")
        # 3, 4, 6: next height representable, stored height, scheduled index representable
        height = self.quantum_height + 1
        if height > U64_MAX:
            raise Reject(R_OVERFLOW, "next height leaves unsigned 64 bits")
        if outer.height != height:
            raise Reject(R_HEIGHT, "stored height is not quantum_height + 1")
        height, select_index = self._next()
        # 7, 8: original parent, original selecting index
        if outer.prev_head != self.chain_tip:
            raise Reject(R_PARENT, "stored prev_head differs from the chain tip")
        if outer.select_index != select_index:
            raise Reject(R_SELECT, "stored select index is not the scheduled pulse")
        # 9, 10: one lookup, compared with the original stored value
        pulse = self._resolve(select_index) if resolved is None else resolved
        if outer.select_value != pulse:
            raise Reject(R_BEACON_MISMATCH, "stored select value differs from the beacon")
        # 11: sidecar framing
        if isinstance(outer, RevealRec):
            if type(side) is not qb.Sidecars:
                raise Reject(R_SIDECAR, "a REVEAL needs its three sidecars")
            if not all(type(part) is bytes for part in (side.logical, side.executed, side.calibration)):
                raise Reject(R_SIDECAR, "each sidecar is bytes")
            return self._admit_reveal(outer, side, pulse, data)
        if side is not None:
            raise Reject(R_SIDECAR, "a FAIL carries no measurement sidecars")
        return self._admit_fail(outer, pulse, data)

    def _admit_reveal(self, outer: RevealRec, side: qb.Sidecars, pulse: bytes, data: bytes) -> Chain5:
        height = outer.height
        try:
            rec = qb.Record.from_bytes(outer.record)
        except qb.Reject as e:
            raise Reject(R_RECORD, str(e)) from e
        if rec.height != height:
            raise Reject(R_HEIGHT, "embedded record height differs from the outer height")
        if rec.parent_hash != self.quantum_tip:
            raise Reject(R_PARENT, "embedded record parent differs from the inner tip")
        receipt = (rec.backend_name, rec.job_id, rec.circuit_index)
        if receipt in self.used:
            raise Reject(R_JOB_REUSED, "provider receipt already consumed")
        try:
            st = qb.statistics(rec.counts, qb.reference_weights(self.basis))
        except qb.Reject as e:
            raise Reject(R_ACCEPTANCE, str(e)) from e
        if not st.passed:
            raise Reject(R_ACCEPTANCE, "histogram fails acceptance; issue FAIL")
        if rec.verdict != 1:
            raise Reject(R_VERDICT, "stored verdict is not PASS for a passing histogram")
        forced = forced_successor5(pulse, self.basis, height)
        if rec.successor_basis != forced:
            raise Reject(R_SUCCESSOR, "successor is not the forced successor")
        if rec.successor_state_root != qb.state_root(self.genesis.region_id, forced):
            raise Reject(R_SUCCESSOR_ROOT, "successor state root is not the root of the forced successor")
        # Remaining inherited checks through a temporary copy that carries the successor the
        # inherited rule expects. The copy is never stored and never hashed into a tip.
        # A passing histogram has neutral shots, so the inherited selection is always defined.
        temp_succ = qb.select(self.genesis.hash(), self.quantum_tip, height, self.genesis.region_id, rec.counts)
        temp_rec = replace(
            rec, successor_basis=temp_succ, successor_state_root=qb.state_root(self.genesis.region_id, temp_succ)
        )
        temp_chain = qb.Chain(self.genesis, self.manifest, self.basis, self.quantum_height, self.quantum_tip, self.used)
        try:
            temp_chain.verify_record(temp_rec.to_bytes(), side)
        except qb.Reject as e:
            raise Reject(R_QUANTUM, str(e)) from e
        return replace(
            self,
            basis=forced,
            quantum_height=height,
            quantum_tip=rec.hash(),
            chain_tip=H(P_REVEAL5, data),
            used=self.used | {receipt},
            verified_blocks=self.verified_blocks + 1,
            history=self.history + ((height, forced, True),),
        )

    def _admit_fail(self, outer: FailRec, pulse: bytes, data: bytes) -> Chain5:
        height = outer.height
        # Any canonical 32-bit reason is admitted by the core chain: it is evidence text, not proof.
        forced = forced_successor5(pulse, self.basis, height)
        if outer.successor_basis != forced:
            raise Reject(R_SUCCESSOR, "stored successor differs from the forced successor")
        tip = H(P_FAIL5, data)
        return replace(
            self,
            basis=forced,
            quantum_height=height,
            quantum_tip=tip,
            chain_tip=tip,
            unverified_blocks=self.unverified_blocks + 1,
            history=self.history + ((height, forced, False),),
        )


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
