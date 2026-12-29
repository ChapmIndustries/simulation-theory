"""MC01 availability admission for LC. See CONTRACT_DataAvailability_v0.1.md.

Only bytes cross the boundary. A publication is producer-side. A custodian
keeps a verified snapshot until rollback or full local adjudication.
"""

from __future__ import annotations

import secrets
import struct
from collections.abc import Callable
from dataclasses import dataclass

from . import em_spot as spot
from . import sampled_challenge as lc
from .contracts.lattice_em import EMState
from .ledger import H, u32, u64

CHUNK = 2560
HEADER = struct.Struct("<4s84s32s")
REQUEST = struct.Struct("<4s32sI32s")
MAX_Q = 64


@dataclass(frozen=True)
class Offer:
    child: spot.Tip
    root: bytes

    @property
    def count(self) -> int:
        return self.child.side**2 * spot.OWNER.size // CHUNK

    def encode(self) -> bytes:
        if type(self.root) is not bytes or len(self.root) != 32:
            raise ValueError("bad extension root")
        return HEADER.pack(b"MC01", self.child.encode(), self.root)

    def key(self) -> bytes:
        return H(b"mc-offer", self.encode())


def decode(parent: spot.Tip, wire: bytes) -> Offer:
    if type(wire) is not bytes or len(wire) != HEADER.size:
        raise ValueError("bad offer length")
    magic, header, root = HEADER.unpack(wire)
    if magic != b"MC01":
        raise ValueError("bad offer version")
    return Offer(spot.decode(parent, header), root)


def _size(m: int, q: int) -> None:
    if type(q) is not int or not 1 <= q <= min(m, MAX_Q):
        raise ValueError("bad chunk sample size")


def query(offer: Offer, q: int, nonce: bytes) -> bytes:
    _size(offer.count, q)
    if type(nonce) is not bytes or len(nonce) != 32:
        raise ValueError("bad verifier nonce")
    return REQUEST.pack(b"MCQ1", offer.key(), q, nonce)


def bulk_query(offer: Offer) -> bytes:
    return b"MCB1" + offer.key()


def sample(offer: Offer, request: bytes) -> tuple[int, ...]:
    """Uniform logical positions without replacement for uniform digest words."""
    if type(request) is not bytes or len(request) != REQUEST.size:
        raise ValueError("bad request length")
    magic, key, q, _ = REQUEST.unpack(request)
    if magic != b"MCQ1" or key != offer.key():
        raise ValueError("unbound request")
    m = offer.count
    _size(m, q)
    selected: set[int] = set()
    counter = 0
    while True:
        for x in struct.unpack("<8I", H(b"mc-pick", request + u64(counter))):
            selected.add(x & (m-1))
            if len(selected) == q:
                return tuple(sorted(selected))
        counter += 1


def _leaf(link: bytes, i: int, chunk: bytes) -> bytes:
    return H(b"mc-leaf", link + u32(i) + chunk)


