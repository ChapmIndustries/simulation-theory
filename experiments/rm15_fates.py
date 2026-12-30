"""Exploratory RM-15 checks at 1500 K. No changes to endpoints or rates."""

from __future__ import annotations

import csv
import sys
from collections import Counter
from itertools import combinations
from math import sqrt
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


if __name__ == "__main__":
    {"terminal": terminal, "energy": energy}[sys.argv[1]](Path(sys.argv[2]))
