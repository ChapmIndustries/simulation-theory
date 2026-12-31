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
from typing import Any, BinaryIO
from collections.abc import Callable
from functools import cache
from importlib import import_module
from time import process_time

from simtheory import ignited as rm10
from simtheory import rm9_trace as tr
from simtheory import water_census as wc
from simtheory.contracts.heat_bath import SpeciesRadialLaw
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


Row = dict[str, Any]


@cache
def _parameters() -> tuple[int, ...]:
    from simtheory.contracts import reactive_water5 as w

    return (w.R, w.C, w.SIN, w.D, w.KRR, w.K12, w.KTT, w.KRT, *w.reference_jet())


def native_forces(frame: b.State) -> b.Evaluation:
    module = import_module("experiments._rm18")
    return b.Evaluation(*module.evaluate(frame.box, frame.species, frame.x, blocks._tables(), _parameters()))


def observe(
    state: blocks.Boundary, evaluate: Callable[[b.State], b.Evaluation] = law.forces,
) -> tuple[blocks.PeroxideReceipt, list[tuple[b.State, b.Evaluation]]]:
    """Log immutable inputs/results of the unchanged scheduled evaluators."""
    seen: list[tuple[b.State, b.Evaluation]] = []

    class Observer(blocks.PeroxideLaw):
        @staticmethod
        def forces(frame: b.State) -> b.Evaluation:
            value = evaluate(frame)
            seen.append((frame, value))
            return value

    receipt = Observer().audit_block(state)
    check(len(seen) == 9 and receipt.parent == state.root(), "incomplete audit")
    return receipt, seen


