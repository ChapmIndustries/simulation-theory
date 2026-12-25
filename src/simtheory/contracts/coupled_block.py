"""CONTRACT_CoupledBlock v0.1. One LatticeEM v0.2 tick, then one local gauge walk."""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass, replace
from struct import pack

from .lattice_em import DEN, RULESET_PLASMA, EMState
from .quantum_walk_gauge import EMPTY, Coin, GaugeWalk, Grid, Layer, Links, Site


def _check_state(em: EMState, walk: GaugeWalk) -> None:
    em.validate()
    if em.ruleset != RULESET_PLASMA:
        raise ValueError("expected LatticeEM v0.2")
    links = walk.links
    if (em.width, em.height) != (links.width, links.height):
        raise ValueError("EM and walk dimensions disagree")
    if em.tick != walk.t:
        raise ValueError("EM and walk clocks disagree")
    if not -(1 << 63) <= walk.charge < 1 << 63 or walk.n0 >= 1 << 64:
        raise OverflowError("walk header outside joint codec")
    # Exclude the asymmetric int64 endpoint so every Z4 rotation remains encodable.
    for coin in walk.cells.values():
        if any(abs(v) >= 1 << 63 for z in coin for v in z):
            raise OverflowError("amplitude outside symmetric int64 range")
    weight = walk.weight()
    # Check bit length first so a fabricated mix count cannot request an enormous shift.
    if weight.bit_length() != walk.n0.bit_length() + walk.mixes or weight != walk.denominator:
        raise ValueError("walk norm mismatch")
    for y in range(em.height):
        for x in range(em.width):
            if links.curl(x, y) != em.bz[y][x] % 4:
                raise ValueError(f"link curl disagrees with bz at {(x, y)}")


def _advance_links(old: EMState, new: EMState, links: Links) -> Links:
    """Recover -E_t from the successor kick, or from Ampere on a zero-current edge."""

    def axis(d: int, a: Grid) -> Grid:
        field, p, kicked = (old.ex, old.px, new.px) if d == 0 else (old.ey, old.py, new.py)
        rows = []
        for y in range(old.height):
            row = []
            for x in range(old.width):
                if old.link_densities(x, y)[d]:
                    delta = kicked[y][x] - p[y][x]
                elif d == 0:
                    delta = new.bz[y][x] - new.bz[y - 1][x] - new.ex[y][x]
                else:
                    delta = new.bz[y][x - 1] - new.bz[y][x] - new.ey[y][x]
                if delta != -field[y][x]:
                    raise ValueError("inconsistent EM link update")
                if delta % DEN:
                    raise ValueError("electric link must be divisible by four")
                row.append((a[y][x] + delta // DEN) % 4)
            rows.append(tuple(row))
        return tuple(rows)

    return Links(axis(0, links.ax), axis(1, links.ay))


@dataclass(frozen=True, init=False)
class CoupledBlock:
    """A joint snapshot. Copy the mutable EM grids on ingress and public access."""

    _em: EMState
    walk: GaugeWalk

    def __init__(self, em: EMState, walk: GaugeWalk) -> None:
        _check_state(em, walk)
        object.__setattr__(self, "_em", em.copy())
        object.__setattr__(self, "walk", walk)

    @property
    def em(self) -> EMState:
        return self._em.copy()

    @classmethod
    def start(cls, em: EMState, cells: Mapping[Site, Coin], charge: int = 1,
              *, links: Links | None = None) -> CoupledBlock:
        """Inject at tick zero. Only preparation may use the optional box-scale lift."""
        em.validate()
        if links is None:
            links = Links.from_em(em)
        return cls(em, GaugeWalk.start(links, cells, charge))

    def step(self, layer: Layer, temporal: Grid | None = None) -> CoupledBlock:
        """Advance atomically. T is a Z4 source exponent, with T=0 by default."""
        old, w = self._em, self.walk
        if any(x >= old.width or y >= old.height for x, y in layer.routes):
            raise ValueError("route outside lattice")
        if temporal is not None and (
            len(temporal) != old.height or any(len(r) != old.width for r in temporal)
            or any(type(k) is not int or k not in range(4) for r in temporal for k in r)
        ):
            raise ValueError("expected a matching grid of Z4 temporal exponents")

        new = old.step()
        if new.tick != old.tick + 1 or new.ruleset != old.ruleset:
            raise ValueError("EM clock or ruleset changed unexpectedly")
        if new.pos != old.pos or new.token_totals() != old.token_totals():
            raise ValueError("EM tokens or fixed ions changed")
        if new.gauss_residuals() != old.gauss_residuals():
            raise ValueError("local Gauss residual changed")

        ready = replace(w, links=_advance_links(old, new, w.links))
        if temporal is not None:
            # One operation adds grad T to the fresh links AND rotates each source by qT.
            ready = ready.gauge(temporal)
        after = ready.step(layer)
        if (after.charge, after.n0, after.mixes, after.links) != (
            w.charge, w.n0, w.mixes + int(layer.mix), ready.links
        ):
            raise ValueError("unexpected walk metadata or links")
        return CoupledBlock(new, after)

    def state_root(self) -> bytes:
        """BLAKE2b-256 of the EM root, walk header and every site's links and amplitudes."""
        em, w = self._em, self.walk
        h = hashlib.blake2b(digest_size=32, person=b"st-coupled-v01")
        h.update(em.state_root())
        h.update(pack("<qQQQ", w.charge, w.t, w.mixes, w.n0))
        for y in range(em.height):
            for x in range(em.width):
                east, north, west, south = w.cells.get((x, y), EMPTY)
                h.update(pack("<BB8q", w.links.ax[y][x], w.links.ay[y][x], *east, *north, *west, *south))
        return h.digest()
