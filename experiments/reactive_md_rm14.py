"""RM-14. Capture all admitted fine frames without modifying PEROXIDE.

Run from repo root with PYTHONPATH=src:.  The disposable, deterministic
binary stream contains positions and synchronized R+J in permanent ID
order. The accepted ledger still stores staggered integers. Negative
ticks denote additional post-redraw views at the same position.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Callable, Iterator
from functools import cache
from importlib import import_module
from itertools import chain
from pathlib import Path
from time import process_time
from typing import Any, BinaryIO

from simtheory import ignited as rm10
from simtheory import rm14_core as core
from simtheory import water_census as wc
from simtheory.bond_events import Graph
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import PEROXIDE as law
from simtheory.contracts.reactive_md import blocks
from simtheory.rm14_core import PACKET, PERIODS, REG, SEEDS, TARGET, check, start
from simtheory.rm14_core import validate as validate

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


def run(period: int, seed: int, folder: Path, checkpoint: Path, *, matched: bool = False) -> None:
    tic = process_time()
    if matched:
        limit, tape = core.schedule(folder.parent, period, seed)
        registration, stride, budget = core.MATCH_REG, 2048, 900
    else:
        check(period in PERIODS and seed in SEEDS, "cell")
        limit, tape = TARGET, dict.fromkeys(range(0, TARGET, period), 1500)
        registration, stride, budget = REG, 4096, 985
    evaluate = law.forces
    if matched:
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
    begin = rm10.redraw(gas, f.kick, seed, 0)
    state = law.genesis(sub.Subcycle(8, begin), rm10.BAND)
    a0 = last = state.reference
    p0 = begin.momentum()
    peak = heat = coasts = 0
    recoil = b.ZERO
    trace = hashlib.sha256()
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
                    check(movie.n == t + (t - 1) // period + 1, "movie size")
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
                print(json.dumps(sample, separators=(",", ":")), file=log, flush=True)
                if t % 1024 == 0:
                    rm10.emit(period=period, seed=seed, t=t, cpu=process_time() - tic, trace=trace.hexdigest())
                if t == limit or (t % 256 == 0 and process_time() - tic >= budget):
                    rm10.emit(stopped=t, period=period, seed=seed, cpu=process_time() - tic)
                    return
                if t % period == 0:
                    after = rm10.redraw(end, f.kick, seed, k, kelvin=tape[t])
                    cycle = sub.Subcycle(8, after)
                    value = cycle.numerator(f)
                    heat += last - value
                    recoil = b.plus((recoil,), b.plus((end.momentum(),), (after.momentum(),), -1))[0]
                    check(b.plus((after.momentum(),), (recoil,))[0] == p0, "redraw momentum")
                    check(value + heat == last + a0 - state.reference, "redraw heat")
                    state = law.State(cycle, a0 - heat, rm10.BAND)
                    last = value
                    trace.update(bytes.fromhex(state.root()))
                    previous = (t, after.x, b.plus(after.p, f.kick), f.bonds)
                    movie.put(-t, *previous[1:])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("period", type=int, choices=PERIODS)
    parser.add_argument("seed", type=int, choices=(*SEEDS, core.PILOT, *core.MATCH_SEEDS))
    parser.add_argument("--rm18", action="store_true", help="use the registered matched-temperature design")
    parser.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    args = parser.parse_args()
    run(args.period, args.seed, args.work / f"{args.period}-{args.seed}", args.checkpoint, matched=args.rm18)


if __name__ == "__main__":
    main()
