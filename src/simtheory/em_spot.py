"""JC01 and wide-grid JC02. Sampled EM headers and exact one-tick proofs.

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

# Legacy sessions and their transcripts still stop at the 16-bit boundary.
SIDES = (16, 32, 64, 128, 256)
TREE_SIDES = SIDES + (512, 1024)
MAX_K = 64
HEADER = struct.Struct("<4sIIQ32s32s")
OWNER = struct.Struct("<5q")
Indices = tuple[int, ...]


def sample_limit(side: int) -> int:
    """Keep the side-16 limit and cap larger sessions at 64 outputs."""
    return min(MAX_K, side * side // 16)


def _check_indices(side: int, indices: Indices) -> None:
    if (type(side) is not int or side not in TREE_SIDES or not 1 <= len(indices) <= sample_limit(side)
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
        if (type(self.side) is not int or self.side not in TREE_SIDES
                or type(self.height) is not int or not 0 <= self.height < 1 << 63
                or any(type(d) is not bytes or len(d) != 32 for d in (self.parent, self.root))):
            raise ValueError("invalid sampled tip")
        magic = b"JC01" if self.side in SIDES else b"JC02"
        return HEADER.pack(magic, RULE, self.side, self.height, self.parent, self.root)

    def hash(self) -> bytes:
        return H(b"jc-em-block", self.encode())


def decode(parent: Tip, data: bytes) -> Tip:
    if len(data) != HEADER.size:
        raise ValueError("bad header length")
    magic, law, side, tick, link, root = HEADER.unpack(data)
    version = b"JC01" if parent.side in SIDES else b"JC02"
    if (magic != version or law != RULE or side != parent.side or tick != parent.height + 1
            or tick >= 1 << 63 or link != parent.hash()):
        raise ValueError("bad sampled link or metadata")
    return Tip(side, tick, link, root)


def sample(tip: Tip, k: int, nonce: bytes) -> Indices:
    """Uniform without replacement under uniform digest words. N is a power of two."""
    if (type(k) is not int or not 1 <= k <= sample_limit(tip.side)
            or type(nonce) is not bytes or len(nonce) != 32):
        raise ValueError("bad challenge parameters")
    seed = tip.hash() + u32(k) + nonce  # tip includes the complete parent hash
    mask = tip.side * tip.side - 1
    chosen: set[int] = set()
    counter = 0
    fmt, tag = ("<16H", b"jc-em-pick") if tip.side in SIDES else ("<8I", b"lc-em-pick32")
    while True:
        for word in struct.unpack(fmt, H(tag, seed + u64(counter))):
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
    """Persistent producer snapshot. A local cache can also be a same-tick fork.

    Compare every packed owner. No external change list is trusted. Copy
    references to retain both versions, rehash only dirty paths and always
    rewrap the tick. The scan and worst-case storage are still linear.
    """

    def __init__(self, state: EMState, previous: Tree | None = None):
        state.validate()
        if state.ruleset != RULE or state.width != state.height or state.width not in TREE_SIDES:
            raise ValueError("expected square EM drift fixture")
        self.side, self.height = state.width, state.tick
        if previous is not None and previous.side != self.side:
            raise ValueError("cache dimensions changed")
        self.levels: tuple[tuple[bytes, ...], ...]
        self.owners = tuple(OWNER.pack(*values) for rows in zip(*state.grids(), strict=True)
                            for values in zip(*rows, strict=True))
        if previous is None:
            level = tuple(_leaf(i, raw) for i, raw in enumerate(self.owners))
            layers = [level]
            self.changed = len(level)
            self.rehashed = 2 * self.changed - 1
            while len(level) > 1:
                level = tuple(_node(level[i], level[i + 1]) for i in range(0, len(level), 2))
                layers.append(level)
        else:
            dirty = {i for i, raw in enumerate(self.owners) if raw != previous.owners[i]}
            self.changed = len(dirty)
            self.rehashed = 0
            layers = list(previous.levels)
            if dirty:
                for depth, cached in enumerate(previous.levels):
                    work = list(cached)
                    if depth == 0:
                        for i in dirty:
                            work[i] = _leaf(i, self.owners[i])
                    else:
                        children = layers[depth - 1]
                        for i in dirty:
                            work[i] = _node(children[2 * i], children[2 * i + 1])
                    layers[depth] = tuple(work)
                    self.rehashed += len(dirty)
                    dirty = {i >> 1 for i in dirty}
        self.levels = tuple(layers)
        self.root = _root(self.side, self.height, self.levels[-1][0])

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
    """Fold the canonical JC01 multiproof in one sorted pass per level.

    Two active siblings must be adjacent. Each orphan consumes one digest
    in ascending active-index order, exactly as in _layers. No peer index,
    path length, partial digest or redundant node is accepted.
    """
    read = stream.read
    size = OWNER.size * len(indices)
    raw = read(size)
    if len(raw) != size:
        raise ValueError("short multiproof")
    level = [(i, _leaf(i, raw[j:j + OWNER.size]))
             for i, j in zip(indices, range(0, size, OWNER.size), strict=True)]
    for _ in range((tip.side * tip.side).bit_length() - 1):
        parents = []
        j = 0
        while j < len(level):
            i, digest = level[j]
            j += 1
            if not i & 1 and j < len(level) and level[j][0] == i + 1:
                left, right = digest, level[j][1]
                j += 1
            else:
                sibling = read(32)
                if len(sibling) != 32:
                    raise ValueError("short multiproof")
                left, right = (sibling, digest) if i & 1 else (digest, sibling)
            parents.append((i >> 1, _node(left, right)))
        level = parents
    if _root(tip.side, tip.height, level[0][1]) != tip.root:
        raise ValueError("wrong Merkle commitment")
    return dict(zip(indices, OWNER.iter_unpack(raw), strict=True))


def replay_openings(parent: Tip, tip: Tip, indices: Indices, proof: bytes) -> tuple[
    dict[tuple[int, int], Values], dict[tuple[int, int], Values]
]:
    """Authenticate both openings. Return locally replayed and committed outputs."""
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
    return local, outputs


def verify(parent: Tip, tip: Tip, indices: Indices, proof: bytes) -> bool:
    """Raise on malformed evidence. Return False on an opened transition mismatch."""
    local, outputs = replay_openings(parent, tip, indices, proof)
    return local == outputs
