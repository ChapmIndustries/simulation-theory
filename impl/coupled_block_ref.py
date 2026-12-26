"""Independent integer CoupledBlock v0.1 and LatticeEM v0.3.

Flat, immutable rows (index y*width+x). A site holds four (real, imaginary)
pairs in E,N,W,S order. Routes map a site index to four input directions
indexed by output direction. The plasma has its own optional external source.
No simulation-package imports. Validation and hashing are outside the stencil.
"""

import hashlib
import struct
from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache

M = 1 << 32
PLASMA = 0x454D0002
PLANES = ("ex", "ey", "bz", "pos", "neg", "px", "py")
MIN, MAX = -(1 << 63), (1 << 63) - 1
U64 = (1 << 64) - 1
IDENTITY = (0, 1, 2, 3)


def _integer(x, low=MIN, high=MAX):
    if type(x) is not int:
        raise TypeError("plain integer required")
    if not low <= x <= high:
        raise OverflowError(f"{x} outside [{low}, {high}]")
    return x


def _plane(values, size, low=MIN, high=MAX):
    a = tuple(values)
    if len(a) != size:
        raise ValueError("wrong plane length")
    for x in a:
        _integer(x, low, high)
    return a


@lru_cache(maxsize=32)
def _neighbours(w, h):
    return tuple(
        (y * w + (x + 1) % w, (y + 1) % h * w + x, y * w + (x - 1) % w, (y - 1) % h * w + x)
        for y in range(h)
        for x in range(w)
    )


def _nearest(x, d):
    a, b = divmod(x, d)
    return a + int(2 * b > d or (2 * b == d and a % 2 == 1))


@dataclass(frozen=True)
class SheetDrive:
    column: int
    increment: int

    def __post_init__(self):
        _integer(self.column, 0, U64)
        _integer(self.increment)


@dataclass(frozen=True)
class Plasma:
    width: int
    height: int
    ex: tuple
    ey: tuple
    bz: tuple
    pos: tuple
    neg: tuple
    px: tuple
    py: tuple
    tick: int = 0

    def __post_init__(self):
        size = _integer(self.width, 3, U64) * _integer(self.height, 3, U64)
        _integer(self.tick, 0, U64)
        for name in PLANES:
            lo = 0 if name in ("pos", "neg") else MIN
            hi = M if name == "pos" else MAX
            object.__setattr__(self, name, _plane(getattr(self, name), size, lo, hi))
        for i, (e, n, _, _) in enumerate(self.neighbours):
            if (self.px[i] and not (self.pos[i] and self.pos[e])) or (self.py[i] and not (self.pos[i] and self.pos[n])):
                raise ValueError("inactive momentum")

    @property
    def neighbours(self):
        return _neighbours(self.width, self.height)

    def gauss(self):
        return tuple(
            self.ex[i] - self.ex[w] + self.ey[i] - self.ey[s] - self.pos[i] + self.neg[i]
            for i, (_, _, w, s) in enumerate(self.neighbours)
        )

    def state_root(self):
        h = hashlib.blake2b(digest_size=32, person=b"st-em-root")
        h.update(struct.pack("<4Q", PLASMA, self.width, self.height, self.tick))
        plane = f"<{len(self.ex)}q"
        for name in PLANES:
            h.update(struct.pack(plane, *getattr(self, name)))
        return h.digest()

    def step(self, sheet=None):
        if sheet is not None:
            if type(sheet) is not SheetDrive:
                raise TypeError("expected SheetDrive")
            _integer(sheet.column, 0, self.width - 1)
        size = len(self.ex)
        b = [0] * size
        px, py = [0] * size, [0] * size
        rx, ry = [0] * size, [0] * size
        for i, (e, n, _, _) in enumerate(self.neighbours):
            curl = self.ey[e] - self.ey[i] + self.ex[i] - self.ex[n]
            b[i] = self.bz[i] - _nearest(curl, 4)
            nx, ny = min(self.pos[i], self.pos[e]), min(self.pos[i], self.pos[n])
            if nx:
                px[i] = self.px[i] - self.ex[i]
                rx[i] = _nearest(nx * px[i], M)
            if ny:
                py[i] = self.py[i] - self.ey[i]
                ry[i] = _nearest(ny * py[i], M)

        # Only the requesting donor writes each oriented grant. A donor
        # never reads grants or spends tokens just received from a neighbour.
        fx, fy = [0] * size, [0] * size
        for i, (_, _, w, s) in enumerate(self.neighbours):
            left = self.neg[i]
            for req, f, edge, sign in ((rx[i], fx, i, 1), (ry[i], fy, i, 1), (-rx[w], fx, w, -1), (-ry[s], fy, s, -1)):
                if req > 0:
                    grant = min(req, left)
                    f[edge] = sign * grant
                    left -= grant
        ex, ey, neg = [], [], []
        for i, (_, _, w, s) in enumerate(self.neighbours):
            source = sheet.increment if sheet is not None and i % self.width == sheet.column else 0
            ex.append(self.ex[i] + b[i] - b[s] + fx[i])
            ey.append(self.ey[i] + b[w] - b[i] + fy[i] + source)
            neg.append(self.neg[i] - fx[i] + fx[w] - fy[i] + fy[s])

        new = Plasma(
            self.width,
            self.height,
            tuple(ex),
            tuple(ey),
            tuple(b),
            self.pos,
            tuple(neg),
            tuple(px),
            tuple(py),
            self.tick + 1,
        )
        if new.pos != self.pos or sum(new.neg) != sum(self.neg) or new.gauss() != self.gauss():
            raise ValueError("plasma audit")
        return new


