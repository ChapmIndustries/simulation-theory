"""CONTRACT_QuantumWalk v0.2. Static Z4 connection and an exact four-channel walk.

Only preparation reads EMState. Each tick mixes locally, routes locally and
transports over one incident link. Weights and fractions are readout audits.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from types import MappingProxyType

from .lattice_em import DIRS, EMState
from .quantum_walk import ZERO, GInt, norm2

Site = tuple[int, int]
Coin = tuple[GInt, GInt, GInt, GInt]  # E, N, W, S, in DIRS order
Grid = tuple[tuple[int, ...], ...]
Route = tuple[int, int, int, int]  # source channel for each output
IDENTITY: Route = (0, 1, 2, 3)
EMPTY: Coin = (ZERO, ZERO, ZERO, ZERO)


def _check_grid(g: Sequence[Sequence[int]], w: int, h: int) -> None:
    if len(g) != h or any(len(row) != w for row in g):
        raise ValueError("grid shape mismatch")
    if any(type(k) is not int for row in g for k in row):
        raise ValueError("integer grid required")


def _check_site(p: Site) -> None:
    if type(p) is not tuple or len(p) != 2 or any(type(v) is not int or v < 0 for v in p):
        raise ValueError("site must be a pair of nonnegative integers")


def _check_coin(c: Coin) -> None:
    if (type(c) is not tuple or len(c) != 4 or any(
            type(z) is not tuple or len(z) != 2 or any(type(v) is not int for v in z) for z in c)):
        raise ValueError("four Gaussian integer pairs required")


def rotate(z: GInt, k: int) -> GInt:
    """Multiply by i**k using only sign changes and swaps."""
    a, b = z
    return ((a, b), (-b, a), (-a, -b), (b, -a))[k % 4]


@dataclass(frozen=True)
class Links:
    """Exponents for positive x and y links, indexed [y][x]."""

    ax: Grid
    ay: Grid

    def __post_init__(self) -> None:
        if len(self.ax) < 3 or len(self.ax[0]) < 3:
            raise ValueError("lattice must be at least 3 x 3")
        for g in (self.ax, self.ay):
            _check_grid(g, self.width, self.height)
            if type(g) is not tuple or any(type(row) is not tuple for row in g):
                raise ValueError("links must be immutable tuples")
            if any(k not in range(4) for row in g for k in row):
                raise ValueError("link exponent outside 0..3")

    @property
    def width(self) -> int:
        return len(self.ax[0])

    @property
    def height(self) -> int:
        return len(self.ax)

    @classmethod
    def from_em(cls, em: EMState) -> Links:
        """Lift the magnetic slice by two neighbour scans. Fix both base cycles to zero."""
        w, h = em.width, em.height
        if type(w) is not int or type(h) is not int or w < 3 or h < 3:
            raise ValueError("invalid EM dimensions")
        _check_grid(em.bz, w, h)
        ax = [[0] * w for _ in range(h)]
        ay = [[0] * w for _ in range(h)]
        # Eastbound wavefront. Each new column reads only its west neighbour.
        for x in range(1, w):
            for y in range(h):
                ay[y][x] = (ay[y][x - 1] + em.bz[y][x - 1]) % 4
        # Close each row on the seam, propagating one cell north per round.
        for y in range(1, h):
            ax[y][-1] = (ax[y - 1][-1] - ay[y - 1][-1] - em.bz[y - 1][-1]) % 4
        links = cls(tuple(map(tuple, ax)), tuple(map(tuple, ay)))
        # The last face closes iff the total flux is zero mod four.
        if links.curl(w - 1, h - 1) != em.bz[-1][-1] % 4:
            raise ValueError("incompatible total flux on periodic lattice")
        return links

    def curl(self, x: int, y: int) -> int:
        return (self.ax[y][x] + self.ay[y][(x + 1) % self.width]
                - self.ax[(y + 1) % self.height][x] - self.ay[y][x]) % 4

    def hop(self, p: Site, d: int) -> tuple[Site, int]:
        """Return the neighbour and oriented exponent. A reverse hop reads the other endpoint."""
        if type(d) is not int or d not in IDENTITY:
            raise ValueError("invalid direction")
        x, y = p
        dx, dy = DIRS[d]
        u, v = (x + dx) % self.width, (y + dy) % self.height
        grid = self.ax if d % 2 == 0 else self.ay
        return (u, v), (grid[y][x] if d < 2 else -grid[v][u] % 4)

    def gauge(self, chi: Grid) -> Links:
        """Add chi(destination) - chi(source) on every positive edge."""
        w, h = self.width, self.height
        _check_grid(chi, w, h)

        def change(g: Grid, dx: int, dy: int) -> Grid:
            return tuple(tuple((g[y][x] + chi[(y + dy) % h][(x + dx) % w] - chi[y][x]) % 4
                               for x in range(w)) for y in range(h))

        return Links(change(self.ax, 1, 0), change(self.ay, 0, 1))


def _butterfly(a: GInt, b: GInt, inverse: bool) -> tuple[GInt, GInt]:
    s = a[0] + b[0], a[1] + b[1]
    d = a[0] - b[0], a[1] - b[1]
    if not inverse:
        return s, d
    if any(k % 2 for k in s + d):
        raise ValueError("outside integer image of Hadamard layer")
    return (s[0] // 2, s[1] // 2), (d[0] // 2, d[1] // 2)


def _mix(c: Coin, inverse: bool) -> Coin:
    return (*_butterfly(c[0], c[1], inverse), *_butterfly(c[2], c[3], inverse))


@dataclass(frozen=True)
class Layer:
    """Optional uniform H pairs followed by site-specific channel permutations."""

    mix: bool = False
    routes: Mapping[Site, Route] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if type(self.mix) is not bool:
            raise ValueError("mix must be boolean")
        for p, route in self.routes.items():
            _check_site(p)
            if (type(route) is not tuple or any(type(d) is not int for d in route)
                    or tuple(sorted(route)) != IDENTITY):
                raise ValueError("route must permute four channels")
        object.__setattr__(self, "routes", MappingProxyType(dict(self.routes)))

    def coin(self, p: Site, c: Coin, inverse: bool = False) -> Coin:
        r = self.routes.get(p, IDENTITY)
        if inverse:
            z = c[r.index(0)], c[r.index(1)], c[r.index(2)], c[r.index(3)]
            return _mix(z, True) if self.mix else z
        z = _mix(c, False) if self.mix else c
        return z[r[0]], z[r[1]], z[r[2]], z[r[3]]


def _weight(c: Coin) -> int:
    return sum(map(norm2, c))


def _shift(cells: Mapping[Site, Coin], links: Links, charge: int, inverse: bool) -> dict[Site, Coin]:
    # Each channel at a destination has exactly one possible predecessor.
    out: dict[Site, list[GInt]] = {}
    for p, c in cells.items():
        for d, z in enumerate(c):
            if z != ZERO:
                dest, k = links.hop(p, (d + 2) % 4 if inverse else d)
                out.setdefault(dest, list(EMPTY))[d] = rotate(z, charge * k)
    return {p: (east, north, west, south) for p, (east, north, west, south) in out.items()}


@dataclass(frozen=True)
class GaugeWalk:
    """Use start() to inject. The physical denominator is sqrt(n0 * 2**mixes)."""

    links: Links
    cells: Mapping[Site, Coin]
    charge: int
    t: int
    mixes: int
    n0: int

    def __post_init__(self) -> None:
        if any(type(v) is not int for v in (self.charge, self.t, self.mixes, self.n0)):
            raise ValueError("integer metadata required")
        if not 0 <= self.mixes <= self.t or self.n0 < 1:
            raise ValueError("invalid tick, mix count or initial norm")
        for p, c in self.cells.items():
            _check_site(p)
            if p[0] >= self.links.width or p[1] >= self.links.height:
                raise ValueError("site outside lattice")
            _check_coin(c)
        active = {p: c for p, c in self.cells.items() if c != EMPTY}
        if not active:
            raise ValueError("zero state")
        object.__setattr__(self, "cells", MappingProxyType(active))

    @classmethod
    def start(cls, links: Links, cells: Mapping[Site, Coin], charge: int = 1) -> GaugeWalk:
        for c in cells.values():
            _check_coin(c)
        return cls(links, cells, charge, 0, 0, sum(map(_weight, cells.values())))

    def step(self, layer: Layer) -> GaugeWalk:
        sent = {p: layer.coin(p, c) for p, c in self.cells.items()}
        after = _shift(sent, self.links, self.charge, False)
        return GaugeWalk(self.links, after, self.charge, self.t + 1, self.mixes + int(layer.mix), self.n0)

    def unstep(self, layer: Layer) -> GaugeWalk:
        """Supply the actual last layer. Undo transport, permutation, then mixing."""
        if self.t == 0:
            raise ValueError("cannot reverse past injection")
        sent = _shift(self.cells, self.links, self.charge, True)
        before = {p: layer.coin(p, c, inverse=True) for p, c in sent.items()}
        return GaugeWalk(self.links, before, self.charge, self.t - 1, self.mixes - int(layer.mix), self.n0)

    def gauge(self, chi: Grid) -> GaugeWalk:
        links = self.links.gauge(chi)
        out: dict[Site, Coin] = {}
        for (x, y), (a, b, c, d) in self.cells.items():
            k = self.charge * chi[y][x]
            out[x, y] = rotate(a, k), rotate(b, k), rotate(c, k), rotate(d, k)
        return GaugeWalk(links, out, self.charge, self.t, self.mixes, self.n0)

    @property
    def denominator(self) -> int:
        return self.n0 << self.mixes

    def weight(self) -> int:
        return sum(map(_weight, self.cells.values()))

    def site_weight(self, p: Site) -> int:
        return _weight(self.cells.get(p, EMPTY))

    def probability(self, p: Site) -> Fraction:
        return Fraction(self.site_weight(p), self.denominator)
