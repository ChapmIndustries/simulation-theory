"""RM-29. Paired H + HO2 deadlines and product energies. See the dated run note."""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import multiprocessing as mp
import time
from bisect import bisect_right
from collections import Counter
from collections.abc import Iterable
from fractions import Fraction
from importlib import import_module
from pathlib import Path
from typing import Any

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.rm15_core import WAIT, initial_state, tables, wilson

REG = "6cd51dc9c6c015effb058154aa6f814ab2682deb1b7ed6af7d15566c68888ca1"
SOURCE = "60723a1b5f04d10e0b12a86ce2922803d6a963fb2d946d88919261b37030b9aa"
DISK = Path("runs/2026-12-30_rm25_raw.tsv")
CLOCKS = (2000, 20000)
LIMITS = tuple(math.floor(fs / qct.DT) for fs in CLOCKS)
WELLS = {"OH": 4411, "H2": 4478, "O2": 5117, "H2O": 9513}
FIELDS = ("law case index deadline seed start_sha256 b E tick kind contact split formation "
          "rupture links valid spin dE").split()
EXTRA = "sample end_sha256 e1_eV e2_eV".split()
Source = dict[str, str]
Record = tuple[int | float | str | Fraction, ...]


def require(ok: bool, what: str) -> None:
    if not ok:
        raise ValueError(what)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plan(registration: Path) -> list[Source]:
    require(digest(registration) == REG and digest(DISK) == SOURCE, "wrong registration or RM-25 data")
    require((WAIT, *LIMITS) == (20117, 201168, 2011687), "clock scale")
    with DISK.open(encoding="ascii") as src:
        rows = list(csv.DictReader(src, delimiter="\t"))
    require([int(r["index"]) for r in rows] == list(range(3300)), "launch coverage")
    # Schedule the four possible long tails first. Output order is always index order.
    return sorted((r for r in rows if int(r["index"]) % 3 == 0 or r["kind"] == "0"),
                  key=lambda r: (r["kind"] != "0", int(r["index"])))


def fragments(kind: int, links: int) -> tuple[tuple[str, tuple[int, ...]], ...]:
    """Partner assignments at absorption. Water may have an extra intramolecular HH edge."""
    def bond(i: int, j: int) -> bool:
        return bool(links & (1 << (5 * i + j)))

    if kind == 5:
        require(links == (1 << 1) | (1 << 13), "H2/O2 partners")
        return (("H2", (0, 1)), ("O2", (2, 3)))
    if kind in (4, 6):
        a, c = ([o for o in (2, 3) if bond(h, o)] for h in (0, 1))
        require(len(a) == len(c) == 1 and not bond(2, 3), "OH partners")
        if kind == 4:
            require(a != c and not bond(0, 1), "two OH")
            return (("OH", (0, a[0])), ("OH", (1, c[0])))
        require(a == c, "water partners")
        return (("H2O", (0, 1, a[0])),)
    require(kind in (0, 1, 2), "guard or unknown fate")
    return ()


def internal(end: b.State, centered: sub.Vecs, name: str, ids: tuple[int, ...]) -> Fraction:
    """Classical excitation relative to nominal well, in eV, with COM translation removed."""
    sp = tuple(end.species[i] for i in ids)
    frag = b.State(end.box, sp, tuple(end.x[i] for i in ids), tuple(centered[i] for i in ids))
    masses = tuple(b.MASS[e] for e in sp)
    k = sum((Fraction(b.dot(p, p), m) for p, m in zip(frag.p, masses, strict=True)), Fraction())
    total = frag.momentum()
    k -= Fraction(b.dot(total, total), sum(masses))
    require(k >= 0, "negative relative kinetic energy")
    v = md.TRANSFER.forces(frag).potential
    return k / (1024 * b.U) + Fraction(v, b.U) + Fraction(WELLS[name], 1000)


def check_clock(t: int, kind: int, contact: int, split: int, limit: int) -> None:
    require(-1 <= contact <= min(301750, t) and t >= 0, "first contact")
    if kind == 1:
        require(t % 16 == 0 and split == -1, "escape")
    elif kind == 0:
        require(contact >= 0 and t - contact >= limit and split == -1, "censor")
    else:
        require(kind in (2, 4, 5, 6) and contact >= 0 and
                t - contact == split + WAIT and 0 <= split <= limit, "confirmation")
    require(t <= (301750 if contact < 0 else contact + limit + WAIT), "late stop")


