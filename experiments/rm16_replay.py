"""Replay admitted RM-13/14 windows, recording synchronized frames, strict graphs and RM-13 J."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from itertools import chain
from pathlib import Path
from struct import Struct
from time import process_time

from simtheory import ignited as ref
from simtheory import rm11_core as va
from simtheory import rm14_core as vb
from simtheory import water_census as wc
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import ATCT, TRANSFER, blocks
from simtheory.ignited import check, emit

REG = "485906e21a1c0f0fb224b06e4d83ae044535374986bd1c64ac7fad6c91be9d75"
PREFIX = Path("runs/2026-12-29_rm16_REGISTRATION.md")
JPACK = Struct("<1152q")
EXPECTED = {
    8: ("578e0f004171122d1812702afc53ff64bfcfe7b8adc871377324b798223084a6",
        "92861dd422a1672a8913a4e131cc17bd2d2eaeca83b18323fedc4dbea5dddcdb",
        "df8ea9bb8992d90d782dbbec762a079069bf02df27bb035f117cdefcb295e74b"),
    9: ("68fbbc78ad44c83e21a808ea624ac619c56e68fffa510fa0f5b59133801c5657",
        "66ed2f826f2dbf7fd6f3ac5e67194add8586dfee75b870787d3da91a22d84b0d",
        "24efe8053adfc6afe3bef6a732a53cde4207a5ad39e151f19d21e45feb7e0c2d"),
}


def rm14(folder: Path, checkpoint: Path, period: int, seed: int) -> None:
    """Stop at the common prefix. No final redraw. Run each cell in a separate process."""
    ref_path = Path("runs/2026-12-29_rm14_results.json")
    saved = next(c["audit"] for c in json.loads(ref_path.read_bytes())["cells"]
                 if (c["P"], c["seed"]) == (period, seed))
    # Run the RM-14 driver as its own process (no experiment-to-experiment import), stopped at t=8192.
    check(folder.name == f"{period}-{seed}", "cell folder")
    subprocess.run([sys.executable, "-m", "experiments.reactive_md_rm14", str(folder.parent), str(period), str(seed),
                    "--checkpoint", str(checkpoint), "--target", "8192"], check=True)
    row = json.loads((folder / "audit").read_bytes().splitlines()[-1])
    check(row == saved, "RM14 prefix mismatch")
    emit(matched=row)


def rm13(folder: Path, checkpoint: Path, version: int) -> None:
    tic = process_time()
    va.check_plan()
    check(hashlib.sha256(va.RM13_PLAN.read_bytes()).hexdigest() == va.RM13, "RM13 registration")
    model = ATCT if version == 8 else TRANSFER
    seen: list[tuple[b.State, b.Evaluation]] = []

    def record(frame: b.State) -> b.Evaluation:
        v = model.forces(frame)
        seen.append((frame, v))
        return v

    class Listen8(blocks.AtctLaw):
        forces = staticmethod(record)

    class Listen9(blocks.TransferLaw):
        forces = staticmethod(record)

    observer = Listen8() if version == 8 else Listen9()
    gas = vb.start(checkpoint)
    f = model.forces(gas)
    begin = ref.redraw(gas, f.kick, va.SEED, 0)
    state = model.genesis(sub.Subcycle(8, begin), ref.BAND)
    a0 = last = state.reference
    p0 = begin.momentum()
    heat = peak = 0
    recoil = b.ZERO
    trace = hashlib.sha256()
    tracker = va.PairTracker()
    tracker.observe(0, gas.species, f.bonds)
    history = [(0, f.bonds, 0)]
    folder.mkdir(parents=True, exist_ok=False)
    with ((folder / "frames").open("xb") as frames, (folder / "graphs").open("xb") as graphs,
          (folder / "kicks").open("xb") as kicks, (folder / "audit").open("x") as log):
        movie = vb.Movie(frames, graphs)
        previous = (0, begin.x, b.plus(begin.p, f.kick), f.bonds)
        movie.put(*previous)
        kicks.write(JPACK.pack(*chain.from_iterable(f.kick)))
        for k in range(1, ref.LENGTH + 1):
            seen.clear()
            receipt = observer.audit_block(state)
            if k == 1 or k % 512 == 0:
                check(receipt == model.audit_block(state), "instrumentation")
            check(len(seen) == 9 and receipt.parent == state.root() and receipt.energies[0] == last, "continuity")
            trace.update(bytes.fromhex(receipt.root()))
            peak = max(peak, max(abs(a + heat - a0) for a in receipt.energies))
            last = receipt.energies[-1]
            phases = vb.lift(state.cycle.frame, receipt.counts, seen)
            check(next(phases) == previous, "ID expansion")
            active = tuple(i for i, c in enumerate(receipt.counts) if c == 8)
            for previous, (_, ev) in zip(phases, seen[1:], strict=True):
                movie.put(*previous)
                full = [b.ZERO] * len(gas.x)
                for i, u in zip(active, ev.kick, strict=True):
                    full[i] = u
                kicks.write(JPACK.pack(*chain.from_iterable(full)))
            state = receipt.state
            end = state.cycle.frame
            t = 8 * k
            check(state.height == k and end.species == gas.species and end.box == gas.box, "identity")
            check(previous[0] == t and previous[1] == end.x, "endpoint")
            check(b.plus((end.momentum(),), (recoil,))[0] == p0, "momentum")
            check(state.reference + heat == a0 and 10 * peak <= blocks.DEN, "band")
            if k % ref.STRIDE:
                continue
            f = model.forces(end)
            check(previous == (t, end.x, b.plus(end.p, f.kick), f.bonds), "full stencil")
            check(state.cycle.numerator(f) == last, "energy")
            kin = state.cycle.numerator(f, True) - f.potential * blocks.FACTOR
            counts = wc.census(end.species, f.bonds)[0]
            check(wc.balanced(counts, 256, 128), "inventory")
            history.append((k, f.bonds, kin))
            tracker.observe(k, gas.species, f.bonds)
            print(json.dumps(dict(t=t, counts=counts, kin=kin)), file=log)
            if k % ref.RESET == 0 and k < ref.LENGTH:
                after = ref.redraw(end, f.kick, va.SEED, k)
                cycle = sub.Subcycle(8, after)
                value = cycle.numerator(f)
                heat += last - value
                recoil = b.plus((recoil,), b.plus((end.momentum(),), (after.momentum(),), -1))[0]
                check(b.plus((after.momentum(),), (recoil,))[0] == p0, "refresh momentum")
                check(value + heat == last + a0 - state.reference, "refresh heat")
                state = blocks.Boundary(cycle, a0 - heat, ref.BAND)
                last = value
                trace.update(bytes.fromhex(state.root()))
                previous = (t, after.x, b.plus(after.p, f.kick), f.bonds)
                movie.put(-t, *previous[1:])
            if k % 128 == 0:
                emit(cpu=process_time() - tic, v=version, t=t, trace=trace.hexdigest())
    h = hashlib.sha256((json.dumps(history, separators=(",", ":")) + "\n").encode()).hexdigest()
    pins = state.root(), trace.hexdigest(), h
    check(pins == EXPECTED[version], "RM13 state, trace or sample history")
    emit(matched=pins, frames=movie.fhash.hexdigest(), graphs=movie.ghash.hexdigest(),
         peak=peak, heat=heat, recoil=recoil, pairs=tracker.report(), cpu=process_time() - tic)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("cell", help="8, 9, or period-seed")
    args = parser.parse_args()
    check(hashlib.sha256(PREFIX.read_bytes()).hexdigest() == REG, "RM16 registration")
    folder = args.work / args.cell
    if args.cell in ("8", "9"):
        rm13(folder, args.checkpoint, int(args.cell))
    else:
        period, seed = map(int, args.cell.split("-"))
        rm14(folder, args.checkpoint, period, seed)


if __name__ == "__main__":
    main()