def _layers(child: spot.Tip, coded: bytes) -> list[list[bytes]]:
    link = child.hash()
    level = [_leaf(link, i//CHUNK, coded[i:i+CHUNK]) for i in range(0, len(coded), CHUNK)]
    levels = [level]
    while len(level) > 1:
        level = [H(b"mc-node", level[j] + level[j+1]) for j in range(0, len(level), 2)]
        levels.append(level)
    return levels


def _packed_rows(child: spot.Tip, world: EMState) -> list[bytes]:
    """Serialize the same private, validated world used to build the JC tree."""
    s = child.side
    if (type(world) is not EMState or world.ruleset != spot.RULE or world.tick != child.height
            or world.width != s or world.height != s):
        raise ValueError("wrong local publication metadata")
    row = struct.Struct(f"<{s}q")
    grids = world.grids()
    if any(len(grid) != s for grid in grids):
        raise ValueError("wrong grid height")
    return [row.pack(*line) for grid in grids for line in grid]


class Publication:
    """Untrusted server. Its erasure set contains physical indices in [0,2M)."""

    def __init__(self, child: spot.Tip, slab: bytes):
        child.encode()
        if type(slab) is not bytes or len(slab) != child.side**2 * spot.OWNER.size:
            raise ValueError("bad slab")
        self._commit(child, slab * 2)

    @classmethod
    def from_state(cls, child: spot.Tip, world: EMState) -> Publication:
        """Opt-in direct MC01 encoder. Only the receiving pin establishes custody."""
        child.encode()
        coded = b"".join(_packed_rows(child, world) * 2)
        pub = cls.__new__(cls)
        pub._commit(child, coded)
        return pub

    def _commit(self, child: spot.Tip, coded: bytes) -> None:
        self.coded = coded
        self.layers = _layers(child, self.coded)
        self.offer = Offer(child, self.layers[-1][0])

    def _slot(self, i: int, missing: frozenset[int]) -> int | None:
        if i not in missing:
            return i
        other = i + self.offer.count
        return None if other in missing else other

    def _chunk(self, j: int) -> bytes:
        return self.coded[j*CHUNK:(j+1)*CHUNK]

    def light(self, request: bytes, missing: frozenset[int] = frozenset()) -> bytes:
        parts = []
        for i in sample(self.offer, request):
            j = self._slot(i, missing)
            if j is None:
                return b""
            parts.append(bytes([j != i]) + self._chunk(j))
            for level in self.layers[:-1]:
                parts.append(level[j ^ 1])
                j >>= 1
        return b"".join(parts)

    def bulk(self, request: bytes, missing: frozenset[int] = frozenset()) -> bytes:
        """One surviving copy per logical position. Full re-encoding replaces paths."""
        if type(request) is not bytes or request != bulk_query(self.offer):
            raise ValueError("bad bulk request")
        parts = []
        for i in range(self.offer.count):
            j = self._slot(i, missing)
            if j is None:
                return b""
            parts.append(self._chunk(j))
        return b"".join(parts)


def check(offer: Offer, request: bytes, response: bytes) -> bool:
    """Authenticate answers only to the verifier's own saved request."""
    try:
        indices = sample(offer, request)
    except ValueError:
        return False
    m = offer.count
    depth = m.bit_length()
    stride = 1 + CHUNK + 32*depth
    if type(response) is not bytes or len(response) != stride * len(indices):
        return False
    link = offer.child.hash()
    for offset, i in enumerate(indices):
        pos = offset*stride
        replica = response[pos]
        if replica > 1:
            return False
        j = i + replica*m
        value = _leaf(link, j, response[pos+1:pos+1+CHUNK])
        pos += 1 + CHUNK
        for _ in range(depth):
            sibling = response[pos:pos+32]
            pair = sibling + value if j & 1 else value + sibling
            value = H(b"mc-node", pair)
            j >>= 1
            pos += 32
        if value != offer.root:
            return False
    return True


def pin(offer: Offer, slab: bytes) -> bytes:
    """Verify both commitments and materialize immutable LC watcher bytes."""
    if type(slab) is not bytes or len(slab) != offer.count * CHUNK:
        raise ValueError("incomplete custody")
    if _layers(offer.child, slab * 2)[-1][0] != offer.root:
        raise ValueError("wrong repetition code commitment")
    child = offer.child
    image = lc.STATE.pack(spot.RULE, child.side, child.side, child.height) + slab
    world = lc._snapshot(child, image)
    if spot.Tree(world).root != child.root:
        raise ValueError("wrong owner commitment")
    return image


class Window:
    """One local custodian. Only MC01 admissions reach its private LC queue."""

    def __init__(self, checkpoint: lc.FullCheckpoint, width: int, k: int, q: int, *,
                 draw: Callable[[int], bytes] = secrets.token_bytes):
        _size(checkpoint.tip.side**2 * spot.OWNER.size // CHUNK, q)
        self._lc = lc.Window(checkpoint, width, k, draw=draw)
        self._q, self._draw = q, draw
        self._used = False
        self._active: tuple[Offer, bytes] | None = None
        self._held: dict[spot.Tip, tuple[Offer, bytes]] = {}

    @property
    def canonical(self) -> lc.FullCheckpoint:
        return self._lc.canonical

    @property
    def head(self) -> spot.Tip:
        return self._lc.head

    @property
    def pending(self) -> tuple[lc.Pending, ...]:
        return self._lc.pending

    def fetch(self, tip: spot.Tip) -> tuple[bytes, bytes]:
        """Local watcher service during W. A nonpending tip raises KeyError."""
        offer, image = self._held[tip]
        return offer.encode(), image

    def begin(self, wire: bytes) -> tuple[bytes, bytes, bytes]:
        if self._used:
            raise ValueError("slot consumed")
        self._used = True
        offer = decode(self.head, wire)
        lc_request = self._lc.begin(offer.child.encode())
        request = query(offer, self._q, self._draw(32))
        self._active = offer, request
        return lc_request, request, bulk_query(offer)

    def answer(self, proof: bytes, response: bytes, slab: bytes) -> bool:
        """A single attempt. Even a successful light client must supply all data."""
        active, self._active = self._active, None
        if active is None:
            return False
        offer, request = active
        if not check(offer, request, response):
            return False
        try:
            image = pin(offer, slab)
        except lc.INVALID:
            return False
        # Keep custody before allowing LC to append. Discard on a failed sample.
        self._held[offer.child] = offer, image
        if not self._lc.answer(proof):
            del self._held[offer.child]
            return False
        return True

    def post(self, wire: bytes) -> int:
        previous = self.pending
        dropped = self._lc.post(wire)
        if dropped:
            self._active = None
            for entry in previous[-dropped:]:
                del self._held[entry.tip]
        return dropped

    def close(self) -> str:
        self._active = None
        self._used = False
        previous = self.pending
        if any(entry.tip not in self._held for entry in previous):
            raise RuntimeError("lost custody, stop before replay")
        outcome = self._lc.close()
        if outcome == "finalized":
            del self._held[previous[0].tip]
        elif outcome == "rejected":
            self._held.clear()
        return outcome
