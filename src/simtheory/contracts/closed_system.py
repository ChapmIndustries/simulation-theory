"""CoupledBlock v0.3. Two mobile signs, local shadow work and explicit support recoil."""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import astuple, dataclass
from struct import pack

from .backreaction import _advance, _current, _scale, shadow
from .coupled_block import CoupledBlock
from .lattice_em import DEN, MASS, EMState
from .lattice_em import Grid as Plane
from .quantum_walk import norm2
from .quantum_walk_gauge import Coin, GaugeWalk, Grid, Layer, Links, Site

Totals = tuple[int, int, int]
Edges = tuple[Plane, Plane]


@dataclass(frozen=True)
class Accounts:
    """Signed cumulative exchanges. Energy in 2M units, impulse in doubled units."""

    w_plus: int = 0
    w_minus: int = 0
    plasma: int = 0
    support_x: int = 0
    support_y: int = 0

    def __post_init__(self) -> None:
        if any(type(v) is not int for v in astuple(self)):
            raise TypeError("integer accounts required")


_EMPTY = Accounts()


def _direction(coin: Coin, k: int) -> tuple[int, int]:
    east, north, west, south = map(norm2, coin)
    return 2 * k * (east - west), 2 * k * (north - south)


def _travel(
    w: GaugeWalk, units: int, old: EMState, layer: Layer, temporal: Grid | None
) -> tuple[GaugeWalk, Edges, int, int]:
    after = _advance(w, old, layer, temporal)
    k, kp = _scale(units, w.mixes), _scale(units, after.mixes)
    jx, jy = _current(after, after.charge * kp)
    ix = iy = 0
    # A common phase per source commutes with each coin and drops out of the weights.
    for site, coin in w.cells.items():
        ax, ay = _direction(coin, k)
        bx, by = _direction(layer.coin(site, coin), kp)
        ix += bx - ax
        iy += by - ay
    for y in range(old.height):
        for x in range(old.width):
            delta = kp * after.site_weight((x, y)) - k * w.site_weight((x, y))
            div = jx[y][x] - jx[y][x - 1] + jy[y][x] - jy[y - 1][x]
            if after.charge * delta + div:
                raise ValueError(f"walk continuity at {(x, y)}")
    return after, (jx, jy), ix, iy


def _density(em: EMState, plus: GaugeWalk, minus: GaugeWalk, units: int) -> Plane:
    kp, km = _scale(units, plus.mixes), _scale(units, minus.mixes)
    return [
        [
            em.pos[y][x] - em.neg[y][x] + kp * plus.site_weight((x, y)) - km * minus.site_weight((x, y))
            for x in range(em.width)
        ]
        for y in range(em.height)
    ]


def _fields(old: EMState, jp: Edges, jm: Edges) -> tuple[EMState, Edges, Edges]:
    """Both walks have checked exact divisibility. Keep even the unsourced sum wide."""
    new = old.copy()
    new.tick += 1
    for y in range(old.height):
        for x in range(old.width):
            new.bz[y][x] -= old.curl_e(x, y) // DEN
    cx, cy = old._plasma_current(new)  # conventional electron current, minus actual grants
    jx = [[0] * old.width for _ in range(old.height)]
    jy = [[0] * old.width for _ in range(old.height)]
    for y in range(old.height):
        for x in range(old.width):
            jx[y][x] = jp[0][y][x] + jm[0][y][x] + cx[y][x]
            jy[y][x] = jp[1][y][x] + jm[1][y][x] + cy[y][x]
            b = new.bz[y][x]
            new.ex[y][x] += b - new.bz[y - 1][x] - jx[y][x]
            new.ey[y][x] += new.bz[y][x - 1] - b - jy[y][x]
    new.validate()
    if new.pos != old.pos or new.token_totals() != old.token_totals():
        raise ValueError("changed ions or species totals")
    return new, (cx, cy), (jx, jy)


def _local_u(s: EMState, x: int, y: int) -> int:
    ex, ey, b = s.ex[y][x], s.ey[y][x], s.bz[y][x]
    nx, ny = s.link_densities(x, y)
    px, py = s.px[y][x], s.py[y][x]
    field = ex * ex + ey * ey + b * (DEN * b - s.curl_e(x, y))
    return MASS * field + nx * px * (px - ex) + ny * py * (py - ey)


def _book(
    old: EMState,
    new: EMState,
    rho: Plane,
    jp: Edges,
    jm: Edges,
    carriers: Edges,
    total: Edges,
    a: Accounts,
    coin_x: int,
    coin_y: int,
) -> Accounts:
    """Book from incident currents and forces. Never set an account from missing energy or momentum."""
    cx, cy = carriers
    jx, jy = total
    wp, wm, residual = a.w_plus, a.w_minus, a.plasma
    sx, sy = a.support_x - coin_x, a.support_y - coin_y
    for y in range(old.height):
        u = (y + 1) % old.height
        for x in range(old.width):
            r = (x + 1) % old.width
            ex, ey = old.ex[y][x], old.ey[y][x]
            dx, dy = ex + new.ex[y][x], ey + new.ey[y][x]
            nx, ny = old.link_densities(x, y)
            px, py = new.px[y][x], new.py[y][x]
            if (nx and px != old.px[y][x] - ex) or (ny and py != old.py[y][x] - ey):
                raise ValueError("plasma kick mismatch")
            p = MASS * (dx * jp[0][y][x] + dy * jp[1][y][x])
            m = MASS * (dx * jm[0][y][x] + dy * jm[1][y][x])
            loss = dx * (nx * px + MASS * cx[y][x]) + dy * (ny * py + MASS * cy[y][x])
            wp += p
            wm += m
            residual += loss

            b = new.bz[y][x]
            out = b * (old.ey[y][r] + new.ey[y][r] - old.ex[u][x] - new.ex[u][x])
            incoming = new.bz[y][x - 1] * dy - new.bz[y - 1][x] * dx
            balance = _local_u(new, x, y) - _local_u(old, x, y) + p + m + loss + MASS * (out - incoming)
            if balance:
                raise ValueError(f"local energy imbalance at {(x, y)}")

            # Matter's Lorentz impulse, less the carrier kick. Coin impulses were removed above.
            sx += ex * (rho[y][x] + rho[y][r]) + DEN * b * (jy[y][x] + jy[y][r]) + 2 * nx * ex
            sy += ey * (rho[y][x] + rho[u][x]) - DEN * b * (jx[y][x] + jx[u][x]) + 2 * ny * ey
    return Accounts(wp, wm, residual, sx, sy)


