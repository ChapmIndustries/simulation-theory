"""Off-ledger RM-9 R contact and identity audit. Feed the compiled reach reader once."""

from __future__ import annotations

import json
import math
import subprocess
import sys
from bisect import bisect_left
from collections import Counter
from collections.abc import Iterable
from functools import lru_cache
from pathlib import Path

import numpy as np

from simtheory import water_census as wc
from simtheory.bond_events import Elements, Graph
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_bend import Q, Edge
from simtheory.rm9_trace import DT, END, HOLD, PREFIX, Timeline, check, data, hold_graphs, line

Delta = tuple[int, ...]


def interaction(points: tuple[Delta, ...]) -> int:
    """Frozen O-H + H-H potential difference in isolation, in 1/U eV."""
    edges = b.neighbours(24 * Q, points)
    separate = {e: r for e, r in edges.items() if e in ((0, 1), (2, 3))}
    sp = (1, 0, 0, 0)
    return b.potential(sp, edges) - b.potential(sp, separate)


def diff(a: Iterable[int], b: Iterable[int]) -> Delta:
    return tuple((int(u) - int(v) + 12 * Q) % (24 * Q) - 12 * Q for u, v in zip(a, b, strict=True))


def dot(a: Delta, b: Delta) -> int:
    return sum(x * y for x, y in zip(a, b, strict=True))


def norm2(a: Delta) -> int:
    return dot(a, a)


def angle(a: Delta, b: Delta) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, dot(a, b) / math.sqrt(norm2(a) * norm2(b))))))


@lru_cache(maxsize=128)
def partners(g: Graph) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = {}
    for i, j in g:
        adj.setdefault(i, set()).add(j)
        adj.setdefault(j, set()).add(i)
    return adj


def isolated(g: Graph, i: int, j: int) -> bool:
    adj = partners(g)
    return adj.get(i) == {j} and adj.get(j) == {i}


def oxygen(sp: Elements, g: Graph, o: int) -> tuple[str, int]:
    adj = partners(g)
    seen = {o}
    ids = [o]
    for i in ids:
        for j in adj.get(i, ()):
            if j not in seen:
                ids.append(j)
                seen.add(j)
    if len(ids) == 1:
        return "O", -1
    if len(ids) == 2:
        return ("O2", -1) if sp[ids[1]] else ("OH", ids[1])
    local = tuple((k, ids.index(j)) for k, i in enumerate(ids) for j in adj[i] if j > i)
    counts, _, other = wc.census(tuple(sp[i] for i in ids), local)
    return ("other" if other else wc.LABELS[counts.index(1)]), -1


def outages(tl: Timeline, pairs: list[Edge]) -> dict[Edge, list[tuple[int, int]]]:
    """Maximal intervals missing the exact isolated pair, inclusive endpoints."""
    out: dict[Edge, list[tuple[int, int]]] = {p: [] for p in pairs}
    active: dict[Edge, int] = {}
    for t, g in zip(tl.ticks, tl.graphs, strict=True):
        for p in pairs:
            if not isolated(g, *p):
                active.setdefault(p, t)
            elif p in active:
                out[p].append((active.pop(p), t - 1))
    for p, t in active.items():
        out[p].append((t, END))
    return out


def read_near(directory: Path, binary: str, pairs: list[Edge], oxy: list[int]) -> Path:
    path = directory / "old-R/hold.xyz64"
    check(path.stat().st_size == (END - HOLD + 1) * 384 * 24)
    request = "".join(f"{i} {j}\n" for i, j in [*pairs, *((o, -1) for o in oxy)])
    tmp = directory / "near"
    with tmp.open("wb") as stream:
        subprocess.run([binary, str(path), str(HOLD), str(END)], input=request.encode(), stdout=stream, check=True)
    return tmp


