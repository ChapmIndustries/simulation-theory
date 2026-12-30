"""Run the two pre-registered RM-20 experiments with the RM-15 extension.

Build per experiments.reactive_md_rm15, then use
PYTHONPATH=src:. python -m experiments.rm20 {saddle,argon} OUTPUT.tsv
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import multiprocessing as mp
import time
from fractions import Fraction
from importlib import import_module
from pathlib import Path
from typing import Any

from experiments import reactive_md_rm15 as rm
from simtheory import qct
from simtheory.contracts.reactive_md import argon as ar

HORIZON = math.ceil(500 / qct.DT)
CAP = math.floor(3000 / qct.DT)
THRESHOLD = Fraction(-5127, 1000)
AR_RAW = "case L T index b E ticks contact ar_tick duration complete clear internal gain hit dE".split()
SIZES = {"saddle": 1450, "argon": 1024}
TEMP = 1500


def propagate(start: ar.Frame, mode: int = 0) -> tuple[Any, ...]:
    return tuple(import_module("experiments._qct").argon(
        ar.CASE, start.box, start.x, start.p, mode, HORIZON, CAP
    ))


def stable(complete: int, duration: int, collision: int, clear: bool, internal: Fraction) -> bool:
    return bool(complete and duration >= rm.WAIT and collision >= 0 and clear and internal < THRESHOLD)


def argon_row(side: int, index: int) -> rm.Row:
    seed = ((1520261229 * 10000 + TEMP) * 8 + 2) * 10000000 + index
    start, impact, energy = qct.sample_argon(ar.CASE, TEMP, seed, side)
    t, contact, ar_tick, duration, complete, x, p = propagate(start)
    end = ar.Frame(start.box, x, p, t)
    if start.momentum() != end.momentum():
        raise ArithmeticError("momentum")
    internal = end.internal()
    clear = end.clear()
    event = stable(complete, duration, ar_tick, clear, internal)
    return (ar.CASE, side, TEMP, index, impact, energy, t, contact, ar_tick, duration, complete,
            int(clear), float(internal), float(start.internal()-internal), int(event), float(end.energy()-start.energy()))


def paired(index: int) -> list[rm.Row]:
    trial = rm.one(12, 4, TEMP, index)
    # A true common flag excludes every candidate including all perturbation
    # halos at every phase and the final frame. Law 9 itself has common=0.
    if trial[-2]:
        return [(9, *trial[1:-2], 0, trial[-1]), trial, (13, *trial[1:])]
    return [rm.one(9, 4, TEMP, index), trial, rm.one(13, 4, TEMP, index)]


def batch(job: tuple[str, int]) -> tuple[list[rm.Row], float]:
    stage, index = job
    start = time.process_time()
    rows = paired(index) if stage == "saddle" else [argon_row(side, index) for side in ar.SIDES]
    return rows, time.process_time()-start


def campaign(stage: str, path: Path, workers: int) -> None:
    rm.tables()
    cpu = 0.0
    origin = time.perf_counter()
    jobs = [(stage, i) for i in range(SIZES[stage])]
    with path.open("x") as stream, mp.get_context("fork").Pool(workers) as pool:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(rm.RAW if stage == "saddle" else AR_RAW)
        for count, (rows, cost) in enumerate(pool.imap(batch, jobs), 1):
            writer.writerows(rows)
            stream.flush()
            cpu += cost
            if count % 100 == 0 or count == len(jobs):
                print(stage, count, "CPU_s", round(cpu, 3), "wall_s", round(time.perf_counter()-origin, 3), flush=True)
    data = path.read_bytes()
    print(path, len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=tuple(SIZES))
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    campaign(args.stage, args.output, args.workers)
