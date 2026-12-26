"""CoupledBlock v0.2. A gauge walk sources the same plasma links it reads."""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass, replace
from struct import pack

from .coupled_block import CoupledBlock
from .lattice_em import DEN, MASS, EMState
from .lattice_em import Grid as Plane
from .quantum_walk import norm2
from .quantum_walk_gauge import EMPTY, Coin, GaugeWalk, Grid, Layer, Links, Site


def _int64(n: int) -> None:
    if type(n) is not int:
        raise TypeError("integer charge required")
    if not -(1 << 63) <= n < 1 << 63:
        raise OverflowError("charge outside signed int64")


def _scale(units: int, mixes: int) -> int:
    """Charge per raw weight. A mixer doubles the raw denominator."""
    if not units:
        return 0
    if mixes > 63 or units % (1 << mixes):
        raise ValueError("fractional charge per weight")
    return units >> mixes


def _advance(w: GaugeWalk, em: EMState, layer: Layer, temporal: Grid | None) -> GaugeWalk:
    if type(layer) is not Layer or any(x >= em.width or y >= em.height for x, y in layer.routes):
        raise ValueError("invalid layer or route outside lattice")
    if temporal is not None and (
        len(temporal) != em.height
        or any(len(row) != em.width for row in temporal)
        or any(type(v) is not int or v not in range(4) for row in temporal for v in row)
    ):
        raise ValueError("expected a matching grid of Z4 temporal exponents")

    def axis(a: Grid, field: Plane) -> Grid:
        if any(e % DEN for row in field for e in row):
            raise ValueError("electric link must be divisible by four")
        return tuple(
            tuple((k - e // DEN) % 4 for k, e in zip(row, values, strict=True))
            for row, values in zip(a, field, strict=True)
        )

    links = Links(axis(w.links.ax, em.ex), axis(w.links.ay, em.ey))
    ready = replace(w, links=links)
    if temporal is not None:
        ready = ready.gauge(temporal)
    after = ready.step(layer)
    if (after.charge, after.n0, after.mixes, after.links, after.t) != (
        w.charge,
        w.n0,
        w.mixes + int(layer.mix),
        ready.links,
        w.t + 1,
    ):
        raise ValueError("unexpected walk metadata or links")
    return after


def _current(w: GaugeWalk, scale: int) -> tuple[Plane, Plane]:
    """Gather *arrived* channels. The E at the head and W at the tail crossed the same edge."""
    width, height = w.links.width, w.links.height
    jx = [[0] * width for _ in range(height)]
    jy = [[0] * width for _ in range(height)]
    for y in range(height):
        for x in range(width):
            here = w.cells.get((x, y), EMPTY)
            right = w.cells.get(((x + 1) % width, y), EMPTY)
            up = w.cells.get((x, (y + 1) % height), EMPTY)
            jx[y][x] = scale * (norm2(right[0]) - norm2(here[2]))
            jy[y][x] = scale * (norm2(up[1]) - norm2(here[3]))
    return jx, jy


def shadow(em: EMState) -> int:
    """Single-slice field and plasma shadow in 2*MASS units, including staggering."""
    u = MASS * em.energy2()
    for y in range(em.height):
        for x in range(em.width):
            u -= MASS * em.bz[y][x] * em.curl_e(x, y)
            nx, ny = em.link_densities(x, y)
            px, py = em.px[y][x], em.py[y][x]
            u += nx * px * (px - em.ex[y][x]) + ny * py * (py - em.ey[y][x])
    return u


def _source(old: EMState, jx: Plane, jy: Plane) -> EMState:
    """Faraday is exact on this sector. Form the complete Ampere sum before checking int64."""
    new = old.copy()
    new.tick += 1
    for y in range(old.height):
        for x in range(old.width):
            new.bz[y][x] -= old.curl_e(x, y) // DEN
    # Reuse v0.2 donor priority, cap, rounding and stock update. Conventional currents are -F.
    cx, cy = old._plasma_current(new)
    work = 0
    for y in range(old.height):
        for x in range(old.width):
            dx = -cx[y][x] - jx[y][x]
            dy = -cy[y][x] - jy[y][x]
            b = new.bz[y][x]
            new.ex[y][x] += b - new.bz[y - 1][x] + dx
            new.ey[y][x] += new.bz[y][x - 1] - b + dy
            nx, ny = old.link_densities(x, y)
            if (nx and new.px[y][x] != old.px[y][x] - old.ex[y][x]) or (
                ny and new.py[y][x] != old.py[y][x] - old.ey[y][x]
            ):
                raise ValueError("carrier impulse mismatch")
            work += (old.ex[y][x] + new.ex[y][x]) * (MASS * dx - nx * new.px[y][x])
            work += (old.ey[y][x] + new.ey[y][x]) * (MASS * dy - ny * new.py[y][x])
    new.validate()
    if new.pos != old.pos or new.token_totals() != old.token_totals():
        raise ValueError("fixed ions or token totals changed")
    if shadow(new) - shadow(old) != work:
        raise ValueError("field and plasma work mismatch")
    return new


@dataclass(frozen=True, init=False)
class BackreactingBlock:
    """An atomic snapshot. units is K at injection, distinct from the walk's phase charge."""

    _core: CoupledBlock
    units: int
    background: Grid

    def __init__(self, em: EMState, walk: GaugeWalk, units: int, background: Grid) -> None:
        _int64(units)
        if any(type(g) is not list or any(type(row) is not list for row in g) for g in em.grids()):
            raise TypeError("expected list planes with list rows")
        core = CoupledBlock(em, walk)
        scale = _scale(units, walk.mixes)
        if (
            type(background) is not tuple
            or len(background) != em.height
            or any(type(row) is not tuple or len(row) != em.width for row in background)
        ):
            raise ValueError("expected immutable background of matching shape")
        for y, row in enumerate(background):
            for x, value in enumerate(row):
                _int64(value)
                if (not units and value) or (units and (value % units or value * units > 0)):
                    raise ValueError("invalid countercharge")
                if walk.t == 0 and value != -units * walk.site_weight((x, y)):
                    raise ValueError("incorrect injection background")
        if sum(map(sum, background)) != -units * walk.n0 or scale * walk.weight() != units * walk.n0:
            raise ValueError("walk charge mismatch")
        object.__setattr__(self, "_core", core)
        object.__setattr__(self, "units", units)
        object.__setattr__(self, "background", background)
        if any(any(row) for row in self.gauss_residuals()):
            raise ValueError("nonzero joint Gauss residual")

    @classmethod
    def start(
        cls, em: EMState, cells: Mapping[Site, Coin], charge: int = 1, *, units: int, links: Links | None = None
    ) -> BackreactingBlock:
        _int64(units)
        em.validate()
        walk = GaugeWalk.start(Links.from_em(em) if links is None else links, cells, charge)
        background = tuple(tuple(-units * walk.site_weight((x, y)) for x in range(em.width)) for y in range(em.height))
        return cls(em, walk, units, background)

    @property
    def em(self) -> EMState:
        return self._core.em

    @property
    def walk(self) -> GaugeWalk:
        return self._core.walk

    @property
    def scale(self) -> int:
        return _scale(self.units, self.walk.mixes)

    def gauss_residuals(self) -> Plane:
        """Subtract both densities from the plasma-only residual, without changing EMState."""
        residual = self.em.gauss_residuals()
        scale = self.scale
        for y, row in enumerate(self.background):
            for x, value in enumerate(row):
                residual[y][x] -= value + scale * self.walk.site_weight((x, y))
        return residual

    def step(self, layer: Layer, temporal: Grid | None = None) -> BackreactingBlock:
        old, w = self.em, self.walk
        if old.tick == (1 << 64) - 1:
            raise OverflowError("joint clock overflow")
        after = _advance(w, old, layer, temporal)
        before_scale, scale = self.scale, _scale(self.units, after.mixes)
        jx, jy = _current(after, scale)
        for y in range(old.height):
            for x in range(old.width):
                div = jx[y][x] - jx[y][x - 1] + jy[y][x] - jy[y - 1][x]
                change = scale * after.site_weight((x, y)) - before_scale * w.site_weight((x, y))
                if change + div:
                    raise ValueError(f"walk continuity at {(x, y)}")
        return BackreactingBlock(_source(old, jx, jy), after, self.units, self.background)

    def state_root(self) -> bytes:
        h = hashlib.blake2b(digest_size=32, person=b"st-coupled-v02")
        h.update(self._core.state_root())
        h.update(pack("<q", self.units))
        for row in self.background:
            for value in row:
                h.update(pack("<q", value))
        return h.digest()
