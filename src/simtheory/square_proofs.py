"""OD03 opt-in availability sidecar. See CONTRACT_DataAvailability_v0.3.

Offers are decoded relative to a local parent. Only the verifier's saved
offer and request are authoritative. No function here advances the ledger.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass

from . import data_availability as mc
from . import em_spot as spot
from .contracts import availability_square as rs
from .ledger import H, u32, u64

HEADER = struct.Struct("<4s120s32s")
AXIS = struct.Struct("<4sBI")
CROSS = struct.Struct("<4sII")
REQUEST = struct.Struct("<4s32sI32s")
Tree = tuple[tuple[bytes, ...], ...]


def _bytes(value: bytes, size: int) -> bool:
    return type(value) is bytes and len(value) == size


@dataclass(frozen=True)
class Offer:
    legacy: mc.Offer
    root: bytes

    @property
    def d(self) -> int:
        return self.legacy.child.side // 4

    def encode(self) -> bytes:
        if not _bytes(self.root, 32):
            raise ValueError("bad square root")
        return HEADER.pack(b"OD03", self.legacy.encode(), self.root)

    def key(self) -> bytes:
        return H(b"od-offer", self.encode())


def decode(parent: spot.Tip, wire: bytes) -> Offer:
    if not _bytes(wire, HEADER.size):
        raise ValueError("bad square offer")
    tag, prior, root = HEADER.unpack(wire)
    if tag != b"OD03":
        raise ValueError("bad square version")
    return Offer(mc.decode(parent, prior), root)


def _size(d: int, q: int) -> None:
    if type(q) is not int or not 1 <= q <= min(d*d, 64):
        raise ValueError("bad square draw count")


def query(offer: Offer, q: int, nonce: bytes) -> bytes:
    _size(offer.d, q)
    if not _bytes(nonce, 32):
        raise ValueError("bad nonce")
    return REQUEST.pack(b"ODQ3", offer.key(), q, nonce)


def sample(offer: Offer, request: bytes) -> tuple[int, ...]:
    if not _bytes(request, REQUEST.size):
        raise ValueError("bad request length")
    tag, key, q, _ = REQUEST.unpack(request)
    if tag != b"ODQ3" or key != offer.key():
        raise ValueError("unbound square draw")
    d = offer.d
    _size(d, q)
    picked: set[int] = set()
    # Every supported population is a power of two.
    for counter in range(1024):
        for w in struct.unpack("<8I", H(b"od-pick", request + u64(counter))):
            picked.add(w & (d*d-1))
            if len(picked) == q:
                return tuple(sorted(picked))
    raise ValueError("draw budget exhausted")


def _tree(level: tuple[bytes, ...], tag: bytes) -> Tree:
    layers = [level]
    while len(level) > 1:
        level = tuple(H(tag, level[i] + level[i+1]) for i in range(0, len(level), 2))
        layers.append(level)
    return tuple(layers)


def _path(tree: Tree, i: int) -> bytes:
    return b"".join(row[(i >> level) ^ 1] for level, row in enumerate(tree[:-1]))


def _fold(node: bytes, i: int, path: bytes, tag: bytes) -> bytes:
    for offset in range(0, len(path), 32):
        other = path[offset:offset+32]
        node = H(tag, other + node if i & 1 else node + other)
        i >>= 1
    return node


def _context(prior: mc.Offer, axis: int, i: int) -> bytes:
    return H(b"od-context", prior.encode() + bytes([axis]) + u32(i))


def _leaves(ctx: bytes, values: rs.Square, start: int = 0) -> Tree:
    return _tree(tuple(H(b"od-cell", ctx + u32(j) + v)
                       for j, v in enumerate(values, start)), b"od-inner")


def _line(d: int, axis: int, i: int) -> range:
    if (type(axis) is not int or axis not in (0, 1)
            or type(i) is not int or not 0 <= i < d):
        raise ValueError("bad axis address")
    return range(i, d*d, d) if axis else range(i*d, (i+1)*d)


class Publication:
    """Untrusted server. commit() also models faulty or split publications."""

    def __init__(self, prior: mc.Offer, slab: bytes):
        self._build(prior, rs.encode(slab, prior.child.side // 8), None)

    @classmethod
    def commit(cls, prior: mc.Offer, rows: rs.Square,
               columns: rs.Square | None = None) -> Publication:
        pub = cls.__new__(cls)
        pub._build(prior, rows, columns)
        return pub

    def _build(self, prior: mc.Offer, rows: rs.Square, columns: rs.Square | None) -> None:
        prior.encode()
        d = prior.child.side // 4
        self.views = (rows, rows if columns is None else columns)
        axes = []
        for a, view in enumerate(self.views):
            if type(view) is not tuple or len(view) != d*d or any(not _bytes(w, rs.SHARE) for w in view):
                raise ValueError("bad square layout")
            for i in range(d):
                values = tuple(view[j] for j in _line(d, a, i))
                axes.append(_leaves(_context(prior, a, i), values))
        self.axes = tuple(axes)
        self.outer = _tree(tuple(t[-1][0] for t in axes), b"od-outer")
        self.offer = Offer(prior, self.outer[-1][0])

    def _opening(self, a: int, r: int, c: int) -> bytes:
        i, j = (c, r) if a else (r, c)
        t = a*self.offer.d + i
        return _path(self.axes[t], j) + _path(self.outer, t)

    def light(self, request: bytes, missing: frozenset[int] = frozenset()) -> bytes:
        parts = []
        for pos in sample(self.offer, request):
            if pos in missing or self.views[0][pos] != self.views[1][pos]:
                return b""
            r, c = divmod(pos, self.offer.d)
            parts.extend((self.views[0][pos], self._opening(0, r, c), self._opening(1, r, c)))
        return b"".join(parts)

    def axis_proof(self, axis: int, i: int) -> bytes:
        d = self.offer.d
        first = _line(d, axis, i)[:d//2]
        t = axis*d + i
        return (AXIS.pack(b"ODA3", axis, i) + b"".join(self.views[axis][p] for p in first)
                + self.axes[t][-2][1] + _path(self.outer, t))

    def conflict(self, r: int, c: int) -> bytes:
        d = self.offer.d
        _line(d, 0, r)
        _line(d, 1, c)
        return CROSS.pack(b"ODX3", r, c) + b"".join(
            self.views[a][r*d+c] + self._opening(a, r, c) for a in (0, 1)
        )


def _path_size(d: int) -> int:
    return 32 * (2*d.bit_length() - 1)


def _opens(offer: Offer, a: int, r: int, c: int, v: bytes, path: bytes) -> bool:
    i, j = (c, r) if a else (r, c)
    h = 32 * (offer.d.bit_length() - 1)
    cell = H(b"od-cell", _context(offer.legacy, a, i) + u32(j) + v)
    root = _fold(cell, j, path[:h], b"od-inner")
    return _fold(root, a*offer.d+i, path[h:], b"od-outer") == offer.root


def check(offer: Offer, request: bytes, reply: bytes) -> bool:
    """One canonical value per position must open against both families."""
    try:
        picks = sample(offer, request)
    except ValueError:
        return False
    d = offer.d
    size = _path_size(d)
    stride = rs.SHARE + 2*size
    if not _bytes(reply, stride * len(picks)):
        return False
    for index, pos in enumerate(picks):
        start = index * stride
        end = start + rs.SHARE
        r, c = divmod(pos, d)
        v = reply[start:end]
        if not rs.valid(v, r < d//2 and c < d//2):
            return False
        if not _opens(offer, 0, r, c, v, reply[end:end+size]):
            return False
        if not _opens(offer, 1, r, c, v, reply[end+size:end+2*size]):
            return False
    return True


def verify_axis(offer: Offer, proof: bytes) -> bool:
    """True only for authenticated evidence of a malformed or non-RS axis."""
    d = offer.d
    k = d // 2
    cut = AXIS.size + k*rs.SHARE
    if not _bytes(proof, cut + 32*(d.bit_length()+1)):
        return False
    tag, a, i = AXIS.unpack_from(proof)
    if tag != b"ODA3" or a > 1 or i >= d:
        return False
    ctx = _context(offer.legacy, a, i)
    values = tuple(proof[p:p+rs.SHARE] for p in range(AXIS.size, cut, rs.SHARE))
    right = proof[cut:cut+32]
    root = H(b"od-inner", _leaves(ctx, values)[-1][0] + right)
    if _fold(root, a*d+i, proof[cut+32:], b"od-outer") != offer.root:
        return False
    if not all(rs.valid(v, i < k) for v in values):
        return True
    expected = _leaves(ctx, rs.parity(values), k)[-1][0]
    return expected != right


def verify_conflict(offer: Offer, proof: bytes) -> bool:
    """Two authenticated but distinct claims about the same intersection."""
    d = offer.d
    stride = rs.SHARE + _path_size(d)
    if not _bytes(proof, CROSS.size + 2*stride):
        return False
    tag, r, c = CROSS.unpack_from(proof)
    if tag != b"ODX3" or r >= d or c >= d:
        return False
    words = []
    for a in (0, 1):
        start = CROSS.size + a*stride
        v = proof[start:start+rs.SHARE]
        if not _opens(offer, a, r, c, v, proof[start+rs.SHARE:start+stride]):
            return False
        words.append(v)
    return words[0] != words[1]


def pin(offer: Offer, received: rs.Partial) -> bytes:
    """Require OD square, MC repetition and JC owner roots. No promotion."""
    slab, full = rs.restore(received, offer.d // 2)
    if Publication.commit(offer.legacy, full).offer.encode() != offer.encode():
        raise ValueError("wrong square commitment")
    return mc.pin(offer.legacy, slab)
