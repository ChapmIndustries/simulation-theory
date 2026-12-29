"""Off-ledger canonical cluster forecasts, independent of MD trajectories.

Run python -m simtheory.bath_forecast [rm5|rm7|rm9] in a clean checkout
without the target JSON. The original RM-5 remains the no-argument default.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext
from hashlib import sha256
from itertools import combinations
from math import atan, cos, exp, expm1, fsum, isfinite, pi, sin, sqrt, tan
from pathlib import Path
from statistics import fmean, stdev
from time import process_time
from typing import Any, Generic, TypeVar

from numpy.polynomial.legendre import leggauss

from simtheory import chem_mayer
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


EXTENDED_LABELS = ("H", "O", "H2", "O2", "OH", "H2O", "HO2", "H2O2", "other_H", "other_O")
TRI_GRIDS = ((40, 64), (72, 100))
BASES = (2, 3, 5, 7, 11, 13)
SHIFTS = 8
PREFIX, FULL = 8192, 32768
RADII = ((1.21, 0.08, 1.60), (1.10, 0.11, 1.30), (1.10, 0.11, 1.30))
INNER = tuple((row[3] * b.Q) ** 2 for row in b.PARAM)
TRI = ((0, 1), (1, 2))
TETRA = (*TRI, (2, 3))
HOOH = (b.H, b.O, b.O, b.H)

PLAN = Path("runs/2026-12-29_rm9_REGISTRATION.md")
PLAN_SHA = "7d60484b6c0fbd00f7c7ddc96718f37e3ff03f46cc6a63c7942a62d81bf21c81"
H = (1, 0, 2, 0, 1, 2, 1, 2, 1, 0)
O = (0, 1, 0, 2, 1, 1, 2, 2, 0, 1)
TOL = 1e-8
Record = dict[str, Any]


@dataclass(frozen=True)
class Pair:
    """All volumes in cubic angstroms. Only the inner window is marked."""

    bound: float
    core: float
    shell_b2: float

    @property
    def edge(self) -> float:
        return self.bound - self.core - 2 * self.shell_b2


Pairs = tuple[Pair, Pair, Pair]


def _pair_record(pairs: Pairs) -> Record:
    return {
        tag: dict(I_b=rounded(p.bound), V_core=rounded(p.core), B2_shell=rounded(p.shell_b2), J=rounded(p.edge))
        for tag, p in zip(("HH", "OH", "OO"), pairs, strict=True)
    }


def rounded(value: float) -> float:
    return float(format(value, ".12g"))


def cluster_counts(
    h: int, o: int, volume: int, pairs: Pairs, water: float, hoo: float, hooh: float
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


def counts(h: int, o: int, volume: int, pairs: Pairs, water: float) -> list[float]:
    """RM-5 excludes HO2 and H2O2. Keep its final two residual atom labels."""
    row = cluster_counts(h, o, volume, pairs, water, 0, 0)
    return row[:6] + row[8:]


@dataclass(frozen=True)
class PairGrid:
    """The same temperature controls the HH integral and every Boltzmann factor."""

    kelvin: int

    @property
    def thermal(self) -> float:
        return KB_EV * self.kelvin

    def pair(self, kind: int) -> Pair:
        """Isolated switched pair. The shell augments J, but only I marks a bond."""
        if kind == 0:
            bound, shell, _ = chem_mayer.integrals(self.kelvin)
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
            arg = -(b.pair_energy(v, a, b.S) / b.U) / self.thermal
            # The first midpoint at i == cut belongs to the unmarked shell.
            return 4 * pi * r**2 / grid * (exp(arg) if i < cut else expm1(arg))

        return Pair(
            fsum(map(weight, range(cut))),
            4 * pi * (on / 100) ** 3 / 3,
            -0.5 * fsum(map(weight, range(cut, off * grid // 100))),
        )


def arm(x: int, y: int) -> Arm:
    return (x, y, 0), b.radial(1, x * x + y * y)


@dataclass(frozen=True)
class WaterGrid(PairGrid):
    """RM-5 water-only trimer basis and original quadrature order."""

    def water_mark(self, left: Arm, right: Arm) -> float:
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
        return exp(-(energy / b.U) / self.thermal)

    def water_volume(self, nr: int, na: int) -> float:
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
                integral = fsum(w * self.water_mark(left, right) for right, w in oriented[j])
                pieces.append((1 if i == j else 2) * wr * ws * r**2 * s**2 * integral)
        return 8 * pi**2 * fsum(pieces)

    def forecast(self) -> dict[str, Any]:
        pairs = (self.pair(0), self.pair(1), self.pair(2))
        low, high = self.water_volume(*COARSE), self.water_volume(*FINE)
        first = counts(256, 128, VOLUME, pairs, low)
        last = counts(256, 128, VOLUME, pairs, high)
        return dict(
            temperature_K=self.kelvin,
            volume_A3=VOLUME,
            atoms_H_O=[256, 128],
            labels=LABELS,
            pairs_A3=_pair_record(pairs),
            radial_nodes_per_A=chem_mayer.GRID,
            water_grids_r_r_cos=[[r, r, a] for r, a in (COARSE, FINE)],
            K_water_A6=[rounded(low), rounded(high)],
            coarse_prediction=list(map(rounded, first)),
            prediction=list(map(rounded, last)),
            max_abs_grid_change=rounded(max(abs(x - y) for x, y in zip(first, last, strict=True))),
        )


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


@dataclass(frozen=True)
class PeroxideGrid(PairGrid):
    """RM-7 and RM-9 use both trimers and the peroxide tetramer."""

    def mark(self, species: tuple[int, ...], x: tuple[b.Vector, ...], wanted: tuple[b.Edge, ...]) -> float:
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
        return exp(-(energy / b.U) / self.thermal)

    def trimer(self, end: int, nr: int, na: int) -> float:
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
                    w * self.mark(species, (left, b.ZERO, (round(s * b.Q * c), round(s * b.Q * t), 0)), TRI)
                    for c, t, w in angles
                )
                symmetry = 2 if end == b.O or i != j else 1
                terms.append(symmetry * r**2 * s**2 * wu * wv * integral)
        return 8 * pi**2 * a * z * fsum(terms)

    def peroxide(self, point: tuple[float, ...]) -> float:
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
        return 2 * (4 * pi) ** 3 * (d * r * s) ** 2 * wd * wr * ws * self.mark(HOOH, x, TETRA)

    def replicates(self, prefix: int, full: int) -> list[tuple[float, float]]:
        """Common nested quadrature points, eight fixed shifts, no system RNG."""
        if not 1 <= prefix <= full:
            raise ValueError("invalid prefixes")
        offsets = [tuple(shift(j, k) for k in range(6)) for j in range(SHIFTS)]
        samples: list[list[float]] = [[] for _ in offsets]
        for i in range(1, full + 1):
            u = tuple(radical(i, base) for base in BASES)
            for offset, row in zip(offsets, samples, strict=True):
                row.append(self.peroxide(tuple((a + c) % 1 for a, c in zip(u, offset, strict=True))))
        return [(fmean(row[:prefix]), fmean(row)) for row in samples]

    def forecast(self) -> dict[str, Any]:
        pairs = (self.pair(0), self.pair(1), self.pair(2))
        samples = self.replicates(PREFIX, FULL)
        tet = [fmean(col) for col in zip(*samples, strict=True)]
        water = [self.trimer(b.H, *grid) for grid in TRI_GRIDS]
        hoo = [self.trimer(b.O, *grid) for grid in TRI_GRIDS]
        volumes = [v for p in pairs for v in (p.bound, p.edge)] + tet + water + hoo
        first, last = [
            cluster_counts(256, 128, VOLUME, pairs, w, r, t) for w, r, t in zip(water, hoo, tet, strict=True)
        ]
        return dict(
            temperature_K=self.kelvin,
            positive_finite_volumes=all(isfinite(x) and x > 0 for x in volumes),
            volume_A3=VOLUME,
            atoms_H_O=[256, 128],
            labels=EXTENDED_LABELS,
            pairs_A3=_pair_record(pairs),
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


Grid = TypeVar("Grid", WaterGrid, PeroxideGrid)


@dataclass(frozen=True)
class SingleForecast(Generic[Grid]):
    dest: Path
    grid: Grid

    def forecast(self) -> Record:
        return self.grid.forecast()


def oxygen_counts(d: Record, index: int) -> list[float]:
    """Independent EGF using the *published*, rounded cluster volumes.

    A(h,o) is the coefficient of x^h y^o in exp(P), with P the sum of
    labelled cluster weights times x^a y^b/(a! b!). Use d/dy unless
    o == 0. Marking a dimer uses its inner weight. Each unmarked edge
    adds both endpoints to the singles, independently of mass balance.
    """
    h, o = d["atoms_H_O"]
    v = d["volume_A3"]
    with localcontext(Context(prec=60)):
        p = [d["pairs_A3"][s] for s in ("HH", "OO", "OH")]
        k = [Decimal(str(d[tag][index])) for tag in ("K_H2O_A6", "K_HO2_A6", "K_H2O2_A9")]
        factors = (2 * v, 2 * v, v)
        edges = [Decimal(str(a["J"])) / b for a, b in zip(p, factors, strict=True)]
        marked = [Decimal(str(a["I_b"])) / b for a, b in zip(p, factors, strict=True)]
        coeff = [Decimal(1), Decimal(1), *edges, k[0] / (2*v**2), k[1] / (2*v**2), k[2] / (4*v**3)]
        if any(not c.is_finite() or c <= 0 for c in coeff + marked):
            raise ValueError("invalid cluster volume")
        if any(a > b for a, b in zip(marked, edges, strict=True)):
            raise ValueError("negative unmarked edge")
        z = [[Decimal(0)] * (h + 1) for _ in range(o + 1)]
        z[0][0] = Decimal(1)
        for j in range(o + 1):
            for i in range(0 if j else 1, h + 1):
                total = Decimal(0)
                for m, c in enumerate(coeff):
                    a, b = H[m], O[m]
                    tag = b if j else a
                    if tag and i >= a and j >= b:
                        total += tag * c * z[j-b][i-a]
                z[j][i] = total / (j or i)
        ratio = [z[o-O[m]][h-H[m]] / z[o][h] for m in range(8)]
        counts = [c * r for c, r in zip(coeff, ratio, strict=True)]
        for m, weight in enumerate(marked, start=2):
            unmarked = (coeff[m] - weight) * ratio[m]
            counts[0] += H[m] * unmarked
            counts[1] += O[m] * unmarked
            counts[m] = weight * ratio[m]
        return [*map(float, counts), 0.0, 0.0]


def shares(counts: list[float]) -> dict[str, list[float]]:
    """Ratios of expected counts. The final two labels count residual atoms."""
    if (len(counts) != 10 or any(not isfinite(x) or x < 0 for x in counts)
            or any(counts[8:])):
        raise ValueError("invalid disjoint-cluster counts")
    result: dict[str, list[float]] = {}
    for key, weights, total in (("H_share", H, 256), ("O_share", O, 128)):
        atoms = [n * x for n, x in zip(weights, counts, strict=True)]
        if abs(fsum(atoms) - total) > TOL:
            raise ValueError("inconsistent atom total")
        result[key] = [x / total for x in atoms]
    number = fsum(counts[:8])
    result["component_share"] = [x / number for x in counts[:8]]
    return result


def diagnostics(d: Record) -> Record:
    fine, coarse = d["prediction"], d["coarse_prediction"]
    shares(coarse)
    result: Record = shares(fine)
    result["max_abs_partition_error"] = max(
        abs(x - y) for i, values in enumerate((coarse, fine))
        for x, y in zip(values, oxygen_counts(d, i), strict=True)
    )
    return result


@dataclass(frozen=True)
class TwoTemperatureForecast:
    """RM-9 checks its registration before evaluating either quadrature."""

    dest: Path
    grids: tuple[PeroxideGrid, PeroxideGrid]

    def validate(self, doc: Record) -> bool:
        """Recheck domains, inventory, grid sensitivity and both recurrences."""
        try:
            if doc["plan_sha256"] != PLAN_SHA or doc["quality"] is not True or len(doc["forecasts"]) != 2:
                return False
            for grid, d in zip(self.grids, doc["forecasts"], strict=True):
                if (d["temperature_K"] != grid.kelvin or d["atoms_H_O"] != [256, 128] or d["volume_A3"] != 24**3
                        or tuple(d["labels"]) != EXTENDED_LABELS or d["positive_finite_volumes"] is not True
                        or d["trimer_grids_r_s_cos"] != [[r, r, a] for r, a in TRI_GRIDS]
                        or d["points_per_shift"] != [PREFIX, FULL]
                        or len(d["K_H2O2_by_shift_A9"]) != SHIFTS):
                    return False
                change = max(abs(x-y) for x, y in zip(d["prediction"], d["coarse_prediction"], strict=True))
                if not (0 <= d["max_abs_grid_change"] <= 0.25 and abs(change - d["max_abs_grid_change"]) <= TOL):
                    return False
                checks = diagnostics(d)
                if checks["max_abs_partition_error"] > TOL or any(d[key] != val for key, val in checks.items()):
                    return False
            return True
        except (ArithmeticError, KeyError, TypeError, ValueError, IndexError):
            return False

    def forecast(self) -> Record:
        if sha256(PLAN.read_bytes()).hexdigest() != PLAN_SHA:
            raise ValueError("broken RM-9 registration")
        rows: list[Record] = []
        for grid in self.grids:
            d = grid.forecast()
            d.update(diagnostics(d))
            rows.append(d)
        result: Record = dict(plan_sha256=PLAN_SHA, forecasts=rows, quality=True)
        result["quality"] = self.validate(result)
        return result


RM5 = SingleForecast(DEST, WaterGrid(TEMP_K))
RM7 = SingleForecast(Path("runs/2026-12-29_rm7_forecast.json"), PeroxideGrid(1500))
RM9 = TwoTemperatureForecast(
    Path("runs/2026-12-29_rm9_forecast.json"), (RM7.grid, PeroxideGrid(1200))
)

# Original unqualified RM-5 entry points.
pair = RM5.grid.pair
water_mark = RM5.grid.water_mark
water_volume = RM5.grid.water_volume
forecast = RM5.forecast


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("law", nargs="?", default="rm5", choices=("rm5", "rm7", "rm9"))
    name = parser.parse_args().law
    law = RM5 if name == "rm5" else RM7 if name == "rm7" else RM9
    cpu = process_time()
    result = law.forecast()
    payload = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")
    with law.dest.open("xb") as stream:
        stream.write(payload)
    digest = sha256(payload).hexdigest()
    if law is RM9:
        for d in result["forecasts"]:
            print(d["temperature_K"], *d["labels"])
            for key in ("prediction", "component_share", "H_share", "O_share"):
                print(key, *d[key])
            print("grid change", d["max_abs_grid_change"], "partition error", d["max_abs_partition_error"])
        print("Q", result["quality"], "forecast SHA-256", digest, law.dest)
        print("CPU seconds", process_time() - cpu)
        return
    print("forecast SHA-256", digest, law.dest)
    if law is RM5:
        print(*result["labels"])
        print("coarse", *result["coarse_prediction"])
        print("fine", *result["prediction"])
    else:
        for key in ("labels", "coarse_prediction", "prediction", "K_H2O2_relative_sd"):
            print(key, *result[key])
    print("max_abs_grid_change", result["max_abs_grid_change"])


if __name__ == "__main__":
    main()
