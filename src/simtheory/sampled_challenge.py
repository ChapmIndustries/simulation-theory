"""Pending sampled EM transitions, authenticated local disputes and full finality.

Single sequencer. Only wire bytes cross the trust boundary. See
docs/contracts/CONTRACT_SampledChallenge_v0.1.md.
"""

from __future__ import annotations

import secrets
import struct
from collections.abc import Callable
from dataclasses import dataclass
from functools import cached_property

from . import em_ledger, ledger
from . import em_spot as spot
from .contracts.lattice_em import EMState

REQUEST = struct.Struct("<4sI32s")
FRAUD = struct.Struct("<4sQ32sI5q")
STATE = struct.Struct("<4Q")
# At most one sibling per opened leaf per level. No unbounded proof reads.
PER_OUTPUT = 14 * (spot.OWNER.size + 20 * 32)
MAX_FRAUD = FRAUD.size + PER_OUTPUT
INVALID = (TypeError, ValueError, OverflowError, struct.error, ledger.InvalidBlock)


def check_fraud(parent: spot.Tip, child: spot.Tip, wire: bytes) -> bool:
    """Check a single disputed output using only two locally stored headers."""
    if type(wire) is not bytes or not FRAUD.size <= len(wire) <= MAX_FRAUD:
        return False
    try:
        magic, height, block, i, *expected = FRAUD.unpack_from(wire)
        if magic != b"LC01" or height != child.height or block != child.hash():
            return False
        local, committed = spot.replay_openings(parent, child, (i,), wire[FRAUD.size:])
        cell = i % child.side, i // child.side
        return tuple(expected) == local[cell] and local[cell] != committed[cell]
    except INVALID:
        return False


def serve(before: spot.Tree, after: spot.Tree, child: spot.Tip, request: bytes) -> bytes:
    """Producer responds to a bound challenge. k is selected by the verifier."""
    if type(request) is not bytes or len(request) != REQUEST.size:
        raise ValueError("bad request length")
    tag, k, nonce = REQUEST.unpack(request)
    if tag != b"LCQ1" or after.root != child.root:
        raise ValueError("wrong challenge or commitment")
    return spot.openings(before, after, spot.sample(child, k, nonce))


def _snapshot(child: spot.Tip, raw: bytes) -> EMState:
    """Read an untrusted full claim in replica_runner.snapshot order."""
    n = child.side
    if type(raw) is not bytes or len(raw) != STATE.size + n * n * spot.OWNER.size:
        raise ValueError("missing or wrong-sized snapshot")
    if STATE.unpack_from(raw) != (spot.RULE, n, n, child.height):
        raise ValueError("snapshot header mismatch")
    world = EMState.vacuum(n, n)
    world.tick = child.height
    row = struct.Struct(f"<{n}q")
    pos = STATE.size
    for grid in world.grids():
        for y in range(n):
            grid[y] = list(row.unpack_from(raw, pos))
            pos += row.size
    return world


class FullCheckpoint:
    """Privately owned full state. The only public constructor takes local genesis."""

    def __init__(self, initial: EMState):
        chain = em_ledger.Chain.start(initial)
        self._world = chain.world
        self._block = chain.blocks[0]
        self._tree = spot.Tree(self._world)
        self._tip = spot.genesis(self._tree)

    @property
    def tip(self) -> spot.Tip:
        return self._tip

    @property
    def flat(self) -> ledger.Block:
        return self._block

    @cached_property
    def _next(self) -> FullCheckpoint:
        # Chain.advance checks the flat checkpoint, replays all cells and audits
        # token counts and Gauss residuals. Neither a peer tree nor a boolean
        # vote can supply the result. Identical forks can share this local work.
        chain = em_ledger.Chain(self._world, [self._block])
        block = chain.advance()
        result = object.__new__(FullCheckpoint)
        result._world, result._block = chain.world, block
        result._tree = spot.Tree(chain.world, self._tree)
        result._tip = spot.successor(self.tip, result._tree)
        return result

    def adjudicate(self, child: spot.Tip) -> FullCheckpoint | None:
        """Return only a matching locally derived successor. Fail closed."""
        try:
            spot.decode(self.tip, child.encode())
            result = self._next
            return result if result.tip == child else None
        except INVALID:
            return None

    def dispute(self, header: bytes, snapshot: bytes) -> bytes | None:
        """Full watcher. None means exact agreement. Unavailable data raises."""
        child = spot.decode(self.tip, header)
        claimed = spot.Tree(_snapshot(child, snapshot), self._tree)
        if claimed.root != child.root:
            raise ValueError("snapshot does not open the proposal")
        canonical = self._next._tree
        if canonical.root == claimed.root:
            return None
        for i, (correct, offered) in enumerate(zip(canonical.owners, claimed.owners, strict=True)):
            if correct != offered:
                head = FRAUD.pack(b"LC01", child.height, child.hash(), i, *spot.OWNER.unpack(correct))
                return head + spot.openings(self._tree, claimed, (i,))
        raise ValueError("different roots without an owner difference")


