"""Shared RM-36d/f source attribution from authenticated bond histories.

All annotations are off-ledger. This module never calls a force routine.
"""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from simtheory import mixed_paths as mp

ROOT = Path(__file__).resolve().parents[2] / "runs"
OUT = "2027-01-01_rm36d_"

# Immutable site order in prepare(), with no use of its random streams.
SP = (0, 0) * 22 + (1, 1) * 24 + (3, 1) * 24 + (2, 2) * 8 + (1, 0) * 23 + (2,) * 16 + (1,) * 8
Key = tuple[int, ...]
Row = dict[str, object]
H, O, N, C = range(4)


def check(ok: bool, msg: str) -> None:
    if not ok:
        raise ValueError(msg)


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def read(path: Path, pin: str = "") -> list[dict[str, str]]:
    data = path.read_bytes().replace(b"\r\n", b"\n")
    check(not pin or sha256(data).hexdigest() == pin, f"bad pin {path}")
    return list(csv.DictReader(data.decode().splitlines(), delimiter="\t"))


def group(g: mp.Graph, i: int) -> Key:
    ids: set[int] = set()
    stack = [i]
    while stack:
        u = stack.pop()
        if u not in ids:
            ids.add(u)
            stack.extend(g[u])
    return tuple(sorted(ids))


def atom_names(sp: Key, ids: Iterable[int]) -> str:
    return ",".join(mp.SYMBOLS[sp[i]] + str(i) for i in ids) or "-"


def before(sp: Key, g: mp.Graph, key: Key) -> str:
    return "|".join(atom_names(sp, v) for v in sorted({group(g, i) for i in key}))


@dataclass(frozen=True)
class Pair:
    route: str
    oxygen: int  # O joining C or N
    rest: Key  # IDs required outside the counted product, e.g. O,H for HO2


def reactants(sp: Key, g: mp.Graph, key: Key) -> Pair | None:
    """Exact, disjoint isolated reactants. The donor need not be the H-bearing O."""
    if len(key) == 2:
        n, o = key
        if not g[n] and len(g[o]) == 1:
            (z,) = g[o]
            if g[z] == (o,) and sp[z] in (H, O):
                return Pair("N+OH" if sp[z] == H else "N+O2", o, (z,))
        if not g[o] and len(g[n]) == 1:
            (z,) = g[n]
            if g[z] == (n,) and sp[z] == N:
                return Pair("O+N2", o, (z,))
        return None
    c, a, b = key
    for old, new in ((a, b), (b, a)):
        if g[c] != (old,) or g[old] != (c,):
            continue
        comp = group(g, new)
        tail = tuple(i for i in comp if i != new)
        if not tail:
            return Pair("CO+O(+M)", new, ())
        if len(tail) == 1 and sp[tail[0]] in (H, O):
            return Pair("CO+OH" if sp[tail[0]] == H else "CO+O2", new, tail)
        if (
            len(tail) == 2
            and sorted(sp[j] for j in tail) == [H, O]
            and any(sp[j] == O and len(g[j]) == 2 for j in comp)
        ):
            return Pair("CO+HO2", new, tail)
    return None


def strict(trace: mp.Trace, i: int, key: Key, pair: Pair, stop: int) -> bool:
    ids = set(key + pair.rest)
    if any(v not in ids for g in trace.g[trace.at(stop) : i] for u in ids for v in g[u]):
        return False
    # Exact cofragment at entry. No spectator is inferred for CO+O.
    return not pair.rest or group(trace.g[i], pair.rest[0]) == pair.rest


@dataclass(frozen=True)
class Evidence:
    pair: Pair | None
    stop: int
    h: int
    direct: bool
    free: bool

    @property
    def route(self) -> str:
        if self.pair:
            return self.pair.route
        return "CO+OH" if self.h >= 0 else "other"


def search(trace: mp.Trace, i: int, key: Key, previous_exit: int, fs: int = 5, window: int = mp.LOOK) -> Evidence:
    """Residence must be contiguous even across unrelated graph changes."""
    start = max(previous_exit, trace.t[i] - window)
    need = math.ceil(fs / mp.DT)
    h = -1
    free = False
    pair: Pair | None = None
    stop = until = trace.t[i]
    for j in range(i - 1, -1, -1):
        end = trace.t[j + 1]
        if end <= start:
            break
        left = max(start, trace.t[j])
        g = trace.g[j]
        if len(key) == 3 and h < 0 and mp.hoco(trace.sp, g, (key[0], key[1], key[2])):
            (h,) = set(g[key[1]] + g[key[2]]) - set(key)
        if len(key) == 2:
            if any(g[u] for u in key):
                until = left
            elif until - left >= need:
                free = True
        found = reactants(trace.sp, g, key)
        if found != pair:
            pair, stop = found, end
        if pair and stop - left >= need:
            return Evidence(pair, stop, h, strict(trace, i, key, pair, stop), free)
    return Evidence(None, -1, h, False, free)


def keys(trace: mp.Trace, i: int) -> set[Key]:
    g = trace.g[i]
    out: set[Key] = set(trace.co2[i])
    for n in trace.nitrogen:
        if len(g[n]) == 1:
            (o,) = g[n]
            if trace.sp[o] == O and g[o] == (n,):
                out.add((n, o))
    return out


