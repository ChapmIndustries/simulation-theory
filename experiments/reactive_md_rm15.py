"""RM-15, RM-17 and RM-19. From repository root, compile once with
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
    if law == 11:
        return md.COUPLED.forces(state)
    if law == 10:
        return md.TRANSFER_SADDLE.forces(state)
    return (md.ATCT if law == 8 else md.TRANSFER).forces(state)


def advance(law: int, case: int, state: b.State, mode: int = 0) -> tuple[Any, ...]:
    if state.species != qct.SP[case] or state.box != qct.BOX or law not in (6, 8, 9, 10, 11):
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


_cache9: dict[tuple[int, int, int], Row] = {}


def _controls(regression: Path, residence: Path) -> None:
    """Use only v0.9 rows from a checked full replay and the short observer."""
    digest = hashlib.sha256(b"".join(sorted(regression.read_bytes().splitlines(True)))).hexdigest()
    if digest != "39b7a18923ba26c7fde8fa7fbffefd1048cd94246f08e9149fabfcdb96c22c10":
        raise ValueError("RM-15 regression digest")
    if hashlib.sha256(residence.read_bytes()).hexdigest() != (
        "56247cd46b40caa9e260b5102adef6b8df70aa4cdbc953c5924eb2f1b4655b70"
    ):
        raise ValueError("use the sorted RM-19 residence table")
    _cache9.clear()
    for path in (regression, residence):
        before = len(_cache9)
        with path.open() as f:
            it = csv.reader(f, delimiter="\t")
            if next(it)[:len(RAW)] != RAW:
                raise ValueError("control header")
            for record in it:
                if record[0] != "9":
                    continue
                c, t, j = map(int, record[1:4])
                if path == residence and c != 3:
                    raise ValueError("wrong residence case")
                row = tuple((float(x) if k in (4, 5, 18) else int(x)) for k, x in enumerate(record[:len(RAW)]))
                key = c, t, j
                if key in _cache9 and row[:-2] + row[-1:] != _cache9[key][:-2] + _cache9[key][-1:]:
                    raise ValueError("inconsistent short replay")
                _cache9[key] = row
        print("control rows added", path, len(_cache9) - before)
    if len(_cache9) != 18020:
        raise ValueError("control overlap")


def paired19(c: int, t: int, j: int) -> tuple[Row, Row]:
    base = _cache9.get((c, t, j))
    # There are too few O or H atoms in cases 0-2. In case 3 a new
    # OH is required. In case 4 the two fragments must share an edge.
    # 'contact' uses 2 A. A possible +1 OO halo in case 4 calls for
    # a separate certificate even on paths with no broad contact.
    if c < 3 or (c == 3 and base is not None and base[8] < 0):
        base = base if base is not None else one(9, c, t, j)
        shared = (*base[1:-2], 1, base[-1])
        return (9, *shared), (11, *shared)
    trial = one(11, c, t, j)
    if trial[-2]:
        if base is not None and base[1:-2] + base[-1:] != trial[1:-2] + trial[-1:]:
            raise ArithmeticError("common certificate")
        return (9, *trial[1:]), trial
    base = base if base is not None else one(9, c, t, j)
    return (*base[:-2], 0, base[-1]), trial


def batch(job: Job) -> tuple[Job, list[Row], float]:
    law, c, t, i, n = job
    start = time.process_time()
    rows: list[Row] = []
    for j in range(i, i + n):
        if law == 911:
            rows.extend(paired19(c, t, j))
        elif law == 910:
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


def campaign(plan: Path, output: Path, workers: int, resume: bool = False, *, coupled: bool = False) -> None:
    if coupled and hashlib.sha256(plan.read_bytes()).hexdigest() != (
        "9d373878e0a2d40a3eb0e933ffbf067509849f4e276a9b7b763baf4814ae4733"
    ):
        raise ValueError("expected the frozen RM-17 plan unchanged")
    jobs: list[Job] = []
    for line in plan.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        law, c, t, i, n, chunk = map(int, line.split())
        if coupled:
            law = 911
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
            labels = {89: (8, 9), 910: (9, 10), 911: (9, 11)}.get(law, (law,))
            have = [(l, c, t, j) in done for j in range(i, i + n) for l in labels]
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
    a.add_argument("--rm19", action="store_true", help="pair TRANSFER with COUPLED using the unchanged RM-17 plan")
    a.add_argument("--controls", nargs=2, type=Path, metavar=("REGRESSION", "RESIDENCE"))
    opts = a.parse_args()
    if opts.controls:
        if not opts.rm19:
            a.error("controls require --rm19")
        _controls(*opts.controls)
    campaign(opts.plan, opts.output, opts.workers, opts.resume, coupled=opts.rm19)
