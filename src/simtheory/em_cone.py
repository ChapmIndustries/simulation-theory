"""Local replay of LatticeEM v0.1 and v0.2 on the periodic owner lattice.

EMCone(state).render(region, tick) returns tuple values in EMState.grids()
order, keyed by wrapped (x, y). Tick is absolute. The checkpoint must remain
fixed for the life of the renderer. Use Checkpoint for a lazy source.

As with any projection, equality assumes a valid checkpoint and accepted
full trajectory. Local reads cannot certify a remote overflow, validate
the whole codec, check global totals or construct the whole-box root.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import NamedTuple

from simtheory.contracts.lattice_em import (
    DEN,
    MASS,
    RULESET_LATTICE_EM_V0,
    RULESET_PLASMA,
    THRESHOLD,
    EMState,
    round_half_even_div,
)

Cell = tuple[int, int]
Values = tuple[int, ...]
Layer = dict[Cell, Values]


@dataclass(frozen=True)
class Checkpoint:
    """Stable random access to one snapshot. read(x, y) returns one owner tuple."""

    width: int
    height: int
    tick: int
    ruleset: int
    read: Callable[[int, int], Values]

    @classmethod
    def from_state(cls, s: EMState) -> Checkpoint:
        grids = s.grids()  # references only, no grid scan or copy

        def read(x: int, y: int) -> Values:
            return tuple(g[y][x] for g in grids)

        return cls(s.width, s.height, s.tick, s.ruleset, read)


@dataclass(frozen=True)
class Stats:
    """Work in the last render. Counts exclude cache hits, include wrapped owners once."""

    checkpoint_cells: int = 0
    cells_computed: int = 0
    donor_cells: int = 0
    bz_cells: int = 0
    layer_sizes: tuple[int, ...] = ()  # checkpoint through answer, in time order


class _Donor(NamedTuple):
    pos: Values       # outward positive and negative grants, both in DIRS order
    neg: Values
    momentum: Values  # kicked momentum on this owner's two links, empty for drift


_NONE = (0, 0, 0, 0)


def _drift(stock: int, scores: Values) -> Values:
    best = max(scores)
    if not stock or best < THRESHOLD:
        return _NONE
    sent = [0] * 4
    sent[scores.index(best)] = 1  # first maximum wins
    return tuple(sent)


def _donor(c: Values, right: Values, up: Values, left: Values, down: Values) -> _Donor:
    """Decide once from old stock and four old incident links. No arrival can be re-spent."""
    ex, ey, _, ions, stock = c[:5]
    field = ex, ey, -left[0], -down[1]
    if len(c) == 5:
        return _Donor(_drift(ions, field), _drift(stock, tuple(-e for e in field)), ())

    # Orient both p and E away from the donor. Nearest-even is odd, so
    # reversing here gives exactly the negative of the link's request.
    momentum = c[5], c[6], -left[5], -down[6]
    kicked = []
    grants = []
    for other, p, e in zip((right, up, left, down), momentum, field, strict=True):
        density = min(ions, other[3])
        if not density and p:
            raise ValueError("momentum on an inactive link")
        new_p = p - e if density else 0
        kicked.append(new_p)
        request = round_half_even_div(density * new_p, MASS)
        sent = min(stock, max(0, request))
        grants.append(sent)
        stock -= sent
    return _Donor(_NONE, tuple(grants), (kicked[0], kicked[1]))


def _checked(v: Values, plasma: bool) -> Values:
    if not isinstance(v, tuple) or len(v) != (7 if plasma else 5):
        raise ValueError("incorrect EM owner layout")
    for n in v:
        if type(n) is not int:
            raise TypeError("expected Python integers")
        if not -(1 << 63) <= n < 1 << 63:
            raise OverflowError("grid value outside signed int64")
    if v[3] < 0 or v[4] < 0:
        raise ValueError("negative token count")
    if plasma:
        if v[3] > MASS:
            raise ValueError("ion density exceeds MASS")
        if not v[3] and (v[5] or v[6]):
            raise ValueError("momentum on an inactive link")
    return v


class EMCone:
    """Cache complete owner values by tick. Overlapping queries share completed cells.

    Storage grows with the union of requested cones. Call clear() to release
    the cache. Intermediate donor and plaquette results last for one layer.
    """

    def __init__(self, source: EMState | Checkpoint):
        cp = Checkpoint.from_state(source) if isinstance(source, EMState) else source
        if (type(cp.ruleset) is not int or cp.ruleset not in (RULESET_LATTICE_EM_V0, RULESET_PLASMA)
                or any(type(n) is not int or not 3 <= n < 1 << 64 for n in (cp.width, cp.height))
                or type(cp.tick) is not int or not 0 <= cp.tick < 1 << 64):
            raise ValueError("invalid EM checkpoint header")
        self._cp = cp
        self._plasma = cp.ruleset == RULESET_PLASMA
        self._layers: dict[int, Layer] = {}
        self.stats = Stats()

    def clear(self) -> None:
        self._layers.clear()
        self.stats = Stats()

    def _neighbors(self, c: Cell) -> tuple[Cell, Cell, Cell, Cell]:
        x, y = c
        w, h = self._cp.width, self._cp.height
        return ((x + 1) % w, y), (x, (y + 1) % h), ((x - 1) % w, y), (x, (y - 1) % h)

    def _grow(self, cells: set[Cell]) -> set[Cell]:
        if len(cells) == self._cp.width * self._cp.height:
            return cells.copy()
        result = cells.copy()
        for c in cells:
            result.update(self._neighbors(c))
        return result

    def _query(self, region: Iterable[Cell], tick: int) -> set[Cell]:
        if type(tick) is not int or not self._cp.tick <= tick < 1 << 64:
            raise ValueError("invalid target tick")
        query = set()
        for x, y in region:
            if type(x) is not int or type(y) is not int:
                raise TypeError("expected integer coordinates")
            query.add((x % self._cp.width, y % self._cp.height))
        return query

    def _plan(self, query: set[Cell], tick: int, reuse: bool) -> list[set[Cell]]:
        need = query
        layers = []
        for t in range(tick, self._cp.tick - 1, -1):
            if reuse and t in self._layers:
                need = need.difference(self._layers[t])
            layers.append(need)
            if t > self._cp.tick:
                need = self._grow(self._grow(need))
        layers.reverse()
        return layers

    def cone(self, region: Iterable[Cell], tick: int) -> list[set[Cell]]:
        """Cold geometric layers, inclusive of checkpoint and query, in time order."""
        return self._plan(self._query(region, tick), tick, reuse=False)

    def _step(self, old: Layer, targets: set[Cell]) -> tuple[Layer, int, int]:
        # Stage one. Each intermediate owner reads its own cross in old.
        donors = {}
        for c in self._grow(targets):
            r, u, l, d = self._neighbors(c)
            donors[c] = _donor(old[c], old[r], old[u], old[l], old[d])

        plaquettes = targets.copy()
        for c in targets:
            _, _, l, d = self._neighbors(c)
            plaquettes.update((l, d))
        bz = {}
        for c in plaquettes:
            r, u, _, _ = self._neighbors(c)
            ex, ey, b = old[c][:3]
            curl = old[r][1] - ey - old[u][0] + ex
            bz[c] = b - round_half_even_div(curl, DEN)

        # Stage two. Gather neighbouring grants. Direction i is opposite i XOR 2.
        out = {}
        for c in targets:
            neighbors = self._neighbors(c)
            _, _, l, d = neighbors
            ex, ey, _, pos, neg = old[c][:5]
            send = donors[c]
            incoming_p = tuple(donors[n].pos[i ^ 2] for i, n in enumerate(neighbors))
            incoming_n = tuple(donors[n].neg[i ^ 2] for i, n in enumerate(neighbors))
            jx = send.pos[0] - incoming_p[0] - send.neg[0] + incoming_n[0]
            jy = send.pos[1] - incoming_p[1] - send.neg[1] + incoming_n[1]
            v = (
                ex + bz[c] - bz[d] - jx,
                ey + bz[l] - bz[c] - jy,
                bz[c],
                pos - sum(send.pos) + sum(incoming_p),
                neg - sum(send.neg) + sum(incoming_n),
                *send.momentum,
            )
            out[c] = _checked(v, self._plasma)
        return out, len(donors), len(bz)

    def render(self, region: Iterable[Cell], tick: int) -> Layer:
        """Read only the missing footprint and compute only missing cone cells."""
        query = self._query(region, tick)
        if not query:
            self.stats = Stats()
            return {}
        plan = self._plan(query, tick, reuse=True)
        start = self._cp.tick
        sizes = []
        donor_cells = bz_cells = 0
        try:
            for t, targets in enumerate(plan, start):
                if not targets:
                    sizes.append(0)
                    continue
                if t == start:
                    fresh = {c: _checked(self._cp.read(*c), self._plasma) for c in targets}
                else:
                    fresh, donors, plaquettes = self._step(self._layers[t - 1], targets)
                    donor_cells += donors
                    bz_cells += plaquettes
                sizes.append(len(fresh))
                if t in self._layers:
                    self._layers[t].update(fresh)
                else:
                    self._layers[t] = fresh
        except Exception:
            self.clear()  # never reuse a partially failed replay
            raise
        self.stats = Stats(sizes[0], sum(sizes[1:]), donor_cells, bz_cells, tuple(sizes))
        return {c: self._layers[tick][c] for c in query}
