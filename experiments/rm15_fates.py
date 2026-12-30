"""Exploratory RM-15 checks at 1500 K. No changes to endpoints or rates."""

from __future__ import annotations

import csv
import hashlib
import multiprocessing as mp
import sys
import time
from collections import Counter
from importlib import import_module
from itertools import combinations
from math import floor, sqrt
from pathlib import Path
from statistics import median

from experiments import reactive_md_rm15 as rm
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub

# Constrained forward heights and separated well depths, RM-13.
CRESTS = (0.244182, 0.590112, 0.706, 0.0, 0.157948, 0.0, 0.0)
DEPTHS = (4.478 + 4.411, 4.478, 5.117, 7.20, 4.411 + 7.20)


def total_energy(frame: b.State) -> float:
    return sub.Subcycle(8, frame).numerator(rm.force(9, frame)) / md.TRANSFER.DEN


def distance(state: b.State, i: int, j: int) -> float:
    return sqrt(sum((u - v) ** 2 for u, v in zip(state.x[i], state.x[j], strict=True))) / b.Q


def inspect_case(case: int, state: b.State) -> tuple[str, float, float]:
    # Describe the instantaneous contact graph at the deadline. This
    # looser outer graph cannot be substituted for the product observer.
    labels = list(range(len(state.species)))
    edges: set[tuple[int, int]] = set()
    for i, j in combinations(labels.copy(), 2):
        if distance(state, i, j) < b.PARAM[state.species[i] + state.species[j]][4] / 100:
            edges.add((i, j))
            left, right = labels[i], labels[j]
            labels = [left if v == right else v for v in labels]
    formula = " + ".join(
        sorted("".join(sorted("HO"[e] for i, e in enumerate(state.species) if labels[i] == k)) for k in set(labels))
    )
    if case != 3:
        return formula, 0.0, 0.0
    r = distance(state, 2, 3)
    if labels.count(labels[0]) != 4:
        return formula, r, 0.0
    if (2, 3) not in edges or not any((0, i) in edges and (1, 5 - i) in edges for i in (2, 3)):
        return "other H2O2 graph", r, 0.0
    if len(edges) > 3:
        return "HOOH with extra edges", r, 0.0
    # Instantaneous O-O relative radial KE, not a mode-specific barrier test.
    sync = b.plus(state.p, rm.force(9, state).kick)
    radial = sum((u - v) * (p - q) for u, v, p, q in zip(state.x[2], state.x[3], sync[2], sync[3], strict=True))
    speed = radial / (r * b.Q**2 * 128 * b.MASS[1] * qct.DT)
    return "HOOH chain", r, 0.25 * qct.AMU * qct.MASS[1] * speed**2


def terminal(path: Path) -> None:
    with path.open() as f:
        selected = [
            r
            for r in csv.DictReader(f, delimiter="\t")
            if r["law"] == "9" and r["T"] == "1500" and r["case"] in ("3", "4") and int(r["index"]) < 240
        ]
    assert len({(r["case"], r["index"]) for r in selected}) == len(selected) == 480
    with Path("runs/2026-12-29_rm15_terminal.tsv").open("w") as f:
        print(
            "case",
            "index",
            "fs_from_contact",
            "outer_graph",
            "oo_A_case3",
            "radial_eV_if_chain",
            "dE",
            sep="\t",
            file=f,
        )
        cnt: Counter[tuple[int, str]] = Counter()
        for r in sorted(selected, key=lambda v: (int(v["case"]), int(v["index"]))):
            if r["status"] != "2":
                continue
            c, i = int(r["case"]), int(r["index"])
            st, _, _ = rm.launch(9, c, 1500, i)
            *obs, x, p = rm.advance(9, c, st)
            assert list(map(int, [r[k] for k in rm.RAW[6:-2]])) == obs[:-1]
            end = b.State(st.box, st.species, x, p, obs[0])
            de = total_energy(end) - total_energy(st)
            assert abs(de - float(r["dE"])) < 1e-12
            label, d, ke = inspect_case(c, end)
            cnt[c, label] += 1
            print(
                c,
                i,
                round((obs[0] - obs[2]) * qct.DT, 5),
                label,
                round(d, 6) if c == 3 else "-",
                round(ke, 7) if label == "HOOH chain" else "-",
                f"{de:.6g}",
                sep="\t",
                file=f,
            )
        print("deadline replay", sorted(cnt.items()))


