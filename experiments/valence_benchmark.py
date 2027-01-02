"""Static benchmark of laws 23 and 27 against measured atomization energies.

Each molecule is relaxed (numerical steepest descent on the exact integer
potential, positions rounded to the Q = 2^32 grid) from a textbook geometry
in a 20 Å box, and its binding energy is compared with the measured
zero-point-exclusive atomization energy De (Minnesota MGAE109 database,
best estimates: https://comp.chem.umn.edu/db/dbs/mgae109.html). Measured
D0 (with zero-point energy removed) is lower by the zero-point energy.

    python experiments/valence_benchmark.py OUT.tsv

Writes one row per molecule with law-23 and law-27 binding, the measured
De and the relaxed first bond length. Takes about a minute.
"""

from __future__ import annotations

import math
import sys

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import mixed, valence

H, O, N, C = 0, 1, 2, 3
Q, U = b.Q, b.U
BOX = 20 * Q
KCAL = 23.060548  # kcal/mol per eV

# MGAE109 best-estimate De, kcal/mol (REF2 column).
MEASURED = {
    "H2": 109.49, "OH": 107.19, "H2O": 232.75, "CH": 84.18, "CH2": 190.66, "CH3": 307.79, "CH4": 420.34,
    "NH": 83.10, "NH2": 182.59, "NH3": 298.02, "CO": 259.42, "CO2": 389.61, "N2": 228.48, "NO": 152.70,
    "CN": 181.27, "HCN": 313.34, "H2CO": 374.35, "C2H2": 405.35, "C2H4": 563.51, "C2H6": 712.80,
}
FITTED = {"CH4", "NH3"}


def _tet(n: int, r: float) -> list[tuple[float, ...]]:
    dirs = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    return [(0, 0, 0)] + [tuple(r * c / math.sqrt(3) for c in d) for d in dirs[:n]]


def _fan(n: int, r: float, step: float | None = None) -> list[tuple[float, ...]]:
    turn = 2 * math.pi / n if step is None else step
    return [(0, 0, 0)] + [(r * math.cos(i * turn), r * math.sin(i * turn), 0.05 * i) for i in range(n)]


def _ethane() -> list[tuple[float, ...]]:
    left = [(-0.36, 1.03 * math.cos(a), 1.03 * math.sin(a)) for a in (0, 2.094, 4.189)]
    right = [(1.89, 1.03 * math.cos(a), 1.03 * math.sin(a)) for a in (1.047, 3.14, 5.236)]
    return [(0, 0, 0), (1.53, 0, 0), *left, *right]


MOLECULES = {
    "H2": ((H, H), [(0, 0, 0), (0.74, 0, 0)]),
    "OH": ((O, H), [(0, 0, 0), (0.97, 0, 0)]),
    "H2O": ((O, H, H), _fan(2, 0.96, math.radians(104.5))),
    "CH": ((C, H), [(0, 0, 0), (1.12, 0, 0)]),
    "CH2": ((C, H, H), _fan(2, 1.08, math.radians(134))),
    "CH3": ((C, H, H, H), _fan(3, 1.08)),
    "CH4": ((C, H, H, H, H), _tet(4, 1.09)),
    "CH5": ((C, H, H, H, H, H), [*_tet(4, 1.09), (0, 0, -1.6)]),
    "NH": ((N, H), [(0, 0, 0), (1.04, 0, 0)]),
    "NH2": ((N, H, H), _fan(2, 1.02, math.radians(103))),
    "NH3": ((N, H, H, H), _tet(3, 1.01)),
    "NH4": ((N, H, H, H, H), _tet(4, 1.03)),
    "CO": ((C, O), [(0, 0, 0), (1.13, 0, 0)]),
    "CO2": ((C, O, O), [(0, 0, 0), (1.16, 0, 0), (-1.16, 0, 0.01)]),
    "N2": ((N, N), [(0, 0, 0), (1.10, 0, 0)]),
    "NO": ((N, O), [(0, 0, 0), (1.15, 0, 0)]),
    "CN": ((C, N), [(0, 0, 0), (1.17, 0, 0)]),
    "HCN": ((C, N, H), [(0, 0, 0), (1.156, 0, 0), (-1.065, 0, 0.01)]),
    "H2CO": ((C, O, H, H), [(0, 0, 0), (1.21, 0, 0), (-0.6, 0.94, 0), (-0.6, -0.94, 0.01)]),
    "C2H2": ((C, C, H, H), [(0, 0, 0), (1.20, 0, 0), (-1.06, 0, 0.01), (2.26, 0, 0.01)]),
    "C2H4": ((C, C, H, H, H, H), [(0, 0, 0), (1.33, 0, 0), (-0.56, 0.93, 0), (-0.56, -0.93, 0.01),
                                  (1.89, 0.93, 0), (1.89, -0.93, 0.01)]),
    "C2H6": ((C, C, H, H, H, H, H, H), _ethane()),
}


def energy(law: int, sp: tuple[int, ...], xs: list[list[float]]) -> float:
    """Potential in eV; zero for separated atoms."""
    x = tuple(tuple(int(round((10 + v) * Q)) % BOX for v in p) for p in xs)
    f = valence.evaluate if law == 27 else mixed.evaluate
    return f(sp, mixed.neighbours(BOX, x), seed=7, temperature=2000).potential / U


def relax(law: int, sp: tuple[int, ...], start: list[tuple[float, ...]], iters: int = 400) -> tuple[float, list]:
    x = [list(p) for p in start]
    e0 = energy(law, sp, x)
    step, h = 0.02, 1e-4
    for _ in range(iters):
        g = []
        for i in range(len(x)):
            row = []
            for k in range(3):
                x[i][k] += h
                ep = energy(law, sp, x)
                x[i][k] -= 2 * h
                em = energy(law, sp, x)
                x[i][k] += h
                row.append((ep - em) / (2 * h))
            g.append(row)
        gn = math.sqrt(sum(v * v for r in g for v in r))
        if gn < 1e-3:
            break
        while step > 1e-6:
            y = [[x[i][k] - step * g[i][k] / max(gn, 1) for k in range(3)] for i in range(len(x))]
            e1 = energy(law, sp, y)
            if e1 < e0:
                x, e0 = y, e1
                step *= 1.3
                break
            step *= 0.5
        else:
            break
    return -e0, x


def main() -> None:
    out = sys.argv[1] if len(sys.argv) > 1 else None
    lines = ["molecule\tlaw23_eV\tlaw27_eV\tmeasured_De_eV\tlaw27_error_pct\tlaw27_r1_A\trole"]
    for name, (sp, start) in MOLECULES.items():
        old, _ = relax(23, sp, start)
        new, x = relax(27, sp, start)
        ref = MEASURED.get(name)
        de = f"{ref / KCAL:.3f}" if ref else ""
        err = f"{100 * (new - ref / KCAL) / (ref / KCAL):+.1f}" if ref else ""
        role = "fitted" if name in FITTED else ("check" if ref else "should not bind extra H")
        lines.append(f"{name}\t{old:.3f}\t{new:.3f}\t{de}\t{err}\t{math.dist(x[0], x[1]):.3f}\t{role}")
        print(lines[-1], flush=True)
    if out:
        with open(out, "w") as fh:
            fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