def pair(source: Source) -> tuple[list[Record], float]:
    start = time.process_time()
    native = import_module("experiments._qct")
    i = int(source["index"])
    seed = 2120261233000000 + i
    sample = qct.sample(14, 3, 1500, seed, qct.RADIUS[3])
    require(sample == qct.sample(17, 3, 1500, seed, qct.RADIUS[3]), "unpaired start")
    st, impact, energy = sample
    launch = initial_state(st)[0]
    spin = md.SPIN_WEIGHTED.draw(seed)
    require(spin == md.SINGLET_CAPTURE.draw(seed) == int(source["spin"]), "spin draw")
    require((seed, launch, impact, energy) == (int(source["seed"]), source["start_sha256"],
                                             float(source["b"]), float(source["E"])), "launch mismatch")
    out: list[Record] = []
    for law in (14, 17):
        model = md.SPIN_WEIGHTED if law == 14 else md.SINGLET_CAPTURE
        initial = model.forces(st, spin if law == 17 else 0)
        base = sub.Subcycle(8, st).numerator(initial)
        early, late = native.run(law, 3, st.x, st.p, -3, WAIT, LIMITS[0], tables(), LIMITS[1], spin)
        require(early == late or early[1] == 0, "nonabsorbing short exit")
        for fs, limit, obs in zip(CLOCKS, LIMITS, (early, late), strict=True):
            tick, kind, contact, split, formation, rupture, links, x, p = obs
            check_clock(tick, kind, contact, split, limit)
            end = b.State(st.box, st.species, x, p, tick)
            require(end.momentum() == st.momentum(), "momentum")
            ev = model.forces(end, spin if law == 17 or contact >= 0 else 0)
            defect = (sub.Subcycle(8, end).numerator(ev) - base) / model.DEN
            row: Record = (law, 3, i, fs, seed, launch, impact, energy, tick, kind, contact, split,
                           formation, rupture, links, 0, spin, defect)
            if law == 17 and fs == 2000:
                require(list(map(str, row)) == [source[k] for k in FIELDS], f"RM-25 replay {i}")
            centered = b.plus(end.p, ev.kick)
            products = [internal(end, centered, name, ids) for name, ids in fragments(kind, links)]
            out.append((*row, int(i % 3 == 0), initial_state(end)[0], *products, *([""] * (2-len(products)))))
    return out, time.process_time() - start


