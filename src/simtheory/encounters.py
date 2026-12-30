"""Strict full-component encounters and passive RM-13 observables. Never called by a law."""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Iterator
from dataclasses import dataclass
from math import sqrt
from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray

from simtheory import bond_events as be
from simtheory import ho2_episodes as ho
from simtheory import rm9_trace as tr
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_subcycle import Vecs
from simtheory.encounter_forces import Parts

Q, BOX = b.Q, 24 * b.Q
CUT = 5 * Q // 2
CHANNELS = (("H2", "OH"), ("H", "HO2"), ("OH", "HO2"))
Ids = tuple[int, ...]
Chunk = NDArray[np.int64]


class Pair(NamedTuple):
    channel: int
    a: Ids
    c: Ids

    @property
    def ids(self) -> Ids:
        return self.a + self.c

    @property
    def name(self) -> str:
        return "+".join(CHANNELS[self.channel])


@dataclass
class Spell:
    pair: Pair
    start: int
    stop: int  # first absent time, including T+1
    origin: str


class Motion(NamedTuple):
    r: tuple[int, ...]
    r2: int
    v2: int
    rv: int
    ma: int
    mb: int

    @property
    def distance(self) -> float:
        return sqrt(self.r2) / (self.ma * self.mb * Q)

    @property
    def kinetic(self) -> float:
        return self.rv**2 / (self.r2 * self.ma * self.mb * (self.ma + self.mb) * 1024 * b.U)

    @property
    def impact(self) -> float:
        return sqrt((self.r2 * self.v2 - self.rv**2) / self.v2) / (self.ma * self.mb * Q) if self.v2 else 0.0


