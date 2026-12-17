"""Registration record for a chain-5 experiment (remedy for schedule grinding).

A Registration binds an experiment identity, beacon identity, genesis hash,
schedule (start_pulse, stride) and horizon, and anchors it to a pulse that
already existed when the registration was written. check_registration requires
that the published_before_pulse (the latest pulse index that existed when the
registration became public, supplied by the checker from an external timestamp
such as a git commit) is strictly before the first selecting pulse, and that
the anchor pulse is not newer than that published index.

This does NOT prove that the registration was actually public before the first
pulse: the checker must be told published_before_pulse by someone who looked
at an external timestamp. The beacon itself is still trusted (pulse_lookup is
not authenticated here). A missing or conflicting beacon value is reported by
the lookup as supplied.

Canonical little-endian encoding, personalisation "st-qb-c5-reg" (12 bytes).

The tip of a registered chain commits to the registration hash so that two
chains with the same genesis and schedule but different registrations have
different tips at every height. A record built against one is rejected by the
other with C5-PARENT. Unregistered chain-5 tips are unchanged.
"""

from __future__ import annotations

import struct
from collections.abc import Callable
from dataclasses import dataclass, field, replace

from simtheory.ledger import H
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_chain5 as c5

P_REG5 = b"st-qb-c5-reg"
assert len(P_REG5) <= 16

_REG = struct.Struct("<4sI32s32s32sQQQQ64s")
assert _REG.size == 4 + 4 + 32 + 32 + 32 + 8 + 8 + 8 + 8 + 64  # 200

U64_MAX = 2**64 - 1


class Reject(ValueError):
    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {detail}" if detail else code)


R_MAGIC = "QRG5-MAGIC"
R_VERSION = "QRG5-VERSION"
R_LENGTH = "QRG5-LENGTH"
R_CANONICAL = "QRG5-NOT-CANONICAL"
R_RANGE = "QRG5-RANGE"
R_ANCHOR = "QRG5-ANCHOR"
R_PUBLISHED = "QRG5-PUBLISHED"
R_GENESIS = "QRG5-GENESIS"
R_HORIZON = "QRG5-HORIZON"
R_CONFLICT = "QRG5-CONFLICT"


@dataclass(frozen=True)
class Registration:
    experiment_id: bytes
    beacon_id: bytes
    genesis_hash: bytes
    start_pulse: int
    stride: int
    horizon: int
    anchor_pulse_index: int
    anchor_pulse_value: bytes

    def __post_init__(self) -> None:
        blobs = (self.experiment_id, self.beacon_id, self.genesis_hash, self.anchor_pulse_value)
        numbers = (self.start_pulse, self.stride, self.horizon, self.anchor_pulse_index)
        if not all(type(b) is bytes for b in blobs) or not all(type(n) is int for n in numbers):
            raise ValueError("registration field type")
        if self.experiment_id == bytes(32):
            raise ValueError("experiment_id is all zero")
        if (
            len(self.experiment_id) != 32
            or len(self.beacon_id) != 32
            or len(self.genesis_hash) != 32
            or len(self.anchor_pulse_value) != 64
        ):
            raise ValueError("registration field length")
        if not (
            0 <= self.start_pulse <= U64_MAX
            and 1 <= self.stride <= U64_MAX
            and 1 <= self.horizon <= U64_MAX
            and 0 <= self.anchor_pulse_index <= U64_MAX
        ):
            raise ValueError("registration range")

    def to_bytes(self) -> bytes:
        return _REG.pack(
            b"QRG5",
            1,
            self.experiment_id,
            self.beacon_id,
            self.genesis_hash,
            self.start_pulse,
            self.stride,
            self.horizon,
            self.anchor_pulse_index,
            self.anchor_pulse_value,
        )

    @classmethod
    def from_bytes(cls, data: bytes) -> Registration:
        if type(data) is not bytes:
            raise Reject(R_LENGTH, "registration is bytes")
        if len(data) != _REG.size:
            raise Reject(R_LENGTH, "registration length")
        f = _REG.unpack(data)
        if f[0] != b"QRG5":
            raise Reject(R_MAGIC, "not QRG5")
        if f[1] != 1:
            raise Reject(R_VERSION, "unsupported version")
        try:
            reg = cls(f[2], f[3], f[4], f[5], f[6], f[7], f[8], f[9])
        except ValueError as e:
            raise Reject(R_CANONICAL, f"registration not canonical: {e}") from e
        if reg.to_bytes() != data:
            raise Reject(R_CANONICAL, "registration not canonical")
        return reg

    def hash(self) -> bytes:
        return H(P_REG5, self.to_bytes())

    def first_selecting_pulse(self) -> int:
        return self.start_pulse + self.stride


