"""RM-7 finite-N canonical cluster forecast. Off-ledger, no trajectory inputs."""

from __future__ import annotations

import json
from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext
from hashlib import sha256
from itertools import combinations
from math import atan, cos, exp, expm1, fsum, isfinite, pi, sin, sqrt, tan
from pathlib import Path
from statistics import fmean, stdev
from typing import Any

from numpy.polynomial.legendre import leggauss

from simtheory import chem_mayer
from simtheory.bath_forecast import Pair, rounded
from simtheory.chem_equilibrium import KB_EV
from simtheory.contracts import reactive_bend as b

DEST = Path("runs/2026-12-29_rm7_forecast.json")
LABELS = ("H", "O", "H2", "O2", "OH", "H2O", "HO2", "H2O2", "other_H", "other_O")
TEMP_K = 1500
THERMAL = KB_EV * TEMP_K
VOLUME = 24**3
TRI_GRIDS = ((40, 64), (72, 100))
BASES = (2, 3, 5, 7, 11, 13)
SHIFTS = 8
PREFIX, FULL = 8192, 32768
RADII = ((1.21, 0.08, 1.60), (1.10, 0.11, 1.30), (1.10, 0.11, 1.30))
INNER = tuple((row[3] * b.Q) ** 2 for row in b.PARAM)
TRI = ((0, 1), (1, 2))
TETRA = (*TRI, (2, 3))
HOOH = (b.H, b.O, b.O, b.H)


