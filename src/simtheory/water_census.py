"""RM-7 off-ledger graph census. Read exact bonds, never rounded frame distances."""

from __future__ import annotations

from collections import Counter
from typing import Any

from simtheory.contracts.reactive_bend import H, O, Edge

LABELS = ("H", "O", "H2", "O2", "OH", "H2O", "HO2", "H2O2", "other_H", "other_O")
Counts = tuple[int, ...]
Water = tuple[int, ...]


def census(sp: tuple[int, ...], bonds: tuple[Edge, ...]) -> tuple[Counts, list[Water], Counter[str]]:
    """Count complete components. Water IDs are O first, then increasing H IDs."""
    n = len(sp)
    if any(type(el) is not int or el not in (H, O) for el in sp):
        raise ValueError("invalid element")
    link: list[list[int]] = [[] for _ in sp]
    for i, j in bonds:
        if (type(i) is not int or type(j) is not int or not 0 <= i < n or not 0 <= j < n
                or i == j or i in link[j]):
            raise ValueError("invalid edge")
        link[i].append(j)
        link[j].append(i)
    seen = bytearray(n)
    c = [0] * len(LABELS)
    water: list[Water] = []
    other: Counter[str] = Counter()
    for i, el in enumerate(sp):
        if seen[i]:
            continue
        near = link[i]
        if not near:
            c[el] += 1
            continue
        if len(near) == 1 and len(link[near[0]]) == 1:
            j = near[0]
            seen[j] = 1
            c[(2, 4, 3)[el + sp[j]]] += 1
            continue
        ids = [i]
        seen[i] = 1
        degrees = o = 0
        for j in ids:
            degrees += len(link[j])
            o += sp[j]
            for k in link[j]:
                if not seen[k]:
                    seen[k] = 1
                    ids.append(k)
        h = len(ids) - o
        if len(ids) == 3 and degrees == 4 and o in (1, 2):
            mid = next(j for j in ids if len(link[j]) == 2)
            if sp[mid] == O:
                if o == 1:
                    water.append((mid, *sorted(link[mid])))
                c[4 + o] += 1
                continue
        # In this connected four-vertex graph two O of degree two and
        # two H of degree one force the entire H-O-O-H path.
        if h == o == 2 and all(len(link[j]) == 1 + sp[j] for j in ids):
            c[7] += 1
            continue
        c[8] += h
        c[9] += o
        other[f"H{h}O{o}/{degrees // 2}"] += 1
    return tuple(c), water, other


def balanced(c: Counts, h: int, o: int) -> bool:
    """The last two entries count atoms outside the eight named components."""
    return (
        len(c) == len(LABELS) and all(type(v) is int and v >= 0 for v in c)
        and c[0] + 2 * c[2] + c[4] + 2 * c[5] + c[6] + 2 * c[7] + c[8] == h
        and c[1] + 2 * c[3] + c[4] + c[5] + 2 * c[6] + 2 * c[7] + c[9] == o
    )


def _paths(sp: tuple[int, ...], bonds: tuple[Edge, ...]) -> tuple[Counts, list[Water]]:
    """Independent frame check. Walk from each leaf, counting a path once."""
    names = ("H", "O", "HH", "OO", "HO", "HOH", "HOO", "HOOH")
    graph: list[set[int]] = [set() for _ in sp]
    for i, j in bonds:
        graph[i].add(j)
        graph[j].add(i)
    c = [0] * len(LABELS)
    c[8], c[9] = sp.count(H), sp.count(O)
    water: list[Water] = []
    for start, adj in enumerate(graph):
        if len(adj) > 1:
            continue
        path = [start]
        while len(path) <= 4:
            remain = graph[path[-1]].difference(path)
            if len(remain) != 1:
                break
            path.append(remain.pop())
        if len(path) > 4 or remain or path[-1] < start:
            continue
        seq = "".join("HO"[sp[j]] for j in path)
        name = min(seq, seq[::-1])
        if name in names:
            c[names.index(name)] += 1
            c[8] -= name.count("H")
            c[9] -= name.count("O")
            if name == "HOH":
                water.append((path[1], start, path[-1]))
    return tuple(c), water


def validate_movie(record: dict[str, Any]) -> None:
    """Validate a parsed RM-7 rm-h2o/1 JSON object. Roots need full states for replay."""
    if (record["schema"], record["box"], record["unitsPerAngstrom"]) != ("rm-h2o/1", 24000, 1000):
        raise ValueError("bad movie header")
    sp = tuple(record["species"])
    focus = tuple(record["focus"])
    if len(sp) != 384 or sp.count(H) != 256 or sp.count(O) != 128:
        raise ValueError("bad movie inventory")
    if (focus and len(focus) != 3) or any(type(i) is not int for i in focus):
        raise ValueError("bad focus IDs")
    if not record["overview"] or bool(focus) != bool(record["detail"]):
        raise ValueError("missing frames")
    first: tuple[int, Water] | None = None
    frames: dict[int, dict[str, Any]] = {}
    for group in ("overview", "detail"):
        last = -1
        for frame in record[group]:
            t = frame["t"]
            if type(t) is not int or t <= last or frames.setdefault(t, frame) != frame:
                raise ValueError("inconsistent movie tick")
            last = t
            root = frame["root"]
            if not isinstance(root, str) or len(root) != 64 or any(x not in "0123456789abcdef" for x in root):
                raise ValueError("invalid gas root")
            if len(frame["x"]) != len(sp) or any(
                len(row) != 3 or any(type(x) is not int or not 0 <= x < 24000 for x in row)
                for row in frame["x"]
            ):
                raise ValueError("bad movie coordinates")
            bonds = tuple((i, j) for i, j in frame["bonds"])
            if tuple(sorted(bonds)) != bonds or any(i >= j for i, j in bonds):
                raise ValueError("noncanonical bonds")
            c, water, _ = census(sp, bonds)
            ref, triples = _paths(sp, bonds)
            if not balanced(c, 256, 128) or c != ref or sorted(water) != sorted(triples):
                raise ValueError("frame graph census disagreement")
            if triples and (first is None or t < first[0]):
                first = t, min(triples)
    # This checks the first *exported* event. The driver sees every tick.
    end = record["overview"][-1]["t"]
    ticks = [f["t"] for f in record["overview"]]
    if len(ticks) != (end + 4095) // 4096 + 1 or ticks[:-1] != list(range(0, end, 4096)):
        raise ValueError("wrong overview cadence")
    if first is None:
        if focus:
            raise ValueError("focus never forms a water")
        return
    expected = [t for t in range(first[0] - 128, first[0] + 129, 16) if 0 <= t <= end]
    if focus != first[1] or [f["t"] for f in record["detail"]] != expected:
        raise ValueError("wrong focus or detail cadence")
