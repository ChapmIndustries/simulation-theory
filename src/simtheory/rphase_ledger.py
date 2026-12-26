"""RationalPhaseWalk v0.1. Native state roots, zero gas fields, no external program."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from struct import Struct

from . import ledger as L
from .contracts.rational_phase_walk import (
    BASE_Q,
    L_BITS,
    PERSON,
    RULESET_RATIONAL_PHASE_WALK as LAW,
    Orbit,
    RationalPhaseWalk as State,
    encode,
    tick_cap,
)

_GENESIS = Struct("<5I")
_INVALID = (ValueError, TypeError, OverflowError, AttributeError, LookupError)


class ReplayMismatch(L.InvalidBlock):
    """An authenticated child claims the wrong result of one transition."""


def _clean(state: State) -> State:
    """Rebuild even frozen values. Reject false caches, bools and subclasses."""
    try:
        if type(state) is not State or type(state.orbit) is not Orbit:
            raise L.InvalidBlock("expected a plain rational-phase state")
        fresh = replace(state, orbit=Orbit(state.orbit.psi))
        w = state.orbit.weights
        if type(state.B) is not int or state.B != fresh.B:
            raise L.InvalidBlock("invalid cached scale")
        if type(w) is not tuple or any(type(x) is not int for x in w) or w != fresh.orbit.weights:
            raise L.InvalidBlock("invalid cached weights")
        return fresh
    except _INVALID as exc:
        raise L.InvalidBlock("invalid rational-phase snapshot") from exc


def validated_root(state: State) -> bytes:
    return _clean(state).state_root()


def genesis_bytes(state: State) -> bytes:
    state = _clean(state)
    if state.t != 0:
        raise L.InvalidBlock("expected tick zero")
    return _GENESIS.pack(LAW, state.s, state.Q, state.p, state.mode)


def read_genesis(data: bytes, trusted_root: bytes) -> State:
    if type(data) is not bytes or len(data) != _GENESIS.size:
        raise L.InvalidBlock("bad rational-phase genesis length")
    if type(trusted_root) is not bytes or len(trusted_root) != 32:
        raise L.InvalidBlock("bad trusted root")
    law, s, q, p, mode = _GENESIS.unpack(data)
    if law != LAW:
        raise L.InvalidBlock("wrong genesis ruleset")
    try:
        state = State.start(s, q, p, mode)
    except _INVALID as exc:
        raise L.InvalidBlock("invalid rational-phase settings") from exc
    if state.state_root() != trusted_root:
        raise L.InvalidBlock("untrusted rational-phase genesis")
    return state


def genesis(state: State) -> L.Block:
    raw = genesis_bytes(state)
    return L.Block(L.H(b"st-rp-genesis", raw), 0, LAW, state.state_root(), 0, (0, 0), (0, 0))


def check_header(block: L.Block) -> None:
    if type(block) is not L.Block or vars(block).keys() != L.Block.__dataclass_fields__.keys():
        raise L.InvalidBlock("expected plain block fields")
    L.check_block(block)
    if block.ruleset != LAW or block.height > tick_cap(BASE_Q):
        raise L.InvalidBlock("wrong law or impossible height")
    if block.mass or block.momentum != (0, 0) or block.obstacle_impulse != (0, 0) or block.producer != L.ZERO32:
        raise L.InvalidBlock("nonzero reserved field")


def _bind(clean: State, block: L.Block) -> State:
    check_header(block)
    if block.height != clean.t or block.state_root != clean.state_root():
        raise L.InvalidBlock("checkpoint mismatch")
    if not clean.t and block != genesis(clean):
        raise L.InvalidBlock("wrong genesis commitment")
    return clean


def validate_checkpoint(state: State, trusted: L.Block) -> None:
    """Above genesis a matching header proves membership only if already trusted."""
    _bind(_clean(state), trusted)


def _advance(clean: State) -> State:
    try:
        # step() checks local balance, and the new immutable state enforces
        # norm, signed work, support, admissible modes and both field bounds.
        return clean.step()
    except _INVALID as exc:
        raise L.InvalidBlock("invalid rational-phase transition") from exc


def validate(before: State, parent: L.Block, block: L.Block, claimed: State | None = None) -> State:
    check_header(block)
    clean = _bind(_clean(before), parent)
    if block.height != parent.height + 1:
        raise L.InvalidBlock("wrong successor height")
    if block.parent_hash != parent.hash():
        raise L.InvalidBlock("wrong parent link")
    expected = _advance(clean)
    if block.state_root != expected.state_root():
        raise ReplayMismatch("rational-phase replay mismatch")
    if claimed is not None and _clean(claimed) != expected:
        raise L.InvalidBlock("false claimed state")
    return expected


def replay(initial: State, blocks: Sequence[L.Block]) -> State:
    if not blocks:
        raise L.InvalidBlock("missing genesis")
    state = _clean(initial)
    check_header(blocks[0])
    if blocks[0] != genesis(state):
        raise L.InvalidBlock("genesis mismatch")
    for i in range(1, len(blocks)):
        state = L.validate(state, blocks[i - 1], blocks[i])
    return state


@dataclass
class Chain:
    world: State
    blocks: list[L.Block]

    @classmethod
    def start(cls, initial: State) -> Chain:
        clean = _clean(initial)
        return cls(clean, [genesis(clean)])

    def advance(self) -> L.Block:
        parent = self.blocks[-1]
        after = _advance(_bind(_clean(self.world), parent))
        child = L.Block(parent.hash(), after.t, LAW, after.state_root(), 0, (0, 0), (0, 0))
        self.blocks.append(replace(child))
        self.world = after
        return child

    def accept(self, block: L.Block, claimed: State | None = None) -> None:
        after = validate(self.world, self.blocks[-1], block, claimed)
        self.blocks.append(replace(block))
        self.world = after


def _preimage(a: State) -> bytes:
    """Contract §5. No received cache or separate per-cell normalization."""
    fields = (LAW, 4, 4, 355, 904, 256, L_BITS, a.s, a.Q, a.p, a.mode,
              a.s**2, 256, -(a.s**2), 64, 4, 64, a.t, a.t, a.L, a.U, a.V, a.W, a.I)
    return b"".join(encode(v) for v in fields) + b"".join(encode(v) for z in a.orbit.psi for v in z)


def snapshot_bytes(state: State) -> bytes:
    """Optional off-chain witness, exactly the native state-root preimage."""
    clean = _clean(state)
    data = _preimage(clean)
    if L.H(PERSON, data) != clean.state_root():
        raise L.InvalidBlock("state encoding drift")
    return data


def read_snapshot(data: bytes, trusted: L.Block) -> State:
    """Bound lengths before integer conversion, then enforce *all* redundant fields."""
    check_header(trusted)
    # At most 8193 bytes for L, 8260 per amplitude, <17 KiB each
    # for U,V,I and <34 KiB for W, by the contract envelopes.
    if type(data) is not bytes or not 160 <= len(data) <= 200_000:
        raise L.InvalidBlock("bad snapshot length")
    if L.H(PERSON, data) != trusted.state_root:
        raise L.InvalidBlock("wrong witness digest")
    values = []
    pos = 0
    for i in range(32):
        if pos + 5 > len(data):
            raise L.InvalidBlock("short field")
        size = int.from_bytes(data[pos + 1:pos + 5], "little")
        cap = 4 if i < 19 else 8193 if i == 19 else 34816 if i == 22 else 17408 if i < 24 else 8260
        end = pos + 5 + size
        if size > cap or end > len(data):
            raise L.InvalidBlock("oversize field")
        v = int.from_bytes(data[pos + 5:end], "little")
        values.append(-v if data[pos] else v)
        pos = end
    s, q, p, mode = values[7:11]
    t, den, u, v, work, impulse, er, ei, nr, ni, wr, wi, sr, si = values[18:]
    try:
        orbit = Orbit(((er, ei), (nr, ni), (wr, wi), (sr, si)))
        state = State(s, q, p, mode, t, den, u, v, work, impulse, orbit)
    except _INVALID as exc:
        raise L.InvalidBlock("invalid state witness") from exc
    if _preimage(state) != data:
        raise L.InvalidBlock("noncanonical state witness")
    return _bind(state, trusted)
