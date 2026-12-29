"""Systematic product Reed-Solomon codec for CONTRACT_DataAvailability_v0.3.

Only publication bytes enter here. Use square_proofs.pin for authenticated
reconstruction. Raw erasure recovery has no notion of a trusted header.
"""

from functools import lru_cache
from math import prod

P = 65_537
LANES = 1_280
CHUNK = 2 * LANES
SHARE = 3 * LANES
SIZES = (2, 4, 8, 16, 32, 64, 128)
Square = tuple[bytes, ...]
Partial = tuple[bytes | None, ...]


def _size(k: int) -> None:
    if type(k) is not int or k not in SIZES:
        raise ValueError("unsupported source dimension")


def valid(word: bytes, source: bool = False) -> bool:
    """u24 lanes in [0,65536], restricted to u16 for source positions."""
    if type(word) is not bytes or len(word) != SHARE:
        return False
    upper = word[2::3]
    if not upper.strip(b"\x00"):
        return True
    if source:
        return False
    return all(not b or (b == 1 and word[3*i:3*i+2] == b"\x00\x00")
               for i, b in enumerate(upper))


def _expand(chunk: bytes) -> bytes:
    raw = bytearray(SHARE)
    raw[0::3], raw[1::3] = chunk[0::2], chunk[1::2]
    return bytes(raw)


def _chunk(word: bytes) -> bytes:
    if not valid(word, True):
        raise ValueError("non-u16 source")
    raw = bytearray(CHUNK)
    raw[0::2], raw[1::2] = word[0::3], word[1::3]
    return bytes(raw)


# Use Python integer arithmetic to process independent base-2^40 digits.
# At most 128 products of two field elements sum to <= 2^39 in each.
_UNIT = int.from_bytes(b"\x01\x00\x00\x00\x00" * LANES, "little")
_MASK = 65535 * _UNIT
_TOP = 255 * _UNIT
_BIAS = P * _UNIT
_STEPS = tuple((m, ((1 << 18) - m) * _UNIT) for m in (2 * P, P))


def _wide(word: bytes) -> int:
    digits = bytearray(5 * LANES)
    for j in range(3):
        digits[j::5] = word[j::3]
    return int.from_bytes(digits, "little")


def _reduce(z: int) -> bytes:
    # 2^16 = -1 mod P. The bias avoids borrow. Each folded digit is
    # between 2 and 131200. Bit 18 of the biased sum tests x >= m.
    x = (z & _MASK) + _BIAS + ((z >> 32) & _TOP) - ((z >> 16) & _MASK)
    for m, bias in _STEPS:
        x -= m * (((x + bias) >> 18) & _UNIT)
    raw = x.to_bytes(5 * LANES, "little")
    word = bytearray(SHARE)
    for j in range(3):
        word[j::3] = raw[j::5]
    return bytes(word)


@lru_cache(maxsize=16)
def _weights(xs: tuple[int, ...], targets: tuple[int, ...]) -> tuple[tuple[int, ...], ...]:
    """Barycentric Lagrange matrix. Targets are disjoint from the basis."""
    inv = [pow(prod(x - y for y in xs if y != x), -1, P) for x in xs]
    matrix = []
    for t in targets:
        num = prod(t - x for x in xs) % P
        matrix.append(tuple(num * w * pow(t - x, -1, P) % P for x, w in zip(xs, inv, strict=True)))
    return tuple(matrix)


def _evaluate(xs: tuple[int, ...], values: Square, targets: tuple[int, ...]) -> Square:
    packed = tuple(map(_wide, values))
    return tuple(_reduce(sum(a * b for a, b in zip(row, packed, strict=True)))
                 for row in _weights(xs, targets))


def parity(values: Square) -> Square:
    """Right half of one axis, including axes in the parity quadrant."""
    k = len(values)
    _size(k)
    if type(values) is not tuple or not all(map(valid, values)):
        raise ValueError("bad axis")
    return _evaluate(tuple(range(k)), values, tuple(range(k, 2*k)))


def encode(slab: bytes, k: int) -> Square:
    """Top-left systematic quadrant, row extension then column extension."""
    _size(k)
    if type(slab) is not bytes or len(slab) != k*k*CHUNK:
        raise ValueError("bad slab")
    top = []
    for start in range(0, len(slab), k*CHUNK):
        row = tuple(_expand(slab[i:i+CHUNK]) for i in range(start, start + k*CHUNK, CHUNK))
        top.append(row + parity(row))
    bottom = [parity(col) for col in zip(*top, strict=True)]
    return tuple(v for row in top for v in row) + tuple(
        v for row in zip(*bottom, strict=True) for v in row
    )


class Stalled(ValueError):
    """No remaining axis has enough survivors. This is not a rank test."""


def _fill(cells: list[bytes | None], line: range, k: int) -> int:
    known = [(j, v) for j, i in enumerate(line) if (v := cells[i]) is not None]
    if not k <= len(known) < 2*k:
        return 0
    targets = tuple(j for j, i in enumerate(line) if cells[i] is None)
    xs = tuple(j for j, _ in known[:k])
    ys = tuple(v for _, v in known[:k])
    for j, v in zip(targets, _evaluate(xs, ys, targets), strict=True):
        cells[line[j]] = v
    return len(targets)


def restore(shares: Partial, k: int) -> tuple[bytes, Square]:
    """Peel known erasures only. Reject disagreements even off the basis."""
    _size(k)
    d = 2*k
    if type(shares) is not tuple or len(shares) != d*d:
        raise ValueError("bad square")
    cells = list(shares)
    for i, word in enumerate(cells):
        if word is not None and not valid(word, i // d < k and i % d < k):
            raise ValueError("bad share")
    holes = cells.count(None)
    lines = [range(i*d, (i+1)*d) for i in range(d)] + [range(i, d*d, d) for i in range(d)]
    while holes:
        filled = sum(_fill(cells, line, k) for line in lines)
        if not filled:
            raise Stalled("insufficient shares for axis decoder")
        holes -= filled

    full = tuple(v for v in cells if v is not None)
    slab = b"".join(_chunk(full[r*d+c]) for r in range(k) for c in range(k))
    if encode(slab, k) != full:
        raise ValueError("inconsistent square")
    return slab, full


def recover(shares: Partial, k: int) -> bytes:
    """Return the unanchored slab for codec tests and offline use."""
    return restore(shares, k)[0]
