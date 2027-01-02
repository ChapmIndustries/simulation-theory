"""Core ledger reference implementation (box mode, Phase 1).

Spec: SPEC_CoreLedger_v0.2 (Drive 01_Specs; mirror docs/SPEC_CORE_LEDGER.md).
Pure Python, integers only. This is the judge that faster implementations must match bit for bit.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, overload

from simtheory.contracts import lattice_gas as lg
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.lattice_em_3d import EMState3D
from simtheory.contracts.rational_phase_walk import RationalPhaseWalk

if TYPE_CHECKING:
    from simtheory.radiate_ledger import State as RadiatingWalk

RULESET_FHP1_V1 = 1
MAX_SIDE = 1 << 16  # spec v0.3 section 2: W, Hgt <= 65536, so W * Hgt <= 2^32 and totals fit in 64 bits


class InvalidBlock(Exception):
    pass
ZERO32 = bytes(32)


def H(person: bytes, data: bytes) -> bytes:
    return hashlib.blake2b(data, digest_size=32, person=person).digest()


def u32(x: int) -> bytes:
    return x.to_bytes(4, "little", signed=False)


def u64(x: int) -> bytes:
    return x.to_bytes(8, "little", signed=False)


def i64(x: int) -> bytes:
    return x.to_bytes(8, "little", signed=True)


def cell_address(q: int, r: int, layer: int = 0, ruleset: int = RULESET_FHP1_V1) -> bytes:
    """Keyless identifier of a cell account. Nobody can sign for it."""
    return H(b"st-cell", u32(ruleset) + i64(q) + i64(r) + u64(layer))


@dataclass
class World:
    """Box-mode state: a W x Hgt periodic axial lattice of one-byte cells, row-major (r outer)."""

    width: int
    height: int
    cells: bytearray

    def idx(self, q: int, r: int) -> int:
        return (r % self.height) * self.width + (q % self.width)

    def get(self, q: int, r: int) -> int:
        return self.cells[self.idx(q, r)]

    def copy(self) -> World:
        return World(self.width, self.height, bytearray(self.cells))


def state_root(world: World) -> bytes:
    level = [
        H(b"st-leaf", i64(q) + i64(r) + bytes([world.cells[r * world.width + q]]))
        for r in range(world.height)
        for q in range(world.width)
    ]
    while len(level) > 1:
        nxt = [H(b"st-node", level[k] + level[k + 1]) for k in range(0, len(level) - 1, 2)]
        if len(level) % 2:
            nxt.append(level[-1])  # promote, never duplicate
        level = nxt
    return H(b"st-root", u32(world.width) + u32(world.height) + level[0])


def totals(world: World) -> tuple[int, int, int]:
    """(mass, momentum_e1, momentum_e2) summed over every cell, obstacle cells included."""
    m = p1 = p2 = 0
    for s in world.cells:
        m += lg.mass(s)
        a, b = lg.momentum(s)
        p1 += a
        p2 += b
    return m, p1, p2


def step(world: World, seed: bytes, tick: int) -> tuple[World, World, tuple[int, int]]:
    """Advance one tick. Returns (post_collision, next_world, obstacle impulse gained this tick)."""
    w, h = world.width, world.height
    post = bytearray(len(world.cells))
    imp1 = imp2 = 0
    for r in range(h):
        for q in range(w):
            s = world.cells[r * w + q]
            out = lg.collide(s, lg.tie_bit(seed, tick, q, r))
            if s & lg.OBSTACLE:
                b1, b2 = lg.momentum(s)
                a1, a2 = lg.momentum(out)
                imp1 += b1 - a1
                imp2 += b2 - a2
            post[r * w + q] = out
    post_world = World(w, h, post)
    nxt = bytearray(len(world.cells))
    for r in range(h):
        for q in range(w):
            nbs = [post_world.get(q - dq, r - dr) for dq, dr in lg.OFFSETS]
            nxt[r * w + q] = lg.stream_into(nbs, world.cells[r * w + q])
    return post_world, World(w, h, nxt), (imp1, imp2)


@dataclass(frozen=True)
class Block:
    parent_hash: bytes
    height: int
    ruleset: int
    state_root: bytes
    mass: int
    momentum: tuple[int, int]
    obstacle_impulse: tuple[int, int]
    producer: bytes = ZERO32

    def encode(self) -> bytes:
        check_block(self)  # canonical types and wire ranges (same checker as the validators)
        return (
            self.parent_hash
            + u64(self.height)
            + u32(self.ruleset)
            + self.state_root
            + u64(self.mass)
            + i64(self.momentum[0])
            + i64(self.momentum[1])
            + i64(self.obstacle_impulse[0])
            + i64(self.obstacle_impulse[1])
            + self.producer
        )

    def hash(self) -> bytes:
        return H(b"st-block", self.encode())


def genesis_params_hash(seed: bytes, width: int, height: int, a: int, d: int,
                        obstacles: frozenset[tuple[int, int]] = frozenset()) -> bytes:
    """Commitment to everything genesis and every later tick depend on (spec section 6).

    Used as the genesis block's parent_hash, so the seed is bound into the whole chain.
    """
    if len(seed) != 32:
        raise ValueError("seed must be 32 bytes")
    if not (4 <= width <= MAX_SIDE and 4 <= height <= MAX_SIDE):
        raise ValueError("box sides must be 4 to 65536")
    check_obstacles(width, height, obstacles)
    mask = b"".join(i64(q) + i64(r) for q, r in sorted(obstacles))
    return H(b"st-genesis-par", seed + u32(width) + u32(height) + u32(a) + u32(d) + H(b"st-obstacles", mask))


def check_obstacles(width: int, height: int, obstacles: frozenset[tuple[int, int]]) -> None:
    """Spec v0.3 section 6: obstacle cells must lie inside the box.

    Without this, an obstacle outside the box changes the genesis commitment but not the physics,
    so two chains with different parameter hashes would have identical states (malleability).
    """
    for q, r in obstacles:
        if not (0 <= q < width and 0 <= r < height):
            raise ValueError(f"obstacle {(q, r)} lies outside the {width} x {height} box")


def genesis_world(seed: bytes, width: int, height: int, a: int, d: int,
                  obstacles: frozenset[tuple[int, int]] = frozenset()) -> World:
    """Seeded airdrop: each fluid channel occupied iff u mod d < a."""
    if not (4 <= width <= MAX_SIDE and 4 <= height <= MAX_SIDE and 0 <= a <= d and 0 < d < 1 << 32):
        raise ValueError("bad genesis parameters")
    check_obstacles(width, height, obstacles)
    cells = bytearray(width * height)
    for r in range(height):
        for q in range(width):
            cells[r * width + q] = genesis_cell(seed, q, r, a, d, obstacles)
    return World(width, height, cells)


def genesis_cell(seed: bytes, q: int, r: int, a: int, d: int,
                 obstacles: frozenset[tuple[int, int]] = frozenset()) -> int:
    """Genesis byte of one cell. Depends only on (seed, q, r), so genesis is local (cone mode)."""
    if (q, r) in obstacles:
        return lg.OBSTACLE
    s = 0
    for i in range(6):
        u = int.from_bytes(H(b"st-genesis", seed + i64(q) + i64(r) + bytes([i]))[:8], "little")
        if u % d < a:
            s |= 1 << i
    return s


def block_for(world: World, parent: Block | None, impulse: tuple[int, int],
              genesis_params: bytes = ZERO32) -> Block:
    m, p1, p2 = totals(world)
    if parent is None:
        return Block(genesis_params, 0, RULESET_FHP1_V1, state_root(world), m, (p1, p2), (0, 0))
    cum = (parent.obstacle_impulse[0] + impulse[0], parent.obstacle_impulse[1] + impulse[1])
    return Block(parent.hash(), parent.height + 1, parent.ruleset, state_root(world), m, (p1, p2), cum)


@dataclass
class Chain:
    seed: bytes
    world: World
    blocks: list[Block] = field(default_factory=list)

    @classmethod
    def start(cls, seed: bytes, width: int, height: int, a: int, d: int,
              obstacles: frozenset[tuple[int, int]] = frozenset()) -> Chain:
        w = genesis_world(seed, width, height, a, d, obstacles)
        g = genesis_params_hash(seed, width, height, a, d, obstacles)
        return cls(seed, w, [block_for(w, None, (0, 0), g)])

    def advance(self) -> Block:
        tick = self.blocks[-1].height
        _, nxt, imp = step(self.world, self.seed, tick)
        b = block_for(nxt, self.blocks[-1], imp)
        self.world = nxt
        self.blocks.append(b)
        return b


U32_MAX, U64_MAX = (1 << 32) - 1, (1 << 64) - 1
I64_MIN, I64_MAX = -(1 << 63), (1 << 63) - 1


def check_fields(block: object, u32s: tuple[str, ...], u64s: tuple[str, ...], pairs: tuple[str, ...],
                 hashes: tuple[str, ...]) -> None:
    """Strict canonical types and wire ranges for a header object (no bytes change; review of PR #28, P1-01/02/04).

    Python treats 1 == 1.0 == True, so dataclass equality alone would accept a float or bool where the
    encoding needs an int; such a block could be accepted yet fail to serialise. Every accepted header must
    encode, so the validator checks the representation first.
    """
    for name in hashes:
        v = getattr(block, name)
        if type(v) is not bytes or len(v) != 32:
            raise InvalidBlock(f"{name} must be exactly 32 bytes (type bytes)")
    for name, hi in [(n, U32_MAX) for n in u32s] + [(n, U64_MAX) for n in u64s]:
        v = getattr(block, name)
        if type(v) is not int or not 0 <= v <= hi:
            raise InvalidBlock(f"{name} must be a plain int in its unsigned wire range")
    for name in pairs:
        v = getattr(block, name)
        if type(v) is not tuple or len(v) != 2 or any(type(x) is not int or not I64_MIN <= x <= I64_MAX for x in v):
            raise InvalidBlock(f"{name} must be a pair of plain ints in the i64 range")


def check_block(block: Block) -> None:
    check_fields(block, ("ruleset",), ("height", "mass"), ("momentum", "obstacle_impulse"),
                 ("parent_hash", "state_root", "producer"))


@overload
def validate(parent_world: World, parent: Block, block: Block, seed: bytes) -> World: ...


@overload
def validate(parent_world: EMState, parent: Block, block: Block, seed: None = None) -> EMState: ...


@overload
def validate(parent_world: EMState3D, parent: Block, block: Block, seed: None = None) -> EMState3D: ...


@overload
def validate(parent_world: BackreactingBlock, parent: Block, block: Block, seed: None = None) -> BackreactingBlock: ...


@overload
def validate(parent_world: ClosedBlock, parent: Block, block: Block, seed: None = None) -> ClosedBlock: ...


@overload
def validate(parent_world: RationalPhaseWalk, parent: Block, block: Block, seed: None = None) -> RationalPhaseWalk: ...


@overload
def validate(parent_world: RadiatingWalk, parent: Block, block: Block, seed: None = None) -> RadiatingWalk: ...


def validate(
    parent_world: World | EMState | EMState3D | BackreactingBlock | ClosedBlock | RationalPhaseWalk | RadiatingWalk,
    parent: Block,
    block: Block,
    seed: bytes | None = None,
) -> World | EMState | EMState3D | BackreactingBlock | ClosedBlock | RationalPhaseWalk | RadiatingWalk:
    """Verify a successor of an accepted header, selecting by the caller's state type.

    FHP replay supplies the trusted parent world and seed (spec section 7).
    Field and walk rulesets bind the entire predecessor to its accepted header.
    """
    if isinstance(parent_world, RationalPhaseWalk):
        from simtheory import rphase_ledger

        if seed is not None:
            raise InvalidBlock("rational phase uses no gas seed")
        return rphase_ledger.validate(parent_world, parent, block)
    if isinstance(parent_world, (BackreactingBlock, ClosedBlock)):
        from simtheory import coupled_ledger

        if seed is not None:
            raise InvalidBlock("coupled rulesets use no gas seed")
        return coupled_ledger.validate(parent_world, parent, block)
    if isinstance(parent_world, (EMState, EMState3D)):
        from simtheory import em_ledger

        if seed is not None:
            raise InvalidBlock("EM uses no gas seed")
        return em_ledger.validate(parent_world, parent, block)
    if not isinstance(parent_world, World):
        # This walk uses optional NumPy. Keep all other validators dependency-free.
        from simtheory import radiate_ledger

        if not isinstance(parent_world, radiate_ledger.State) or seed is not None:
            raise InvalidBlock("expected a radiating walk without a gas seed")
        return radiate_ledger.validate(parent_world, parent, block)
    if parent.ruleset != RULESET_FHP1_V1 or seed is None:
        raise InvalidBlock("expected a seeded FHP-I predecessor")
    check_block(block)
    for name in ("parent_hash", "state_root", "producer"):
        if len(getattr(block, name)) != 32:
            raise InvalidBlock(f"{name} must be exactly 32 bytes")
    if block.parent_hash != parent.hash():
        raise InvalidBlock("parent hash mismatch")
    if block.height != parent.height + 1:
        raise InvalidBlock("height mismatch")
    if block.ruleset != parent.ruleset:
        raise InvalidBlock("ruleset mismatch")
    post, nxt, imp = step(parent_world, seed, parent.height)
    # (b) per-cell collision check: each fluid cell keeps its own mass and momentum
    for s, out in zip(parent_world.cells, post.cells):
        if not s & lg.OBSTACLE and (lg.mass(s) != lg.mass(out) or lg.momentum(s) != lg.momentum(out)):
            raise InvalidBlock("collision broke a cell invariant")
    if state_root(nxt) != block.state_root:
        raise InvalidBlock("state root does not match recomputed transition")
    if block.mass != parent.mass:
        raise InvalidBlock("mass changed")
    before = (parent.momentum[0] + parent.obstacle_impulse[0], parent.momentum[1] + parent.obstacle_impulse[1])
    after = (block.momentum[0] + block.obstacle_impulse[0], block.momentum[1] + block.obstacle_impulse[1])
    if before != after:
        raise InvalidBlock("momentum plus obstacle impulse changed")
    expected = block_for(nxt, parent, imp)
    if replace(expected, producer=block.producer) != block:
        raise InvalidBlock("header totals do not match recomputed state")
    return nxt


def replay(chain: Chain, width: int, height: int, a: int, d: int,
           obstacles: frozenset[tuple[int, int]] = frozenset()) -> bool:
    """Re-run from genesis and confirm every block validates.

    The genesis block's parent_hash must equal the commitment to (seed, box, density, obstacles),
    so a validator cannot be handed a different seed for the same chain.
    """
    w = genesis_world(chain.seed, width, height, a, d, obstacles)
    g = genesis_params_hash(chain.seed, width, height, a, d, obstacles)
    check_block(chain.blocks[0])
    if block_for(w, None, (0, 0), g) != chain.blocks[0]:
        raise InvalidBlock("genesis mismatch")
    for parent, blk in zip(chain.blocks, chain.blocks[1:]):
        w = validate(w, parent, blk, chain.seed)
    return True
