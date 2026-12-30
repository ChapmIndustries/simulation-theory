"""RM-11 off-ledger searches. Only integer potentials decide steps and gates."""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from hashlib import sha256
from math import acos, degrees
from typing import Any

from simtheory import rm10_minima as ref
from simtheory.rm10_minima import Point, Species, _chain, _edges, _geometry, _shift
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import ATCT, PEROXIDE, TRANSFER

Energy = Callable[[Point], int]
Row = dict[str, Any]
OH = 0.96966
CENTERS: dict[str, Point] = {
    "H2": (0.74144,),
    "O2": (1.20752,),
    "OH": (OH,),
    "H2O": (OH, OH, 104.5),
    "HO2": (OH, 1.331, 104.5),
    "H2O2": (OH, 1.4518, OH, 104.5, 104.5, 113.7),
}
CUTS = {
    "H-H": ("H2", 0), "O-O": ("O2", 0), "O-H": ("OH", 0), "HO-H": ("H2O", 1),
    "H-OO": ("HO2", 0), "HO-O": ("HO2", 1), "HOO-H": ("H2O2", 2), "HO-OH": ("H2O2", 1),
}


def _species(name: str) -> Species:
    return tuple(b.O if x == "O" else b.H for x in ref.TARGETS[name][0])


def _minimize(energy: Energy, q: Point, axes: dict[int, float], levels: int) -> tuple[Point, int, bool]:
    value = energy(q)
    for k in range(levels):
        for _ in range(256):
            old = value
            for i, step in axes.items():
                start = q
                for sign in (-1, 1):
                    p = _shift(start, i, sign * step / 2**k)
                    trial = energy(p)
                    if trial < value:
                        q, value = p, trial
            if old == value:
                break
        else:
            return q, value, False
    return q, value, True


def _positive(energy: Energy, q: Point, e: int, bonds: int) -> bool:
    """Positive pivots of the exact, diagonally rescaled central Hessian."""
    h = [0.001 if i < bonds else 0.1 for i in range(len(q))]
    a = [[0] * len(q) for _ in q]
    for i, step in enumerate(h):
        u, v = _shift(q, i, step), _shift(q, i, -step)
        a[i][i] = 4 * (energy(u) + energy(v) - 2 * e)
        for j, t in enumerate(h[:i]):
            a[i][j] = a[j][i] = (
                energy(_shift(u, j, t)) - energy(_shift(u, j, -t))
                - energy(_shift(v, j, t)) + energy(_shift(v, j, -t))
            )
    for i in range(len(q)):
        if a[i][i] <= 0:
            return False
        for j in range(i + 1, len(q)):
            for k in range(i + 1, len(q)):
                a[j][k] = a[i][i] * a[j][k] - a[j][i] * a[i][k]
    return True


def _relax(name: str, hand: int, version: int = 8) -> Row:
    sp, center = _species(name), CENTERS[name]
    axes = {i: 0.02 if i < len(sp) - 1 else 2.0 for i in range(len(center))}
    start = tuple(x + hand * (6 if i == 5 else axes[i]) for i, x in enumerate(center))

    def energy(q: Point) -> int:
        return (ATCT if version == 8 else TRANSFER).potential(sp, _edges(q, hand))

    q, e, done = _minimize(energy, start, axes, 16)
    edges = _edges(q, hand)
    return dict(hand=hand, units=e, geometry=_geometry(len(sp), edges), converged=done,
                chain=_chain(sp, edges), positive=_positive(energy, q, e, len(sp) - 1))


def _old_center(name: str) -> Point:
    if name == "H2O":
        return 0.95785, 0.95785, degrees(acos(-0.25038))
    return ref.TARGETS[name][1]


