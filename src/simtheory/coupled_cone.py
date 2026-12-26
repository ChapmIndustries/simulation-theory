"""Cold, exact local projections of an accepted CoupledBlock v0.1 history.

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

from .contracts.coupled_block import CoupledBlock
from .contracts.lattice_em import DEN, DIRS, RULESET_PLASMA
from .contracts.quantum_walk import GInt
from .contracts.quantum_walk_gauge import EMPTY, IDENTITY, Coin, Grid, Layer, Site, rotate
from .em_cone import Checkpoint as EMCheckpoint
from .em_cone import EMCone, Values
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
