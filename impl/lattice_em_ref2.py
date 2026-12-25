"""Independent implementation of CONTRACT_LatticeEM_v0.1 (ruleset 2).

Flat field planes use index j * width + i. States are immutable. All arithmetic
is over Python integers. Reject unencodable input or output, never wrap. The
draft does not expressly prescribe this overflow policy or the tick domain.
"""

import hashlib
import struct
from dataclasses import dataclass

MIN_I64 = -(1 << 63)
MAX_I64 = (1 << 63) - 1
RULESET = 2
PLANES = ("ex", "ey", "bz", "pos", "neg")


def _check_int(name, value, lower):
    if type(value) is not int:
        raise TypeError(f"{name} requires plain Python integers")
    if value < MIN_I64 or value > MAX_I64:
        raise OverflowError(f"{name} outside signed int64")
    if value < lower:
        raise ValueError(f"{name} below {lower}")


@dataclass(frozen=True)
class State:
    """Construct from five flat iterables in A3 order, then an optional tick."""

    width: int
    height: int
    ex: tuple
    ey: tuple
    bz: tuple
    pos: tuple
    neg: tuple
    tick: int = 0

    def __post_init__(self):
        _check_int("width", self.width, 3)
        _check_int("height", self.height, 3)
        _check_int("tick", self.tick, 0)
        for name in PLANES:
            plane = tuple(getattr(self, name))
            if len(plane) != self.width * self.height:
                raise ValueError(f"wrong length for {name}")
            lower = 0 if name in ("pos", "neg") else MIN_I64
            for value in plane:
                _check_int(name, value, lower)
            object.__setattr__(self, name, plane)


def state_root(state):
    """A3, reading 'little-endian int64' as applying to the header too."""
    h = hashlib.blake2b(digest_size=32, person=b"st-em-root")
    h.update(struct.pack("<4q", RULESET, state.width, state.height, state.tick))
    row = struct.Struct(f"<{state.width}q")
    for name in PLANES:
        plane = getattr(state, name)
        for start in range(0, len(plane), state.width):
            h.update(row.pack(*plane[start:start + state.width]))
    return h.digest()


def round_quarter(n):
    """Nearest integer to n/4. Floor division makes the remainder 0..3."""
    q, r = divmod(n, 4)
    return q + int(r > 2 or (r == 2 and q % 2 != 0))


def _sites(s):
    """Yield flat indices for centre, east, north, west and south."""
    w, h = s.width, s.height
    for j in range(h):
        for i in range(w):
            yield (j * w + i,
                   j * w + (i + 1) % w, ((j + 1) % h) * w + i,
                   j * w + (i - 1) % w, ((j - 1) % h) * w + i)


def gauss(s):
    """A2 residual per site in audit precision, even outside int64."""
    return tuple(s.ex[c] - s.ex[w] + s.ey[c] - s.ey[d] - s.pos[c] + s.neg[c]
                 for c, _, _, w, d in _sites(s))


def step(s):
    """Return the next state. No arrival can be spent in this tick."""
    size = s.width * s.height
    b = [0] * size
    jx, jy = [0] * size, [0] * size
    pos, neg = list(s.pos), list(s.neg)
    for c, e, n, w, d in _sites(s):
        curl = s.ey[e] - s.ey[c] - s.ex[n] + s.ex[c]
        b[c] = s.bz[c] - round_quarter(curl)

        # A route records destination, current plane, link owner, orientation.
        routes = ((e, jx, c, 1), (n, jy, c, 1), (w, jx, w, -1), (d, jy, d, -1))
        out = (s.ex[c], s.ey[c], -s.ex[w], -s.ey[d])
        for sign, stock, result in ((1, s.pos, pos), (-1, s.neg, neg)):
            if stock[c] == 0:
                continue
            drive = tuple(sign * field for field in out)
            best = max(drive)
            if best < 2:
                continue
            dest, current, owner, direction = routes[drive.index(best)]
            result[c] -= 1
            result[dest] += 1
            current[owner] += sign * direction

    x, y = list(s.ex), list(s.ey)
    for c, _, _, w, d in _sites(s):
        x[c] += b[c] - b[d] - jx[c]
        y[c] += b[w] - b[c] - jy[c]
    return State(s.width, s.height, x, y, b, pos, neg, s.tick + 1)
