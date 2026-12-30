"""RM-15 and RM-17. From repository root, compile once with
g++ -std=c++17 -O3 -march=native -fPIC -shared $(python3-config --includes) experiments/rm15.cpp -lgmpxx -lgmp -o experiments/_qct.so
Run PYTHONPATH=src:. python -m experiments.reactive_md_rm15 --help

--start-digest appends one SHA-256 to each raw trajectory row.
--starts-only regenerates the launch manifest without the native stepper.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import multiprocessing as mp
import re
import time
from functools import cache, partial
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
WITH_DIGEST = [*RAW, "start_sha256"]
PAIRED = {89: (8, 9), 910: (9, 10)}
COMMON = RAW.index("common")
Job = tuple[int, int, int, int, int]
Row = tuple[int | float, ...]
OutputRow = tuple[int | float | str, ...]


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


def batch(job: Job, *, start_digest: bool = False) -> tuple[Job, list[OutputRow], float]:
    law, c, t, i, n = job
    start = time.process_time()
    rows: list[OutputRow] = []

    def run(code: int, index: int) -> OutputRow:
        if not start_digest:
            return one(code, c, t, index)
        st, impact, energy = launch(code, c, t, index)
        digest, _ = initial_state(st)
        return (*_integrate(code, c, t, index, st, impact, energy), digest)

    for j in range(i, i + n):
        # A certified common path reuses the actual start as well as the result.
        if law == 910:
            trial = run(10, j)
            rows.append((9, *trial[1:]) if trial[COMMON] else run(9, j))
            rows.append(trial)
        elif law == 89:
            base = run(8, j)
            rows.append(base)
            rows.append((9, *base[1:]) if base[COMMON] else run(9, j))
        else:
            rows.append(run(law, j))
    return job, rows, time.process_time() - start


def plan_jobs(plan: Path) -> list[Job]:
    jobs: list[Job] = []
    for line in plan.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        law, c, t, i, n, chunk = map(int, line.split())
        jobs.extend((law, c, t, j, min(chunk, i + n - j)) for j in range(i, i + n, chunk))
    return jobs


def starts_only(plan: Path, output: Path) -> None:
    """Regenerate every planned law independently in numeric key order."""
    keys = sorted(
        (law, c, t, j)
        for code, c, t, i, n in plan_jobs(plan)
        for law in PAIRED.get(code, (code,))
        for j in range(i, i + n)
    )
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate launch")
    with output.open("x", encoding="ascii", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow([*RAW[:6], "start_sha256", "start_json"])
        for key in keys:
            state, impact, energy = launch(*key)
            writer.writerow([*key, impact, energy, *initial_state(state)])


def campaign(plan: Path, output: Path, workers: int, resume: bool = False, *, start_digest: bool = False) -> None:
    jobs = plan_jobs(plan)
    header = WITH_DIGEST if start_digest else RAW
    # Interleave fixed jobs across all groups for load balancing.
    jobs.sort(key=lambda job: (job[3], -job[1], job[0], job[2]))
    if resume:
        with output.open() as saved:
            it = csv.reader(saved, delimiter="\t")
            if next(it) != header:
                raise ValueError("header")
            done: set[tuple[int, int, int, int]] = set()
            for record in it:
                if len(record) != len(header):
                    raise ValueError("incomplete row")
                if start_digest:
                    check_digest(record[-1])
                code, case, temp, index = map(int, record[:4])
                done.add((code, case, temp, index))
        pending: list[Job] = []
        for job in jobs:
            law, c, t, i, n = job
            have = [(l, c, t, j) in done for j in range(i, i + n) for l in PAIRED.get(law, (law,))]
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
            writer.writerow(header)
        worker = partial(batch, start_digest=True) if start_digest else batch
        for number, (job, rows, cost) in enumerate(pool.imap_unordered(worker, jobs, chunksize=1), 1):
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
    mode = a.add_mutually_exclusive_group()
    mode.add_argument("--start-digest", action="store_true", help="append SHA-256 of the initial integer state")
    mode.add_argument("--starts-only", action="store_true", help="write sorted launches only, without integration")
    opts = a.parse_args()
    if opts.starts_only:
        if opts.resume:
            a.error("--starts-only requires a fresh output")
        starts_only(opts.plan, opts.output)
    else:
        campaign(opts.plan, opts.output, opts.workers, opts.resume, start_digest=opts.start_digest)
