"""RM-14. Ordered HOO identities in a complete, sparse record of strict bond edits.

The caller must supply every changed graph, even an excursion of one phase.
Distance, velocities and redraws do not enter this connectivity analysis.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace

from simtheory import bond_events as be
from simtheory import rm9_trace as trace
from simtheory import water_census as wc
from simtheory.bond_events import Elements, Graph
from simtheory.contracts.reactive_bend import H, O

Triple = tuple[int, int, int]
Atoms = tuple[int, ...]
Parts = dict[str, tuple[Atoms, ...]]
Side = tuple[tuple[str, Atoms], ...]
QUIET = 64


def components(species: Elements, graph: Graph) -> Parts:
    """All connected components by census name, including free atoms and X graphs.

    HOO IDs are (H, central O, terminal O). OH starts with H. Other tuples
    are in increasing ID order. Empty named populations are present.
    """
    counts = wc.census(species, graph)[0]  # also validate all species and edges
    adj = be._adj(set(graph))
    groups: dict[str, list[Atoms]] = {k: [] for k in wc.LABELS[:8]}
    seen: set[int] = set()
    for i, el in enumerate(species):
        if i in seen:
            continue
        if i not in adj:
            groups[("H", "O")[el]].append((i,))
            continue
        ids = tuple(sorted(be._walk(i, adj)))
        seen.update(ids)
        if len(ids) == 2:
            j = ids[1]
            name = ("H2", "OH", "O2")[el + species[j]]
            if name == "OH" and el == O:
                ids = (j, i)
        else:
            (name,), _ = be._inventory(species, ids, adj)
            if name == "HO2":
                h = next(v for v in ids if species[v] == H)
                mid = next(iter(adj[h]))
                tip = next(v for v in ids if v != h and v != mid)
                ids = (h, mid, tip)
        groups.setdefault(name, []).append(ids)
    if tuple(len(groups[k]) for k in wc.LABELS[:8]) != counts[:8]:
        raise ValueError("component census disagreement")
    return {k: tuple(sorted(v)) for k, v in groups.items()}


@dataclass(frozen=True)
class Change:
    """The union-connected event, including complete species and partner IDs.

    A loss's 'before' includes the tracked triple itself. A lone triple
    precludes assignment of a graph partner, even if a bystander is close.
    """

    reaction: str
    kind: str
    before: Side
    after: Side
    lost: Graph
    made: Graph


@dataclass(frozen=True)
class Spell:
    """Observed occupancy [start,stop), over integer frames 0 through end.

    None for formation or loss indicates left or right censoring. Gaps
    count absent frames between spells of exactly the same ordered ID.
    """

    ids: Triple
    start: int
    stop: int
    formation: Change | None
    loss: Change | None
    previous_gap: int | None = None
    gap: int | None = None

    @property
    def returned(self) -> bool:
        return self.gap is not None and self.gap <= QUIET

    @property
    def switch(self) -> bool:
        h, mid, tip = self.ids
        return self.loss is not None and ("HO2", (h, tip, mid)) in self.loss.after

    def confirmed(self, end: int, quiet: int = QUIET) -> bool:
        """Observed loss with no strict return at stop+1 through stop+quiet."""
        return self.loss is not None and self.stop + quiet <= end and (self.gap is None or self.gap > quiet)


def _side(parts: Parts, event: be.Event) -> Side:
    touched = set(event.ids)
    return tuple(sorted((k, ids) for k, groups in parts.items() for ids in groups if ids[0] in touched))


def _triples(parts: Parts) -> set[Triple]:
    return {(h, mid, tip) for h, mid, tip in parts["HO2"]}


def spells(species: Elements, rows: Iterable[trace.Sample], end: int) -> list[Spell]:
    """Rebuild all uninterrupted strict spells, retaining even net-zero exchanges."""
    timeline = trace.Timeline(rows)
    if (
        type(end) is not int
        or not 0 <= end <= trace.END
        or any(type(t) is not int for t in timeline.ticks)
        or timeline.ticks[0] != 0
        or timeline.ticks[-1] > end
    ):
        raise ValueError("invalid observation window")
    old = components(species, timeline.at(0))
    live: dict[Triple, tuple[int, Change | None]] = {ids: (0, None) for ids in _triples(old)}
    result: list[Spell] = []
    for t in timeline.ticks[1:]:
        now = timeline.at(t)
        parts = components(species, now)
        current = _triples(parts)
        if live.keys() != current:
            edits: dict[int, Change] = {}
            for event in be.classify(species, timeline.at(t - 1), now):
                edit = Change(event.reaction, event.kind, _side(old, event), _side(parts, event), event.lost, event.made)
                for i in event.ids:
                    edits[i] = edit
            for ids in live.keys() - current:
                start, why = live.pop(ids)
                result.append(Spell(ids, start, t, why, edits[ids[0]]))
            for ids in current - live.keys():
                live[ids] = (t, edits[ids[0]])
        old = parts
    for ids, (start, why) in live.items():
        result.append(Spell(ids, start, end + 1, why, None))

    result.sort(key=lambda s: (s.start, s.ids))
    last: dict[Triple, int] = {}
    for k, spell in enumerate(result):
        if spell.ids in last:
            j = last[spell.ids]
            gap = spell.start - result[j].stop
            result[j] = replace(result[j], gap=gap)
            result[k] = replace(spell, previous_gap=gap)
        last[spell.ids] = k
    return result
