"""CoupledBlock v0.4. Local contact recoil and ballistic grains with finite internal energy."""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass
from struct import pack

from .backreaction import shadow
from .closed_system import Edges, Totals, _density, _direction, _fields, _local_u, _travel
from .coupled_block import CoupledBlock
from .lattice_em import DEN, MASS, EMState
from .lattice_em import Grid as Plane
from .quantum_walk import norm2
from .quantum_walk_gauge import EMPTY, Coin, GaugeWalk, Grid, Layer, Links, Site

G = 1 << 64
D = 4 * G // MASS
STREAM = Layer()


@dataclass(frozen=True, slots=True)
class Body:
    """A neutral token. Coordinates are cell + remainder/(2 mass). Momentum is doubled."""

    x: int
    y: int
    mass: int
    fuel: int
    px: int = 0
    py: int = 0
    rx: int = 0
    ry: int = 0

    def words(self) -> tuple[int, ...]:
        return self.x, self.y, self.mass, self.fuel, self.px, self.py, self.rx, self.ry

    def __post_init__(self) -> None:
        if any(type(v) is not int for v in self.words()):
            raise TypeError("integer body required")
        m = self.mass
        if not 1 <= m <= G or m & (m - 1):
            raise ValueError("mass must be a power of two through G")
        if self.fuel < 0:
            raise ValueError("insufficient internal energy")
        if min(self.x, self.y) < 0 or not (-m <= self.rx < m and -m <= self.ry < m):
            raise ValueError("invalid position or remainder")
        if max(abs(self.px), abs(self.py)) > 2 * m:
            raise ValueError("body speed exceeds one cell per axis")

    def kinetic(self) -> int:
        return (G // self.mass) * (self.px**2 + self.py**2)

    def advance(self, w: int, h: int, qx: int, qy: int, credit: int) -> Body:
        """Local impulse work, then free drift. Never refund a hop or reset momentum."""
        if any(type(v) is not int for v in (w, h, qx, qy, credit)):
            raise TypeError("integer impulse, credit and dimensions required")
        if not (0 <= self.x < w and 0 <= self.y < h):
            raise ValueError("body outside drift domain")
        m = self.mass
        px, py = self.px + qx, self.py + qy
        work = (G // m) * (qx * (self.px + px) + qy * (self.py + py))
        hx, rx = divmod(self.rx + px + m, 2 * m)
        hy, ry = divmod(self.ry + py + m, 2 * m)
        out = Body((self.x + hx) % w, (self.y + hy) % h, m, self.fuel + credit - work, px, py, rx - m, ry - m)
        if out.kinetic() + out.fuel != self.kinetic() + self.fuel + credit:
            raise ValueError("body work mismatch")
        return out


def _exchange(old: EMState, new: EMState, rho: Plane, carriers: Edges, total: Edges, x: int, y: int) -> Totals:
    """Energy credit and doubled grain impulse, from two positive edges and one face."""
    r, u = (x + 1) % old.width, (y + 1) % old.height
    ex, ey = old.ex[y][x], old.ey[y][x]
    dx, dy = ex + new.ex[y][x], ey + new.ey[y][x]
    nx, ny = old.link_densities(x, y)
    px, py = new.px[y][x], new.py[y][x]
    if (nx and px != old.px[y][x] - ex) or (ny and py != old.py[y][x] - ey):
        raise ValueError("carrier kick mismatch")
    jx, jy = total
    # J already includes conventional carrier current −F. Verify the carrier transport separately.
    cx, cy = carriers
    if new.neg[y][x] - old.neg[y][x] != cx[y][x] - cx[y][x - 1] + cy[y][x] - cy[y - 1][x]:
        raise ValueError("carrier continuity")
    work = dx * (MASS * jx[y][x] + nx * px) + dy * (MASS * jy[y][x] + ny * py)
    b = new.bz[y][x]
    outward = b * (old.ey[y][r] + new.ey[y][r] - old.ex[u][x] - new.ex[u][x])
    inward = new.bz[y][x - 1] * dy - new.bz[y - 1][x] * dx
    if _local_u(new, x, y) - _local_u(old, x, y) + work + MASS * (outward - inward):
        raise ValueError("site shadow work mismatch")
    qx = ex * (rho[y][x] + rho[y][r] + 2 * nx) + DEN * b * (jy[y][x] + jy[y][r])
    qy = ey * (rho[y][x] + rho[u][x] + 2 * ny) - DEN * b * (jx[y][x] + jx[u][x])
    return D * work, qx, qy


def _move_grains(
    grains: tuple[Body, ...], old: EMState, new: EMState, rho: Plane, carriers: Edges, total: Edges
) -> tuple[Body, ...]:
    # Scatter IDs into local bins. Each site reads only its own bin, in immutable ID order.
    bins: dict[Site, list[int]] = {}
    for i, g in enumerate(grains):
        bins.setdefault((g.x, g.y), []).append(i)
    result = list(grains)
    w, h = old.width, old.height
    for y in range(h):
        for x in range(w):
            credit, qx, qy = _exchange(old, new, rho, carriers, total, x, y)
            ids = bins.get((x, y), [])
            if not ids and (credit or qx or qy):
                raise ValueError("exchange without a local grain")
            for i in ids:
                g = grains[i]
                if credit or qx or qy or g.px or g.py:
                    result[i] = g.advance(w, h, qx, qy, credit)
                credit = qx = qy = 0
    return tuple(result)


@dataclass(frozen=True, init=False)
class RecoilBlock:
    """Atomic two-sign state. Only the mobile tag supplies a nonidentity coin."""

    _positive: CoupledBlock
    _negative: CoupledBlock
    units: int
    select: int
    tag: Body
    grains: tuple[Body, ...]
    origin: Totals

    def __init__(
        self,
        em: EMState,
        plus: GaugeWalk,
        minus: GaugeWalk,
        units: int,
        select: int,
        tag: Body,
        grains: tuple[Body, ...],
        origin: Totals | None = None,
    ) -> None:
        if type(units) is not int or not 0 < units < 1 << 63:
            raise ValueError("positive int64 units required")
        if type(select) is not int or select not in (-1, 0, 1):
            raise ValueError("invalid species selector")
        if type(em) is not EMState or any(
            type(g) is not list or any(type(row) is not list for row in g) for g in em.grids()
        ):
            raise TypeError("expected EMState with list planes")
        if any(type(w) is not GaugeWalk or type(w.links) is not Links for w in (plus, minus)):
            raise TypeError("expected two gauge walks")
        if (plus.charge, minus.charge) != (1, -1) or plus.links != minus.links or plus.n0 != minus.n0:
            raise ValueError("opposite signs, common links and equal norms required")
        if plus.mixes or minus.mixes:
            raise ValueError("unmixed sector only")
        object.__setattr__(self, "_positive", CoupledBlock(em, plus))
        object.__setattr__(self, "_negative", CoupledBlock(em, minus))
        if type(tag) is not Body or type(grains) is not tuple or any(type(g) is not Body for g in grains):
            raise TypeError("expected a tag and immutable grain tuple")
        if len(grains) != em.width * em.height or any(g.mass != G for g in grains):
            raise ValueError("invalid grain inventory")
        if any(g.x >= em.width or g.y >= em.height for g in (tag, *grains)):
            raise ValueError("body outside lattice")
        if not em.tick:
            if any(plus.site_weight(p) != minus.site_weight(p) for p in plus.cells):
                raise ValueError("unbalanced injection")
            if any(g.px or g.py or g.rx or g.ry for g in (tag, *grains)):
                raise ValueError("genesis bodies must be centered at rest")
            if any(g.y * em.width + g.x != i for i, g in enumerate(grains)):
                raise ValueError("wrong genesis grain order")
        elif origin is None:
            raise ValueError("missing origin")
        object.__setattr__(self, "units", units)
        object.__setattr__(self, "select", select)
        object.__setattr__(self, "tag", tag)
        object.__setattr__(self, "grains", grains)
        if any(any(row) for row in self.gauss_residuals()):
            raise ValueError("joint Gauss residual")
        actual = self.totals()
        if origin is None:
            origin = actual
        if type(origin) is not tuple or len(origin) != 3 or any(type(v) is not int for v in origin):
            raise TypeError("integer origin triple required")
        if actual != origin:
            raise ValueError("energy or momentum mismatch")
        object.__setattr__(self, "origin", origin)

    @classmethod
    def start(
        cls,
        em: EMState,
        plus_cells: Mapping[Site, Coin],
        minus_cells: Mapping[Site, Coin],
        *,
        units: int,
        site: Site,
        mass: int,
        select: int = 1,
        tag_fuel: int = 1 << 104,
        grain_fuel: int = 1 << 128,
        links: Links | None = None,
    ) -> RecoilBlock:
        em.validate()
        if type(site) is not tuple or len(site) != 2:
            raise TypeError("expected tag site pair")
        tag = Body(*site, mass, tag_fuel)
        grains = tuple(Body(x, y, G, grain_fuel) for y in range(em.height) for x in range(em.width))
        if links is None:
            links = Links.from_em(em)
        return cls(
            em,
            GaugeWalk.start(links, plus_cells, 1),
            GaugeWalk.start(links, minus_cells, -1),
            units,
            select,
            tag,
            grains,
        )

    @property
    def em(self) -> EMState:
        return self._positive.em

    @property
    def plus(self) -> GaugeWalk:
        return self._positive.walk

    @property
    def minus(self) -> GaugeWalk:
        return self._negative.walk

    def gauss_residuals(self) -> Plane:
        em = self.em
        rho = _density(em, self.plus, self.minus, self.units)
        return [[em.divergence(x, y) - q for x, q in enumerate(row)] for y, row in enumerate(rho)]

    def mechanical(self) -> Totals:
        energy = px = py = 0
        for body in (self.tag, *self.grains):
            energy += body.kinetic() + body.fuel
            px += body.px
            py += body.py
        return energy, px, py

    def totals(self) -> Totals:
        em = self.em
        energy, px, py = self.mechanical()
        for y in range(em.height):
            for x in range(em.width):
                nx, ny = em.link_densities(x, y)
                b = DEN * em.bz[y][x]
                px += b * (em.ey[y][x] + em.ey[y][(x + 1) % em.width]) + 2 * nx * em.px[y][x]
                py += -b * (em.ex[y][x] + em.ex[(y + 1) % em.height][x]) + 2 * ny * em.py[y][x]
        for w in (self.plus, self.minus):
            for coin in w.cells.values():
                dx, dy = _direction(coin, self.units)
                px += dx
                py += dy
        return D * shadow(em) + energy, px, py

    def step(self, temporal: Grid | None = None) -> RecoilBlock:
        old = self.em
        if old.tick == (1 << 64) - 1:
            raise OverflowError("joint clock overflow")
        if temporal is not None and (type(temporal) is not tuple or any(type(row) is not tuple for row in temporal)):
            raise TypeError("immutable temporal grid required")
        site = self.tag.x, self.tag.y
        turn = Layer(routes={site: (2, 1, 0, 3)})
        lp = turn if self.select == 1 else STREAM
        lm = turn if self.select == -1 else STREAM
        q = 0
        if self.select:
            incident = self.plus if self.select == 1 else self.minus
            c = incident.cells.get(site, EMPTY)
            q = 4 * self.units * (norm2(c[0]) - norm2(c[2]))
        tag = self.tag.advance(old.width, old.height, q, 0, 0)
        select = -self.select if q else self.select
        p, jp, ax, ay = _travel(self.plus, self.units, old, lp, temporal)
        m, jm, bx, by = _travel(self.minus, self.units, old, lm, temporal)
        if (ax + bx + q, ay + by) != (0, 0):
            raise ValueError("contact impulse mismatch")
        new, carriers, total = _fields(old, jp, jm)
        rho = _density(old, self.plus, self.minus, self.units)
        grains = _move_grains(self.grains, old, new, rho, carriers, total)
        return RecoilBlock(new, p, m, self.units, select, tag, grains, self.origin)

    def state_root(self) -> bytes:
        h = hashlib.blake2b(digest_size=32, person=b"st-coupled-v04")
        h.update(self._positive.state_root())
        h.update(self._negative.state_root())
        h.update(pack("<qb", self.units, self.select))
        for row in (self.origin, self.tag.words(), *(g.words() for g in self.grains)):
            for v in row:
                n = (abs(v).bit_length() + 7) // 8
                h.update(pack("<BQ", int(v < 0), n))
                h.update(abs(v).to_bytes(n, "little"))
        return h.digest()