def check_registration(
    reg: Registration,
    pulse_lookup: Callable[[int], bytes],
    published_before_pulse: int,
) -> None:
    """Reject unless the registration is consistent with the given published_before_pulse.

    published_before_pulse is the latest pulse index that existed when the
    registration became public (supplied by the checker from an external
    timestamp). The first selecting pulse is start_pulse + stride.
    """
    if not (0 <= published_before_pulse <= U64_MAX):
        raise Reject(R_RANGE, "published_before_pulse out of range")
    if not (
        0 <= reg.start_pulse <= U64_MAX
        and 1 <= reg.stride <= U64_MAX
        and 1 <= reg.horizon <= U64_MAX
        and 0 <= reg.anchor_pulse_index <= U64_MAX
    ):
        raise Reject(R_RANGE, "schedule or horizon out of range")
    # Whole horizon representable.
    if reg.horizon > (U64_MAX - reg.start_pulse) // reg.stride:
        raise Reject(R_RANGE, "horizon does not fit in 64 bits")
    # Anchor must not be newer than the published index.
    if reg.anchor_pulse_index > published_before_pulse:
        raise Reject(R_ANCHOR, "anchor pulse is newer than published_before_pulse")
    # First selecting pulse must be after the published index.
    first = reg.first_selecting_pulse()
    if first > U64_MAX:
        raise Reject(R_RANGE, "first selecting pulse overflows")
    if published_before_pulse >= first:
        raise Reject(R_PUBLISHED, "published_before_pulse is not before first selecting pulse")
    # Anchor value must match the lookup.
    try:
        looked = pulse_lookup(reg.anchor_pulse_index)
    except Exception as e:
        raise Reject(R_ANCHOR, f"anchor pulse lookup failed: {e}") from e
    if len(looked) != 64 or looked != reg.anchor_pulse_value:
        raise Reject(R_ANCHOR, "anchor pulse value does not match lookup")


def _bound_tip(chain: c5.Chain5, reg: Registration) -> bytes:
    """Initial chain tip that commits to the registration (unregistered tip unchanged)."""
    return H(
        c5.P_START5,
        chain.genesis.hash()
        + chain.start_pulse.to_bytes(8, "little")
        + chain.stride.to_bytes(8, "little")
        + reg.hash(),
    )


def open_registered_chain(
    reg: Registration,
    genesis: qb.Genesis,
    manifest: qb.Manifest,
    pulse_lookup: Callable[[int], bytes],
    published_before_pulse: int,
) -> RegisteredChain:
    check_registration(reg, pulse_lookup, published_before_pulse)
    if genesis.hash() != reg.genesis_hash:
        raise Reject(R_GENESIS, "genesis hash does not match registration")
    chain = c5.Chain5.start(genesis, manifest, pulse_lookup, reg.start_pulse, reg.stride)
    chain = replace(chain, chain_tip=_bound_tip(chain, reg))
    return RegisteredChain(chain, reg)


@dataclass(frozen=True)
class RegisteredChain:
    """Frozen wrapper. Horizon is checked at contract step 5 (after height, before scheduled-index).

    The tip commits to the registration so differently registered chains diverge.
    """

    chain: c5.Chain5
    registration: Registration

    def _check_horizon(self, height: int) -> None:
        if height > self.registration.horizon:
            raise Reject(R_HORIZON, "horizon already reached")

    def append_reveal(self, record_bytes: bytes, side: qb.Sidecars) -> RegisteredChain:
        # Perform early admission steps so horizon is at position 5.
        height = self.chain.quantum_height + 1
        if height > c5.U64_MAX:
            raise c5.Reject(c5.R_OVERFLOW, "next height leaves unsigned 64 bits")
        self._check_horizon(height)
        return replace(self, chain=self.chain.append_reveal(record_bytes, side))

    def append_fail(self, reason_code: int = c5.REASON_ORDINARY) -> RegisteredChain:
        height = self.chain.quantum_height + 1
        if height > c5.U64_MAX:
            raise c5.Reject(c5.R_OVERFLOW, "next height leaves unsigned 64 bits")
        self._check_horizon(height)
        return replace(self, chain=self.chain.append_fail(reason_code))

    def append(self, data: bytes, side: qb.Sidecars | None = None) -> RegisteredChain:
        # Byte path: parse enough to know the height, then horizon at step 5, then full admit.
        if type(data) is not bytes or len(data) < 4:
            raise c5.Reject(c5.R_FORMAT, "a record is bytes and starts with a 4-byte magic")
        magic = data[:4]
        outer: c5.RevealRec | c5.FailRec
        if magic == b"QCR5":
            outer = c5.RevealRec.from_bytes(data)
        elif magic == b"QCF5":
            outer = c5.FailRec.from_bytes(data)
        else:
            raise c5.Reject(c5.R_KIND, "unknown record magic")
        height = self.chain.quantum_height + 1
        if height > c5.U64_MAX:
            raise c5.Reject(c5.R_OVERFLOW, "next height leaves unsigned 64 bits")
        if outer.height != height:
            raise c5.Reject(c5.R_HEIGHT, "stored height is not quantum_height + 1")
        self._check_horizon(height)
        return replace(self, chain=self.chain.append(data, side))

    @property
    def quantum_height(self) -> int:
        return self.chain.quantum_height

    @property
    def basis(self) -> int:
        return self.chain.basis

    @property
    def chain_tip(self) -> bytes:
        return self.chain.chain_tip

    @property
    def quantum_tip(self) -> bytes:
        return self.chain.quantum_tip


@dataclass
class RegistrationBook:
    """Map from experiment_id to Registration. Conflict on different contents; identical re-add is silent."""

    _book: dict[bytes, Registration] = field(default_factory=dict)

    def add(self, reg: Registration) -> None:
        existing = self._book.get(reg.experiment_id)
        if existing is None:
            self._book[reg.experiment_id] = reg
            return
        if existing.to_bytes() != reg.to_bytes():
            raise Reject(R_CONFLICT, "conflicting registration for experiment_id")
        # identical: silent

    def get(self, experiment_id: bytes) -> Registration | None:
        return self._book.get(experiment_id)