def energy(path: Path) -> None:
    with path.open() as f:
        selected = [r for r in csv.DictReader(f, delimiter="\t") if r["law"] == "9" and r["T"] == "1500"]
    with Path("runs/2026-12-29_rm15_energy.tsv").open("w") as f:
        print(
            "ch",
            "n",
            "contact",
            "accessible",
            "inner_access",
            "formed_access",
            "kept_access",
            "kept_below",
            "median_total_eV",
            "median_total_hits_eV",
            sep="\t",
            file=f,
        )
        for case in range(5):
            group = [r for r in selected if int(r["case"]) == case]
            energies = [total_energy(rm.launch(9, case, 1500, int(r["index"]))[0]) + DEPTHS[case] for r in group]
            for ch in rm.CHANNELS[case]:

                def bit(r: dict[str, str], name: str, ch: int = ch) -> bool:
                    return bool(int(r[name]) & (1 << ch))

                hit = [e for e, r in zip(energies, group, strict=True) if bit(r, "valid")]
                access = [
                    r for e, r in zip(energies, group, strict=True) if int(r["contact"]) >= 0 and e >= CRESTS[ch - 1]
                ]
                above = sum(bit(r, "valid") for r in access)
                print(
                    ch,
                    len(group),
                    sum(int(r["contact"]) >= 0 for r in group),
                    len(access),
                    sum(int(r["close"]) >= 0 for r in access),
                    sum(bit(r, "seen") for r in access),
                    above,
                    len(hit) - above,
                    round(median(energies), 6),
                    round(median(hit), 6) if hit else "-",
                    sep="\t",
                    file=f,
                )


_LONG = floor(2000 / qct.DT)
_ROOT = "runs/2026-12-30_rm19_"
_EXTRA = "RM15 graph200 short_graph oo_A radial_eV final_tick fate start_ticks start_fs final_graph final_dE".split()


def _follow(job: tuple[int, int]) -> tuple[tuple[object, ...], float]:
    before = time.process_time()
    t, i = job
    st, impact, energy = rm.launch(9, 3, t, i)
    run = import_module("experiments._qct").run
    *obs, x, p, end_tick, kind, split, at200, ex, ep = run(
        9, 3, st.x, st.p, -2, rm.WAIT, rm.LIMIT, rm.tables(), _LONG
    )
    short = b.State(st.box, st.species, x, p, obs[0])
    end = b.State(st.box, st.species, ex, ep, end_tick)
    if not st.momentum() == short.momentum() == end.momentum():
        raise ArithmeticError("long replay momentum")
    initial = sub.Subcycle(8, st).numerator(rm.force(9, st))

    def de(frame: b.State) -> float:
        return (sub.Subcycle(8, frame).numerator(rm.force(9, frame)) - initial) / md.TRANSFER.DEN

    label, r, ke = inspect_case(3, short)
    final = inspect_case(3, end)[0]
    fate = {0: "censored", 1: "escape", 2: "H+HO2", 3: "timeout", 4: "2OH", 5: "H2+O2", 6: "H2O+O"}[kind]
    if kind == 0 and (final.startswith("HOOH") or final == "other H2O2 graph"):
        fate = "HOOH*" if final.startswith("HOOH") else "other_bound"
    if obs[1] == 1 and (1 << kind) != obs[6]:
        raise ArithmeticError("early product changed")
    row = (
        9, 3, t, i, impact, energy, *obs, de(short), int(t != 1500 or i < 1150), at200, label,
        r, ke if label == "HOOH chain" else "-", end_tick, fate, split,
        split * qct.DT if split >= 0 else "-", final, de(end),
    )
    return row, time.process_time() - before


def residence(path: Path, *, resume: bool = False) -> None:
    """Descriptive v0.9 replay. Preserve the short and long endpoints separately."""
    rm.tables()
    start = time.perf_counter()
    jobs = [(t, i) for i in range(3300) for t in (1500, 1000, 2000) if i < 160 or t == 1500]
    if resume:
        with path.open() as saved:
            data = csv.reader(saved, delimiter="\t")
            if next(data) != rm.RAW + _EXTRA:
                raise ValueError("residence header")
            done: set[tuple[int, int]] = set()
            for record in data:
                key = int(record[2]), int(record[3])
                if key in done or len(record) != len(rm.RAW + _EXTRA):
                    raise ValueError("bad row")
                done.add(key)
        jobs = [job for job in jobs if job not in done]
        if len(done) + len(jobs) != 3620:
            raise ValueError("unexpected launch")
        print("previous", len(done), "pending", len(jobs), flush=True)
    cpu = 0.0
    with path.open("a" if resume else "x") as f, mp.get_context("fork").Pool(9) as pool:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        if not resume:
            writer.writerow(rm.RAW + _EXTRA)
        for j, (row, cost) in enumerate(pool.imap_unordered(_follow, jobs), 1):
            writer.writerow(row)
            f.flush()
            cpu += cost
            if j % 100 == 0:
                print(j, len(jobs), round(cpu, 2), round(time.perf_counter() - start, 2), flush=True)
    print("worker_cpu_s", cpu, "wall_s", time.perf_counter() - start)
    print("raw", hashlib.sha256(path.read_bytes()).hexdigest())


