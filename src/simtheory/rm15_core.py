"""Shared RM-15 QCT helpers: launch, integrate, raw-row schema and the raw-row reader.

Moved verbatim from experiments/reactive_md_rm15.py and experiments/rm15_score.py so
later campaigns (RM-20 and on) import a library instead of another experiment script
(AGENTS.md). The native stepper is still loaded lazily from experiments._qct.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from collections import defaultdict
from functools import cache
from importlib import import_module
from pathlib import Path
from random import Random
from typing import Any, NamedTuple

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub

ROOT = Path("runs/2026-12-29_rm15")
ROOT17 = Path("runs/2026-12-30_rm17")
WAIT = math.ceil(200 / qct.DT)
LIMIT = math.floor(300 / qct.DT)
CHANNELS = ((1,), (2,), (3, 7), (4, 5), (6,))
RAW = "law case T index b E ticks status contact close seen separated valid best1 best2 runs1 runs2 common dE".split()
WITH_DIGEST = [*RAW, "start_sha256"]
PAIRED = {89: (8, 9), 910: (9, 10), 911: (9, 11)}
COMMON = RAW.index("common")
Job = tuple[int, int, int, int, int]
Row = tuple[int | float, ...]
OutputRow = tuple[int | float | str, ...]


@cache
def tables() -> tuple[Any, ...]:
    return tuple(b.table(i) for i in range(3))


def force(law: int, state: b.State) -> b.Evaluation:
    if law in (12, 13):
        from simtheory.contracts.reactive_md import ho2oh
        return ho2oh.forces(state, well_only=law == 13)
    if law == 14:
        raise ValueError("use SPIN_WEIGHTED.forces(frame, spin) with the recorded label")
    if law == 6:
        return state.forces()
    if law == 11:
        return md.COUPLED.forces(state)
    if law == 10:
        return md.TRANSFER_SADDLE.forces(state)
    return (md.ATCT if law == 8 else md.TRANSFER).forces(state)


def advance(law: int, case: int, state: b.State, mode: int = 0) -> tuple[Any, ...]:
    if state.species != qct.SP[case] or state.box != qct.BOX or law not in (6, 8, 9, 10, 11, 12, 13):
        raise ValueError("invalid trajectory")
    return tuple(import_module("experiments._qct").run(law, case, state.x, state.p, mode, WAIT, LIMIT, tables()))


def launch(law: int, case: int, t: int, i: int) -> tuple[b.State, float, float]:
    seed = ((1520261229 * 10000 + t) * 8 + case) * 10000000 + i
    return qct.sample(law, case, t, seed, qct.RADIUS[case])


def initial_state(st: b.State) -> tuple[str, str]:
    """XD encoding. Hash compact ASCII plus LF, including the staggered R in atom order.

    The second return value is the same JSON without its record terminator.
    Keep law and sampling metadata in the key, separate from the physical state.
    """
    text = json.dumps([8, st.box, st.tick, st.species, st.x, st.p], separators=(",", ":"))
    return hashlib.sha256((text + "\n").encode("ascii")).hexdigest(), text


def check_digest(value: str) -> None:
    if not re.fullmatch("[0-9a-f]{64}", value):
        raise ValueError("invalid start_sha256")


def _integrate(law: int, case: int, t: int, i: int, st: b.State, impact: float, energy: float) -> Row:
    *obs, x, p = advance(law, case, st)
    final = b.State(st.box, st.species, x, p, obs[0])
    if st.momentum() != final.momentum():
        raise ArithmeticError("momentum")

    def cross(frame: b.State) -> int:
        return sub.Subcycle(8, frame).numerator(force(law, frame))

    de = (cross(final) - cross(st)) / md.ADAPTIVE.DEN
    return (law, case, t, i, impact, energy, *obs, de)


def one(law: int, case: int, t: int, i: int) -> Row:
    return _integrate(law, case, t, i, *launch(law, case, t, i))



def wilson(h: int, n: int) -> tuple[float, float]:
    if not 0 <= h <= n or n <= 0:
        raise ValueError("counts")
    z = 1.959963984540054
    center = h + z * z / 2
    half = z * math.sqrt(h * (1 - h / n) + z * z / 4)
    return ((center - half) / (n + z * z) if h else 0.0, (center + half) / (n + z * z) if h < n else 1.0)


def scale(c: int, t: int) -> float:
    return math.pi * qct.RADIUS[c] ** 2 * qct.mean_speed(c, t) * 1e-9


class Observation(NamedTuple):
    impact: float
    energy: float
    ticks: int
    status: int
    contact: int
    close: int
    seen: int
    separated: int
    valid: int
    best1: int
    best2: int
    runs1: int
    runs2: int
    common: int
    drift: float


def check19(c: int, t: int, i: int, ob: Observation) -> None:
    """Check the frozen launch prefix independently of the paired equality test."""
    rng = Random(((1520261229 * 10000 + t) * 8 + c) * 10000000 + i)
    assert ob.impact == qct.RADIUS[c] * math.sqrt(rng.random()), "wrong seed or disk"
    assert ob.energy == -qct.KB * t * (math.log(1 - rng.random()) + math.log(1 - rng.random())), "wrong energy"
    assert ob.common in (0, 1) and ob.status in range(4)
    assert 0 < ob.ticks and -1 <= ob.contact <= min(ob.ticks, 10 * LIMIT)
    assert ob.close == -1 or 0 <= ob.contact <= ob.close <= ob.ticks
    assert ob.contact >= 0 or not ob.seen
    assert (ob.status == 1) == bool(ob.valid & 126)  # #7 residence can coexist with later exchange
    if ob.status == 0:
        assert ob.ticks % 16 == 0
    elif ob.status == 3:
        assert ob.contact == -1 and ob.ticks == 10 * LIMIT
    else:
        assert ob.contact >= 0 and (WAIT if ob.status == 1 else LIMIT) <= ob.ticks - ob.contact <= LIMIT + WAIT
    if c == 3:
        assert ob.valid in (0, 1 << 4, 1 << 5), "nonexclusive branches"
    for j, (best, runs) in enumerate(((ob.best1, ob.runs1), (ob.best2, ob.runs2))):
        if j >= len(CHANNELS[c]):
            assert best == runs == 0
            continue
        ch = CHANNELS[c][j]
        assert 0 <= runs <= ob.ticks and 0 <= best <= ob.ticks
        assert ch == 7 or best <= WAIT
        assert (runs > 0) == bool(ob.separated & (1 << ch))
        assert not best or runs > 0


def read(path: Path, plan: Path, *, coupled: bool = False) -> dict[tuple[int, int, int], list[Observation]]:
    if not __debug__:
        raise RuntimeError("coverage checks require assertions")
    rows: dict[tuple[int, int, int], dict[int, Observation]] = defaultdict(dict)
    digests: dict[tuple[int, int, int, int], str] = {}
    with path.open() as f:
        it = csv.reader(f, delimiter="\t")
        header = next(it)
        assert header in (RAW, WITH_DIGEST)
        for row in it:
            assert len(row) == len(header)
            law, c, t, i = map(int, row[:4])
            if header == WITH_DIGEST:
                digest = row.pop()
                check_digest(digest)
                digests[law, c, t, i] = digest
            g = rows[law, c, t]
            assert i not in g
            ob = Observation._make((float(row[4]), float(row[5]), *map(int, row[6:-1]), float(row[-1])))
            assert 0 <= c < len(CHANNELS) and 0 <= ob.impact <= qct.RADIUS[c] and ob.energy >= 0
            assert math.isfinite(ob.energy) and math.isfinite(ob.drift)
            assert not ob.seen & ~sum(1 << ch for ch in CHANNELS[c])
            assert not (ob.valid & ~ob.separated or ob.separated & ~ob.seen)
            for j, ch in enumerate(CHANNELS[c]):
                assert bool(ob.valid & (1 << ch)) == ((ob.best1, ob.best2)[j] >= WAIT)
            if coupled:
                check19(c, t, i, ob)
            g[i] = ob
    expected: dict[tuple[int, int, int], set[int]] = defaultdict(set)
    for line in plan.read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        code, c, t, start, n, chunk = map(int, line.split())
        assert n > 0 and chunk > 0 and 0 <= start < start + n <= 10_000_000
        for law in {89: (8, 9), 910: (9, 11 if coupled else 10)}.get(code, (code,)):
            indices = expected[law, c, t]
            window = range(start, start + n)
            assert indices.isdisjoint(window), "overlapping plan"
            indices.update(window)
    assert rows.keys() == expected.keys(), "group coverage"
    for key, g in rows.items():
        assert g.keys() == expected[key], "index coverage"
        law, c, t = key
        if law in (10, 11) or (law == 9 and (8, c, t) in rows):
            control = rows[9 if law == 11 else law - 1, c, t]
            assert g.keys() == control.keys(), "unmatched seeds"
            for i, ob in g.items():
                twin = control[i]
                assert (ob.impact, ob.energy) == (twin.impact, twin.energy), "unmatched launches"
                if coupled:
                    assert ob.common == twin.common, "inconsistent shared-path flag"
                if digests:
                    assert digests[law, c, t, i] == digests[9 if law == 11 else law - 1, c, t, i], "unmatched starts"
                if twin.common:
                    assert ob == twin
    return {k: [v[i] for i in sorted(v)] for k, v in rows.items()}


Campaign = dict[tuple[int, int, int], list[Observation]]
