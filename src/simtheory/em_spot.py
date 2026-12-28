"""JC01. Sampled EM headers and exact one-tick proofs, separate from flat EM blocks.

Only the producer (and both parties at genesis) builds Tree. A verifier retains
just its local Tip. It must choose the nonce AFTER receiving a fixed commitment.
A True result attests only to the challenged outputs relative to that parent.
"""

from __future__ import annotations

import io
import struct
from collections.abc import Iterator
from dataclasses import dataclass

from .contracts.lattice_em import RULESET_LATTICE_EM_V0 as RULE
from .contracts.lattice_em import EMState
from .em_cone import Checkpoint, EMCone, Values
from .ledger import H, ZERO32, u32, u64

SIDES = (16, 32, 64)
MAX_K = 16
HEADER = struct.Struct("<4sIIQ32s32s")
OWNER = struct.Struct("<5q")
Indices = tuple[int, ...]


def _check_indices(side: int, indices: Indices) -> None:
    if (type(side) is not int or side not in SIDES or not 1 <= len(indices) <= MAX_K
            or any(type(i) is not int or not 0 <= i < side * side for i in indices)
            or indices != tuple(sorted(set(indices)))):
        raise ValueError("noncanonical challenge")


@dataclass(frozen=True)
class Tip:
    side: int
    height: int
    parent: bytes
    root: bytes

    def encode(self) -> bytes:
        if (type(self.side) is not int or self.side not in SIDES
                or type(self.height) is not int or not 0 <= self.height < 1 << 63
                or any(type(d) is not bytes or len(d) != 32 for d in (self.parent, self.root))):
            raise ValueError("invalid sampled tip")
        return HEADER.pack(b"JC01", RULE, self.side, self.height, self.parent, self.root)

    def hash(self) -> bytes:
        return H(b"jc-em-block", self.encode())


def decode(parent: Tip, data: bytes) -> Tip:
    if len(data) != HEADER.size:
        raise ValueError("bad header length")
    magic, law, side, tick, link, root = HEADER.unpack(data)
    if (magic != b"JC01" or law != RULE or side != parent.side or tick != parent.height + 1
            or tick >= 1 << 63 or link != parent.hash()):
        raise ValueError("bad sampled link or metadata")
    return Tip(side, tick, link, root)


def sample(tip: Tip, k: int, nonce: bytes) -> Indices:
    """Uniform without replacement under uniform digest words. N is a power of two."""
    if type(k) is not int or not 1 <= k <= MAX_K or type(nonce) is not bytes or len(nonce) != 32:
        raise ValueError("bad challenge parameters")
    seed = tip.hash() + u32(k) + nonce  # tip includes the complete parent hash
    mask = tip.side * tip.side - 1
    chosen: set[int] = set()
    counter = 0
    while True:
        for word in struct.unpack("<16H", H(b"jc-em-pick", seed + u64(counter))):
            chosen.add(word & mask)
            if len(chosen) == k:
                return tuple(sorted(chosen))
        counter += 1


def footprint(side: int, indices: Indices) -> Indices:
    """The exact one-step region needed by EMCone, including wrap and overlaps."""
    _check_indices(side, indices)
    return tuple(sorted({
        ((i // side + dy) % side) * side + (i % side + dx) % side
        for i in indices for dy in range(-2, 3) for dx in range(abs(dy) - 2, 3 - abs(dy))
    }))


def _root(side: int, tick: int, top: bytes) -> bytes:
    return H(b"jc-em-root", u32(RULE) + u32(side) + u64(tick) + top)


def _leaf(i: int, raw: bytes) -> bytes:
    return H(b"jc-em-leaf", u32(i) + raw)


def _node(left: bytes, right: bytes) -> bytes:
    return H(b"jc-em-pair", left + right)


def _layers(side: int, indices: Indices) -> Iterator[tuple[Indices, Indices]]:
    """Canonical order at each level. No peer-supplied paths, indices or lengths."""
    for _ in range((side * side).bit_length() - 1):
        parents = tuple(sorted({i >> 1 for i in indices}))
        active = set(indices)
        yield parents, tuple(i ^ 1 for i in indices if (i ^ 1) not in active)
        indices = parents


class Tree:
    """Immutable snapshot bytes, with all levels retained for serving multiproofs."""

    def __init__(self, state: EMState):
        state.validate()
        if state.ruleset != RULE or state.width != state.height or state.width not in SIDES:
            raise ValueError("expected square EM drift fixture")
        self.side, self.height = state.width, state.tick
        self.owners = tuple(OWNER.pack(*values) for rows in zip(*state.grids(), strict=True)
                            for values in zip(*rows, strict=True))
        level = tuple(_leaf(i, raw) for i, raw in enumerate(self.owners))
        self.levels = [level]
        while len(level) > 1:
            level = tuple(_node(level[i], level[i + 1]) for i in range(0, len(level), 2))
            self.levels.append(level)
        self.root = _root(self.side, self.height, level[0])

    def proof(self, indices: Indices) -> bytes:
        values = b"".join(self.owners[i] for i in indices)
        return values + b"".join(self.levels[level][i]
                                 for level, (_, siblings) in enumerate(_layers(self.side, indices))
                                 for i in siblings)


def genesis(tree: Tree) -> Tip:
    if tree.height:
        raise ValueError("expected local genesis")
    return Tip(tree.side, 0, ZERO32, tree.root)


def successor(parent: Tip, tree: Tree) -> Tip:
    if tree.side != parent.side or tree.height != parent.height + 1:
        raise ValueError("wrong successor tree")
    return Tip(tree.side, tree.height, parent.hash(), tree.root)


def openings(before: Tree, after: Tree, indices: Indices) -> bytes:
    return before.proof(footprint(before.side, indices)) + after.proof(indices)


def _recover(tip: Tip, indices: Indices, stream: io.BytesIO) -> dict[int, Values]:
    def take(size: int) -> bytes:
        data = stream.read(size)
        if len(data) != size:
            raise ValueError("short multiproof")
        return data

    raw = {i: take(OWNER.size) for i in indices}
    level = {i: _leaf(i, data) for i, data in raw.items()}
    for parents, siblings in _layers(tip.side, indices):
        level.update((i, take(32)) for i in siblings)
        level = {p: _node(level[2 * p], level[2 * p + 1]) for p in parents}
    if _root(tip.side, tip.height, level[0]) != tip.root:
        raise ValueError("wrong Merkle commitment")
    return {i: OWNER.unpack(data) for i, data in raw.items()}


def verify(parent: Tip, tip: Tip, indices: Indices, proof: bytes) -> bool:
    """Raise on malformed evidence. Return False on an opened transition mismatch."""
    decode(parent, tip.encode())
    s = parent.side
    region = footprint(s, indices)
    stream = io.BytesIO(proof)
    old = _recover(parent, region, stream)
    new = _recover(tip, indices, stream)
    if stream.read(1):
        raise ValueError("extra proof bytes")

    cp = Checkpoint(s, s, parent.height, RULE, lambda x, y: old[y * s + x])
    cone = EMCone(cp)
    outputs = {(i % s, i // s): v for i, v in new.items()}
    local = cone.render(outputs, tip.height)
    stats = cone.stats
    if (stats.checkpoint_cells != len(region) or stats.cells_computed != len(indices)
            or stats.donor_cells > 5 * len(indices) or stats.bz_cells > 3 * len(indices)):
        raise ValueError("unexpected local work")
    return local == outputs
