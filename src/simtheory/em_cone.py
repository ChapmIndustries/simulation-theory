"""Local replay of LatticeEM and LatticeEM3D, both v0.1 and v0.2.

EMCone(state).render(region, tick) returns tuple values in EMState.grids()
order, keyed by wrapped (x, y). Tick is absolute. The checkpoint must remain
fixed for the life of the renderer. Use Checkpoint for a lazy source.
EMCone3D and Checkpoint3D take (x, y, z) and use EMState3D.grids() order.

As with any projection, equality assumes a valid checkpoint and accepted
full trajectory. Local reads cannot certify a remote overflow, validate
the whole codec, check global totals or construct the whole-box root.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Generic, NamedTuple, TypeVar

from simtheory.contracts.lattice_em import (
    DEN,
    MASS,
    RULESET_LATTICE_EM_V0,
    RULESET_PLASMA,
    THRESHOLD,
    EMState,
    round_half_even_div,
)
from simtheory.contracts.lattice_em_3d import LAWS_3D, RULESET_EDGE_CURL_3D, EMState3D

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
    bz_cells: int = 0  # in 3D each such owner computes all three faces
    layer_sizes: tuple[int, ...] = ()  # checkpoint through answer, in time order


class _Donor(NamedTuple):
    pos: Values       # outward positive and negative grants in neighbour order
    neg: Values
    momentum: Values  # kicked momentum on this owner's two links, empty for drift


_NONE = (0, 0, 0, 0)


def _drift(stock: int, scores: Values) -> Values:
    best = max(scores)
    if not stock or best < THRESHOLD:
        return (0,) * len(scores)
    sent = [0] * len(scores)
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


def _check_words(v: Values) -> None:
    for n in v:
        if type(n) is not int:
            raise TypeError("expected Python integers")
        if not -(1 << 63) <= n < 1 << 63:
            raise OverflowError("grid value outside signed int64")


def _checked(v: Values, plasma: bool) -> Values:
    if not isinstance(v, tuple) or len(v) != (7 if plasma else 5):
        raise ValueError("incorrect EM owner layout")
    _check_words(v)
    if v[3] < 0 or v[4] < 0:
        raise ValueError("negative token count")
    if plasma:
        if v[3] > MASS:
            raise ValueError("ion density exceeds MASS")
        if not v[3] and (v[5] or v[6]):
            raise ValueError("momentum on an inactive link")
    return v


C = TypeVar("C", bound=tuple[int, ...])


class _LocalCone(ABC, Generic[C]):
    """Two nearest-neighbour stages per tick. Share geometry and cache only."""

    def __init__(self, start: int, volume: int):
        self._start = start
        self._volume = volume
        self._layers: dict[int, dict[C, Values]] = {}
        self.stats = Stats()

    @abstractmethod
    def _read(self, cell: C) -> Values: ...

    @abstractmethod
    def _neighbors(self, c: C) -> tuple[C, ...]: ...

    @abstractmethod
    def _query(self, region: Iterable[C], tick: int) -> set[C]: ...

    @abstractmethod
    def _step(self, old: dict[C, Values], targets: set[C]) -> tuple[dict[C, Values], int, int]: ...

    def clear(self) -> None:
        self._layers.clear()
        self.stats = Stats()

    def _grow(self, cells: set[C]) -> set[C]:
        if len(cells) == self._volume:
            return cells.copy()
        result = cells.copy()
        for c in cells:
            result.update(self._neighbors(c))
        return result

    def _plan(self, query: set[C], tick: int, reuse: bool) -> list[set[C]]:
        need = query
        layers: list[set[C]] = []
        for t in range(tick, self._start - 1, -1):
            if reuse and t in self._layers:
                need = need.difference(self._layers[t])
            layers.append(need)
            if t > self._start:
                need = self._grow(self._grow(need))
        layers.reverse()
        return layers

    def cone(self, region: Iterable[C], tick: int) -> list[set[C]]:
        """Cold geometric layers, inclusive of checkpoint and query, in time order."""
        return self._plan(self._query(region, tick), tick, reuse=False)

    def render(self, region: Iterable[C], tick: int) -> dict[C, Values]:
        """Read only the missing footprint and compute only missing cone cells."""
        query = self._query(region, tick)
        if not query:
            self.stats = Stats()
            return {}
        plan = self._plan(query, tick, reuse=True)
        start = self._start
        sizes: list[int] = []
        donor_cells = bz_cells = 0
        try:
            for t, targets in enumerate(plan, start):
                if not targets:
                    sizes.append(0)
                    continue
                if t == start:
                    fresh = {c: self._read(c) for c in targets}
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


class EMCone(_LocalCone[Cell]):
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
        super().__init__(cp.tick, cp.width * cp.height)

    def _read(self, cell: Cell) -> Values:
        return _checked(self._cp.read(*cell), self._plasma)

    def _neighbors(self, c: Cell) -> tuple[Cell, Cell, Cell, Cell]:
        x, y = c
        w, h = self._cp.width, self._cp.height
        return ((x + 1) % w, y), (x, (y + 1) % h), ((x - 1) % w, y), (x, (y - 1) % h)

    def _query(self, region: Iterable[Cell], tick: int) -> set[Cell]:
        if type(tick) is not int or not self._cp.tick <= tick < 1 << 64:
            raise ValueError("invalid target tick")
        query = set()
        for x, y in region:
            if type(x) is not int or type(y) is not int:
                raise TypeError("expected integer coordinates")
            query.add((x % self._cp.width, y % self._cp.height))
        return query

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


Cell3D = tuple[int, int, int]
Layer3D = dict[Cell3D, Values]


@dataclass(frozen=True)
class Checkpoint3D:
    """Stable random access to (Ex, Ey, Ez, Bx, By, Bz, pos, neg) per owner."""

    width: int
    height: int
    depth: int
    tick: int
    ruleset: int
    read: Callable[[int, int, int], Values]

    @classmethod
    def from_state(cls, s: EMState3D) -> Checkpoint3D:
        grids = s.grids()  # no scan, validation or whole-box copy

        def read(x: int, y: int, z: int) -> Values:
            return tuple(g[z][y][x] for g in grids)

        return cls(s.width, s.height, s.depth, s.tick, s.ruleset, read)


def _checked3(v: Values) -> Values:
    if type(v) is not tuple or len(v) != 8:
        raise ValueError("incorrect EM3D owner layout")
    _check_words(v)
    if min(v[6:]) < 0:
        raise ValueError("negative token count")
    return v


class EMCone3D(_LocalCone[Cell3D]):
    """Exact 3D projection from a fixed checkpoint, independent of the box step.

    cone() returns a sufficient envelope, the wrapped L1 ball of radius
    2 * remaining ticks at each layer. A donor one cell behind the target
    compares an edge owned two cells behind, so one layer per tick fails.
    """

    def __init__(self, source: EMState3D | Checkpoint3D):
        cp = Checkpoint3D.from_state(source) if isinstance(source, EMState3D) else source
        if (type(cp.ruleset) is not int or cp.ruleset not in LAWS_3D
                or any(type(n) is not int or not 0 <= n < 1 << 63 for n in (cp.width, cp.height, cp.depth, cp.tick))
                or min(cp.width, cp.height) < 3 or cp.depth < 1):
            raise ValueError("invalid EM3D checkpoint header")
        self._cp = cp
        super().__init__(cp.tick, cp.width * cp.height * cp.depth)

    def _read(self, cell: Cell3D) -> Values:
        return _checked3(self._cp.read(*cell))

    def _query(self, region: Iterable[Cell3D], tick: int) -> set[Cell3D]:
        cp = self._cp
        if type(tick) is not int or not cp.tick <= tick < 1 << 63:
            raise ValueError("invalid target tick")
        query: set[Cell3D] = set()
        for x, y, z in region:
            if any(type(n) is not int for n in (x, y, z)):
                raise TypeError("expected integer coordinates")
            query.add((x % cp.width, y % cp.height, z % cp.depth))
        return query

    def _neighbors(self, c: Cell3D) -> tuple[Cell3D, ...]:
        # Preserve the first four priorities of ruleset 2, even at a tie.
        x, y, z = c
        w, h, d = self._cp.width, self._cp.height, self._cp.depth
        return (
            ((x + 1) % w, y, z), (x, (y + 1) % h, z),
            ((x - 1) % w, y, z), (x, (y - 1) % h, z),
            (x, y, (z + 1) % d), (x, y, (z - 1) % d),
        )

    def _step(self, old: Layer3D, targets: set[Cell3D]) -> tuple[Layer3D, int, int]:
        # First stage. Each donor reads old incident edges. Each face owner
        # reads only its old forward neighbours. Drift always sees raw edges.
        donors: dict[Cell3D, _Donor] = {}
        for c in self._grow(targets):
            _, _, xm, ym, _, zm = self._neighbors(c)
            ex, ey, ez, _, _, _, pos, neg = old[c]
            field = ex, ey, -old[xm][0], -old[ym][1], ez, -old[zm][2]
            donors[c] = _Donor(_drift(pos, field), _drift(neg, tuple(-e for e in field)), ())

        owners = targets.copy()
        for c in targets:
            _, _, xm, ym, _, zm = self._neighbors(c)
            owners.update((xm, ym, zm))
        faces: dict[Cell3D, Values] = {}

        def circulation(a: int, b: int, d: int, e: int) -> int:
            if self._cp.ruleset == RULESET_EDGE_CURL_3D:
                return (round_half_even_div(a, DEN) - round_half_even_div(b, DEN)
                        - round_half_even_div(d, DEN) + round_half_even_div(e, DEN))
            return round_half_even_div(a - b - d + e, DEN)

        for c in owners:
            xp, yp, _, _, zp, _ = self._neighbors(c)
            ex, ey, ez, bx, by, bz = old[c][:6]
            faces[c] = (
                bx - circulation(old[yp][2], ez, old[zp][1], ey),
                by - circulation(old[zp][0], ex, old[xp][2], ez),
                bz - circulation(old[xp][1], ey, old[yp][0], ex),
            )
            _check_words(faces[c])  # stored B, even if only needed for adjacent E

        # Second stage. At depth one or two, +/-z may share an owner but
        # the directions remain distinct, including their two current signs.
        opposite = (2, 3, 0, 1, 5, 4)
        out: Layer3D = {}
        for c in targets:
            neighbors = self._neighbors(c)
            _, _, xm, ym, _, zm = neighbors
            send = donors[c]
            inc_p = tuple(donors[n].pos[opposite[i]] for i, n in enumerate(neighbors))
            inc_n = tuple(donors[n].neg[opposite[i]] for i, n in enumerate(neighbors))
            jx, jy, jz = (send.pos[i] - inc_p[i] - send.neg[i] + inc_n[i] for i in (0, 1, 4))
            ex, ey, ez, _, _, _, pos, neg = old[c]
            bx, by, bz = faces[c]
            out[c] = _checked3((
                ex + bz - faces[ym][2] - by + faces[zm][1] - jx,
                ey + bx - faces[zm][0] - bz + faces[xm][2] - jy,
                ez + by - faces[xm][1] - bx + faces[ym][0] - jz,
                bx, by, bz,
                pos - sum(send.pos) + sum(inc_p),
                neg - sum(send.neg) + sum(inc_n),
            ))
        return out, len(donors), len(faces)
