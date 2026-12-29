"""RM-5 static, canonical, finite-N cluster estimate. Off the ledger."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext
from hashlib import sha256
from math import exp, expm1, fsum, isfinite, pi, sqrt
from pathlib import Path
from typing import Any

from numpy.polynomial.legendre import leggauss

from simtheory import chem_mayer as pb
from simtheory.chem_equilibrium import KB_EV
from simtheory.contracts import reactive_bend as b
from simtheory.mixture_shell import LABELS

TEMP_K = 1800
VOLUME = 24**3
THERMAL = KB_EV * TEMP_K
COARSE = (48, 64)
FINE = (80, 128)
DEST = Path("runs/2026-12-29_rm5_forecast.json")
Row = tuple[int, int, int, int]
Arm = tuple[b.Vector, Row]


@dataclass(frozen=True)
class Pair:
    """All volumes in cubic angstroms. Only the inner window is marked."""

    bound: float
    core: float
    shell_b2: float

    @property
    def edge(self) -> float:
        return self.bound - self.core - 2 * self.shell_b2


def pair(kind: int) -> Pair:
    if kind == 0:
        bound, shell_b2, _ = pb.integrals(TEMP_K)
        return Pair(bound, pb.CORE_VOLUME, shell_b2)
    if kind not in (1, 2):
        raise ValueError("invalid pair")
    on, off = b.PARAM[kind][3:]
    cut, end = on * pb.GRID // 100, off * pb.GRID // 100

    def term(i: int) -> float:
        radius = (i + 0.5) / pb.GRID
        x = b.nearest((2 * i + 1) * b.Q, 2 * pb.GRID)
        rep, att, _, _ = b.radial(kind, x * x)
        arg = -(b.pair_energy(rep, att, b.S) / b.U) / THERMAL
        return 4 * pi * radius**2 / pb.GRID * (exp(arg) if i < cut else expm1(arg))

    return Pair(
        fsum(map(term, range(cut))),
        4 * pi * (on / 100) ** 3 / 3,
        -0.5 * fsum(map(term, range(cut, end))),
    )


def arm(x: int, y: int) -> Arm:
    return (x, y, 0), b.radial(1, x * x + y * y)


def water_mark(left: Arm, right: Arm) -> float:
    """Two H displacements from O. Use the kernel's full trimer and strict census."""
    (x, a), (y, c) = left, right
    d = (x[0] - y[0], x[1] - y[1], 0)
    vectors = {(0, 2): x, (1, 2): y, (0, 1): d}
    rows = {(0, 2): a, (1, 2): c, (0, 1): b.radial(0, b.dot(d, d))}
    energy, orders = b.terms((b.H, b.H, b.O), vectors, rows)
    for key, vec in vectors.items():
        oh = key[1] == 2
        core = 10000 * b.dot(vec, vec) < (b.PARAM[int(oh)][3] * b.Q) ** 2
        if (core and orders.get(key, 0) > b.S // 2) != oh:
            return 0.0
    return exp(-(energy / b.U) / THERMAL)


def water_volume(nr: int, na: int) -> float:
    """8 pi² integral r² s² dr ds dcos(theta) exp(-U3/kT) over water, in Å⁶."""
    r_max = b.PARAM[1][3] / 100
    radii = [
        (r_max * (1 + float(u)) / 2, r_max * float(w) / 2)
        for u, w in zip(*leggauss(nr), strict=True)
    ]
    angles = [(float(u), sqrt(1 - float(u) ** 2), float(w)) for u, w in zip(*leggauss(na), strict=True)]
    oriented = [
        [(arm(round(r * b.Q * x), round(r * b.Q * y)), w) for x, y, w in angles]
        for r, _ in radii
    ]
    # Exchange symmetry before lattice rounding. Labelled H, so both orders count.
    pieces: list[float] = []
    for i, (r, wr) in enumerate(radii):
        left = arm(round(r * b.Q), 0)
        for j in range(i + 1):
            s, ws = radii[j]
            integral = fsum(w * water_mark(left, right) for right, w in oriented[j])
            pieces.append((1 if i == j else 2) * wr * ws * r**2 * s**2 * integral)
    return 8 * pi**2 * fsum(pieces)


def counts(h: int, o: int, volume: int, pairs: tuple[Pair, Pair, Pair], water: float) -> list[float]:
    """Disjoint labelled polymers. A marked pair carries I_b, its unmarked edge J."""
    if h < 2 or o < 2 or volume <= 0 or not isfinite(water) or water < 0:
        raise ValueError("invalid matching inputs")
    if any(not 0 <= p.bound <= p.edge or not isfinite(p.edge) for p in pairs):
        raise ValueError("requires nonnegative marked, residual and edge weights")
    with localcontext(Context(prec=50, rounding=ROUND_HALF_EVEN)):
        hh, ho, oo = (Decimal(str(p.edge)) / volume for p in pairs)
        k = Decimal(str(water)) / volume**2
        # Z(0,o) uses an O tag. All other rows use a single H tag.
        z = [[Decimal(1)] * (o + 1) for _ in range(h + 1)]
        for j in range(2, o + 1):
            z[0][j] = z[0][j - 1] + (j - 1) * oo * z[0][j - 2]
        for i in range(1, h + 1):
            for j in range(o + 1):
                value = z[i - 1][j]
                if i >= 2:
                    value += (i - 1) * hh * z[i - 2][j]
                if j:
                    value += j * ho * z[i - 1][j - 1]
                    if i >= 2:
                        value += (i - 1) * j * k * z[i - 2][j - 1]
                z[i][j] = value
        norm = z[h][o]
        bhh, bho, boo = (Decimal(str(p.bound)) / volume for p in pairs)
        h2 = (h * (h - 1) // 2) * bhh * z[h - 2][o] / norm
        o2 = (o * (o - 1) // 2) * boo * z[h][o - 2] / norm
        oh = h * o * bho * z[h - 1][o - 1] / norm
        h2o = (h * (h - 1) // 2) * o * k * z[h - 2][o - 1] / norm
        free_h = h - 2 * h2 - oh - 2 * h2o
        free_o = o - 2 * o2 - oh - h2o
        return [float(x) for x in (free_h, free_o, h2, o2, oh, h2o, 0, 0)]


def rounded(value: float) -> float:
    return float(format(value, ".12g"))


def forecast() -> dict[str, Any]:
    pairs = (pair(0), pair(1), pair(2))
    low, high = water_volume(*COARSE), water_volume(*FINE)
    first = counts(256, 128, VOLUME, pairs, low)
    last = counts(256, 128, VOLUME, pairs, high)
    return dict(
        temperature_K=TEMP_K,
        volume_A3=VOLUME,
        atoms_H_O=[256, 128],
        labels=LABELS,
        pairs_A3={
            tag: dict(I_b=rounded(p.bound), V_core=rounded(p.core), B2_shell=rounded(p.shell_b2), J=rounded(p.edge))
            for tag, p in zip(("HH", "OH", "OO"), pairs, strict=True)
        },
        radial_nodes_per_A=pb.GRID,
        water_grids_r_r_cos=[[r, r, a] for r, a in (COARSE, FINE)],
        K_water_A6=[rounded(low), rounded(high)],
        coarse_prediction=list(map(rounded, first)),
        prediction=list(map(rounded, last)),
        max_abs_grid_change=rounded(max(abs(x - y) for x, y in zip(first, last, strict=True))),
    )


if __name__ == "__main__":
    result = forecast()
    payload = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")
    with DEST.open("xb") as stream:
        stream.write(payload)
    print("forecast SHA-256", sha256(payload).hexdigest(), DEST)
    print(*result["labels"])
    print("coarse", *result["coarse_prediction"])
    print("fine", *result["prediction"])
    print("max_abs_grid_change", result["max_abs_grid_change"])
