"""RM-15, RM-17, RM-19, RM-20, RM-21 and RM-25. From repository root, compile once with
g++ -std=c++17 -O3 -march=native -fPIC -shared $(python3-config --includes) experiments/rm15.cpp -lgmpxx -lgmp -o experiments/_qct.so
Run PYTHONPATH=src:. python -m experiments.reactive_md_rm15 --help

--start-digest appends one SHA-256 to each raw trajectory row.
--starts-only regenerates the launch manifest without the native stepper.
--rm25 takes the RM-25 registration and creates the intermediate table for rm15_score --rm25.
--rm21 takes the SHA-pinned registration as the plan and writes four matched rows per launch.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import multiprocessing as mp
import time
from functools import partial
from importlib import import_module
from pathlib import Path
from typing import Any

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub

from simtheory.rm15_core import (  # noqa: F401  (re-exported for campaign scripts and tests)
    WAIT,
    LIMIT,
    CHANNELS,
    RAW,
    WITH_DIGEST,
    PAIRED,
    COMMON,
    Job,
    Row,
    OutputRow,
    tables,
    force,
    advance,
    launch,
    initial_state,
    check_digest,
    _integrate,
    one,
    _controls,
    paired19,
    batch,
)


def plan_jobs(plan: Path, coupled: bool = False) -> list[Job]:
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


def campaign(
    plan: Path, output: Path, workers: int, resume: bool = False, *, start_digest: bool = False, coupled: bool = False
) -> None:
    jobs = plan_jobs(plan, coupled)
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


def pair21(key: tuple[int, int]) -> tuple[list[OutputRow], float]:
    """Two laws, two windows, full start equality and endpoint momentum audits."""
    start = time.process_time()
    native = import_module("experiments._qct")
    c, i = key
    seed = 2120261230000000 + c * 1000000 + i
    sample = qct.sample(9, c, 1500, seed, qct.RADIUS[c])
    st, impact, energy = sample
    if qct.sample(14, c, 1500, seed, qct.RADIUS[c]) != sample:
        raise ArithmeticError("unpaired initial conditions")
    digest, _ = initial_state(st)
    base = sub.Subcycle(8, st).numerator(md.TRANSFER.forces(st))
    rows: list[OutputRow] = []
    controls: dict[int, tuple[Any, ...]] = {}
    horizon = math.floor(2000 / qct.DT)
    for law in (9, 14):
        code = md.SPIN_WEIGHTED.draw(seed) if c == 3 and law == 14 else 0
        args = (law, c, st.x, st.p)
        if c == 3:
            snapshots = native.run(*args, -3, WAIT, LIMIT, tables(), horizon, code)
        for j, (deadline, limit) in enumerate(((300, LIMIT), (2000, horizon))):
            if c == 3:
                tick, kind, contact, split, formation, rupture, links, x, p = snapshots[j]
                valid = 0
            else:
                record = native.run(*args, -4, WAIT, limit, tables())
                if law == 9:
                    controls[deadline] = record
                elif record != controls[deadline]:
                    raise ArithmeticError("different untagged evolution")
                tick, kind, contact, valid = record[0], record[1], record[2], record[6]
                x, p = record[-2:]
                split = formation = rupture = links = -1
            spin = code if contact >= 0 else 0
            end = b.State(st.box, st.species, x, p, tick)
            if end.momentum() != st.momentum():
                raise ArithmeticError("momentum")
            f = md.SPIN_WEIGHTED.forces(end, spin) if law == 14 else md.TRANSFER.forces(end)
            defect = (sub.Subcycle(8, end).numerator(f) - base) / md.TRANSFER.DEN
            rows.append((law, c, i, deadline, seed, digest, impact, energy, tick, kind, contact,
                         split, formation, rupture, links, valid, spin, defect))
    return rows, time.process_time() - start


RAW21 = "law case index deadline seed start_sha256 b E tick kind contact split formation rupture links valid spin dE".split()
REG21 = "7686f7e12e21a888c7a2a818878e64df9c30c7443c85c2defef0da892266a97e"


def campaign21(registration: Path, output: Path, workers: int) -> None:
    if hashlib.sha256(registration.read_bytes()).hexdigest() != REG21:
        raise ValueError("wrong RM-21 freeze")
    jobs = [(c, i) for c, n in enumerate((128, 128, 128, 3300, 128)) for i in range(n)]
    tables()
    cpu = 0.0
    start = time.perf_counter()
    with output.open("x", encoding="ascii", newline="") as f, mp.get_context("fork").Pool(workers) as pool:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(RAW21)
        for count, (rows, cost) in enumerate(pool.imap(pair21, jobs), 1):
            cpu += cost
            writer.writerows(rows)
            f.flush()
            if count % 200 == 0 or count == len(jobs):
                print(count, len(jobs), "worker_cpu_s", round(cpu, 3), "wall_s", round(time.perf_counter()-start, 3),
                      flush=True)
    print("rows_sha256", hashlib.sha256(output.read_bytes()).hexdigest())


REG25 = "2a3414a9940c3e384bb040d93967aaafb9aa62d0ea4eabd8dda533f15093d2c6"


def launch25(i: int) -> tuple[OutputRow, float]:
    """Regenerate every launch. Integrate singlets and mark identical triplet paths for the pinned join."""
    start = time.process_time()
    seed = 2120261233000000 + i
    sample = qct.sample(17, 3, 1500, seed, qct.RADIUS[3])
    if sample != qct.sample(14, 3, 1500, seed, qct.RADIUS[3]):
        raise ArithmeticError("RM-25 start mismatch")
    st, impact, energy = sample
    label = md.SINGLET_CAPTURE.draw(seed)
    prefix: OutputRow = (17, 3, i, 2000, seed, initial_state(st)[0], impact, energy)
    if label == 3:
        # The triplet correction in law 14 vanishes identically outside
        # 2 A, including both probes. Law 17 adds zero to that surface.
        return (*prefix, "same_triplet"), time.process_time() - start
    native = import_module("experiments._qct")
    _, late = native.run(17, 3, st.x, st.p, -3, WAIT, LIMIT, tables(), math.floor(2000/qct.DT), label)
    tick, kind, contact, split, formation, rupture, links, x, p = late
    end = b.State(st.box, st.species, x, p, tick)
    if kind == 3 or st.momentum() != end.momentum():
        raise ArithmeticError("RM-25 guard or momentum")

    def cross(frame: b.State) -> int:
        return sub.Subcycle(8, frame).numerator(md.SINGLET_CAPTURE.forces(frame, label))

    de = (cross(end) - cross(st)) / md.SINGLET_CAPTURE.DEN
    return (*prefix, tick, kind, contact, split, formation, rupture, links, 0, label, de), time.process_time() - start


def campaign25(registration: Path, output: Path, workers: int) -> None:
    """Intermediate record. Complete and validate with rm15_score --rm25 and the fresh RM-21 replay."""
    if hashlib.sha256(registration.read_bytes()).hexdigest() != REG25:
        raise ValueError("wrong RM-25 freeze")
    tables()
    cpu = 0.0
    start = time.perf_counter()
    with output.open("x", encoding="ascii", newline="") as f, mp.get_context("fork").Pool(workers) as pool:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(RAW21)
        for count, (row, cost) in enumerate(pool.imap(launch25, range(3300)), 1):
            cpu += cost
            writer.writerow(row)
            if count % 100 == 0:
                f.flush()
                print(count, "worker_cpu_s", round(cpu, 3), "wall_s", round(time.perf_counter()-start, 3), flush=True)
    print("intermediate_sha256", hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("plan", type=Path)
    a.add_argument("output", type=Path)
    a.add_argument("--workers", type=int, default=9)
    a.add_argument("--resume", action="store_true", help="continue an intact deterministic batch prefix")
    a.add_argument("--rm19", action="store_true", help="pair TRANSFER with COUPLED using the unchanged RM-17 plan")
    a.add_argument("--controls", nargs=2, type=Path, metavar=("REGRESSION", "RESIDENCE"))
    mode = a.add_mutually_exclusive_group()
    mode.add_argument("--rm25", action="store_true", help="singlet capture with pinned triplet reuse")
    mode.add_argument("--rm21", action="store_true", help="spin-weighted factorial on fresh seeds")
    mode.add_argument("--start-digest", action="store_true", help="append SHA-256 of the initial integer state")
    mode.add_argument("--starts-only", action="store_true", help="write sorted launches only, without integration")
    opts = a.parse_args()
    if opts.rm19 and opts.start_digest:
        a.error("--rm19 rows carry no launch digest; run --starts-only on the plan instead")
    if opts.controls:
        if not opts.rm19:
            a.error("controls require --rm19")
        _controls(*opts.controls)
    if opts.rm25:
        if opts.resume or opts.rm19:
            a.error("--rm25 requires a fresh output and no --rm19")
        campaign25(opts.plan, opts.output, opts.workers)
    elif opts.rm21:
        if opts.resume or opts.rm19:
            a.error("--rm21 requires a fresh output and no --rm19")
        campaign21(opts.plan, opts.output, opts.workers)
    elif opts.starts_only:
        if opts.resume or opts.rm19:
            a.error("--starts-only requires a fresh output and no --rm19")
        starts_only(opts.plan, opts.output)
    else:
        campaign(opts.plan, opts.output, opts.workers, opts.resume, start_digest=opts.start_digest, coupled=opts.rm19)