def _lift(em):
    """Genesis only. Integrate along rows, carrying the mismatch on the x seam."""
    w, size = em.width, len(em.bz)
    ax, ay = [0] * size, [0] * size
    seam = 0
    for row in range(0, size, w):
        last = row + w - 1
        for i in range(row, last):
            ay[i + 1] = (ay[i] + em.bz[i]) % 4
        ax[last] = seam
        seam = (seam - ay[last] - em.bz[last]) % 4
    if seam:
        raise ValueError("nonclosing flux")
    return tuple(ax), tuple(ay)


def _rotate(pair, exponent):
    a, b = pair
    return ((a, b), (-b, a), (-a, -b), (b, -a))[exponent % 4]


def _coin(site):
    for i in (0, 2):
        (a, b), (c, d) = site[i : i + 2]
        yield a + c, b + d
        yield a - c, b - d


def hop(width, height, cells, charge, ax, ay, mix, routes, temporal):
    """Low-level walk on given *new* links. Caller supplies checked grids."""
    if type(mix) is not bool:
        raise TypeError("bad mixing flag")
    checked = {}
    for i, route in routes.items():
        _integer(i, 0, width * height - 1)
        checked[i] = _plane(route, 4, 0, 3)
        if tuple(sorted(checked[i])) != IDENTITY:
            raise ValueError("invalid permutation")
    out = [[(0, 0)] * 4 for _ in cells]
    for i, adj in enumerate(_neighbours(width, height)):
        phases = (ax[i], ay[i], -ax[adj[2]], -ay[adj[3]])
        source = tuple(_rotate(z, charge * temporal[i]) for z in cells[i])
        coin = tuple(_coin(source)) if mix else source
        for direction, channel in enumerate(checked.get(i, IDENTITY)):
            out[adj[direction]][direction] = _rotate(coin[channel], charge * phases[direction])
    return tuple(map(tuple, out))


def _weight(cells):
    return sum(a * a + b * b for site in cells for a, b in site)