@dataclass(frozen=True)
class Pending:
    tip: spot.Tip
    deadline: int


class Window:
    """One proposal per clock slot. Submit challenges before closing each slot."""

    def __init__(self, checkpoint: FullCheckpoint, width: int, k: int, *,
                 draw: Callable[[int], bytes] = secrets.token_bytes):
        if type(width) is not int or width < 1:
            raise ValueError("bad window")
        if type(k) is not int or not 1 <= k <= spot.sample_limit(checkpoint.tip.side):
            raise ValueError("bad sample size")
        self._width, self._k, self._draw = width, k, draw
        self._full = checkpoint
        self._pending: list[Pending] = []
        self._active: tuple[spot.Tip, spot.Indices] | None = None
        self._clock = 0
        self._used = False

    @property
    def canonical(self) -> FullCheckpoint:
        return self._full

    @property
    def pending(self) -> tuple[Pending, ...]:
        return tuple(self._pending)

    @property
    def head(self) -> spot.Tip:
        return self._pending[-1].tip if self._pending else self._full.tip

    def begin(self, header: bytes) -> bytes:
        """Consume the slot before yielding a private draw. No second try."""
        if self._used or type(header) is not bytes:
            raise ValueError("unavailable proposal slot or bad header")
        self._used = True
        child = spot.decode(self.head, header)
        nonce = self._draw(32)
        self._active = (child, spot.sample(child, self._k, nonce))
        return REQUEST.pack(b"LCQ1", self._k, nonce)

    def answer(self, proof: bytes) -> bool:
        """Consume the outstanding challenge. True means pending only."""
        active, self._active = self._active, None
        if active is None or type(proof) is not bytes or len(proof) > PER_OUTPUT * self._k:
            return False
        child, indices = active
        try:
            if not spot.verify(self.head, child, indices, proof):
                return False
        except INVALID:
            return False
        self._pending.append(Pending(child, self._clock + self._width))
        return True

    def post(self, wire: bytes) -> int:
        """Return the number of discarded entries, zero for invalid evidence."""
        if type(wire) is not bytes or not FRAUD.size <= len(wire) <= MAX_FRAUD:
            return 0
        height = FRAUD.unpack_from(wire)[1]
        at = height - self._full.tip.height - 1
        if not 0 <= at < len(self._pending):
            return 0
        parent = self._pending[at - 1].tip if at else self._full.tip
        if not check_fraud(parent, self._pending[at].tip, wire):
            return 0
        removed = len(self._pending) - at
        del self._pending[at:]
        self._active = None
        return removed

    def close(self) -> str:
        """End one tick, even when no proposal arrived. Proofs precede expiry."""
        self._clock += 1
        self._active, self._used = None, False
        if not self._pending or self._pending[0].deadline > self._clock:
            return "waiting"
        successor = self._full.adjudicate(self._pending[0].tip)
        if successor is None:
            self._pending.clear()
            return "rejected"
        self._full = successor
        del self._pending[0]
        return "finalized"