def wrap(d: int, box: int = BOX) -> int:
    return (d + box // 2) % box - box // 2


def motion(pair: Pair, sp: be.Elements, x: Vecs, u: Vecs) -> Motion:
    """Scale both displacement and relative U/M by the product of fragment masses."""
    def moments(g: Ids) -> tuple[int, tuple[int, ...], tuple[int, ...]]:
        m = sum(b.MASS[sp[i]] for i in g)
        base = x[g[0]]
        center = tuple(m * base[k] + sum(b.MASS[sp[i]] * wrap(x[i][k] - base[k]) for i in g[1:])
                       for k in range(3))
        pulse = tuple(sum(u[i][k] for i in g) for k in range(3))
        return m, center, pulse
    ma, xa, ua = moments(pair.a)
    mb, xb, ub = moments(pair.c)
    r = tuple(wrap(mb * xa[k] - ma * xb[k], ma * mb * BOX) for k in range(3))
    v = tuple(mb * ua[k] - ma * ub[k] for k in range(3))
    return Motion(r, b.dot(r, r), b.dot(v, v), b.dot(r, v), ma, mb)


def radial(pair: Pair, m: Motion, parts: dict[int, Parts]) -> tuple[float, ...]:
    """Outward relative force in eV/Angstrom, including environment. Internal terms cancel."""
    def projection(ids: Ids, n: int) -> int:
        return sum(b.dot(m.r, parts[i][n]) for i in ids)

    scale = Q / (2 * b.U * (m.ma + m.mb) * sqrt(m.r2))
    return tuple((m.mb * projection(pair.a, n) - m.ma * projection(pair.c, n)) * scale for n in range(4))


def _centers(x: Chunk, groups: tuple[Ids, ...], sp: be.Elements) -> Chunk:
    """COM floored to 1/65536 A. int64 is safe before any squared distance."""
    ids = np.asarray(groups)
    base = x[:, ids[:, 0], :]
    accum = np.zeros_like(base)
    mass = 0
    for k, i in enumerate(groups[0]):
        weight = b.MASS[sp[i]]
        if k:
            d = (x[:, ids[:, k], :] - base + BOX // 2) % BOX - BOX // 2
            accum += weight * d
        mass += weight
    return ((base + accum // mass) % BOX) >> 16


def _groups(parts: ho.Parts, kind: str) -> tuple[Ids, ...]:
    return tuple((o, h) for h, o in parts["OH"]) if kind == "OH" else parts[kind]


def nearby(x: Chunk, sp: be.Elements, parts: ho.Parts) -> Iterator[set[Pair]]:
    """All contacts on this constant graph. Widen by two coarse ticks, refine the fringe exactly."""
    centers = {k: _centers(x, _groups(parts, k), sp) for k in ("H", "H2", "OH", "HO2") if parts[k]}
    hits: list[set[Pair]] = [set() for _ in x]
    for channel, (left, right) in enumerate(CHANNELS):
        if not parts[left] or not parts[right]:
            continue
        a, c = _groups(parts, left), _groups(parts, right)
        box, cut = BOX >> 16, CUT >> 16
        d = np.abs(centers[left][:, :, None, :] - centers[right][:, None, :, :])
        sq = (np.minimum(d, box - d) ** 2).sum(axis=3)
        for t, i, j in zip(*(v.tolist() for v in np.nonzero(sq < (cut + 2) ** 2)), strict=True):
            p = Pair(channel, a[i], c[j])
            if sq[t, i, j] >= (cut - 2) ** 2:
                m = motion(p, sp, tuple(map(tuple, x[t].tolist())), (b.ZERO,) * len(sp))
                if m.r2 >= (m.ma * m.mb * CUT) ** 2:
                    continue
            hits[t].add(p)
    yield from hits


def eligible(pair: Pair, parts: ho.Parts) -> bool:
    left, right = CHANNELS[pair.channel]
    return pair.a in _groups(parts, left) and pair.c in _groups(parts, right)


def find(x: Chunk, sp: be.Elements, timeline: tr.Timeline) -> list[Spell]:
    """Return one record per contiguous occupancy, including time zero and the final frame."""
    live: dict[Pair, Spell] = {}
    result: list[Spell] = []
    prev: ho.Parts = {}
    for k, (first, graph) in enumerate(zip(timeline.ticks, timeline.graphs, strict=True)):
        end = timeline.ticks[k + 1] if k + 1 < len(timeline.ticks) else len(x)
        parts = ho.components(sp, graph)
        for lo in range(first, end, 128):
            for t, present in enumerate(nearby(x[lo:min(lo + 128, end)], sp, parts), lo):
                for pair in live.keys() - present:
                    live.pop(pair)
                for pair in sorted(present - live.keys()):
                    origin = "initial" if t == 0 else "entry" if eligible(pair, prev) else "relabel"
                    live[pair] = Spell(pair, t, t + 1, origin)
                    result.append(live[pair])
                for s in live.values():
                    s.stop = t + 1
                prev = parts
    return result


def links(ids: Ids, graph: be.Graph) -> be.Graph:
    """Keep external bonds as well: the classifier must see them to reject partial components."""
    return tuple((i, j) for i, j in graph if i in ids or j in ids)


def cross(pair: Pair, graph: be.Graph) -> bool:
    left, right = pair.a, pair.c if pair.channel else pair.c[:1]
    return any((i in left and j in right) or (j in left and i in right) for i, j in graph)


def product(pair: Pair, graph: be.Graph) -> str:
    """Strict stable product channels with permanent IDs. Input is the incident graph."""
    ids = pair.ids
    if any(i not in ids or j not in ids for i, j in graph):
        return "."
    adj = be._adj(set(graph))
    if pair.channel == 0:
        o, h = pair.c
        return "H2O+H" if len(graph) == 2 and len(adj.get(o, ())) == 2 and h in adj[o] else "."
    if pair.channel == 2:
        o, h = pair.a
        donor, c, d = pair.c
        return "H2O+O2" if len(graph) == 3 and adj.get(o) == {h, donor} and d in adj.get(c, ()) else "."
    h, g, o, p = ids
    if len(graph) == 2:
        if g in adj.get(h, ()) and p in adj.get(o, ()):
            return "H2+O2"
        if any(adj.get(i) == {h, g} for i in (o, p)):
            return "H2O+O"
        if any(u in adj.get(h, ()) and v in adj.get(g, ()) for u, v in ((o, p), (p, o))):
            return "2OH"
    if len(graph) == 3 and p in adj.get(o, ()) and any(
        adj.get(h) == {u} and adj.get(g) == {v} for u, v in ((o, p), (p, o))
    ):
        return "H2O2"
    return "."


class Outcome(NamedTuple):
    label: str
    follow: int
    first_cross: int
    restored: int
    first_product: int
    longest: int
    terminal: int
    final: str
    censored: int


def follow(s: Spell, timeline: tr.Timeline, end: int) -> Outcome:
    """If identity is lost, follow up to 2048 frames. Stop at first strict restoration.

    A clean shell exit while reactants remain unchanged closes the observation.
    A new eligible spell cannot take credit for an earlier event.
    """
    pair, t = s.pair, s.stop
    original = links(pair.ids, timeline.at(s.start))
    limit = min(t + 2047, end)
    crossed = restored = made = -1
    longest = run = 0
    last = t - 1
    final = "."
    previous: be.Graph = ()
    while t <= limit:
        g = links(pair.ids, timeline.at(t))
        if g == original:
            restored = t if crossed >= 0 else -1
            last = t
            final, run = ".", 0
            break
        k = bisect_right(timeline.ticks, t)
        last = min(limit, timeline.ticks[k] - 1) if k < len(timeline.ticks) else limit
        if crossed < 0 and cross(pair, g):
            crossed = t
        final = product(pair, g)
        if final != ".":
            if made < 0:
                made = t
            run = (run if previous == g else 0) + last - t + 1
            longest = max(run, longest)
        else:
            run = 0
        t, previous = last + 1, g
    label = "reactive" if run >= 128 else "recrossing" if restored >= 0 else "non-reactive"
    return Outcome(label, last, crossed, restored, made, longest, run, final, int(last == end and restored < 0))


def coords(x: Chunk, ids: Ids) -> Vecs:
    return tuple(tuple(x[i].tolist()) for i in ids)


def csv_ids(ids: Ids) -> str:
    return ",".join(map(str, ids))


def as_rows(path: str) -> Iterator[tr.Sample]:
    import json

    with open(path) as f:
        for line in f:
            t, g = json.loads(line)
            yield t, tuple((i, j) for i, j in g)


def incoming(pair: Pair, x: Vecs) -> tuple[int, int, int]:
    """Squared closest interfragment distance and its IDs. Restrict to incoming H--O for H2+OH."""
    return min((sum(wrap(x[i][k] - x[j][k]) ** 2 for k in range(3)), i, j)
               for i in pair.a for j in (pair.c if pair.channel else pair.c[:1]))


def candidates(x: Chunk) -> Iterator[be.Adjacency]:
    """Conservative 2 A plus stencil halo for every frame of an analysis chunk."""
    i, j = np.triu_indices(x.shape[1], 1)
    d = np.abs(x - x[0])
    skin = np.minimum(d, BOX - d).max(axis=0)
    d = np.abs(x[0, i] - x[0, j])
    use = (np.minimum(d, BOX - d) <= 2 * Q + 1 + skin[i] + skin[j]).all(axis=1)
    i, j = i[use], j[use]
    edges = list(zip(i.tolist(), j.tolist(), strict=True))
    d = np.abs(x[:, i] - x[:, j])
    # A lower bound in units of 2^-20 A. No native int64 squares of Q-scaled lengths.
    lo = np.minimum(d, BOX - d) >> 12
    for row in (lo**2).sum(axis=2) <= ((2 * Q >> 12) + 1)**2:
        yield be._adj({edges[k] for k in row.nonzero()[0].tolist()})


def local_edges(adj: be.Adjacency, ids: set[int]) -> be.Graph:
    """Keep all environmental edges in each connected candidate component."""
    seen = set(ids)
    stack = list(ids)
    while stack:
        for j in adj.get(stack.pop(), ()):
            if j not in seen:
                seen.add(j)
                stack.append(j)
    return tuple(sorted((i, j) for i in seen for j in adj.get(i, ()) if i < j))