@dataclass(frozen=True)
class Spell:
    draw: int
    key: Key
    tick: int
    exit: int
    first: int
    episode: int
    route: str
    first_route: str
    evidence: Evidence
    prior: str
    one: str
    ten: str
    long: str

    @property
    def product(self) -> str:
        return "CO2" if len(self.key) == 3 else "NO"

    def active(self, t: int) -> bool:
        return self.tick <= t < self.exit

    def age(self, t: int) -> int:
        return min(t, self.exit - 1) - self.tick

    def row(self, sp: Key) -> Row:
        e = self.evidence
        return dict(
            draw=self.draw,
            product=self.product,
            ids=atom_names(sp, self.key),
            tick=self.tick,
            fs=f"{self.tick * mp.DT:.8f}",
            exit_excl=self.exit,
            first=self.first,
            episode=self.episode,
            route=self.route,
            local=e.pair.route if e.pair else "HOCO" if e.h >= 0 else "other",
            incoming_O=e.pair.oxygen if e.pair else -1,
            rest=atom_names(sp, e.pair.rest) if e.pair else "-",
            stop_excl=e.stop,
            HOCO_H=e.h,
            strict=int(e.direct),
            free_N_O=int(e.free),
            prior=self.prior,
            first_route=self.first_route,
            route1=self.one,
            route10=self.ten,
            route200look=self.long,
            held200="yes" if self.age(mp.END) >= mp.WAIT else "censored" if self.exit > mp.END else "no",
        )


def spells(trace: mp.Trace, draw: int) -> list[Spell]:
    """One sweep over changes, then bounded searches only at entries."""
    starts: dict[Key, int] = {}
    ended: list[tuple[int, Key, int]] = []
    for i, t in enumerate(trace.t):
        now = keys(trace, i)
        check(i > 0 or not now, "nonempty genesis")
        for k in starts.keys() - now:
            ended.append((starts.pop(k), k, t))
        for k in now - starts.keys():
            starts[k] = i
    ended.extend((i, k, mp.END + 1) for k, i in starts.items())
    last: dict[Key, Spell] = {}
    rows: list[Spell] = []
    for i, key, end in sorted(ended):
        t = trace.t[i]
        old = last.get(key)
        cutoff = old.exit if old else 0
        e = search(trace, i, key, cutoff)
        alt = [
            search(trace, i, key, cutoff, 1),
            search(trace, i, key, cutoff, 10),
            search(trace, i, key, cutoff, 5, math.floor(200 / mp.DT)),
        ]
        prior = (old.one, old.ten, old.long) if old else ("",) * 3
        one, ten, long = (a.route if a.pair or not prev else prev for a, prev in zip(alt, prior, strict=True))
        renewed = old is None or e.pair is not None
        item = Spell(
            draw,
            key,
            t,
            end,
            old.first if old else t,
            t if renewed or not old else old.episode,
            e.route if renewed or not old else old.route,
            old.first_route if old else e.route,
            e,
            before(trace.sp, trace.g[i - 1], key),
            one,
            ten,
            long,
        )
        last[key] = item
        rows.append(item)
    return rows


def authenticate(source: Path, row: dict[str, str], draw: int) -> tuple[Path, Row]:
    folder = source / f"law25_{draw}"
    fields: Row = {}
    meta = json.loads((folder / "metadata.json").read_bytes())
    for name in (
        "law",
        "draw",
        "placement",
        "bath",
        "preparation",
        "initial_root",
        "frame_root",
        "root",
        "blocks",
        "tick",
    ):
        check(str(meta[name]) == row[name], f"receipt {name}")
        fields[name] = meta[name]
    check(
        meta["law"] == 25 and meta["draw"] == draw and meta["tick"] == mp.END and meta["blocks"] == mp.END // 8,
        "extent",
    )
    base = 363231 + 1000 * draw
    check([meta[k] for k in ("placement", "bath", "preparation")] == [base, base + 1, base + 2], "seed")
    check(10 * meta["max_residual"] <= meta["den"], "drift")
    for file in ("audit.tsv", "census.tsv", "metadata.json", "starts.jsonl", "links.jsonl"):
        key = Path(file).stem + "_sha256"
        value = digest(folder / file)
        check(value == row[key], f"draw {draw}, {key}")
        fields[key] = value
    fields["peak_eV"] = meta["max_residual"] / meta["den"]
    return folder, fields


def populations(sp: Key, g: mp.Graph) -> Counter[str]:
    """Isolated components for the eight exposure terms."""
    result: Counter[str] = Counter()
    singles = {(O,): "O", (N,): "N", (H, O): "OH", (O, O): "O2", (O, C): "CO", (N, N): "N2"}
    seen: set[int] = set()
    for i in range(len(sp)):
        if i in seen:
            continue
        part = group(g, i)
        seen.update(part)
        types = tuple(sorted(sp[j] for j in part))
        if types in singles:
            result[singles[types]] += 1
        elif types == (H, O, O) and any(sp[j] == O and len(g[j]) == 2 for j in part):
            result["HO2"] += 1
    return result