def summarize(path: Path) -> None:
    """Report by original deadline, fate and time to first retained separation."""
    with path.open() as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == rm.RAW + _EXTRA
        rows = sorted(reader, key=lambda x: (int(x["T"]), int(x["index"])))
    assert [(int(r["T"]), int(r["index"])) for r in rows] == [
        (t, i) for t in (1000, 1500, 2000) for i in range(3300 if t == 1500 else 160)
    ]
    with Path("runs/2026-12-29_rm15_primary_raw.tsv").open() as f:
        old = {
            (r["T"], r["index"]): r
            for r in csv.DictReader(f, delimiter="\t") if r["law"] == "9" and r["case"] == "3"
        }
    assert len(old) == 1470
    for r in rows:
        assert r["law"] == "9" and r["case"] == "3"
        t, i = r["T"], r["index"]
        assert int(r["RM15"]) == int((t, i) in old)
        if (t, i) in old:
            assert all(r[k] == old[t, i][k] for k in rm.RAW if k != "common")
        if r["status"] == "2":
            assert int(r["ticks"]) - int(r["contact"]) >= rm.LIMIT and int(r["graph200"]) >= 0
        if r["fate"] in ("2OH", "H2+O2", "H2O+O", "H+HO2"):
            start = int(r["start_ticks"])
            assert 0 <= start <= _LONG and int(r["final_tick"]) == int(r["contact"]) + start + rm.WAIT
            assert float(r["start_fs"]) == start * qct.DT
        else:
            assert int(r["start_ticks"]) == -1
    print("case 3 overlap", len(old), "long ticks", _LONG, "wait", rm.WAIT, "short", rm.LIMIT)
    print("endpoint |dE|", max(abs(float(r["final_dE"])) for r in rows))
    print("steps", sum(max(int(r["ticks"]), int(r["final_tick"])) for r in rows))
    ends = (100, 200, 300, 400, 500, 750, 1000, 1500, 2000)
    short_counts: Counter[tuple[str, int, str, str, str]] = Counter()
    bins: Counter[tuple[str, int, str, str, int]] = Counter()
    for study in ("RM15", "RM17"):
        for temp in (1000, 1500, 2000):
            group = [r for r in rows if int(r["T"]) == temp and (study == "RM17" or r["RM15"] == "1")]
            deadline = [r for r in group if r["status"] == "2"]
            print(study, temp, len(group), "short", sorted(Counter(r["valid"] for r in group).items()))
            print("all", sorted(Counter(r["fate"] for r in group).items()))
            print("deadline", len(deadline), sorted(Counter(r["fate"] for r in deadline).items()))
            for r in deadline:
                short_counts[study, temp, r["short_graph"], r["fate"], r["final_graph"]] += 1
            for which, part in (("all", group), ("deadline", deadline)):
                for r in part:
                    edge = -1 if r["start_fs"] == "-" else next(j for j in ends if float(r["start_fs"]) <= j)
                    bins[study, temp, which, r["fate"], edge] += 1
    with Path(_ROOT + "residence.tsv").open("w") as out:
        w = csv.DictWriter(out, fieldnames=rm.RAW + _EXTRA, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with Path(_ROOT + "fates.tsv").open("w") as f:
        print("study", "T", "deadline_graph", "fate", "end_graph", "n", sep="\t", file=f)
        for key, n in sorted(short_counts.items()):
            print(*key, n, sep="\t", file=f)
    with Path(_ROOT + "times.tsv").open("w") as f:
        print("study", "T", "subset", "fate", "upper_fs", "n", sep="\t", file=f)
        for bucket, count in sorted(bins.items()):
            print(*bucket, count, sep="\t", file=f)


if __name__ == "__main__":
    actions = {"terminal": terminal, "energy": energy, "residence": residence, "summarize": summarize}
    if sys.argv[1] == "resume":
        residence(Path(sys.argv[2]), resume=True)
    else:
        actions[sys.argv[1]](Path(sys.argv[2]))
