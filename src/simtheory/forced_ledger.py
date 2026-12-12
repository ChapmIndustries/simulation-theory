"""Forced ledger (ruleset 3, draft): the FORCING v0.1 body force inside the block format.

Why: the Poiseuille channel (runs/2026-12-12_fhp_poiseuille.md) drove its flow from the experiment harness, outside
the ledger, so nobody could replay it from blocks. Here the force is part of the chain: its parameters are bound into
the genesis commitment, repeated in every header, and every firing is recomputed by the validator. A block that lies
about the force (direction, strength, number of firings, impulse, or the state it produced) is rejected.

Ruleset numbers: 1 = plain FHP-I (frozen; SPEC_CoreLedger v0.3). 2 is reserved for the faster tie-bit PRF proposal
(docs/PROPOSAL_TieBitPRF_v0.1.md). 3 = this module: ruleset 1 physics plus one constant body force. Ruleset 1 bytes
are untouched; with threshold 0 the states (and state roots) of a ruleset 3 chain equal those of ruleset 1.

One tick, block n (n >= 1), tick index t = n - 1 (as in ruleset 1):
  1. collide with ruleset 1 tie bits at tick t; obstacle cells bounce back (obstacle impulse as in ruleset 1);
  2. stream;
  3. force: forcing.apply_cell(state, key, t, q, r, k, threshold) on every cell, key = forcing.key_from_seed(seed).
     Each firing moves one particle from channel k+3 to channel k inside a fluid cell: mass unchanged,
     momentum + 2 * OFFSETS[k].

Header (ruleset 3) = the ruleset 1 fields, in the same order, followed by
  force_dir        u8    k in 0..5 (equal to the genesis commitment)
  force_threshold  u64   0..2^32 (equal to the genesis commitment; 2^32 = always fires when eligible)
  force_firings    u64   cumulative number of firings since genesis
  force_impulse    i64 x2  cumulative momentum added by the force since genesis (= 2 * firings * OFFSETS[k])
hashed with person b"st-block". The ruleset field (3) makes these headers disjoint from ruleset 1 headers.

Conservation book, checked exactly at every block:
  mass(n) == mass(n-1)
  momentum(n) + obstacle_impulse(n) - force_impulse(n) == momentum(n-1) + obstacle_impulse(n-1) - force_impulse(n-1)

Genesis commitment: H(b"st-genesis-frc", ruleset-1 genesis commitment || u8 k || u64 threshold).
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

from simtheory import ledger as L
from simtheory.contracts import forcing
from simtheory.contracts import lattice_gas as lg

RULESET_FHP1_FORCED_V1 = 3
THRESHOLD_MAX = 1 << 32


def _check_force(k: int, threshold: int) -> None:
    if type(k) is not int or type(threshold) is not int:
        raise ValueError("force direction and threshold must be plain ints")
    if not (0 <= k < 6 and 0 <= threshold <= THRESHOLD_MAX):
        raise ValueError("force direction must be 0..5 and threshold 0..2^32")


@dataclass(frozen=True)
class ForcedBlock:
    parent_hash: bytes
    height: int
    ruleset: int
    state_root: bytes
    mass: int
    momentum: tuple[int, int]
    obstacle_impulse: tuple[int, int]
    force_dir: int
    force_threshold: int
    force_firings: int
    force_impulse: tuple[int, int]
    producer: bytes = L.ZERO32

    def check(self) -> None:
        """Canonical types and wire ranges of every field; every accepted header must encode."""
        L.check_fields(self, ("ruleset",), ("height", "mass", "force_threshold", "force_firings"),
                       ("momentum", "obstacle_impulse", "force_impulse"), ("parent_hash", "state_root", "producer"))
        if type(self.force_dir) is not int or not 0 <= self.force_dir < 6 or self.force_threshold > THRESHOLD_MAX:
            raise L.InvalidBlock("force fields out of range")

    def encode(self) -> bytes:
        self.check()
        return (
            self.parent_hash
            + L.u64(self.height)
            + L.u32(self.ruleset)
            + self.state_root
            + L.u64(self.mass)
            + L.i64(self.momentum[0])
            + L.i64(self.momentum[1])
            + L.i64(self.obstacle_impulse[0])
            + L.i64(self.obstacle_impulse[1])
            + self.producer
            + bytes([self.force_dir])
            + L.u64(self.force_threshold)
            + L.u64(self.force_firings)
            + L.i64(self.force_impulse[0])
            + L.i64(self.force_impulse[1])
        )

    def hash(self) -> bytes:
        return L.H(b"st-block", self.encode())


def genesis_params_hash(seed: bytes, width: int, height: int, a: int, d: int, k: int, threshold: int,
                        obstacles: frozenset[tuple[int, int]] = frozenset()) -> bytes:
    _check_force(k, threshold)
    base = L.genesis_params_hash(seed, width, height, a, d, obstacles)
    return L.H(b"st-genesis-frc", base + bytes([k]) + L.u64(threshold))


def force_world(world: L.World, key: int, tick: int, k: int, threshold: int) -> tuple[L.World, int]:
    """Reference force step on a box (pure Python, every cell). Returns (new world, firings)."""
    w = world.width
    out = bytearray(world.cells)
    fired = 0
    for r in range(world.height):
        for q in range(w):
            ns, f = forcing.apply_cell(world.cells[r * w + q], key, tick, q, r, k, threshold)
            out[r * w + q] = ns
            fired += f
    return L.World(w, world.height, out), fired


def step(world: L.World, seed: bytes, tick: int, k: int, threshold: int) -> tuple[L.World, L.World, tuple[int, int], int]:
    """One forced tick. Returns (post_collision, next_world, obstacle impulse this tick, firings this tick)."""
    post, streamed, imp = L.step(world, seed, tick)
    nxt, fired = force_world(streamed, forcing.key_from_seed(seed), tick, k, threshold)
    return post, nxt, imp, fired


def block_for(world: L.World, parent: ForcedBlock | None, impulse: tuple[int, int], fired: int,
              k: int, threshold: int, genesis_params: bytes = L.ZERO32) -> ForcedBlock:
    m, p1, p2 = L.totals(world)
    root = L.state_root(world)
    if parent is None:
        return ForcedBlock(genesis_params, 0, RULESET_FHP1_FORCED_V1, root, m, (p1, p2), (0, 0), k, threshold, 0, (0, 0))
    a, b = lg.OFFSETS[k]
    return ForcedBlock(
        parent.hash(), parent.height + 1, parent.ruleset, root, m, (p1, p2),
        (parent.obstacle_impulse[0] + impulse[0], parent.obstacle_impulse[1] + impulse[1]),
        k, threshold, parent.force_firings + fired,
        (parent.force_impulse[0] + 2 * fired * a, parent.force_impulse[1] + 2 * fired * b),
    )


@dataclass
class ForcedChain:
    seed: bytes
    k: int
    threshold: int
    world: L.World
    blocks: list[ForcedBlock] = field(default_factory=list)
    last_fired_rows: object = None

    @classmethod
    def start(cls, seed: bytes, width: int, height: int, a: int, d: int, k: int, threshold: int,
              obstacles: frozenset[tuple[int, int]] = frozenset(), world: L.World | None = None) -> ForcedChain:
        """Start a chain. `world` lets a caller pass a precomputed genesis (it is checked, not trusted)."""
        g = genesis_params_hash(seed, width, height, a, d, k, threshold, obstacles)
        w = L.genesis_world(seed, width, height, a, d, obstacles)
        if world is not None and world.cells != w.cells:
            raise ValueError("supplied genesis world is not the airdrop for these parameters")
        return cls(seed, k, threshold, w, [block_for(w, None, (0, 0), 0, k, threshold, g)])

    def advance(self) -> ForcedBlock:
        tick = self.blocks[-1].height
        _, nxt, imp, fired = step(self.world, self.seed, tick, self.k, self.threshold)
        return self._append(nxt, imp, fired)

    def advance_fast(self) -> ForcedBlock:
        """Same block via the NumPy engines (fast.step + forcing.apply_np); state root still by the reference."""
        import numpy as np

        from simtheory import fast

        tick = self.blocks[-1].height
        arr = np.frombuffer(bytes(self.world.cells), dtype=np.uint8).reshape(self.world.height, self.world.width)
        bits, _ = fast.tie_bits_lazy(self.seed, tick, arr)
        streamed, imp = fast.step(arr, bits)
        nxt, fired, rows = forcing.apply_np(streamed, forcing.key_from_seed(self.seed), tick, self.k, self.threshold)
        self.last_fired_rows = rows  # per-row firings of this tick (for flow measurements; not part of the block)
        world = L.World(self.world.width, self.world.height, bytearray(nxt.tobytes()))
        return self._append(world, (int(imp[0]), int(imp[1])), fired)

    def _append(self, nxt: L.World, imp: tuple[int, int], fired: int) -> ForcedBlock:
        b = block_for(nxt, self.blocks[-1], imp, fired, self.k, self.threshold)
        b.check()  # a transition whose cumulative books leave the wire ranges is invalid, never wrapped
        self.world = nxt
        self.blocks.append(b)
        return b


def validate(parent_world: L.World, parent: ForcedBlock, block: ForcedBlock, seed: bytes) -> L.World:
    """Recompute the forced transition and check every rule. Returns the recomputed world or raises InvalidBlock.

    `parent_world` is trusted to be the state `parent` commits to: true inside replay(), which builds it. For a
    state received from outside, use validate_checkpoint(), which authenticates it first.
    """
    block.check()
    if block.parent_hash != parent.hash():
        raise L.InvalidBlock("parent hash mismatch")
    if block.height != parent.height + 1:
        raise L.InvalidBlock("height mismatch")
    if block.ruleset != parent.ruleset or block.ruleset != RULESET_FHP1_FORCED_V1:
        raise L.InvalidBlock("ruleset mismatch")
    if (block.force_dir, block.force_threshold) != (parent.force_dir, parent.force_threshold):
        raise L.InvalidBlock("force parameters differ from the genesis commitment")
    k, threshold = parent.force_dir, parent.force_threshold
    post, nxt, imp, fired = step(parent_world, seed, parent.height, k, threshold)
    for s, out in zip(parent_world.cells, post.cells):
        if not s & lg.OBSTACLE and (lg.mass(s) != lg.mass(out) or lg.momentum(s) != lg.momentum(out)):
            raise L.InvalidBlock("collision broke a cell invariant")
    if L.state_root(nxt) != block.state_root:
        raise L.InvalidBlock("state root does not match recomputed transition")
    if block.force_firings != parent.force_firings + fired:
        raise L.InvalidBlock("force firing count does not match recomputation")
    if block.mass != parent.mass:
        raise L.InvalidBlock("mass changed")

    def book(b: ForcedBlock, i: int) -> int:
        return b.momentum[i] + b.obstacle_impulse[i] - b.force_impulse[i]

    if (book(parent, 0), book(parent, 1)) != (book(block, 0), book(block, 1)):
        raise L.InvalidBlock("momentum + obstacle impulse - force impulse changed")
    expected = block_for(nxt, parent, imp, fired, k, threshold)
    expected.check()  # overflow of a cumulative field makes the transition invalid
    if replace(expected, producer=block.producer) != block:
        raise L.InvalidBlock("header totals do not match recomputed state")
    return nxt


def validate_checkpoint(parent_world: L.World, headers: list[ForcedBlock], block: ForcedBlock, seed: bytes,
                        width: int, height: int, a: int, d: int,
                        obstacles: frozenset[tuple[int, int]] = frozenset(), *,
                        trusted_parent_hash: bytes) -> L.World:
    """Validate `block` from an externally supplied checkpoint (review of PR #28, P1-03 and P1-03-R2).

    `headers` = blocks 0..n-1 of the chain; `trusted_parent_hash` = the hash of block n-1 obtained from a source the
    caller already trusts (its own earlier full replay, a published run identity, a finalised chain). Hash links alone
    prove nothing: anyone can build a self-consistent header history whose last state root matches a fabricated state.
    The trust anchor is that hash. Authenticates, before recomputing anything:
      - the anchor: headers[-1].hash() == trusted_parent_hash (so the whole linked history is the trusted one);
      - the seed and force parameters: headers[0] is a genesis header whose parent_hash is the ruleset 3 commitment
        to (seed, box, density, obstacles, k, threshold);
      - the header history: every header is canonical and hash-linked to its predecessor with consecutive heights;
      - the parent state: its root and totals equal those committed by headers[-1].
    A state with the same totals but a different arrangement of particles is therefore rejected.
    Cost: one state root plus one hash per header, not a replay.
    """
    if not headers:
        raise L.InvalidBlock("need the header history from genesis")
    g = headers[0]
    g.check()
    if g.height != 0 or g.ruleset != RULESET_FHP1_FORCED_V1 or g.force_firings != 0 or g.force_impulse != (0, 0) \
            or g.obstacle_impulse != (0, 0):
        raise L.InvalidBlock("first header is not a ruleset 3 genesis header")
    if g.parent_hash != genesis_params_hash(seed, width, height, a, d, g.force_dir, g.force_threshold, obstacles):
        raise L.InvalidBlock("genesis commitment does not match seed and parameters")
    for prev, cur in zip(headers, headers[1:]):
        cur.check()
        if cur.parent_hash != prev.hash() or cur.height != prev.height + 1:
            raise L.InvalidBlock("header history is not hash-linked")
        if cur.ruleset != RULESET_FHP1_FORCED_V1 or (cur.force_dir, cur.force_threshold) != (g.force_dir, g.force_threshold):
            raise L.InvalidBlock("header history leaves ruleset 3 or its genesis force parameters")
    parent = headers[-1]
    if type(trusted_parent_hash) is not bytes or parent.hash() != trusted_parent_hash:
        raise L.InvalidBlock("header history does not end at the trusted parent hash")
    if (parent_world.width, parent_world.height) != (width, height):
        raise L.InvalidBlock("checkpoint box size mismatch")
    if L.state_root(parent_world) != parent.state_root:
        raise L.InvalidBlock("checkpoint state does not match the parent's state root")
    m, p1, p2 = L.totals(parent_world)
    if (m, (p1, p2)) != (parent.mass, parent.momentum):
        raise L.InvalidBlock("checkpoint totals do not match the parent header")
    return validate(parent_world, parent, block, seed)


def replay(chain: ForcedChain, width: int, height: int, a: int, d: int, k: int, threshold: int,
           obstacles: frozenset[tuple[int, int]] = frozenset()) -> bool:
    """Re-run from genesis. The validator brings its own (k, threshold); a chain built with others fails at genesis."""
    w = L.genesis_world(chain.seed, width, height, a, d, obstacles)
    g = genesis_params_hash(chain.seed, width, height, a, d, k, threshold, obstacles)
    chain.blocks[0].check()
    if block_for(w, None, (0, 0), 0, k, threshold, g) != chain.blocks[0]:
        raise L.InvalidBlock("genesis mismatch")
    for parent, blk in zip(chain.blocks, chain.blocks[1:]):
        w = validate(w, parent, blk, chain.seed)
    return True
