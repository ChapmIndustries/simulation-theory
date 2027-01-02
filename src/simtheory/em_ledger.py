"""LatticeEM adapter for the core ledger. See runs/2026-12-25_em_ledger.md.

Use the exact 148-byte ledger.Block. Its parent_hash authenticates the
predecessor root through the entire accepted predecessor header. The EM
state root binds the law, dimensions, tick and all five, seven or eight grids.
Gas accounting fields and producer are reserved zero here. Species totals
can exceed u64 and are checked separately using mathematical integers.
"""

from __future__ import annotations

import struct
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import Generic, TypeVar

from simtheory import ledger as L
from simtheory.contracts.lattice_em import RULESET_LATTICE_EM_V0, RULESET_PLASMA, EMState
from simtheory.contracts.lattice_em_3d import LAWS_3D, RULESET_EDGE_CURL_3D, EMState3D

LAWS = (RULESET_LATTICE_EM_V0, RULESET_PLASMA, *LAWS_3D)
State = EMState | EMState3D
# Preserve a known dimension, also allow callers dispatching on decoded genesis.
_S = TypeVar("_S", EMState, EMState3D, State)


def validated_root(state: State) -> bytes:
    """Validate the scalar representation before using a supplied snapshot."""
    if ((type(state) is not EMState and type(state) is not EMState3D)
            or vars(state).keys() != type(state).__dataclass_fields__.keys()):
        raise L.InvalidBlock("expected plain EMState fields")
    if isinstance(state, EMState):  # EMState3D validates strict list types in its own codec.
        for grid in (state.ex, state.ey, state.bz, state.pos, state.neg, state.px, state.py):
            if type(grid) is not list or any(type(row) is not list for row in grid):
                raise L.InvalidBlock("expected list grids with list rows")
    try:
        root = state.state_root()  # validates layout, plain ints, counts and active links
    except (TypeError, ValueError, OverflowError) as e:
        raise L.InvalidBlock(f"invalid EM state: {e}") from e
    # v0.1 §1 is narrower than the shared engine's unsigned header codec.
    if state.ruleset == RULESET_LATTICE_EM_V0 and max(state.width, state.height, state.tick) > L.I64_MAX:
        raise L.InvalidBlock("v0.1 header exceeds signed int64")
    return root


def _header(block: L.Block) -> None:
    if type(block) is not L.Block or vars(block).keys() != L.Block.__dataclass_fields__.keys():
        raise L.InvalidBlock("expected ledger.Block")
    L.check_block(block)
    if block.ruleset not in LAWS:
        raise L.InvalidBlock("unknown EM ruleset")
    if block.mass or block.momentum != (0, 0) or block.obstacle_impulse != (0, 0) or block.producer != L.ZERO32:
        raise L.InvalidBlock("nonzero reserved EM field")


def _block(state: State, link: bytes, root: bytes) -> L.Block:
    return L.Block(link, state.tick, state.ruleset, root, 0, (0, 0), (0, 0))


def genesis(state: State) -> L.Block:
    """The complete initial state is an external input. There is no simulation seed."""
    root = validated_root(state)
    if state.tick != 0:
        raise L.InvalidBlock("expected genesis tick zero")
    return _block(state, L.H(b"st-em-genesis", root), root)


def validate_checkpoint(state: State, trusted: L.Block) -> None:
    """The caller must already trust this header, independently of the sender."""
    _header(trusted)
    root = validated_root(state)
    if trusted.ruleset != state.ruleset:
        raise L.InvalidBlock("predecessor ruleset mismatch")
    if trusted.height != state.tick:
        raise L.InvalidBlock("predecessor height mismatch")
    if trusted.state_root != root:
        raise L.InvalidBlock("predecessor root mismatch")
    if not trusted.height and trusted.parent_hash != L.H(b"st-em-genesis", root):
        raise L.InvalidBlock("genesis commitment mismatch")


def _link(before: State, parent: L.Block, block: L.Block) -> None:
    validate_checkpoint(before, parent)
    _header(block)
    if block.ruleset != parent.ruleset:
        raise L.InvalidBlock("ruleset mismatch")
    if block.height != parent.height + 1:
        raise L.InvalidBlock("height mismatch")
    if block.parent_hash != parent.hash():
        raise L.InvalidBlock("parent hash mismatch")


