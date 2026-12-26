"""Cold, exact projections of accepted coupled histories.

ReactiveCone covers the two feedback laws on the fixed YC schedule.
Use replay_region for a range with authenticated endpoint snapshots.

CoupledCone(block, steps).render(region, tick) uses an absolute tick and
a sequence of (layer, temporal) pairs beginning at the checkpoint. Supply
Checkpoint instead of a resident block for lazy access. All inputs must
remain stable. No whole-box lift, copy, normalization or validation here.
In particular, this cannot establish a remote block's admissibility or root.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from typing import NamedTuple

from . import coupled_ledger as CL
from . import ledger as L
from .contracts.backreaction import BackreactingBlock, _scale
from .contracts.closed_system import ClosedBlock
from .contracts.coupled_block import CoupledBlock
from .contracts.lattice_em import DEN, DIRS, RULESET_PLASMA
from .contracts.quantum_walk import GInt, norm2
from .contracts.quantum_walk_gauge import EMPTY, IDENTITY, Coin, GaugeWalk, Grid, Layer, Site, rotate
from .coupled_publication import bind
from .em_cone import Checkpoint as EMCheckpoint
from .em_cone import EMCone, Values, _checked, _donor
from .em_cone import Stats as EMStats

Temporal = Grid | Callable[[int, int], int] | None
Step = tuple[Layer, Temporal]
Port = tuple[Site, int]  # owner, then positive axis (link) or direction (channel)


class Owner(NamedTuple):
    em: Values  # ex, ey, bz, pos, neg, px, py
    ax: int
    ay: int
    coin: Coin  # east, north, west, south, including zeros


@dataclass(frozen=True)
class Checkpoint:
    """Immutable view. Readers take (x,y,axis) or (x,y,direction), already wrapped."""

    em: EMCheckpoint
    charge: int
    read_link: Callable[[int, int, int], int]
    read_channel: Callable[[int, int, int], GInt]

    @classmethod
    def from_block(cls, block: CoupledBlock) -> Checkpoint:
        walk = block.walk
        links = walk.links.ax, walk.links.ay
        # The public .em accessor deep-copies the box. Borrow only the sealed
        # snapshot's read closure and never expose a mutable row to a caller.
        return cls(
            EMCheckpoint.from_state(block._em), walk.charge,
            lambda x, y, axis: links[axis][y][x],
            lambda x, y, d: walk.cells.get((x, y), EMPTY)[d],
        )


@dataclass(frozen=True)
class Stats:
    """Each size tuple starts with checkpoint reads, followed by successor counts."""

    em: EMStats = EMStats()
    link_sizes: tuple[int, ...] = ()
    channel_sizes: tuple[int, ...] = ()
    temporal_reads: int = 0

    @property
    def checkpoint_cells(self) -> int:
        # Every link and channel read is at an owner in the EM footprint.
        return self.em.checkpoint_cells

    @property
    def checkpoint_words(self) -> int:
        """Integer values, counting one per link and two per Gaussian pair."""
        if not self.link_sizes:
            return 0
        return 7 * self.checkpoint_cells + self.link_sizes[0] + 2 * self.channel_sizes[0]

    @property
    def link_updates(self) -> int:
        return sum(self.link_sizes[1:])

    @property
    def channel_updates(self) -> int:
        return sum(self.channel_sizes[1:])


def _z4(k: int) -> int:
    if type(k) is not int or not 0 <= k < 4:
        raise ValueError("expected Z4 exponent")
    return k


def _amplitude(z: GInt) -> GInt:
    if type(z) is not tuple or len(z) != 2 or any(type(k) is not int for k in z):
        raise TypeError("expected Gaussian integer pair")
    if any(abs(k) >= 1 << 63 for k in z):
        raise OverflowError("amplitude outside symmetric int64 range")
    return z


def _edge(src: Site, dest: Site, d: int) -> Port:
    return (src if d < 2 else dest), d % 2


class CoupledCone:
    """Project the two laws. Every call starts cold, even after a failed read."""

    def __init__(self, source: CoupledBlock | Checkpoint, steps: Sequence[Step]):
        cp = Checkpoint.from_block(source) if isinstance(source, CoupledBlock) else source
        if cp.em.ruleset != RULESET_PLASMA:
            raise ValueError("coupled replay requires plasma")
        if type(cp.charge) is not int or not -(1 << 63) <= cp.charge < 1 << 63:
            raise ValueError("invalid charge")
        self._fields = EMCone(cp.em)  # checks the header without reading any cell
        self._cp = cp
        self._steps = steps
        self.stats = Stats()

    def _neighbor(self, p: Site, d: int) -> Site:
        dx, dy = DIRS[d]
        return (p[0] + dx) % self._cp.em.width, (p[1] + dy) % self._cp.em.height

    def _plan(self, query: set[Site], n: int) -> tuple[list[set[Port]], list[set[Port]]]:
        """Trace channel inputs through the route and retain each used link back to tick zero of replay."""
        channels: list[set[Port]] = [set() for _ in range(n + 1)]
        links: list[set[Port]] = [set() for _ in range(n + 1)]
        channels[n] = {(p, d) for p in query for d in IDENTITY}
        links[n] = {(p, a) for p in query for a in (0, 1)}
        for t in range(n, 0, -1):
            layer, _ = self._steps[t - 1]
            for dest, d in channels[t]:
                src = self._neighbor(dest, d ^ 2)
                j = layer.routes.get(src, IDENTITY)[d]
                channels[t - 1].add((src, j))
                if layer.mix:
                    channels[t - 1].add((src, j ^ 1))
                if self._cp.charge % 4:
                    links[t].add(_edge(src, dest, d))
            links[t - 1] = links[t].copy()
        return links, channels

    def _advance(
        self, t: int, edges: set[Port], outputs: set[Port],
        links: dict[Port, int], channels: dict[Port, GInt],
    ) -> tuple[dict[Port, int], dict[Port, GInt], int]:
        layer, temporal = self._steps[t]
        phase: dict[Site, int] = {}

        def scalar(p: Site) -> int:
            if temporal is None:
                return 0
            if p not in phase:
                x, y = p
                phase[p] = _z4(temporal(x, y) if callable(temporal) else temporal[y][x])
            return phase[p]

        # On accepted steps both successor expressions for delta equal
        # -E_old. Read that cached value in place, including on insulators.
        old = self._fields._layers[self._cp.em.tick + t]
        fresh = {}
        for p, a in edges:
            e = old[p][a]
            if e % DEN:
                raise ValueError("electric link must be divisible by four")
            grad = scalar(self._neighbor(p, a)) - scalar(p)
            fresh[p, a] = (links[p, a] - e // DEN + grad) % 4

        q = self._cp.charge % 4
        out = {}
        for dest, d in outputs:
            src = self._neighbor(dest, d ^ 2)
            j = layer.routes.get(src, IDENTITY)[d]
            if layer.mix:
                x, y = channels[src, j & ~1]
                u, v = channels[src, j | 1]
                z = (x - u, y - v) if j & 1 else (x + u, y + v)
            else:
                z = channels[src, j]
            if q:
                a = fresh[_edge(src, dest, d)]
                # The common source phase commutes with the real coin.
                z = rotate(z, q * (scalar(src) + (a if d < 2 else -a)))
            out[dest, d] = _amplitude(z)
        return fresh, out, len(phase)

    def render(self, region: Iterable[Site], tick: int) -> dict[Site, Owner]:
        """Return all local words at each distinct wrapped owner. No retained replay cache."""
        self.stats = Stats()
        cp = self._cp
        if type(tick) is not int or not cp.em.tick <= tick < 1 << 64:
            raise ValueError("invalid target tick")
        n = tick - cp.em.tick
        if n > len(self._steps):
            raise ValueError("schedule ends before target tick")
        try:
            answer = self._fields.render(region, tick)
            if not answer:
                return {}
            edges, channels = self._plan(set(answer), n)
            a = {(p, d): _z4(cp.read_link(*p, d)) for p, d in edges[0]}
            z = {(p, d): _amplitude(cp.read_channel(*p, d)) for p, d in channels[0]}
            reads = 0
            for t in range(n):
                a, z, count = self._advance(t, edges[t + 1], channels[t + 1], a, z)
                reads += count
            self.stats = Stats(self._fields.stats, tuple(map(len, edges)), tuple(map(len, channels)), reads)
            return {p: Owner(v, a[p, 0], a[p, 1], (z[p, 0], z[p, 1], z[p, 2], z[p, 3]))
                    for p, v in answer.items()}
        finally:
            self._fields.clear()



class ReactiveOwner(NamedTuple):
    """All local words, with a single shared connection and plus first in v0.3."""

    em: Values
    ax: int
    ay: int
    coins: tuple[Coin, ...]
    background: int | None


def walks(state: CL.State) -> tuple[GaugeWalk, ...]:
    if isinstance(state, BackreactingBlock):
        return (state.walk,)
    return state.plus, state.minus


def _fields(state: CL.State) -> EMCheckpoint:
    # Borrow a stable, already validated slice. The public accessor copies every row.
    core = state._core if isinstance(state, BackreactingBlock) else state._positive
    return EMCheckpoint.from_state(core._em)


def read_owner(state: CL.State, site: Site) -> ReactiveOwner:
    """Read one in-range owner of an accepted, stable checkpoint without a scan."""
    x, y = site
    species = walks(state)
    links = species[0].links
    if type(x) is not int or type(y) is not int or not (0 <= x < links.width and 0 <= y < links.height):
        raise ValueError("expected an in-range owner")
    bg = state.background[y][x] if isinstance(state, BackreactingBlock) else None
    return ReactiveOwner(
        _fields(state).read(x, y), links.ax[y][x], links.ay[y][x],
        tuple(w.cells.get(site, EMPTY) for w in species), bg,
    )


def current(scale: int, here: Coin, right: Coin, up: Coin) -> tuple[int, int]:
    """Identity transport preserves each sender's channel weight."""
    return (scale * (norm2(here[0]) - norm2(right[2])),
            scale * (norm2(here[1]) - norm2(up[3])))


