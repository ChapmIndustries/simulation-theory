"""Shared RM-14 definitions used by the experiment drivers and analysis.

Moved verbatim from experiments/reactive_md_rm14.py and experiments/rm14_analysis.py
so that experiment scripts do not import each other (AGENTS.md shared-helper rule).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from fractions import Fraction
from itertools import chain
from pathlib import Path
from struct import Struct
from typing import BinaryIO

from simtheory import ignited as rm10
from simtheory import rm9_trace as tr
from simtheory.contracts import reactive_bend as b
from simtheory.bond_events import Graph
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import PEROXIDE as law
from simtheory.contracts.reactive_md import blocks

__all__ = [
    "CHECKPOINT", "LABEL", "ORIGIN", "PACKET", "PERIODS", "PLAN", "PREFIX", "REG", "SEEDS",
    "TARGET", "THRESHOLD", "cell", "check", "history", "law", "line", "start", "validate",
]

REG = "7c68a9b740d2cdc42c048a835a5ee98dd887e99f22060b7e57f5090ecf6856a1"
PLAN = Path("runs/2026-12-29_rm14_REGISTRATION.md")
CHECKPOINT = "43b87b3d5f19e7a257b282bace6cef1dd48180486a0b3ea84761911519e80765"
ORIGIN = "6ca3f0f6578c9d4b34ad71b7bef069ffe40a099048276a78e09fb845dbe64b78"
PERIODS = (256, 1024, 4096)
SEEDS = (291401, 291402, 291403)
TARGET = 16384
PACKET = Struct("<i2304q")
PREFIX = "2026-12-29_rm14_"
LABEL = ("H", "OH", "HO2")
THRESHOLD = -5.213
check = rm10.check


def validate() -> None:
    rm10.check_plan()
    check(hashlib.sha256(PLAN.read_bytes()).hexdigest() == REG, "registration")


def start(checkpoint: Path) -> b.State:
    validate()
    raw = checkpoint.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == CHECKPOINT, "checkpoint digest")
    check(json.loads(raw)["root"] == ORIGIN, "checkpoint root")
    return rm10.initial("ignited", checkpoint)


def line(*values: object) -> str:
    return "\t".join(map(str, values)) + "\n"


def cell(work: Path, p: int, s: int) -> Path:
    return work / f"{p}-{s}"


def history(folder: Path, end: int, digest: str) -> list[tr.Sample]:
    rows: list[tr.Sample] = []
    h = hashlib.sha256()
    with (folder / "graphs").open("rb") as f:
        for data in f:
            t, graph = json.loads(data)
            if t > end:
                break
            h.update(data)
            rows.append((t, tuple((i, j) for i, j in graph)))
    check(h.hexdigest() == digest, "graph digest")
    return rows


# RM-18 uses the same checkpoint, recorder, census, and temperature convention.
MATCH_PLAN = Path("runs/2026-12-30_rm18_REGISTRATION.md")
MATCH_REG = "884c98e26262f4bcba63993bf8528f26ee93406df365fa835ac0dd3d5785ae83"
MATCH_SEEDS = (301801, 301802, 301803)
PILOT = 301800
TRAIN = ((256, PILOT), (1024, PILOT), *((4096, seed) for seed in MATCH_SEEDS))
SCORED = tuple((p, s) for p in PERIODS for s in MATCH_SEEDS)


def check_match() -> None:
    check(hashlib.sha256(MATCH_PLAN.read_bytes()).hexdigest() == MATCH_REG, "RM-18 registration")


def horizon(lengths: list[int]) -> int:
    check(bool(lengths) and min(lengths) >= 4096, "incomplete RM-18")
    return min(8192, min(lengths) // 2048 * 2048)


def pilot_target(p: int, t: int) -> int:
    check(p in (256, 1024) and t > 0 and t % p == 0, "pilot boundary")
    return {256: (3000, 2350), 1024: (2650, 1950)}[p][int(t >= 4096)]


def matched_target(prior: int, anchor: Fraction, pilot: Fraction) -> int:
    return max(500, min(5000, round(prior + anchor - pilot)))


def temperatures(folder: Path, p: int, seed: int) -> list[Fraction]:
    """Read only pre-redraw kinetic samples for calibration, in chronological order."""
    series: list[Fraction] = []
    with (folder / "audit").open() as file:
        for i, row in enumerate(file, 1):
            r = json.loads(row)
            check(r["t"] == i * 128 and type(r["kin"]) is int and r["kin"] > 0, "temperature series")
            if i % 16 == 0:
                check((r["reg"], r["period"], r["seed"]) == (MATCH_REG, p, seed), "wrong calibration")
            series.append(rm10.temp(r["kin"]))
    check(len(series) % 2 == 0 and len(series) <= 64, "partial audit")
    return series


def schedule(work: Path, p: int, seed: int) -> tuple[int, dict[int, int]]:
    """Precompute a fixed temperature tape from independent runs, never live forces."""
    check_match()
    check((p, seed) in SCORED or (p, seed) in TRAIN, "RM-18 cell")
    tape = {0: 1500}
    if (p, seed) in TRAIN:
        for t in range(p, 8192, p):
            tape[t] = 1500 if p == 4096 else pilot_target(p, t)
        return 8192, tape
    samples = {(q, s): temperatures(cell(work, q, s), q, s) for q, s in TRAIN}
    end = horizon([128 * len(xs) for xs in samples.values()])
    for t in range(p, end, p):
        window = slice(t // 128, (t + p) // 128)
        n = p // 128
        a = sum((x for s in MATCH_SEEDS for x in samples[4096, s][window]), Fraction()) / (3 * n)
        b_temp = sum(samples[p, PILOT][window], Fraction()) / n
        tape[t] = matched_target(pilot_target(p, t), a, b_temp)
    return end, tape


def lift(
    frame: b.State, counts: blocks.Ints, seen: list[tuple[b.State, b.Evaluation]]
) -> Iterator[tuple[int, sub.Vecs, sub.Vecs, Graph]]:
    """Invert active-ID compression, including certified free flight."""
    active = tuple(i for i, c in enumerate(counts) if c == 8)
    free = {i: blocks._free(frame.p[i], frame.species[i]) for i, c in enumerate(counts) if c == 1}
    for k, (part, value) in enumerate(seen):
        check(part.tick == frame.tick + k, "clock")
        x = blocks._positions(frame, active, part.x, free, k)
        u = list(frame.p)
        for i, (a, c, d), (j, v, w) in zip(active, part.p, value.kick, strict=True):
            u[i] = a + j, c + v, d + w
        bonds = tuple((active[i], active[j]) for i, j in value.bonds)
        yield part.tick, x, tuple(u), bonds


class Movie:
    def __init__(self, frames: BinaryIO, graphs: BinaryIO):
        self.frames, self.graphs = frames, graphs
        self.fhash, self.ghash = hashlib.sha256(), hashlib.sha256()
        self.graph: Graph | None = None
        self.last = -1
        self.n = 0

    def put(self, t: int, x: sub.Vecs, u: sub.Vecs, bonds: Graph) -> None:
        if t < 0:
            check(-t == self.last and self.graph == bonds, "bath edits")
        else:
            check(t == self.last + 1, "phase gap")
            self.last = t
        raw = PACKET.pack(t, *chain.from_iterable(x), *chain.from_iterable(u))
        self.frames.write(raw)
        self.fhash.update(raw)
        self.n += 1
        if bonds != self.graph:
            row = (json.dumps([t, bonds], separators=(",", ":")) + "\n").encode()
            self.graphs.write(row)
            self.ghash.update(row)
            self.graph = bonds


EQUIP_PLAN = Path("runs/2026-12-30_rm22_REGISTRATION.md")
EQUIP_REG = "5fd4762d768e71668bbd7d251f6a8fce0331b684f51f3ade1d3f419b9cd831a7"
EQUIP_SEEDS = (302201, 302202, 302203)
EQUIP_END = 8192


def check_equip() -> None:
    check(hashlib.sha256(EQUIP_PLAN.read_bytes()).hexdigest() == EQUIP_REG, "RM-22 registration")