def audit_transition(before: State, after: State) -> bytes:
    """Check the successor against an already validated predecessor. Return its root."""
    root = validated_root(after)
    if (after.ruleset, after.width, after.height) != (before.ruleset, before.width, before.height):
        raise L.InvalidBlock("successor ruleset or dimensions changed")
    if isinstance(before, EMState3D) and (not isinstance(after, EMState3D) or after.depth != before.depth):
        raise L.InvalidBlock("successor depth changed")
    if after.tick != before.tick + 1:
        raise L.InvalidBlock("successor tick mismatch")
    if before.token_totals() != after.token_totals():
        raise L.InvalidBlock("A1 token totals changed")
    if before.ruleset == RULESET_PLASMA and before.pos != after.pos:
        raise L.InvalidBlock("A1 fixed ions moved")
    if before.gauss_residuals() != after.gauss_residuals():
        raise L.InvalidBlock("A2 Gauss residual changed")
    if (isinstance(before, EMState3D) and isinstance(after, EMState3D)
            and before.ruleset == RULESET_EDGE_CURL_3D
            and before.magnetic_divergence() != after.magnetic_divergence()):
        raise L.InvalidBlock("A2 magnetic divergence changed")
    return root


def _transition(before: _S) -> tuple[_S, bytes]:
    try:
        after = before.step()
    except (TypeError, ValueError, OverflowError) as e:
        raise L.InvalidBlock(f"invalid EM transition: {e}") from e
    return after, audit_transition(before, after)


def check_claim(before: State, parent: L.Block, block: L.Block, claimed: State) -> None:
    """Bind both snapshots and check invariants. This alone cannot authorize a block."""
    _link(before, parent, block)
    if audit_transition(before, claimed) != block.state_root:
        raise L.InvalidBlock("claimed state root mismatch")


def validate(before: _S, parent: L.Block, block: L.Block, claimed: State | None = None) -> _S:
    """Authenticate the predecessor, then replay forward. Return only locally computed data."""
    if claimed is None:
        _link(before, parent, block)
    else:
        check_claim(before, parent, block, claimed)
    expected, root = _transition(before)
    if root != block.state_root or (claimed is not None and claimed != expected):
        raise L.InvalidBlock("A3 replay mismatch")
    return expected


def replay(initial: _S, blocks: Sequence[L.Block]) -> _S:
    """Verify a nonempty genesis-first chain against separately supplied initial data."""
    if not blocks:
        raise L.InvalidBlock("missing genesis")
    _header(blocks[0])
    if genesis(initial) != blocks[0]:
        raise L.InvalidBlock("genesis mismatch")
    state = initial.copy()
    for n in range(1, len(blocks)):
        state = validate(state, blocks[n - 1], blocks[n])
    return state


@dataclass
class Chain(Generic[_S]):
    world: _S
    blocks: list[L.Block]

    @classmethod
    def start(cls, initial: _S) -> Chain[_S]:
        first = genesis(initial)
        return cls(initial.copy(), [first])

    def advance(self) -> L.Block:
        parent = self.blocks[-1]
        validate_checkpoint(self.world, parent)
        after, root = _transition(self.world)
        block = _block(after, parent.hash(), root)
        self.blocks.append(block)
        self.world = after
        return block


def _rows(state: State) -> Iterator[list[int]]:
    if isinstance(state, EMState3D):
        for cube in state.grids():
            for plane in cube:
                yield from plane
    else:
        for grid in state.grids():
            yield from grid


def genesis_bytes(state: State) -> bytes:
    """Binary input to --verify --em, exactly the A3 preimage at tick zero."""
    genesis(state)
    if isinstance(state, EMState3D):
        head = struct.pack("<5Q", state.ruleset, state.width, state.height, state.depth, state.tick)
    else:
        head = struct.pack("<4Q", state.ruleset, state.width, state.height, state.tick)
    pack = struct.Struct(f"<{state.width}q").pack
    return head + b"".join(pack(*row) for row in _rows(state))


def read_genesis(data: bytes, trusted_root: bytes) -> State:
    """Check length and external commitment before allocating grids."""
    if type(data) is not bytes or len(data) < 32:
        raise L.InvalidBlock("missing EM genesis header")
    law, w, h = struct.unpack_from("<3Q", data)
    if law in LAWS_3D:
        if len(data) < 40:
            raise L.InvalidBlock("missing EM3D genesis header")
        depth, tick = struct.unpack_from("<2Q", data, 24)
        offset, fields, person = 40, 8, b"st-em3d-root"
    else:
        depth, tick = 1, struct.unpack_from("<Q", data, 24)[0]
        offset, fields, person = 32, 7 if law == RULESET_PLASMA else 5, b"st-em-root"
    if law not in LAWS or tick or min(w, h) < 3 or depth < 1 or len(data) != offset + 8 * w * h * depth * fields:
        raise L.InvalidBlock("invalid EM genesis layout")
    if type(trusted_root) is not bytes or L.H(person, data) != trusted_root:
        raise L.InvalidBlock("untrusted EM genesis root")
    state = EMState3D.vacuum(w, h, depth, law) if law in LAWS_3D else EMState.vacuum(w, h, law)
    codec = struct.Struct(f"<{w}q")
    for row in _rows(state):
        row[:] = codec.unpack_from(data, offset)
        offset += codec.size
    if genesis(state).state_root != trusted_root:
        raise L.InvalidBlock("decoded EM genesis root mismatch")
    return state