@dataclass(frozen=True, init=False)
class ClosedBlock:
    """One atomic paired state. A non-genesis import needs its original totals and accounts."""

    _positive: CoupledBlock
    _negative: CoupledBlock
    units: int
    accounts: Accounts
    origin: Totals

    def __init__(
        self,
        em: EMState,
        plus: GaugeWalk,
        minus: GaugeWalk,
        units: int,
        accounts: Accounts = _EMPTY,
        origin: Totals | None = None,
    ) -> None:
        if type(units) is not int or not 0 < units < 1 << 63:
            raise ValueError("expected positive int64 units")
        if type(accounts) is not Accounts:
            raise TypeError("expected Accounts")
        if type(em) is not EMState or any(
            type(g) is not list or any(type(row) is not list for row in g) for g in em.grids()
        ):
            raise TypeError("expected EMState with plain list grids")
        if any(type(w) is not GaugeWalk or type(w.links) is not Links for w in (plus, minus)):
            raise TypeError("expected two gauge walks")
        if (plus.charge, minus.charge) != (1, -1) or plus.links != minus.links or plus.n0 != minus.n0:
            raise ValueError("expected opposite signs, common links and equal initial norms")
        object.__setattr__(self, "_positive", CoupledBlock(em, plus))
        object.__setattr__(self, "_negative", CoupledBlock(em, minus))
        object.__setattr__(self, "units", units)
        object.__setattr__(self, "accounts", accounts)
        if em.tick == 0:
            if accounts != _EMPTY or any(plus.site_weight(p) != minus.site_weight(p) for p in plus.cells):
                raise ValueError("unbalanced injection or nonzero initial accounts")
        elif origin is None:
            raise ValueError("missing origin")
        if any(any(row) for row in self.gauss_residuals()):
            raise ValueError("joint Gauss residual")
        actual = self.totals()
        if origin is None:
            origin = actual
        if type(origin) is not tuple or len(origin) != 3 or any(type(v) is not int for v in origin):
            raise TypeError("three integer origin totals required")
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
        links: Links | None = None,
    ) -> ClosedBlock:
        em.validate()
        if links is None:
            links = Links.from_em(em)
        return cls(em, GaugeWalk.start(links, plus_cells, 1), GaugeWalk.start(links, minus_cells, -1), units)

    @property
    def plus(self) -> GaugeWalk:
        return self._positive.walk

    @property
    def minus(self) -> GaugeWalk:
        return self._negative.walk

    @property
    def em(self) -> EMState:
        return self._positive.em

    def gauss_residuals(self) -> Plane:
        em = self.em
        rho = _density(em, self.plus, self.minus, self.units)
        return [[em.divergence(x, y) - v for x, v in enumerate(row)] for y, row in enumerate(rho)]

    def totals(self) -> Totals:
        em, a = self.em, self.accounts
        px, py = a.support_x, a.support_y
        for y in range(em.height):
            for x in range(em.width):
                nx, ny = em.link_densities(x, y)
                b = em.bz[y][x]
                px += DEN * b * (em.ey[y][x] + em.ey[y][(x + 1) % em.width]) + 2 * nx * em.px[y][x]
                py -= DEN * b * (em.ex[y][x] + em.ex[(y + 1) % em.height][x]) - 2 * ny * em.py[y][x]
        for w in (self.plus, self.minus):
            k = _scale(self.units, w.mixes)
            for c in w.cells.values():
                dx, dy = _direction(c, k)
                px += dx
                py += dy
        return shadow(em) + a.w_plus + a.w_minus + a.plasma, px, py

    def step(self, plus_layer: Layer, minus_layer: Layer, temporal: Grid | None = None) -> ClosedBlock:
        old = self.em
        if old.tick == (1 << 64) - 1:
            raise OverflowError("joint clock overflow")
        p, jp, ax, ay = _travel(self.plus, self.units, old, plus_layer, temporal)
        m, jm, bx, by = _travel(self.minus, self.units, old, minus_layer, temporal)
        new, carriers, total = _fields(old, jp, jm)
        rho = _density(old, self.plus, self.minus, self.units)
        booked = _book(old, new, rho, jp, jm, carriers, total, self.accounts, ax + bx, ay + by)
        return ClosedBlock(new, p, m, self.units, booked, self.origin)

    def state_root(self) -> bytes:
        h = hashlib.blake2b(digest_size=32, person=b"st-coupled-v03")
        h.update(self._positive.state_root())
        h.update(self._negative.state_root())
        h.update(pack("<q", self.units))
        for value in (*astuple(self.accounts), *self.origin):
            length = (abs(value).bit_length() + 7) // 8
            h.update(pack("<BQ", int(value < 0), length))
            h.update(abs(value).to_bytes(length, "little"))
        return h.digest()