def _atom(name: str, version: int = 8) -> Row:
    pair = [_relax(name, hand, version) for hand in (-1, 1)]
    x, y = (r["units"] for r in pair)
    agree = abs(x - y) * 10**6 <= b.U
    checks = all(r["converged"] and r["chain"] and r["positive"] for r in pair)
    d0 = (sum(ref.HF[s] for s in ref.TARGETS[name][0]) - ref.HF[name]) / ref.J_PER_MOL
    model = Fraction(-min(x, y), b.U)
    old = -PEROXIDE.potential(_species(name), _edges(_old_center(name), 1)) / b.U
    return {
        "starts": pair, "agree": agree, "v7_at_fit_eV": old, f"v{version}_eV": float(model),
        "ATcT_eV": float(d0), "error_pct": float(100 * (model - d0) / d0),
        "pass": checks and agree and 100 * abs(model - d0) <= 3 * d0,
    }


def _scan(version: int, name: str, axis: int, relax: bool) -> Row:
    """Hash ASCII 'radius_in_1e-5_A signed_energy_units\\n' rows in order.

    Optional OO continuation relaxes only OH lengths from the preceding
    solution. Bends and torsion stay fixed. Report every resolved fall
    as [crest Å, trough Å, relative crest eV, relative trough eV, drop eV].
    """
    sp = _species(name)
    q = CENTERS[name] if version >= 8 else _old_center(name)
    potential = {7: PEROXIDE.potential, 8: ATCT.potential, 9: TRANSFER.potential}[version]

    def energy(p: Point) -> int:
        return potential(sp, _edges(p, 1))

    start, end = round(q[axis] * 100000), 200000 if relax else 260000
    axes = {i: 0.002 for i in range(len(sp) - 1) if i != axis}
    trace = sha256()
    dips: list[list[float]] = []
    maximum = high = low = first = value = 0
    hi = lo = drop = 0
    falling = False
    done = True
    count = 0

    def record() -> None:
        dips.append([hi / 1e5, lo / 1e5, (high - first) / b.U, (low - first) / b.U, (high - low) / b.U])

    for radius in (*range(start, end, 100), end):
        q = (*q[:axis], radius / 100000, *q[axis + 1 :])
        if relax:
            q, value, ok = _minimize(energy, q, axes, 11)
            done &= ok
        else:
            value = energy(q)
        trace.update(f"{radius} {value}\n".encode("ascii"))
        count += 1
        if radius == start:
            maximum = high = first = value
            hi = start
        maximum = max(maximum, value)
        drop = max(drop, maximum - value)
        if falling:
            if value < low:
                lo, low = radius, value
            elif (value - low) * 10**8 > b.U:
                record()
                falling = False
                hi, high = radius, value
        elif value > high:
            hi, high = radius, value
        elif (high - value) * 10**8 > b.U:
            falling = True
            lo, low = radius, value
    if falling:
        record()
    return {
        "n": count, "trace": trace.hexdigest(), "dips": dips, "drawdown_u": drop,
        "drawdown_eV": drop / b.U, "rise_eV": (value - first) / b.U, "converged": done,
        "pass": done and drop * 10**8 <= b.U,
    }


def isolated() -> Row:
    atoms = {name: _atom(name) for name in CENTERS}
    cuts = {str(v): {key: _scan(v, name, i, False) for key, (name, i) in CUTS.items()} for v in (7, 8)}
    extra = {str(v): {name: _scan(v, name, 1, True) for name in ("HO2", "H2O2")} for v in (7, 8)}
    return {
        "atoms": atoms, "cuts": cuts, "OO_relaxed_OH": extra,
        "M": all(row["pass"] for row in atoms.values()), "C": all(row["pass"] for row in cuts["8"].values()),
    }

def transfer_checks() -> Row:
    atoms = {name: _atom(name, 9) for name in CENTERS}
    cuts = {key: _scan(9, name, i, False) for key, (name, i) in CUTS.items()}
    extra = {name: _scan(9, name, 1, True) for name in ("HO2", "H2O2")}
    return {
        "atoms": atoms, "cuts": cuts, "OO_relaxed_OH": extra,
        "M": all(row["pass"] for row in atoms.values()), "C": all(row["pass"] for row in cuts.values()),
    }