def _sites(cells, em):
    size = len(em.bz)
    if isinstance(cells, Mapping):
        filled = [((0, 0),) * 4] * size
        for (x, y), value in cells.items():
            _integer(x, 0, em.width - 1)
            _integer(y, 0, em.height - 1)
            filled[y * em.width + x] = value
        cells = filled
    dense = tuple(tuple(_plane(pair, 2, -MAX) for pair in site) for site in cells)
    if len(dense) != size or any(len(site) != 4 for site in dense):
        raise ValueError("bad walk layout")
    return dense


@dataclass(frozen=True)
class Joint:
    em: Plasma
    ax: tuple
    ay: tuple
    cells: tuple
    charge: int
    mixes: int
    n0: int

    def __post_init__(self):
        if type(self.em) is not Plasma:
            raise TypeError("requires plasma")
        size = len(self.em.bz)
        _integer(self.charge)
        _integer(self.mixes, 0, self.em.tick)
        _integer(self.n0, 1, U64)
        object.__setattr__(self, "ax", _plane(self.ax, size, 0, 3))
        object.__setattr__(self, "ay", _plane(self.ay, size, 0, 3))
        object.__setattr__(self, "cells", _sites(self.cells, self.em))
        norm = _weight(self.cells)
        # Reject impossible checkpoints before shifting by an untrusted m.
        if self.mixes >= norm.bit_length() or norm != self.n0 << self.mixes:
            raise ValueError("walk weight")
        for i, (e, n, _, _) in enumerate(self.em.neighbours):
            if (self.ax[i] + self.ay[e] - self.ax[n] - self.ay[i] - self.em.bz[i]) % 4:
                raise ValueError("magnetic curl")

    @classmethod
    def start(cls, em, cells, charge, links=None):
        if type(em) is not Plasma or em.tick != 0:
            raise ValueError("expected tick-zero plasma")
        dense = _sites(cells, em)
        ax, ay = _lift(em) if links is None else links
        return cls(em, ax, ay, dense, charge, 0, _weight(dense))

    def state_root(self):
        h = hashlib.blake2b(digest_size=32, person=b"st-coupled-v01")
        h.update(self.em.state_root())
        h.update(struct.pack("<qQQQ", self.charge, self.em.tick, self.mixes, self.n0))
        for x, y, site in zip(self.ax, self.ay, self.cells, strict=True):
            h.update(struct.pack("<BB8q", x, y, *(c for z in site for c in z)))
        return h.digest()

    def gauge(self, chi):
        chi = _plane(chi, len(self.ax), 0, 3)
        ax, ay, cells = [], [], []
        for i, (e, n, _, _) in enumerate(self.em.neighbours):
            ax.append((self.ax[i] + chi[e] - chi[i]) % 4)
            ay.append((self.ay[i] + chi[n] - chi[i]) % 4)
            cells.append(tuple(_rotate(z, self.charge * chi[i]) for z in self.cells[i]))
        return Joint(self.em, tuple(ax), tuple(ay), tuple(cells), self.charge, self.mixes, self.n0)

    def step(self, mix=False, routes=None, temporal=None):
        old = self.em
        new = old.step()
        size = len(self.ax)
        t = (0,) * size if temporal is None else _plane(temporal, size, 0, 3)
        ax, ay = [], []
        for i, (e, n, w, s) in enumerate(old.neighbours):
            dx = new.px[i] - old.px[i] if old.pos[i] and old.pos[e] else new.bz[i] - new.bz[s] - new.ex[i]
            dy = new.py[i] - old.py[i] if old.pos[i] and old.pos[n] else new.bz[w] - new.bz[i] - new.ey[i]
            if dx != -old.ex[i] or dy != -old.ey[i] or dx % 4 or dy % 4:
                raise ValueError("inexact electric transport")
            ax.append((self.ax[i] + dx // 4 + t[e] - t[i]) % 4)
            ay.append((self.ay[i] + dy // 4 + t[n] - t[i]) % 4)
        cells = hop(old.width, old.height, self.cells, self.charge, ax, ay, mix, {} if routes is None else routes, t)
        return Joint(new, tuple(ax), tuple(ay), cells, self.charge, self.mixes + int(mix), self.n0)
