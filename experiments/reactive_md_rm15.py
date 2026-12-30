"""RM-15, RM-17, RM-19, RM-20 and RM-21. From repository root, compile once with
g++ -std=c++17 -O3 -march=native -fPIC -shared $(python3-config --includes) experiments/rm15.cpp -lgmpxx -lgmp -o experiments/_qct.so
Run PYTHONPATH=src:. python -m experiments.reactive_md_rm15 --help

--start-digest appends one SHA-256 to each raw trajectory row.
--starts-only regenerates the launch manifest without the native stepper.
--rm21 takes the SHA-pinned registration as the plan and writes four matched rows per launch.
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
PAIRED = {89: (8, 9), 910: (9, 10), 911: (9, 11)}
COMMON = RAW.index("common")
Job = tuple[int, int, int, int, int]
Row = tuple[int | float, ...]
OutputRow = tuple[int | float | str, ...]


@cache
def tables() -> tuple[Any, ...]:
    return tuple(b.table(i) for i in range(3))


def force(law: int, state: b.State) -> b.Evaluation:
    if law in (12, 13):
        from simtheory.contracts.reactive_md import ho2oh
        return ho2oh.forces(state, well_only=law == 13)
    if law == 14:
        raise ValueError("use SPIN_WEIGHTED.forces(frame, spin) with the recorded label")
    if law == 6:
        return state.forces()
    if law == 11:
        return md.COUPLED.forces(state)
    if law == 10:
        return md.TRANSFER_SADDLE.forces(state)
    return (md.ATCT if law == 8 else md.TRANSFER).forces(state)


def advance(law: int, case: int, state: b.State, mode: int = 0) -> tuple[Any, ...]:
    if state.species != qct.SP[case] or state.box != qct.BOX or law not in (6, 8, 9, 10, 11, 12, 13):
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
        if law == 911:
            for row in paired19(c, t, j):
                if start_digest:
                    # Paired controls may come from the checked RM-19 cache.
                    st, _, _ = launch(int(row[0]), c, t, j)
                    rows.append((*row, initial_state(st)[0]))
                else:
                    rows.append(row)
        # A certified common path reuses the actual start as well as the result.
        elif law == 910:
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


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("plan", type=Path)
    a.add_argument("output", type=Path)
    a.add_argument("--workers", type=int, default=9)
    a.add_argument("--resume", action="store_true", help="continue an intact deterministic batch prefix")
    a.add_argument("--rm19", action="store_true", help="pair TRANSFER with COUPLED using the unchanged RM-17 plan")
    a.add_argument("--controls", nargs=2, type=Path, metavar=("REGRESSION", "RESIDENCE"))
    mode = a.add_mutually_exclusive_group()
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
    if opts.rm21:
        if opts.resume or opts.rm19:
            a.error("--rm21 requires a fresh output and no --rm19")
        campaign21(opts.plan, opts.output, opts.workers)
    elif opts.starts_only:
        if opts.resume or opts.rm19:
            a.error("--starts-only requires a fresh output and no --rm19")
        starts_only(opts.plan, opts.output)
    else:
        campaign(opts.plan, opts.output, opts.workers, opts.resume, start_digest=opts.start_digest, coupled=opts.rm19)