def pair(kind: int) -> Pair:
    """Isolated switched pair. The shell augments J, but only I marks a bond."""
    if kind == 0:
        bound, shell, _ = chem_mayer.integrals(TEMP_K)
        return Pair(bound, chem_mayer.CORE_VOLUME, shell)
    if kind not in (1, 2):
        raise ValueError("bad pair kind")
    grid = chem_mayer.GRID
    on, off = b.PARAM[kind][3:]
    cut = on * grid // 100

    def weight(i: int) -> float:
        r = (i + 0.5) / grid
        x = b.nearest((2 * i + 1) * b.Q, 2 * grid)
        v, a, _, _ = b.radial(kind, x * x)
        arg = -(b.pair_energy(v, a, b.S) / b.U) / THERMAL
        return 4 * pi * r**2 / grid * (exp(arg) if i < cut else expm1(arg))

    return Pair(
        fsum(map(weight, range(cut))),
        4 * pi * (on / 100) ** 3 / 3,
        -0.5 * fsum(map(weight, range(cut, off * grid // 100))),
    )


def mark(species: tuple[int, ...], x: tuple[b.Vector, ...], wanted: tuple[b.Edge, ...]) -> float:
    """Boltzmann factor on one specified labelled topology. Retain all cross contacts."""
    edges: dict[b.Edge, b.Vector] = {}
    rows: dict[b.Edge, tuple[int, int, int, int]] = {}
    inside: list[b.Edge] = []
    for i, j in combinations(range(len(species)), 2):
        a, c = x[i], x[j]
        d = (a[0] - c[0], a[1] - c[1], a[2] - c[2])
        kind = species[i] + species[j]
        sq = b.dot(d, d)
        edges[i, j] = d
        rows[i, j] = b.radial(kind, sq)
        if 10000 * sq < INNER[kind]:
            inside.append((i, j))
    energy, orders = b.terms(species, edges, rows)
    if tuple(e for e in inside if orders.get(e, 0) > b.S // 2) != wanted:
        return 0.0
    return exp(-(energy / b.U) / THERMAL)


def trimer(end: int, nr: int, na: int) -> float:
    """H-O-end. Return the volume for a labelled set, including both HOO assignments."""
    if end not in (b.H, b.O):
        raise ValueError("bad terminal atom")
    species = (b.H, b.O, end)
    nodes = [(float(x), float(w)) for x, w in zip(*leggauss(nr), strict=True)]
    angles = [(float(c), sqrt(1 - float(c) ** 2), float(w)) for c, w in zip(*leggauss(na), strict=True)]
    terms: list[float] = []
    a = b.PARAM[1][3] / 200
    z = b.PARAM[1 + end][3] / 200
    for i, (u, wu) in enumerate(nodes):
        r = (1 + u) * a
        left = (round(r * b.Q), 0, 0)
        for j, (v, wv) in enumerate(nodes):
            if end == b.H and j > i:
                break
            s = (1 + v) * z
            integral = fsum(
                w * mark(species, (left, b.ZERO, (round(s * b.Q * c), round(s * b.Q * t), 0)), TRI)
                for c, t, w in angles
            )
            symmetry = 2 if end == b.O or i != j else 1
            terms.append(symmetry * r**2 * s**2 * wu * wv * integral)
    return 8 * pi**2 * a * z * fsum(terms)


def radical(index: int, base: int) -> float:
    """Halton coordinate at a positive index."""
    if index <= 0 or base < 2:
        raise ValueError("invalid radical inverse")
    value, place = 0.0, 1.0
    while index:
        index, digit = divmod(index, base)
        place /= base
        value += digit * place
    return value


def shift(rep: int, dim: int) -> float:
    word = sha256(f"RM7:{rep}:{dim}".encode("ascii")).digest()[:8]
    return int.from_bytes(word, "big") / 2**64


def radius(u: float, centre: float, scale: float, limit: float) -> tuple[float, float]:
    """Truncated Cauchy inverse CDF and its derivative, including full radial support."""
    lo = atan(-centre / scale)
    width = atan((limit - centre) / scale) - lo
    q = tan(lo + u * width)
    return centre + scale * q, scale * width * (1 + q * q)


def peroxide(point: tuple[float, ...]) -> float:
    """One importance-weighted sample of the HOOH volume in Å^9."""
    (d, wd), (r, wr), (s, ws) = (radius(point[i], *p) for i, p in enumerate(RADII))
    c, k, phi = 2 * point[3] - 1, 2 * point[4] - 1, 2 * pi * point[5]
    t = s * sqrt(1 - k * k)
    # O1 at origin, O2 on +x. Each OH cosine uses the local inward OO direction.
    x = (
        (round(b.Q * r * c), round(b.Q * r * sqrt(1 - c * c)), 0),
        b.ZERO,
        (round(b.Q * d), 0, 0),
        (round(b.Q * (d - s * k)), round(b.Q * t * cos(phi)), round(b.Q * t * sin(phi))),
    )
    # Two distinct H assignments to the labelled O pair. No extra O reversal.
    return 2 * (4 * pi) ** 3 * (d * r * s) ** 2 * wd * wr * ws * mark(HOOH, x, TETRA)


def replicates(prefix: int, full: int) -> list[tuple[float, float]]:
    """Common nested quadrature points, eight fixed shifts, no system RNG."""
    if not 1 <= prefix <= full:
        raise ValueError("invalid prefixes")
    offsets = [tuple(shift(j, k) for k in range(6)) for j in range(SHIFTS)]
    samples: list[list[float]] = [[] for _ in offsets]
    for i in range(1, full + 1):
        u = tuple(radical(i, base) for base in BASES)
        for offset, row in zip(offsets, samples, strict=True):
            row.append(peroxide(tuple((a + c) % 1 for a, c in zip(u, offset, strict=True))))
    return [(fmean(row[:prefix]), fmean(row)) for row in samples]


def counts(
    h: int, o: int, volume: int, pairs: tuple[Pair, Pair, Pair], water: float, hoo: float, hooh: float
) -> list[float]:
    """Disjoint labelled sets. The input cluster volumes already include topology multiplicities."""
    if h < 2 or o < 2 or volume <= 0 or any(x < 0 or not isfinite(x) for x in (water, hoo, hooh)):
        raise ValueError("invalid cluster inputs")
    if any(not 0 <= p.bound <= p.edge or not isfinite(p.edge) for p in pairs):
        raise ValueError("negative residual or invalid pair")
    with localcontext(Context(prec=50, rounding=ROUND_HALF_EVEN)):
        hh, oh, oo = (Decimal(str(p.edge)) / volume for p in pairs)
        bhh, boh, boo = (Decimal(str(p.bound)) / volume for p in pairs)
        w, r, t = (Decimal(str(x)) / volume**n for x, n in ((water, 2), (hoo, 2), (hooh, 3)))
        z = [[Decimal(1)] * (o + 1) for _ in range(h + 1)]
        for j in range(2, o + 1):
            z[0][j] = z[0][j - 1] + (j - 1) * oo * z[0][j - 2]
        for i in range(1, h + 1):
            for j in range(o + 1):
                value = z[i - 1][j]
                if i >= 2:
                    value += (i - 1) * hh * z[i - 2][j]
                if j:
                    value += j * oh * z[i - 1][j - 1]
                    if i >= 2:
                        value += (i - 1) * j * w * z[i - 2][j - 1]
                if j >= 2:
                    choices = j * (j - 1) // 2
                    value += choices * r * z[i - 1][j - 2]
                    if i >= 2:
                        value += (i - 1) * choices * t * z[i - 2][j - 2]
                z[i][j] = value
        norm = z[h][o]
        ch, co = h * (h - 1) // 2, o * (o - 1) // 2
        h2 = ch * bhh * z[h - 2][o] / norm
        o2 = co * boo * z[h][o - 2] / norm
        hydroxyl = h * o * boh * z[h - 1][o - 1] / norm
        h2o = ch * o * w * z[h - 2][o - 1] / norm
        ho2 = h * co * r * z[h - 1][o - 2] / norm
        h2o2 = ch * co * t * z[h - 2][o - 2] / norm
        free_h = h - 2 * h2 - hydroxyl - 2 * h2o - ho2 - 2 * h2o2
        free_o = o - 2 * o2 - hydroxyl - h2o - 2 * ho2 - 2 * h2o2
        return [float(x) for x in (free_h, free_o, h2, o2, hydroxyl, h2o, ho2, h2o2, 0, 0)]


def forecast() -> dict[str, Any]:
    pairs = (pair(0), pair(1), pair(2))
    samples = replicates(PREFIX, FULL)
    tet = [fmean(col) for col in zip(*samples, strict=True)]
    water = [trimer(b.H, *grid) for grid in TRI_GRIDS]
    hoo = [trimer(b.O, *grid) for grid in TRI_GRIDS]
    volumes = [v for p in pairs for v in (p.bound, p.edge)] + tet + water + hoo
    first, last = [
        counts(256, 128, VOLUME, pairs, w, r, t) for w, r, t in zip(water, hoo, tet, strict=True)
    ]
    return dict(
        temperature_K=TEMP_K,
        positive_finite_volumes=all(isfinite(x) and x > 0 for x in volumes),
        volume_A3=VOLUME,
        atoms_H_O=[256, 128],
        labels=LABELS,
        pairs_A3={
            tag: dict(I_b=rounded(p.bound), V_core=rounded(p.core), B2_shell=rounded(p.shell_b2), J=rounded(p.edge))
            for tag, p in zip(("HH", "OH", "OO"), pairs, strict=True)
        },
        radial_nodes_per_A=chem_mayer.GRID,
        trimer_grids_r_s_cos=[[r, r, a] for r, a in TRI_GRIDS],
        K_H2O_A6=list(map(rounded, water)),
        K_HO2_A6=list(map(rounded, hoo)),
        K_H2O2_A9=list(map(rounded, tet)),
        halton_bases=BASES,
        cauchy_centre_scale_limit_A=RADII,
        points_per_shift=[PREFIX, FULL],
        K_H2O2_by_shift_A9=[list(map(rounded, row)) for row in samples],
        K_H2O2_relative_sd=[rounded(stdev(col) / fmean(col)) for col in zip(*samples, strict=True)],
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
    for name in ("labels", "coarse_prediction", "prediction", "K_H2O2_relative_sd"):
        print(name, *result[name])
    print("max_abs_grid_change", result["max_abs_grid_change"])