def write_tsv(path: Path, header: list[str], rows: Iterable[Iterable[Any]]) -> None:
    with path.open("x", encoding="ascii", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(path, digest(path))


def campaign(registration: Path, output: Path, workers: int) -> None:
    jobs = plan(registration)
    require(not output.exists(), "use a fresh output file")
    tables()
    cpu = 0.0
    start = time.perf_counter()
    records: dict[int, list[Record]] = {}
    with mp.get_context("fork").Pool(workers) as pool:
        for n, (rows, cost) in enumerate(pool.imap_unordered(pair, jobs), 1):
            cpu += cost
            key = int(rows[0][2])
            require(key not in records and len(rows) == 4, "duplicate or incomplete")
            records[key] = rows
            if n % 100 == 0 or n == len(jobs):
                print(n, "pairs, worker_cpu_s", round(cpu, 3),
                      "wall_s", round(time.perf_counter()-start, 3), flush=True)
    require(set(records) == {int(job["index"]) for job in jobs}, "incomplete campaign")
    write_tsv(output, FIELDS + EXTRA, (r for i in sorted(records) for r in records[i]))


# Exact eV edges with two open-ended bins. A value on a boundary goes right.
EDGES = tuple(Fraction(s) for s in ("0", ".25", ".5", "1", "2", "3", "4", "5"))
BINS = "neg 0_to_0.25 0.25_to_0.5 0.5_to_1 1_to_2 2_to_3 3_to_4 4_to_5 ge5".split()


def band(a: int, b5: int, lo: int = 1940, hi: int = 7780) -> str:
    if b5 == 0:
        return "undefined"
    if 1000 * a < lo * b5:
        return "low"
    return "inside" if 1000 * a <= hi * b5 else "high"


def odds(a: int, b5: int) -> tuple[float, float, float]:
    if not a + b5:
        return math.nan, math.nan, math.nan
    lo, hi = wilson(a, a + b5)
    return a / b5 if b5 else math.nan, lo / (1 - lo), hi / (1 - hi) if hi < 1 else math.inf


def checked(registration: Path, raw: Path) -> dict[tuple[int, int, int], Source]:
    jobs = {int(row["index"]): row for row in plan(registration)}
    result: dict[tuple[int, int, int], Source] = {}
    with raw.open(encoding="ascii") as f:
        reader = csv.DictReader(f, delimiter="\t")
        require(reader.fieldnames == FIELDS + EXTRA, "schema")
        for row in reader:
            i, law, fs = (int(row[k]) for k in ("index", "law", "deadline"))
            key = i, law, fs
            require(key not in result and i in jobs and law in (14, 17) and fs in CLOCKS, "unexpected key")
            old = jobs[i]
            require(all(row[k] == old[k] for k in ("case", "seed", "start_sha256", "b", "E", "spin", "valid"))
                    and row["sample"] == str(int(i % 3 == 0)), "start or sample")
            if law == 17 and fs == 2000:
                require(all(row[k] == old[k] for k in FIELDS), "short replay")
            require(math.isfinite(float(row["dE"])) and len(bytes.fromhex(row["end_sha256"])) == 32, "endpoint")
            kind = int(row["kind"])
            check_clock(int(row["tick"]), kind, int(row["contact"]), int(row["split"]), LIMITS[CLOCKS.index(fs)])
            products = fragments(kind, int(row["links"]))
            for j, field in enumerate(("e1_eV", "e2_eV")):
                require((row[field] != "") == (j < len(products)), "product count")
                if row[field]:
                    Fraction(row[field])
            result[key] = row
    require(len(result) == 4 * len(jobs), "missing record")
    for i in jobs:
        for law in (14, 17):
            first, last = (result[i, law, fs] for fs in CLOCKS)
            require(first["contact"] == last["contact"], "contact changed")
            if first["kind"] != "0":
                require(dict(first, deadline="20000") == last, "absorbed endpoint changed")
            else:
                require(int(last["tick"]) >= int(first["tick"]), "backwards stop")
    return result


def score(registration: Path, raw: Path, prefix: Path) -> None:
    data = checked(registration, raw)
    print("raw", digest(raw), "rows", len(data))
    primary = range(0, 3300, 3)
    summary: list[Record] = []
    hist: list[Record] = []
    transitions: list[Record] = []
    for law in (14, 17):
        moves = Counter((int(data[i, law, 2000]["kind"]), int(data[i, law, 20000]["kind"])) for i in primary)
        transitions.extend((law, a, c, n) for (a, c), n in sorted(moves.items()))
        bands: list[str] = []
        for fs in CLOCKS:
            rows = [data[i, law, fs] for i in primary]
            counts = Counter(int(r["kind"]) for r in rows)
            n4, n5 = counts[4], counts[5]
            bands.append(band(n4, n5))
            summary.append((law, fs, len(rows), sum(r["spin"] == "1" for r in rows),
                            *(counts[k] for k in (0, 1, 2, 4, 5, 6)), *odds(n4, n5), bands[-1],
                            band(n4, n5, 1944, 7776), max(abs(float(r["dE"])) for r in rows),
                            sum(int(r["tick"]) for r in rows)))
            bins = {name: [0] * len(BINS) for name in WELLS}
            for r in rows:
                for j, (name, _) in enumerate(fragments(int(r["kind"]), int(r["links"])), 1):
                    bins[name][bisect_right(EDGES, Fraction(r[f"e{j}_eV"]))] += 1
            for name, expected in (("OH", 2*n4), ("H2", n5), ("O2", n5), ("H2O", counts[6])):
                require(sum(bins[name]) == expected, "histogram total")
                hist.append((law, fs, name, expected, *bins[name]))
        print("law", law, "bands", bands, "rescue", bands == ["low", "inside"])
    with DISK.open(encoding="ascii") as src:
        original = list(csv.DictReader(src, delimiter="\t"))
    updated: Counter[int] = Counter()
    for r in original:
        i = int(r["index"])
        fate = int(r["kind"])
        if fate == 0:
            late = data[i, 17, 20000]
            fate = int(late["kind"])
            print("historical censor", i, "primary", late["sample"], "to", fate,
                  "ticks after contact", int(late["tick"]) - int(late["contact"]))
        updated[fate] += 1
    print("conditional full law 17", sorted(updated.items()), "odds", odds(updated[4], updated[5]))
    print("maximum absolute defect including supplements", max(abs(float(r["dE"])) for r in data.values()))
    write_tsv(Path(f"{prefix}_counts.tsv"),
              ("law fs n singlet censor escape return twoOH H2_O2 H2O_O odds lo95 hi95 band "
               "rm25_band max_abs_dE_eV ticks").split(), summary)
    write_tsv(Path(f"{prefix}_hist.tsv"), ["law", "fs", "species", "n", *BINS], hist)
    write_tsv(Path(f"{prefix}_moves.tsv"), ["law", "from2", "to20", "n"], transitions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registration", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--score", type=Path, metavar="RAW", help="read raw rows and use OUTPUT as summary prefix")
    args = parser.parse_args()
    if args.score is None:
        campaign(args.registration, args.output, args.workers)
    else:
        score(args.registration, args.score, args.output)
