"""RM-44. Run PYTHONPATH=src python3 experiments/rm44.py OUTPUT.tsv.

See runs/2027-01-01_rm44_REGISTRATION.md for the frozen decision rule.
No native dependency or cross-experiment imports.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from typing import Protocol

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import bond_order, mixed, valence
from simtheory.contracts.reactive_md.coordination import Graph, Species
from simtheory.contracts.reactive_subcycle import Vecs, vector

REGISTRATION = "d6a0f8bc524a257de953a94ea61fc3edc17cd987946c7f9c528f43f98d7422e0"
MODEL = "586407aa015ff15e685bc48e45d3f3e600b18427439e8fa3620fa08622e35f2c"
# valence.py pin moved to the merged file (PR 151 7f1ba65: docstring/frame-root spelling only;
# registered hash was acff9c53...; physics byte-identical, outputs reproduce).
CONTROL = "e26f6a481f8436158111b34ae99fef725d7646e5b0666121844053963d4c0f0a"
Q, U, BOX, FORCE = b.Q, b.U, 20 * b.Q, 1 << 28
HF = tuple(map(Fraction, ("216.034", "246.844", "470.583", "711.404")))
EV_KJ = Fraction("1.602176634e-19") * Fraction("6.02214076e23") / 1000
CM_EV = Fraction("6.62607015e-34") * 299792458 * 100 / Fraction("1.602176634e-19")
ATCT = "https://atct.anl.gov/Thermochemical%20Data/version%201.148/species/?species_number="
NIST = "https://cccbdb.nist.gov/exp2x.asp?casno="
Edges = tuple[b.Edge, ...]


class Surface(Protocol):
    def __call__(self, sp: Species, edges: Graph, *, seed: int, temperature: int) -> b.Evaluation: ...


@dataclass(frozen=True)
class Molecule:
    """Heavy sites in chain order, then H offsets in mÅ relative to the listed parents."""

    chain: str
    heavy: Vecs
    hydrogen: tuple[tuple[int, b.Vector], ...]
    number: int
    hf: str
    cas: str
    cm: str

    @property
    def species(self) -> Species:
        return tuple(map("HONC".index, self.chain)) + (b.H,) * len(self.hydrogen)

    def energies(self) -> tuple[Fraction, Fraction]:
        d0 = (sum((HF[i] for i in self.species), Fraction()) - Fraction(self.hf)) / EV_KJ
        return d0, d0 + Fraction(self.cm) * CM_EV

    def starts(self) -> Iterator[tuple[str, Vecs]]:
        for tag, scale, heavy_scale in (
            ("nominal", 100, 100), ("small", 94, 94), ("large", 106, 106),
            ("compressed", 100, 88), ("extended", 100, 116),
        ):
            points: list[b.Vector] = []
            for i, (parent, delta) in enumerate((*((j, b.ZERO) for j in range(len(self.chain))), *self.hydrogen)):
                xyz: list[int] = []
                for k in range(3):
                    shift = (17 * i + 13 * k + 7 * i * k + scale) % 31 - 15 if scale != 100 else 0
                    a = self.heavy[parent][k] * heavy_scale + delta[k] * scale + 100 * shift
                    xyz.append(BOX // 2 + b.nearest(a * Q, 100000))
                points.append(vector(*xyz))
            yield tag, tuple(points)

    def matches(self, edges: Edges) -> bool:
        """Exact labelled graph up to any like-element permutation. No bond-order labels."""
        n, size = len(self.chain), len(self.species)
        if len(edges) != size - 1 or any(not 0 <= i < j < size for i, j in edges):
            return False
        hh = {(i, j) for i, j in edges if j < n}
        ends = [(i, j) for i, j in edges if i < n <= j]
        if sorted(j for _, j in ends) != list(range(n, size)):
            return False
        for p in permutations(range(n)):
            if any(self.chain[k] != self.chain[q] for k, q in enumerate(p)):
                continue
            if hh != {(min(i, j), max(i, j)) for i, j in zip(p, p[1:])}:
                continue
            if sorted(i for i, _ in ends) == sorted(p[i] for i, _ in self.hydrogen):
                return True
        return False


Z = b.ZERO
METHYL = ((0, (-363, 1028, 0)), (0, (-363, -514, 890)), (0, (-363, -514, -890)))
LEFT = ((0, (-545, 944, 0)), (0, (-545, -944, 0)))
PANEL = {
    "C2N2": Molecule("NCCN", (Z, (1160, 0, 0), (2540, 0, 0), (3700, 0, 0)), (),
                     278, "308.19", "460195&charge=0", "3404.0"),
    "CH2NH": Molecule("CN", (Z, (1270, 0, 0)), (*LEFT, (1, (510, 883, 0))),
                      105, "96.40", "2053294", "8440.9"),
    "CH3NH2": Molecule("CN", (Z, (1470, 0, 0)), (*METHYL, (1, (370, 470, 820)), (1, (370, 470, -820))),
                       58, "-6.44", "74895", "13061.0"),
    "CH3CHO": Molecule("CCO", (Z, (1500, 0, 0), (2105, 1048, 0)), (*METHYL, (1, (550, -953, 0))),
                       51, "-154.89", "75070", "11738.5"),
    "HNCO": Molecule("NCO", (Z, (1210, 0, 0), (2370, 0, 0)), ((0, (-550, 850, 0)),),
                     139, "-115.92", "75138&charge=0", "4572.2"),
    "propyne": Molecule("CCC", (Z, (1460, 0, 0), (2660, 0, 0)), (*METHYL, (2, (1060, 0, 0))),
                        52, "192.68", "74997", "11818.5"),
    "CH3CN": Molecule("CCN", (Z, (1460, 0, 0), (2620, 0, 0)), METHYL,
                      78, "81.15", "75058", "9623.0"),
    "allene": Molecule("CCC", (Z, (1310, 0, 0), (2620, 0, 0)), (*LEFT, (2, (545, 0, 944)), (2, (545, 0, -944))),
                       60, "197.43", "463490", "11660.0"),
}
CONTROLS = {
    "N2": Molecule("NN", (Z, (1098, 0, 0)), (), 4, "0", "7727379", "1175.778"),
    "CO": Molecule("CO", (Z, (1128, 0, 0)), (), 40, "-113.799", "630080", "1081.747"),
}


@dataclass(frozen=True)
class Search:
    sp: Species
    surface: Surface

    def evaluate(self, graph: Graph) -> b.Evaluation:
        return self.surface(self.sp, graph, seed=7, temperature=2000)

    def at(self, x: Vecs) -> b.Evaluation:
        return self.evaluate(mixed.neighbours(BOX, x))

    def descend(self, x: Vecs) -> tuple[Vecs, b.Evaluation, int, str]:
        ev = self.at(x)
        step, cap = 2 * 10**12, Q // 25
        for n in range(4000):
            peak = max(abs(c) for v in ev.kick for c in v)
            if 5000 * peak <= FORCE:
                return x, ev, n, "force"
            while step:
                num, den = step * Q, 10**14 * FORCE
                if num * peak > cap * den:
                    num, den = cap, peak
                trial = tuple(vector(*((v + b.nearest(f * num, den)) % BOX for v, f in zip(p, g, strict=True)))
                              for p, g in zip(x, ev.kick, strict=True))
                if trial == x:
                    return x, ev, n, "grid"
                new = self.at(trial)
                if new.potential < ev.potential:
                    x, ev = trial, new
                    step = min(10**14, (13 * step + 9) // 10)
                    break
                step //= 2
            else:
                return x, ev, n, "stalled"
        return x, ev, 4000, "limit"

    def residual(self, x: Vecs) -> Fraction:
        h, largest = Q >> 14, 0
        for i, p in enumerate(x):
            for k in range(3):
                values: list[int] = []
                for shift in (h, -h):
                    y = list(x)
                    y[i] = vector(*((v + (shift if j == k else 0)) % BOX for j, v in enumerate(p)))
                    values.append(self.at(tuple(y)).potential)
                largest = max(largest, abs(values[0] - values[1]))
        return Fraction(largest * Q, 2 * h * U)

    def cuts(self, x: Vecs, ev: b.Evaluation) -> tuple[int, ...]:
        """Remove every cross interaction for each cut of an already matched tree."""
        edges = mixed.neighbours(BOX, x)
        costs: list[int] = []
        for cut in ev.bonds:
            group = {cut[0]}
            for _ in range(len(x)):
                for e in ev.bonds:
                    if e != cut and group.intersection(e):
                        group.update(e)
            if cut[1] in group:
                raise ValueError("cycle")
            keep = {(i, j): d for (i, j), d in edges.items() if (i in group) == (j in group)}
            costs.append(self.evaluate(keep).potential - ev.potential)
        return tuple(costs)


@dataclass(frozen=True)
class Endpoint:
    tag: str
    x: Vecs
    ev: b.Evaluation
    steps: int
    stop: str
    grad: Fraction
    costs: tuple[int, ...]

    @property
    def status(self) -> str:
        if self.grad > Fraction(1, 500):
            return "unresolved"
        if not self.costs:
            return "census"
        if min(self.costs) * 10000 <= U:
            return "cut"
        return "retained"

    @property
    def binding(self) -> Fraction:
        return Fraction(-self.ev.potential, U)


def solve(m: Molecule, surface: Surface) -> list[Endpoint]:
    opt = Search(m.species, surface)
    if opt.evaluate({}).potential != 0:
        raise ValueError("isolated atom limit")
    ends: list[Endpoint] = []
    for tag, start in m.starts():
        x, ev, n, stop = opt.descend(start)
        costs = opt.cuts(x, ev) if m.matches(ev.bonds) else ()
        ends.append(Endpoint(tag, x, ev, n, stop, opt.residual(x), costs))
    return ends


def winner(ends: list[Endpoint]) -> Endpoint | None:
    return min((r for r in ends if r.status == "retained"), key=lambda r: r.ev.potential, default=None)


def score(errors: list[Fraction], count: int) -> tuple[Fraction, Fraction, bool]:
    if not errors:
        raise ValueError("no retained targets")
    mean = sum(map(abs, errors), Fraction()) / len(errors)
    worst = max(map(abs, errors))
    return mean, worst, len(errors) == count and mean <= 10 and worst <= 25


def fmt(value: Fraction) -> str:
    return f"{float(value):.9f}"


HEADER = ("law sample molecule species start status selected steps stop max_fd_eV_A bonds cuts_eV "
          "min_cut_eV stationary_proxy_eV hf0_kJmol D0_eV ZPE_cm-1 ZPE_eV ref_De_eV law_De_eV error_eV "
          "error_pct potential_Q59 endpoint_Q32 atct_url nist_url").split()


def row(law: int, name: str, m: Molecule, r: Endpoint, chosen: bool) -> list[str]:
    d0, ref = m.energies()
    err = r.binding - ref
    fields = [
        str(law), "panel" if name in PANEL else "control", name, "".join("HONC"[i] for i in m.species),
        r.tag, r.status, str(int(chosen)), str(r.steps), r.stop, fmt(r.grad),
        ",".join(f"{i}-{j}" for i, j in r.ev.bonds) or "-",
        ",".join(fmt(Fraction(c, U)) for c in r.costs), fmt(Fraction(min(r.costs), U)) if r.costs else "",
        fmt(r.binding) if r.status != "unresolved" else "", m.hf, fmt(d0), m.cm, fmt(ref - d0), fmt(ref),
        fmt(r.binding) if chosen else "", fmt(err) if chosen else "", fmt(100 * err / ref) if chosen else "",
        str(r.ev.potential), ";".join(",".join(map(str, p)) for p in r.x), ATCT + str(m.number), NIST + m.cas,
    ]
    if len(fields) != len(HEADER):
        raise ValueError("width")
    return fields


def verify() -> None:
    reg = Path(__file__).resolve().parents[1] / "runs/2027-01-01_rm44_REGISTRATION.md"
    for path, expected in ((reg, REGISTRATION), (Path(bond_order.__file__), MODEL), (Path(valence.__file__), CONTROL)):
        if sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != expected:
            raise ValueError(f"pin mismatch {path.name}")
    if (bond_order.LAW, bond_order.RULESET) != (28, 0x434D001B):
        raise ValueError("wrong model")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    verify()
    print("registration", REGISTRATION, flush=True)
    table = ["\t".join(HEADER)]
    for model in (bond_order, valence):
        errors: list[Fraction] = []
        for name, m in {**PANEL, **CONTROLS}.items():
            ends = solve(m, model.evaluate)
            win = winner(ends)
            for r in ends:
                table.append("\t".join(row(model.LAW, name, m, r, win is r)))
            ref = m.energies()[1]
            kept = sum(r.status == "retained" for r in ends)
            lowest = min((r for r in ends if r.status != "unresolved"), key=lambda r: r.ev.potential, default=None)
            print(model.LAW, name, f"kept={kept}/{len(ends)}", "ref", fmt(ref),
                  "De", fmt(win.binding) if win else "-", "err_pct", fmt(100 * (win.binding - ref) / ref) if win else "-",
                  "best", win.tag if win else "-", "lowest", lowest.status if lowest else "unresolved", flush=True)
            if win and name in PANEL:
                errors.append(100 * (win.binding - ref) / ref)
        if errors:
            mean, worst, passed = score(errors, len(PANEL))
            print(model.LAW, f"panel={len(errors)}/{len(PANEL)}", "MAPE", fmt(mean), "max", fmt(worst),
                  "PASS" if passed else "FAIL", flush=True)
        else:
            print(model.LAW, "panel=0 FAIL")
    args.output.write_bytes(("\n".join(table) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