Slice = dict[Site, ReactiveOwner]


class ReactiveCone:
    """YC streams only. Project a valid stable state, without validating remote data.

    The cold plan uses one wrapped Manhattan diamond of radius two per
    tick per target. Two adjacent stages suffice even in donor contention.
    No stored account drives the recurrence. Stats exclude root checks.
    """

    def __init__(self, state: CL.State):
        if type(state) not in (BackreactingBlock, ClosedBlock):
            raise TypeError("expected a coupled ledger checkpoint")
        self._state = state
        cp = _fields(state)
        self._grid = EMCone(cp)
        self._species = walks(state)
        self._scales = tuple(
            _scale(state.units, w.mixes) * (-1 if i else 1) for i, w in enumerate(self._species)
        )
        self.stats = EMStats()

    def _step(self, old: Slice, targets: set[Site]) -> tuple[Slice, int, int]:
        cross = self._grid._grow(targets)
        neighbors = {p: self._grid._neighbors(p) for p in cross}
        donors = {}
        links = {}
        for p, (r, u, l, d) in neighbors.items():
            c = old[p]
            ex, ey = c.em[:2]
            donors[p] = _donor(c.em, old[r].em, old[u].em, old[l].em, old[d].em)
            links[p] = (c.ax - ex // DEN) % 4, (c.ay - ey // DEN) % 4

        faces = targets.copy()
        for p in targets:
            faces.update(neighbors[p][2:])
        bz = {}
        for p in faces:
            r, u, _, _ = neighbors[p]
            ex, ey, b = old[p].em[:3]
            curl = old[r].em[1] - ey - old[u].em[0] + ex
            bz[p] = b - curl // DEN

        out = {}
        for p in targets:
            r, u, l, d = neighbors[p]
            c = old[p]
            ex, ey, _, ions, stock = c.em[:5]
            send = donors[p]
            incoming = tuple(donors[n].neg[i ^ 2] for i, n in enumerate(neighbors[p]))
            fx, fy = send.neg[0] - incoming[0], send.neg[1] - incoming[1]
            coins: list[Coin] = []
            for i, w in enumerate(self._species):
                jx, jy = current(self._scales[i], c.coins[i], old[r].coins[i], old[u].coins[i])
                fx -= jx
                fy -= jy
                # Reverse hops use the destination's newly advanced positive edge.
                q = w.charge
                coins.append((
                    rotate(old[l].coins[i][0], q * links[l][0]),
                    rotate(old[d].coins[i][1], q * links[d][1]),
                    rotate(old[r].coins[i][2], -q * links[p][0]),
                    rotate(old[u].coins[i][3], -q * links[p][1]),
                ))
            # Keep the unsourced Ampere sum wide through both currents.
            em = _checked((
                ex + bz[p] - bz[d] + fx, ey + bz[l] - bz[p] + fy, bz[p],
                ions, stock - sum(send.neg) + sum(incoming), *send.momentum,
            ), True)
            out[p] = ReactiveOwner(em, *links[p], tuple(coins), c.background)
        return out, len(donors), len(bz)

    def render(self, region: Iterable[Site], tick: int) -> Slice:
        self.stats = EMStats()
        query = self._grid._query(region, tick)
        if not query:
            return {}
        plan = self._grid.cone(query, tick)
        layer = {p: read_owner(self._state, p) for p in plan[0]}
        sizes = [len(layer)]
        grants = faces = 0
        for targets in plan[1:]:
            if any(v.em[0] % DEN or v.em[1] % DEN for v in layer.values()):
                raise ValueError("electric link must be divisible by four")
            layer, ng, nb = self._step(layer, targets)
            grants += ng
            faces += nb
            sizes.append(len(layer))
        self.stats = EMStats(sizes[0], sum(sizes[1:]), grants, faces, tuple(sizes))
        return layer


def check_constants(before: CL.State, after: CL.State) -> None:
    """Static and reduction checks on two *already authenticated* YC snapshots."""
    a = before._core if isinstance(before, BackreactingBlock) else before._positive
    b = after._core if isinstance(after, BackreactingBlock) else after._positive
    if (type(before) is not type(after) or before.units != after.units
            or a._em.pos != b._em.pos or a._em.token_totals() != b._em.token_totals()):
        raise L.InvalidBlock("changed geometry, law, units, ions or stock total")
    if isinstance(before, ClosedBlock) and isinstance(after, ClosedBlock) and before.origin != after.origin:
        raise L.InvalidBlock("changed closed origin")
    if isinstance(before, BackreactingBlock) and isinstance(after, BackreactingBlock):
        if before.background != after.background:
            raise L.InvalidBlock("changed countercharge")
    for v, w in zip(walks(before), walks(after), strict=True):
        if (v.charge, v.n0, v.mixes) != (w.charge, w.n0, w.mixes):
            raise L.InvalidBlock("changed stream metadata")


def replay_region(
    before: CL.State, after: CL.State, headers: Sequence[L.Block], tip_hash: bytes, region: Iterable[Site],
    *, start: int = 0,
) -> tuple[Slice, EMStats]:
    """Check a region against the last root, starting at the first root.

    The caller fixes the first height and pins the last hash independently.
    A nonzero start assumes a previously accepted checkpoint. Membership
    alone cannot vouch for intermediate physics or unsampled outputs.
    """
    chain = bind(headers, tip_hash)
    if type(start) is not int or chain[0].height != start:
        raise L.InvalidBlock("wrong replay start")
    first = CL._checkpoint(before, chain[0])
    last = CL._checkpoint(after, chain[-1])
    check_constants(first, last)
    cone = ReactiveCone(first)
    try:
        answer = cone.render(region, chain[-1].height)
    except (ValueError, OverflowError) as exc:
        raise L.InvalidBlock("invalid local transition") from exc
    if any(value != read_owner(last, p) for p, value in answer.items()):
        raise L.InvalidBlock("committed region differs from replay")
    return answer, cone.stats
