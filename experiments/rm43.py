"""RM-43. Relax the twelve unfitted targets on the unmodified law-27 surface.

PYTHONPATH=src python experiments/rm43.py runs/2027-01-01_rm43.tsv
See runs/2027-01-01_rm43_REGISTRATION.md. No optional accelerators.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import isqrt
from pathlib import Path

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import mixed, valence
from simtheory.contracts.reactive_subcycle import Vecs, vector

Q, U, BOX = b.Q, b.U, 20 * b.Q
FORCE, PROBE = 1 << 28, Q >> 14
REGISTRATION = "4ec95cb276699ba8df3c8edc88e69c41e71b01db177993db19600beb15bd60d3"
# valence.py after the main merge (docstring and frame-root spelling only since the 9e7c857 run,
# which pinned caf1f6ec...; the physics is byte-identical and rm43.tsv reproduces).
LAW_HASH = "e26f6a481f8436158111b34ae99fef725d7646e5b0666121844053963d4c0f0a"
ELEMENTS = "HONC"
ATCT = "https://atct.anl.gov/Thermochemical%20Data/version%201.148/species/?species_number="
NIST = "https://cccbdb.nist.gov/exp2x.asp?casno="
HF = tuple(map(Fraction, ("216.034", "246.844", "470.583", "711.404")))
EV_KJ = Fraction("1.602176634e-19") * Fraction("6.02214076e23") / 1000
CM_EV = Fraction("6.62607015e-34") * 299792458 * 100 / Fraction("1.602176634e-19")
# ATcT gas ID, formation at 0 K in kJ/mol, NIST query and ZPE in cm^-1,
# Petruzielo et al. Table 5 ZPE in kcal/mol (sensitivity only).
DATA = {
    "CH": (114, "592.994", "3315375&charge=0", "1416.074", "4.04"),
    "CH2": (65, "391.079", "2465567", "3479.5", "10.55"),
    "CH3": (33, "149.879", "2229074", "6362.3", "18.55"),
    "NH": (133, "358.75", "13774920", "1623.563", "4.64"),
    "NH2": (91, "188.92", "13770406&charge=0", "4008.9", "11.84"),
    "HCN": (47, "129.685", "74908", "3412.5", "9.95"),
    "H2CO": (38, "-105.380", "50000", "5643.5", "16.52"),
    "C2H2": (39, "228.88", "74862", "5660.5", "16.5"),
    "C2H4": (31, "60.90", "74851", "10784.7", "31.66"),
    "C2H6": (28, "-68.38", "74840", "15853.5", "46.23"),
    "N2H4": (336, "111.71", "302012", "11204.9", "32.68"),
    "CH3OH": (34, "-189.91", "67561", "10848.5", "31.72"),
}


@dataclass(frozen=True)
class Target:
    # One or two heavy atoms come first. Each terminus lists H offsets in mÅ.
    heavy: str
    left: Vecs
    span: int = 0
    right: Vecs = ()

    @property
    def species(self) -> tuple[int, ...]:
        return tuple(map(ELEMENTS.index, self.heavy)) + (b.H,) * (len(self.left) + len(self.right))

    @property
    def second(self) -> set[int]:
        return {1, *range(2 + len(self.left), len(self.species))} if self.span else set()

    def starts(self) -> Iterator[tuple[str, Vecs]]:
        coords = (b.ZERO, *((b.ZERO,) if self.span else ()), *self.left, *self.right)
        variants = [("nominal", 100, self.span), ("small", 94, self.span), ("large", 106, self.span)]
        if self.span:
            variants += [("short", 100, 1120), ("long", 100, 1780)]
        for label, scale, span in variants:
            def point(i: int, p: b.Vector, s: int = scale, d: int = span) -> b.Vector:
                def coordinate(k: int, v: int) -> int:
                    a = v + (d if k == 0 and i in self.second else 0)
                    delta = (17 * i + 13 * k + 7 * i * k + s) % 31 - 15 if s != 100 else 0
                    return BOX // 2 + b.nearest(Q * (s * a + 100 * delta), 100000)
                return vector(*(coordinate(k, v) for k, v in enumerate(p)))
            yield label, tuple(point(i, p) for i, p in enumerate(coords))

    def matches(self, bonds: tuple[b.Edge, ...]) -> bool:
        # These targets are trees of one or two centers with terminal H only.
        if len(bonds) != len(self.species) - 1 or (self.span and (0, 1) not in bonds):
            return False
        n = len(self.heavy)
        ends = [(i, j) for i, j in bonds if i < n <= j]
        return (sorted(j for _, j in ends) == list(range(n, len(self.species)))
                and sum(i == 0 for i, _ in ends) == len(self.left))


METHYL: Vecs = ((-363, 1028, 0), (-363, -514, 890), (-363, -514, -890))
TARGETS = {
    "CH": Target("C", ((1120, 0, 0),)),
    "CH2": Target("C", ((422, 994, 0), (422, -994, 0))),
    "CH3": Target("C", ((1080, 0, 0), (-540, 935, 0), (-540, -935, 0))),
    "NH": Target("N", ((1036, 0, 0),)),
    "NH2": Target("N", ((635, 798, 0), (635, -798, 0))),
    "HCN": Target("CN", ((-1065, 0, 0),), 1156),
    "H2CO": Target("CO", ((-590, 936, 0), (-590, -936, 0)), 1210),
    "C2H2": Target("CC", ((-1060, 0, 0),), 1200, ((1060, 0, 0),)),
    "C2H4": Target("CC", ((-560, 930, 0), (-560, -930, 0)), 1330, ((560, 930, 0), (560, -930, 0))),
    "C2H6": Target("CC", METHYL, 1530, ((363, -1028, 0), (363, 514, 890), (363, 514, -890))),
    "N2H4": Target("NN", ((-380, 624, 712), (-380, 624, -712)), 1450, ((380, -712, 624), (380, 712, 624))),
    "CH3OH": Target("CO", METHYL, 1430, ((330, -904, 0),)),
}


def references(name: str) -> tuple[Fraction, Fraction, Fraction]:
    _, hf, _, cm, alt = DATA[name]
    d0 = (sum(HF[i] for i in TARGETS[name].species) - Fraction(hf)) / EV_KJ
    return d0, d0 + Fraction(cm) * CM_EV, d0 + Fraction(alt) * Fraction("4.184") / EV_KJ


def evaluate(sp: tuple[int, ...], x: Vecs) -> b.Evaluation:
    return valence.evaluate(sp, mixed.neighbours(BOX, x), seed=7, temperature=2000)


def descend(sp: tuple[int, ...], x: Vecs) -> tuple[Vecs, b.Evaluation, int, str]:
    """Backtracking steepest descent. Step units are 10^-14 Å²/eV."""
    ev = evaluate(sp, x)
    step = 2 * 10**12
    limit = Q // 25
    for iteration in range(4000):
        peak = max(abs(v) for row in ev.kick for v in row)
        if 5000 * peak <= FORCE:
            return x, ev, iteration, "force"
        # Cap each displacement at 0.04 Å before rounding down the cap to Q.
        while step:
            def move(p: int, v: int, size: int = step, norm: int = peak) -> int:
                dx = (b.nearest(v * limit, norm) if size * norm * Q > 10**14 * FORCE * limit
                      else b.nearest(size * v * Q, 10**14 * FORCE))
                return (p + dx) % BOX
            trial = tuple(vector(*(move(p, v) for p, v in zip(row, kick, strict=True)))
                          for row, kick in zip(x, ev.kick, strict=True))
            if trial == x:
                return x, ev, iteration, "grid"
            new = evaluate(sp, trial)
            if new.potential < ev.potential:
                x, ev = trial, new
                step = min(10**14, (13 * step + 9) // 10)
                break
            step //= 2
        else:
            return x, ev, iteration, "stalled"
    return x, ev, 4000, "limit"


def residual(sp: tuple[int, ...], x: Vecs) -> Fraction:
    """Independent central differences in eV/Å, without reading the kick."""
    largest = 0
    for i, p in enumerate(x):
        for k in range(3):
            values = []
            for h in (PROBE, -PROBE):
                y = list(x)
                y[i] = vector(*((v + (h if j == k else 0)) % BOX for j, v in enumerate(p)))
                values.append(evaluate(sp, tuple(y)).potential)
            largest = max(largest, abs(values[0] - values[1]))
    return Fraction(largest * Q, 2 * PROBE * U)


def separation(target: Target, x: Vecs, ev: b.Evaluation) -> tuple[int, ...]:
    """Frozen single cuts. Removing all cross edges is infinite separation."""
    graph = mixed.neighbours(BOX, x)
    n = len(target.heavy)
    groups = [{i} for i in range(n, len(x))]
    if target.span:
        # Use the actual H assignment when the census matches.
        groups.insert(0, {1, *(j for i, j in ev.bonds if i == 1 and j >= n)}
                      if target.matches(ev.bonds) else target.second)
    costs = []
    for group in groups:
        sub = {(i, j): d for (i, j), d in graph.items() if (i in group) == (j in group)}
        apart = valence.evaluate(target.species, sub, seed=7, temperature=2000)
        costs.append(apart.potential - ev.potential)
    return tuple(costs)


@dataclass(frozen=True)
class Endpoint:
    label: str
    x: Vecs
    ev: b.Evaluation
    iterations: int
    stop: str
    grad: Fraction
    match: bool
    cuts: tuple[int, ...]

    @property
    def binding(self) -> Fraction:
        return Fraction(-self.ev.potential, U)

    @property
    def status(self) -> str:
        if self.grad > Fraction(1, 500):
            return "unresolved"
        if not self.match:
            return "census"
        if min(self.cuts) * 10000 <= U:
            return "cut"
        return "retained"

    def bonds(self) -> str:
        return ",".join(f"{i}-{j}" for i, j in self.ev.bonds) or "-"


def solve(target: Target) -> list[Endpoint]:
    sp = target.species
    if valence.evaluate(sp, {}, seed=7).potential != 0:
        raise ValueError("nonzero separated atom limit")
    rows = []
    for label, initial in target.starts():
        x, ev, steps, stop = descend(sp, initial)
        rows.append(Endpoint(label, x, ev, steps, stop, residual(sp, x),
                             target.matches(ev.bonds), separation(target, x, ev)))
    return rows


def choose(rows: list[Endpoint], *, diagnostic: bool = False) -> Endpoint | None:
    keep = (r for r in rows if r.status == "retained" or (diagnostic and r.status != "unresolved"))
    return min(keep, key=lambda r: r.ev.potential, default=None)


def percent(law: Fraction, ref: Fraction) -> Fraction:
    return 100 * (law - ref) / ref


def score(errors: Sequence[Fraction], unresolved: bool = False) -> tuple[Fraction, Fraction, bool]:
    if not errors:
        raise ValueError("no represented molecules")
    mean = sum(map(abs, errors), Fraction()) / len(errors)
    worst = max(map(abs, errors))
    return mean, worst, not unresolved and mean <= 10 and worst <= 25


def decimal(v: Fraction, signed: bool = False) -> str:
    # Formatting only. Do not round before deciding the gates.
    return format(float(v), "+.8f" if signed else ".8f")


HEADER = (
    "molecule species status n_retained n_starts hf0_kJmol D0_eV ZPE_cm-1 ZPE_eV ref_De_eV "
    "law_De_eV error_eV error_pct alt_ref_De_eV alt_error_pct endpoint_start bonds_0based "
    "r01_A min_cut_eV first_cut_eV max_fd_eV_A lowest_start lowest_binding_eV lowest_proxy_error_pct "
    "endpoint_Q32 atct_url nist_url verification"
).split()


def table_row(name: str, runs: list[Endpoint]) -> list[str]:
    win, low = choose(runs), choose(runs, diagnostic=True)
    display = win or low
    d0, ref, alt = references(name)
    number, hf, query, zpe, _ = DATA[name]
    target = TARGETS[name]
    fields = [
        name, "".join(ELEMENTS[s] for s in target.species),
        display.status if display else "unresolved",
        str(sum(r.status == "retained" for r in runs)), str(len(runs)),
        hf, decimal(d0), zpe, decimal(ref - d0), decimal(ref),
        decimal(win.binding) if win else "",
        decimal(win.binding - ref, True) if win else "",
        decimal(percent(win.binding, ref), True) if win else "",
        decimal(alt), decimal(percent(win.binding, alt), True) if win else "",
    ]
    if display:
        p, q = display.x[:2]
        sq = sum(((a - c + BOX // 2) % BOX - BOX // 2)**2 for a, c in zip(p, q, strict=True))
        fields.extend([display.label, display.bonds(), decimal(Fraction(isqrt(sq), Q)),
                       decimal(Fraction(min(display.cuts), U)), decimal(Fraction(display.cuts[0], U)),
                       decimal(display.grad)])
    else:
        fields.extend([""] * 6)
    fields.extend([
        low.label if low else "", decimal(low.binding) if low else "",
        decimal(percent(low.binding, ref), True) if low else "",
        ";".join(",".join(map(str, p)) for p in display.x) if display else "",
        ATCT + str(number), NIST + query, "inputs_verified_De_derived",
    ])
    if len(fields) != len(HEADER):
        raise ValueError("table width")
    return fields


def verify() -> None:
    registration = Path(__file__).resolve().parents[1] / "runs/2027-01-01_rm43_REGISTRATION.md"
    for path, digest in ((registration, REGISTRATION), (Path(valence.__file__), LAW_HASH)):
        if sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(f"pin mismatch {path.name}")
    if (valence.LAW, valence.RULESET) != (27, 0x434D001A) or DATA.keys() != TARGETS.keys():
        raise ValueError("wrong model or panel")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    verify()
    print("registration", REGISTRATION)
    print("name start steps stop binding_eV max_fd_eV_A status bonds first_cut_eV min_cut_eV")
    lines = ["\t".join(HEADER)]
    groups: dict[str, dict[str, Fraction]] = {k: {} for k in ("primary", "alternative", "without_CH_NH", "proxy")}
    unresolved = False
    for name, target in TARGETS.items():
        rows = solve(target)
        for r in rows:
            print(name, r.label, r.iterations, r.stop, decimal(r.binding), decimal(r.grad), r.status,
                  r.bonds(), decimal(Fraction(r.cuts[0], U)), decimal(Fraction(min(r.cuts), U)), flush=True)
        _, ref, alt = references(name)
        win, low = choose(rows), choose(rows, diagnostic=True)
        if low is None:
            unresolved = True
        else:
            groups["proxy"][name] = percent(low.binding, ref)
        if win:
            groups["primary"][name] = percent(win.binding, ref)
            groups["alternative"][name] = percent(win.binding, alt)
            if name not in {"CH", "NH"}:
                groups["without_CH_NH"][name] = percent(win.binding, ref)
        lines.append("\t".join(table_row(name, rows)))
    args.output.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    for group, data in groups.items():
        if not data:
            print(group, "n=0 FAIL")
            continue
        avg, worst, passed = score(list(data.values()), unresolved)
        print(group, f"n={len(data)}", "MAPE", decimal(avg), "max", decimal(worst),
              max(data, key=lambda key: abs(data[key])), "PASS" if passed else "FAIL")


if __name__ == "__main__":
    main()