def main(root: Path, binary: str) -> None:
    sp, snaps = data("R")
    pairs = [(i, j) for i, j in snaps[HOLD] if not (sp[i] or sp[j]) and isolated(snaps[HOLD], i, j)]
    check(len(pairs) == 77 and all(isolated(g, *p) for t, g in snaps.items() if t >= HOLD for p in pairs))
    oxy = [i for i, s in enumerate(sp) if s]
    tl = hold_graphs(root, "R")
    for t, g in snaps.items():
        if t >= HOLD:
            check(tl.at(t) == g)
    spans = outages(tl, pairs)
    near = read_near(root, binary, pairs, oxy)
    xyz = np.memmap(root / "old-R/hold.xyz64", dtype="<i8", mode="r", shape=(END - HOLD + 1, 384, 3))
    for f in json.loads(Path(PREFIX + "R.json").read_bytes())["overview"]:
        if f["t"] >= HOLD:
            expected = np.rint(xyz[f["t"] - HOLD] * 1000 / Q).astype(np.int64) % 24000
            check(np.array_equal(expected, f["x"]))

    # Incident graph at the final exterior tick, not after the attacking H enters.
    records: dict[Edge, Counter[str]] = {p: Counter() for p in pairs}
    oh_min: dict[Edge, int] = {}
    overall: dict[str, Counter[str]] = {}
    overlap: dict[Edge, set[int]] = {p: set() for p in pairs}
    by_start = {p: [u for u, _ in spans[p]] for p in pairs}
    detail = [
        line(
            "pair",
            "o",
            "pre",
            "spectator",
            "first",
            "last",
            "closest",
            "attacked",
            "OH_A",
            "HH_A",
            "OHH_deg",
            "HOH_deg",
            "HH_outage",
            "new_OH_edge",
            "same_at_exit",
            "same_plus64",
            "same_at_min",
            "frozen_interaction_eV",
        )
    ]
    with near.open() as rows:
        for row in rows:
            i, j, o, u, v, t, h = map(int, row.split())
            p = i, j
            check(HOLD <= u <= t <= v <= END and h in p)
            lo, hi = max(HOLD, u - 1), min(END, v + 1)
            before = tl.at(lo)
            name, other = oxygen(sp, before, o)
            r = records[p]
            r["all"] += 1
            if u == HOLD or v == END:
                name = "censored"
            elif not isolated(before, i, j):
                name = "nonpair"
            r[name] += 1
            c = overall.setdefault(name, Counter())
            c["episodes"] += 1
            c["ticks"] += v - u + 1
            k = bisect_left(by_start[p], u)
            if k and spans[p][k - 1][1] >= u:
                k -= 1
            missed = False
            while k < len(spans[p]) and spans[p][k][0] <= v:
                overlap[p].add(k)
                k += 1
                missed = True
            c["break"] += int(missed)
            if name not in ("O", "OH"):
                continue
            coords = xyz[t - HOLD]
            arm, hh = diff(coords[o], coords[h]), diff(coords[i + j - h], coords[h])
            d = norm2(arm)
            check(d * 25 < (9 * Q) ** 2 and d <= norm2(diff(coords[o], coords[i + j - h])))
            for cutoff in (170, 160, 155, 150, 149, 140, 130):
                c[f"lt{cutoff}"] += 10000 * d < (cutoff * Q) ** 2
            align = dot(arm, hh) < 0 and 4 * dot(arm, hh) ** 2 >= 3 * d * norm2(hh)
            c["aligned"] += align
            c["aligned_lt160"] += align and 10000 * d < (160 * Q) ** 2
            new_edge = any(
                bool(partners(tl.at(a)).get(o, set()) & {i, j})
                for a in [u, *tl.ticks[bisect_left(tl.ticks, u + 1) : bisect_left(tl.ticks, v + 1)]]
            )
            c["new_edge"] += new_edge
            bend = "."
            energy = "."
            at_min = isolated(tl.at(t), i, j) and oxygen(sp, tl.at(t), o) == (name, other)
            c["same_at_min"] += at_min
            if name == "OH":
                points = tuple(tuple(map(int, coords[a])) for a in (o, other, h, i + j - h))
                energy = f"{interaction(points) / b.U:.7f}"
                oh_min[p] = min(oh_min.get(p, d), d)
                bend_angle = angle(diff(coords[other], coords[o]), diff(coords[h], coords[o]))
                bend = f"{bend_angle:.3f}"
                good = align and 85 <= bend_angle <= 125
                r["aligned"] += align
                r["both"] += good
                c["both"] += good
                c["both_lt160"] += good and 10000 * d < (160 * Q) ** 2
                r["deep"] += 10000 * d < (150 * Q) ** 2
            returns = []
            for tick, label in ((hi, "exit"), (hi + 64, "plus64")):
                if tick > END:
                    returns.append(".")
                    c["censored_" + label] += 1
                else:
                    g = tl.at(tick)
                    same = isolated(g, i, j) and oxygen(sp, g, o) == (name, other)
                    returns.append(str(int(same)))
                    c[label] += same
                    r[name + "_" + label] += same
            detail.append(
                line(
                    f"{i}-{j}",
                    o,
                    name,
                    other,
                    u,
                    v,
                    t,
                    h,
                    f"{math.sqrt(d) / Q:.7f}",
                    f"{math.sqrt(norm2(hh)) / Q:.7f}",
                    f"{angle(arm, hh):.3f}",
                    bend,
                    int(missed),
                    int(new_edge),
                    *returns,
                    int(at_min),
                    energy,
                )
            )
    Path(PREFIX + "radicals.tsv").write_text("".join(detail))
    ledger = [
        line(
            "pair",
            "absences",
            "ticks",
            "longest",
            "all_O",
            "O",
            "OH",
            "O2",
            "HO2",
            "H2O",
            "other",
            "OH_min_A",
            "OH_lt1.5",
            "OH_aligned",
            "OH_both",
            "OH_same_exit",
            "OH_same_plus64",
        )
    ]
    breaks = [
        line("pair", "from", "through", "ticks", "reason_first", "HH_A_first", "HH_A_max", "O_support", "alternate")
    ]
    for p in pairs:
        i, j = p
        durations = [b - a + 1 for a, b in spans[p]]
        r = records[p]
        smallest = f"{math.sqrt(oh_min[p]) / Q:.7f}" if p in oh_min else "."
        ledger.append(
            line(
                f"{i}-{j}",
                len(durations),
                sum(durations),
                max(durations, default=0),
                r["all"],
                r["O"],
                r["OH"],
                r["O2"],
                r["HO2"],
                r["H2O"],
                r["other"] + r["censored"] + r["nonpair"],
                smallest,
                r["deep"],
                r["aligned"],
                r["both"],
                r["OH_exit"],
                r["OH_plus64"],
            )
        )
        for k, (u, v) in enumerate(spans[p]):
            ds = [norm2(diff(f[i], f[j])) for f in xyz[u - HOLD : v - HOLD + 1]]
            why = "extra" if p in tl.at(u) else ("radius" if 100 * ds[0] >= (11 * Q) ** 2 else "order")
            alternate = any(
                (partners(tl.at(t)).get(i, set()) - {j}) or (partners(tl.at(t)).get(j, set()) - {i})
                for t in range(u, v + 1)
            )
            breaks.append(
                line(
                    f"{i}-{j}",
                    u,
                    v,
                    v - u + 1,
                    why,
                    f"{math.sqrt(ds[0]) / Q:.7f}",
                    f"{math.sqrt(max(ds)) / Q:.7f}",
                    int(k in overlap[p]),
                    int(alternate),
                )
            )
    Path(PREFIX + "H2.tsv").write_text("".join(ledger))
    Path(PREFIX + "outages.tsv").write_text("".join(breaks))
    lengths = [v - u + 1 for p in pairs for u, v in spans[p]]
    print(
        "pairs ever absent",
        sum(bool(v) for v in spans.values()),
        "episodes",
        len(lengths),
        "ticks",
        sum(lengths),
        "max fs",
        1000 * DT * max(lengths, default=0),
    )
    print(
        "pairs exposed",
        {s: sum(r[s] > 0 for r in records.values()) for s in ("all", "O", "OH", "aligned", "both", "deep")},
    )
    for key, stats in sorted(overall.items()):
        print(key, dict(stats))


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
