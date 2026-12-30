"""RM-15 and RM-17. From repository root, compile once with
g++ -std=c++17 -O3 -march=native -fPIC -shared $(python3-config --includes) experiments/rm15.cpp -lgmpxx -lgmp -o experiments/_qct.so
Run PYTHONPATH=src:. python -m experiments.reactive_md_rm15 --help
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import multiprocessing as mp
import time
from functools import cache
from importlib import import_module
from pathlib import Path
from typing import Any

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub

WAIT = math.ceil(200 / qct.DT)
LIMIT = math.floor(300 / qct.DT)
CHANNELS = ((1,), (2,), (3, 7), (4, 5), (6,))
RAW = "law case T index b E ticks status contact close seen separated valid best1 best2 runs1 runs2 common dE".split()
Job = tuple[int, int, int, int, int]
Row = tuple[int | float, ...]


@cache
def tables() -> tuple[Any, ...]:
    return tuple(b.table(i) for i in range(3))


def force(law: int, state: b.State) -> b.Evaluation:
    if law == 6:
        return state.forces()
    if law == 10:
        return md.TRANSFER_SADDLE.forces(state)
    return (md.ATCT if law == 8 else md.TRANSFER).forces(state)


def advance(law: int, case: int, state: b.State, mode: int = 0) -> tuple[Any, ...]:
    if state.species != qct.SP[case] or state.box != qct.BOX or law not in (6, 8, 9, 10):
        raise ValueError("invalid trajectory")
    return tuple(import_module("experiments._qct").run(law, case, state.x, state.p, mode, WAIT, LIMIT, tables()))


def launch(law: int, case: int, t: int, i: int) -> tuple[b.State, float, float]:
    seed = ((1520261229 * 10000 + t) * 8 + case) * 10000000 + i
    return qct.sample(law, case, t, seed, qct.RADIUS[case])


def one(law: int, case: int, t: int, i: int) -> Row:
    st, impact, energy = launch(law, case, t, i)
    *obs, x, p = advance(law, case, st)
    final = b.State(st.box, st.species, x, p, obs[0])
    if st.momentum() != final.momentum():
        raise ArithmeticError("momentum")

    def cross(frame: b.State) -> int:
        return sub.Subcycle(8, frame).numerator(force(law, frame))

    de = (cross(final) - cross(st)) / md.ADAPTIVE.DEN
    return (law, case, t, i, impact, energy, *obs, de)


def batch(job: Job) -> tuple[Job, list[Row], float]:
    law, c, t, i, n = job
    start = time.process_time()
    rows: list[Row] = []
    for j in range(i, i + n):
        if law == 910:
            trial = one(10, c, t, j)
            rows.append((9, *trial[1:]) if trial[-2] else one(9, c, t, j))
            rows.append(trial)
        elif law == 89:
            base = one(8, c, t, j)
            rows.append(base)
            rows.append((9, *base[1:]) if base[-2] else one(9, c, t, j))
        else:
            rows.append(one(law, c, t, j))
    return job, rows, time.process_time() - start


def campaign(plan: Path, output: Path, workers: int, resume: bool = False) -> None:
    jobs: list[Job] = []
    for line in plan.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        law, c, t, i, n, chunk = map(int, line.split())
        jobs.extend((law, c, t, j, min(chunk, i + n - j)) for j in range(i, i + n, chunk))
    # Interleave fixed jobs across all groups for load balancing.
    jobs.sort(key=lambda job: (job[3], -job[1], job[0], job[2]))
    if resume:
        with output.open() as saved:
            it = csv.reader(saved, delimiter="\t")
            if next(it) != RAW:
                raise ValueError("header")
            done: set[tuple[int, int, int, int]] = set()
            for record in it:
                if len(record) != len(RAW):
                    raise ValueError("incomplete row")
                code, case, temp, index = map(int, record[:4])
                done.add((code, case, temp, index))
        pending: list[Job] = []
        for job in jobs:
            law, c, t, i, n = job
            have = [(l, c, t, j) in done for j in range(i, i + n) for l in {89: (8, 9), 910: (9, 10)}.get(law, (law,))]
            if any(have) and not all(have):
                raise ValueError("partial batch")
            if not all(have):
                pending.append(job)
        jobs = pending
        print("previous rows", len(done), "pending batches", len(jobs), flush=True)
    tables()
    start = time.perf_counter()
    cpu: dict[tuple[int, int, int], float] = {}
    with output.open("a" if resume else "x") as f, mp.get_context("fork").Pool(workers) as pool:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        if not resume:
            writer.writerow(RAW)
        for number, (job, rows, cost) in enumerate(pool.imap_unordered(batch, jobs, chunksize=1), 1):
            writer.writerows(rows)
            f.flush()
            key = job[:3]
            cpu[key] = cpu.get(key, 0) + cost
            if number % 250 == 0:
                print(number, len(jobs), round(sum(cpu.values()), 2), round(time.perf_counter() - start, 2), flush=True)
    for key in sorted(cpu):
        print(*key, round(cpu[key], 4))
    print("worker_cpu_s", round(sum(cpu.values()), 3), "wall_s", round(time.perf_counter() - start, 3))
    print(
        "sorted_rows_sha256", hashlib.sha256("".join(sorted(output.read_text().splitlines(True))).encode()).hexdigest()
    )


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("plan", type=Path)
    a.add_argument("output", type=Path)
    a.add_argument("--workers", type=int, default=9)
    a.add_argument("--resume", action="store_true", help="continue an intact deterministic batch prefix")
    opts = a.parse_args()
    campaign(opts.plan, opts.output, opts.workers, opts.resume)