def run(period: int, seed: int, folder: Path, checkpoint: Path, *, matched: bool = False,
        target: int = TARGET, equip: bool = False) -> None:
    tic = process_time()
    radial = SpeciesRadialLaw(seed, period) if equip else None
    spacing = radial.stride if radial else period
    tape: dict[int, int]
    if radial:
        check_equip()
        check(not matched and period in PERIODS and seed in EQUIP_SEEDS and target == TARGET, "RM-22 cell")
        limit, tape = EQUIP_END, {}
        registration, stride, budget = EQUIP_REG, 2048, 0
    elif matched:
        limit, tape = schedule(folder.parent, period, seed)
        registration, stride, budget = MATCH_REG, 2048, 900
    else:
        check(period in PERIODS and seed in SEEDS, "cell")
        check(0 < target <= TARGET, "target")
        limit, tape = target, dict.fromkeys(range(0, target, period), 1500)
        registration, stride, budget = REG, 4096, 985
    evaluate = law.forces
    if matched or radial:
        try:
            import_module("experiments._rm18")
        except ModuleNotFoundError as exc:
            if exc.name != "experiments._rm18":
                raise
        else:
            evaluate = native_forces
        rm10.emit(native=evaluate is native_forces, period=period, seed=seed, reg=registration)
    gas = start(checkpoint)
    f = law.forces(gas)
    entry = radial.contact(gas, f.kick) if radial else None
    begin = entry.frame if entry else rm10.redraw(gas, f.kick, seed, 0)
    state = law.genesis(sub.Subcycle(8, begin), rm10.BAND)
    a0 = last = state.reference
    p0 = begin.momentum()
    peak = heat = coasts = 0
    recoil = b.ZERO
    trace = hashlib.sha256()
    species_heat = [0, 0]
    species_recoil = [b.ZERO, b.ZERO]
    if entry:
        check(sub.Subcycle(8, gas).numerator(f) == a0 + sum(entry.heat), "entry energy")
        check(b.plus((p0,), b.plus(entry.recoil[:1], entry.recoil[1:]))[0] == gas.momentum(), "entry recoil")
        trace.update(entry.digest)
    genesis = state.root()
    folder.mkdir(parents=True, exist_ok=False)
    with (
        (folder / "frames").open("xb") as frames,
        (folder / "graphs").open("xb") as graphs,
        (folder / "audit").open("x") as log,
    ):
        movie = Movie(frames, graphs)
        movie.put(0, begin.x, b.plus(begin.p, f.kick), f.bonds)
        previous = (0, begin.x, b.plus(begin.p, f.kick), f.bonds)
        for k in range(1, limit // 8 + 1):
            receipt, views = observe(state, evaluate)
            if k == 1 or k % 512 == 0:
                if evaluate is native_forces:
                    replay, originals = observe(state)
                    check(receipt == replay and views == originals, "native PEROXIDE replay")
                else:
                    check(receipt == law.audit_block(state), "PEROXIDE replay")
            check(receipt.energies[0] == last, "energy discontinuity")
            trace.update(bytes.fromhex(receipt.root()))
            coasts += receipt.counts.count(1)
            peak = max(peak, max(abs(a + heat - a0) for a in receipt.energies))
            last = receipt.energies[-1]
            phases = lift(state.cycle.frame, receipt.counts, views)
            check(next(phases) == previous, "active ID expansion")
            for previous in phases:
                movie.put(*previous)
            state = receipt.state
            end = state.cycle.frame
            t = 8 * k
            check(state.height == k and end.species == gas.species and end.box == gas.box, "identity")
            check(previous[0] == t and previous[1] == end.x, "endpoint")
            check(b.plus((end.momentum(),), (recoil,))[0] == p0, "momentum")
            check(state.reference + heat == a0 and 10 * peak <= law.DEN, "band")
            if t % 128 == 0:
                f = law.forces(end)
                check(previous == (t, end.x, b.plus(end.p, f.kick), f.bonds), "full stencil")
                check(state.cycle.numerator(f) == last, "energy")
                kin = state.cycle.numerator(f, True) - f.potential * blocks.FACTOR
                counts = wc.census(end.species, f.bonds)[0]
                check(wc.balanced(counts, 256, 128), "inventory")
                sample: Row = dict(t=t, kin=kin, counts=counts)
                if matched:
                    sample["target"] = tape[(t - 1) // period * period]
                if t % stride == 0:
                    check(movie.n == t + (t - 1) // spacing + 1, "movie size")
                    sample.update(
                        reg=registration,
                        period=period,
                        seed=seed,
                        genesis=genesis,
                        root=state.root(),
                        trace=trace.hexdigest(),
                        frames=movie.fhash.hexdigest(),
                        graphs=movie.ghash.hexdigest(),
                        a0=a0,
                        last=last,
                        heat=heat,
                        recoil=recoil,
                        peak=peak,
                        coasts=coasts,
                    )
                    if radial and entry:
                        sample.update(species_heat=species_heat, species_recoil=species_recoil,
                                      entry_heat=entry.heat, entry_recoil=entry.recoil,
                                      entry_digest=entry.digest.hex(), spacing=spacing)
                print(json.dumps(sample, separators=(",", ":")), file=log, flush=True)
                if t % 1024 == 0:
                    rm10.emit(period=period, seed=seed, t=t, cpu=process_time() - tic, trace=trace.hexdigest())
                if t == limit or (budget and t % 256 == 0 and process_time() - tic >= budget):
                    rm10.emit(stopped=t, period=period, seed=seed, cpu=process_time() - tic)
                    return
            if t % spacing == 0:
                if radial:
                    # The lifted view carries the exact co-located J even for
                    # certified free atoms, where it is zero. Reconstruct it
                    # and reuse the last potential (inactive atoms are free).
                    j = b.plus(previous[2], end.p, -1)
                    f = b.Evaluation(views[-1][1].potential, j, previous[3])
                    check(state.cycle.numerator(f) == last, "contact stencil")
                    exchange = radial.contact(end, j)
                    after = exchange.frame
                    trace.update(exchange.digest)
                    for e in (b.H, b.O):
                        species_heat[e] += exchange.heat[e]
                        species_recoil[e] = b.plus((species_recoil[e],), (exchange.recoil[e],))[0]
                else:
                    after = rm10.redraw(end, f.kick, seed, k, kelvin=tape[t])
                cycle = sub.Subcycle(8, after)
                value = cycle.numerator(f)
                heat += last - value
                recoil = b.plus((recoil,), b.plus((end.momentum(),), (after.momentum(),), -1))[0]
                check(b.plus((after.momentum(),), (recoil,))[0] == p0, "redraw momentum")
                check(value + heat == last + a0 - state.reference, "redraw heat")
                if radial:
                    check(sum(species_heat) == heat, "species heat")
                    check(b.plus(species_recoil[:1], species_recoil[1:])[0] == recoil, "species recoil")
                state = law.State(cycle, a0 - heat, rm10.BAND)
                last = value
                trace.update(bytes.fromhex(state.root()))
                previous = (t, after.x, b.plus(after.p, f.kick), f.bonds)
                movie.put(-t, *previous[1:])
