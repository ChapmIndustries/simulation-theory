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
from collections.abc import Callable
from functools import cache
from importlib import import_module
from pathlib import Path
from time import process_time
from typing import Any

from simtheory import ignited as rm10
from simtheory import rm14_core as core
from simtheory import water_census as wc
from simtheory.contracts.heat_bath import SpeciesRadialLaw
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import PEROXIDE as law
from simtheory.contracts.reactive_md import blocks
from simtheory.rm14_core import PACKET, PERIODS, REG, SEEDS, TARGET, Movie, check, lift, start  # noqa: F401 (re-export)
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


def run(period: int, seed: int, folder: Path, checkpoint: Path, *, matched: bool = False,
        target: int = TARGET, equip: bool = False) -> None:
    tic = process_time()
    radial = SpeciesRadialLaw(seed, period) if equip else None
    spacing = radial.stride if radial else period
    tape: dict[int, int]
    if radial:
        core.check_equip()
        check(not matched and period in PERIODS and seed in core.EQUIP_SEEDS and target == TARGET, "RM-22 cell")
        limit, tape = core.EQUIP_END, {}
        registration, stride, budget = core.EQUIP_REG, 2048, 0
    elif matched:
        limit, tape = core.schedule(folder.parent, period, seed)
        registration, stride, budget = core.MATCH_REG, 2048, 900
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("period", type=int, choices=PERIODS)
    parser.add_argument("seed", type=int, choices=(*SEEDS, core.PILOT, *core.MATCH_SEEDS, *core.EQUIP_SEEDS))
    parser.add_argument("--rm22", action="store_true", help="use the species-resolved radial bath")
    parser.add_argument("--rm18", action="store_true", help="use the registered matched-temperature design")
    parser.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    parser.add_argument("--target", type=int, default=TARGET, help="stop early (RM-16 prefix replay); not with --rm18")
    args = parser.parse_args()
    check(not (args.rm18 and args.target != TARGET), "target")
    run(args.period, args.seed, args.work / f"{args.period}-{args.seed}", args.checkpoint, matched=args.rm18,
        target=args.target, equip=args.rm22)


if __name__ == "__main__":
    main()
