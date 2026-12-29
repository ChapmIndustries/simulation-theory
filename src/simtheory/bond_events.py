"""Off-ledger graph differences. An endpoint edit is not a chemical rate measurement."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from simtheory import water_census as wc
from simtheory.contracts.reactive_bend import H, O, Edge

Graph = tuple[Edge, ...]
Elements = tuple[int, ...]
Adjacency = dict[int, set[int]]

# Keep equations readable in both directions. This lookup only orders terms.
_PAIRS = (
    ("H2", "OH"),
    ("H2O", "H"),
    ("H", "O2"),
    ("OH", "O"),
    ("O", "H2"),
    ("OH", "H"),
    ("HO2", "H"),
    ("HO2", "O"),
    ("HO2", "OH"),
    ("H2O", "O"),
    ("H2O", "O2"),
    ("OH", "O2"),
    ("H2", "O2"),
    ("H", "O"),
)
_ORDER = {tuple(sorted(pair)): pair for pair in _PAIRS}


@dataclass(frozen=True)
class Event:
    """One changed connected component of the union of the two complete graphs."""

    ids: tuple[int, ...]
    lost: Graph
    made: Graph
    left: tuple[str, ...]
    right: tuple[str, ...]
    kind: str
    delta: wc.Counts

    @property
    def reaction(self) -> str:
        return "+".join(self.left) + "->" + "+".join(self.right)


def edges_text(edges: Iterable[Edge]) -> str:
    return ",".join(f"{i}-{j}" for i, j in edges) or "."


def _canonical(n: int, source: Iterable[Edge]) -> set[Edge]:
    result: set[Edge] = set()
    for i, j in source:
        if type(i) is not int or type(j) is not int or not (0 <= i < n and 0 <= j < n) or i == j:
            raise ValueError("bad edge")
        edge = (i, j) if i < j else (j, i)
        if edge in result:
            raise ValueError("duplicate edge")
        result.add(edge)
    return result


def _adj(graph: set[Edge]) -> Adjacency:
    neighbors: Adjacency = {}
    for i, j in graph:
        neighbors.setdefault(i, set()).add(j)
        neighbors.setdefault(j, set()).add(i)
    return neighbors


def _walk(start: int, neighbors: Adjacency) -> set[int]:
    seen = {start}
    stack = [start]
    while stack:
        for j in neighbors.get(stack.pop(), ()):
            if j not in seen:
                seen.add(j)
                stack.append(j)
    return seen


def _inventory(sp: Elements, ids: tuple[int, ...], adj: Adjacency) -> tuple[tuple[str, ...], wc.Counts]:
    """Read whole components including unchanged bonds and newly isolated atoms."""
    seen: set[int] = set()
    total: Counter[str] = Counter()
    names: list[str] = []
    for i in ids:
        if i in seen:
            continue
        atoms = sorted(_walk(i, adj))
        seen.update(atoms)
        index = {a: k for k, a in enumerate(atoms)}
        local = tuple((index[a], index[b]) for a in atoms for b in adj.get(a, ()) if a < b)
        counts, _, other = wc.census(tuple(sp[a] for a in atoms), local)
        total.update(dict(zip(wc.LABELS, counts, strict=True)))
        if other:
            names.append("X" + next(iter(other)))
        else:
            names.append(wc.LABELS[counts.index(1)])
    terms = tuple(sorted(names))
    return _ORDER.get(terms, terms), tuple(total[label] for label in wc.LABELS)


def _kind(lost: Graph, made: Graph, left: tuple[str, ...], right: tuple[str, ...]) -> str:
    if any(term.startswith("X") for term in left + right):
        return "unresolved"
    if len(made) == 1 and not lost:
        return "association"
    if len(lost) == 1 and not made:
        return "dissociation"
    if len(lost) == len(made) == 1 and set(lost[0]).intersection(made[0]):
        if left == right:
            return "exchange"
        if len(left) == len(right) == 2:
            return "transfer"
    return "unresolved"


def classify(sp: Elements, before: Iterable[Edge], after: Iterable[Edge]) -> list[Event]:
    """Partition all edits by connectivity, including links that survived the interval.

    A transfer means one edge lost and one gained at a common atom, with two
    named reactants and two different named products. Even a single edit can be
    a threshold fluctuation. A third body or a hidden intermediate cannot be
    assigned from the strict graphs.
    """
    if any(type(el) is not int or el not in (H, O) for el in sp):
        raise ValueError("bad species")
    old = _canonical(len(sp), before)
    new = _canonical(len(sp), after)
    if old == new:
        return []
    removed, added = old - new, new - old
    union = _adj(old | new)
    a, b = _adj(old), _adj(new)
    active = {i for pair in removed | added for i in pair}
    result: list[Event] = []
    while active:
        group = _walk(min(active), union)
        active.difference_update(group)
        ids = tuple(sorted(group))
        lost = tuple(sorted(e for e in removed if e[0] in group))
        made = tuple(sorted(e for e in added if e[0] in group))
        left, initial = _inventory(sp, ids, a)
        right, final = _inventory(sp, ids, b)
        delta = tuple(v - u for u, v in zip(initial, final, strict=True))
        result.append(Event(ids, lost, made, left, right, _kind(lost, made, left, right), delta))
    return result
