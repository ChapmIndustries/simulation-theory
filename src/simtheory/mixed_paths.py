"""Read-only per-phase graph audit for RM-36 and RM-36b. See runs/2026-12-31_rm36b.md."""

from __future__ import annotations

import json
import math
from bisect import bisect_right
from collections.abc import Iterator
from pathlib import Path

from simtheory import qct
from simtheory.contracts import reactive_bend as b

DT = qct.DT
WAIT = math.ceil(200 / DT)
LOOK = math.floor(50 / DT)
END = 786432
PERIOD = 2048
SYMBOLS = "HONC"
STEM = "2026-12-31_rm36b_"
Graph = tuple[tuple[int, ...], ...]
Triple = tuple[int, int, int]
Source = tuple[str, int, int, int]  # reactants, CO oxygen, incoming oxygen, cofragment


def check(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def adjacency(n: int, edges: tuple[b.Edge, ...]) -> Graph:
    rows: list[list[int]] = [[] for _ in range(n)]
    for i, j in edges:
        check(0 <= i < j < n, "edge ids")
        rows[i].append(j)
        rows[j].append(i)
    return tuple(tuple(sorted(row)) for row in rows)


def product(sp: tuple[int, ...], g: Graph, c: int) -> Triple | None:
    if len(g[c]) == 2:
        a, d = g[c]
        if sp[a] == sp[d] == 1 and set(g[a] + g[d]) <= {c, a, d}:
            return c, a, d
    return None


def precursor(sp: tuple[int, ...], g: Graph, key: Triple) -> Source | None:
    c, a, d = key
    for old, new in ((a, d), (d, a)):
        if g[c] != (old,) or g[old] != (c,):
            continue
        if not g[new]:
            return "CO+O", old, new, -1
        if len(g[new]) == 1:
            other = g[new][0]
            if g[other] == (new,) and sp[other] in (0, 1):
                return ("CO+OH" if sp[other] == 0 else "CO+O2"), old, new, other
    return None


def hoco(sp: tuple[int, ...], g: Graph, key: Triple) -> bool:
    c, a, d = key
    extra = set(g[a] + g[d]) - set(key)
    if g[c] != (a, d) or len(extra) != 1:
        return False
    h = next(iter(extra))
    return sp[h] == 0 and set(g[h]) <= {a, d}


class Trace:
    def __init__(self, sp: tuple[int, ...], ticks: list[int], graphs: list[Graph]):
        check(bool(ticks) and len(ticks) == len(graphs) and ticks[0] == 0 and ticks[-1] <= END, "trace times")
        check(all(a < d for a, d in zip(ticks, ticks[1:])), "time order")
        self.sp, self.t, self.g = sp, ticks, graphs
        self.carbons = [i for i, s in enumerate(sp) if s == 3]
        self.nitrogen = [i for i, s in enumerate(sp) if s == 2]
        self.co2 = [{k for c in self.carbons if (k := product(sp, g, c))} for g in graphs]

    def at(self, tick: int) -> int:
        return bisect_right(self.t, tick) - 1

    def history(self, i: int) -> Iterator[tuple[int, int, Graph]]:
        cutoff = max(0, self.t[i] - LOOK)
        for j in range(i - 1, -1, -1):
            if self.t[j + 1] <= cutoff:
                break
            yield max(cutoff, self.t[j]), self.t[j + 1], self.g[j]

    def source(self, i: int, key: Triple, fs: int) -> tuple[Source, int, bool]:
        last = None
        stop = 0
        via = False
        for start, end, g in self.history(i):
            via |= hoco(self.sp, g, key)
            candidate = precursor(self.sp, g, key)
            if candidate != last:
                last, stop = candidate, end
            if candidate and stop - start >= math.ceil(fs / DT):
                return candidate, stop, via
        return ("multi-body", -1, -1, -1), -1, via

    def partners(self, g: Graph, atom: int, exclude: int = -1) -> str:
        return ",".join(SYMBOLS[self.sp[k]] + str(k) for k in g[atom] if k != exclude) or "-"

    def lost(self, i: int, atom: int, c: int) -> str:
        for j in range(i - 1, -1, -1):
            partners = self.partners(self.g[j], atom, c)
            if partners != "-":
                return f"{partners}@{self.t[j + 1] - 1}"
        return "-"

    def entries(self) -> list[dict[str, object]]:
        rows: list[dict[str, object]] = []
        origin: dict[Triple, tuple[str, int]] = {}
        carbon: dict[int, tuple[str, int]] = {}
        for i in range(1, len(self.t)):
            t = self.t[i]
            prev = self.g[i - 1]
            for key in sorted(self.co2[i] - self.co2[i - 1]):
                c, a, d = key
                (src, old, new, other), stop, via = self.source(i, key, 5)
                route = "HOCO" if via else src
                parent, first = origin.setdefault(key, (route, t))
                entrance, born = carbon.setdefault(c, (route, t))
                past = self.g[self.at(max(0, t - math.ceil(20 / DT)))]
                sites = set(key)
                while True:
                    expanded = sites | {j for atom in sites for j in past[atom]}
                    if expanded == sites:
                        break
                    sites = expanded
                end = next((self.t[j] for j in range(i + 1, len(self.t)) if key not in self.co2[j]), END + 1)
                lag = t + WAIT
                cont = "0" if end <= lag and end <= END else "1" if lag <= END else "NA"
                rows.append(
                    dict(
                        tick=t,
                        fs=t * DT,
                        C=c,
                        O1=a,
                        O2=d,
                        C_before=self.partners(prev, c),
                        O1_before=self.partners(prev, a),
                        O2_before=self.partners(prev, d),
                        O1_previous_nonC=self.lost(i, a, c),
                        O2_previous_nonC=self.lost(i, d, c),
                        connected_20fs_before="|".join(
                            f"{SYMBOLS[self.sp[z]]}{z}={self.partners(past, z)}" for z in sorted(sites)
                        ),
                        first_C=int(t == born),
                        C_first_route=entrance,
                        delta_CO2=len(self.co2[i]) - len(self.co2[i - 1]),
                        first=int(first == t),
                        first_tick=first,
                        first_route=parent,
                        route=route,
                        precursor=src,
                        CO_O=old,
                        incoming_O=new,
                        partner=other,
                        separated_until_excl=stop,
                        via_HOCO=int(via),
                        src_1fs=self.source(i, key, 1)[0][0],
                        src_10fs=self.source(i, key, 10)[0][0],
                        exit_excl=end,
                        continuous_200fs=cont,
                        at_200fs=int(key in self.co2[self.at(lag)]) if lag <= END else "NA",
                        draws_to_200fs=min(lag - 1, END - 1) // PERIOD - (t - 1) // PERIOD,
                        final_triple=int(key in self.co2[-1]),
                        final_C=int(any(k[0] == c for k in self.co2[-1])),
                        final_spell=int(end > END),
                    )
                )
        return rows

    def nitrogen_events(self) -> list[dict[str, object]]:
        """Require N + O2, then NO + free O with no outside bonds between."""
        rows: list[dict[str, object]] = []
        credited: dict[tuple[int, int, int], int] = {}
        for i, g in enumerate(self.g[1:], 1):
            for n in self.nitrogen:
                if len(g[n]) != 1:
                    continue
                o = g[n][0]
                if self.sp[o] != 1 or g[o] != (n,):
                    continue
                prev = self.g[i - 1]
                if (
                    prev[n] == (o,)
                    and prev[o] == (n,)
                    and not any(self.sp[z] == 1 and prev[z] and not g[z] for z in range(len(g)))
                ):
                    continue
                partner = -1
                stop = -1
                for start, end, old in self.history(i):
                    candidate = old[o][0] if not old[n] and len(old[o]) == 1 else -1
                    if candidate < 0 or self.sp[candidate] != 1 or old[candidate] != (o,) or g[candidate]:
                        partner = -1
                        continue
                    if candidate != partner:
                        partner, stop = candidate, end
                    if stop - start < math.ceil(5 / DT):
                        continue
                    ids = {n, o, partner}
                    if any(set(p[u]) - ids for p in self.g[self.at(stop) : i] for u in ids):
                        break
                    key = n, min(o, partner), max(o, partner)
                    if stop <= credited.get(key, -1):
                        break
                    credited[key] = self.t[i]
                    rows.append(dict(tick=self.t[i], N=n, NO_O=o, free_O=partner, separated_until_excl=stop))
                    break
        return rows


def read(path: Path, sp: tuple[int, ...]) -> Trace:
    ticks: list[int] = []
    gs: list[Graph] = []
    with path.open() as stream:
        for line in stream:
            t, edges = json.loads(line)
            ticks.append(t)
            gs.append(adjacency(len(sp), tuple((i, j) for i, j in edges)))
    return Trace(sp, ticks, gs)
