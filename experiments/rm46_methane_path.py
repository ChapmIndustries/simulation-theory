"""RM-46. Connected constrained paths and a registered test of RM-41 rate errors.

No time steps. Each image is evaluated independently on the integer law-27 graph.
Search distances are in Q ticks per angstrom. Energies are in U ticks per eV.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import heapq
import math
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import NamedTuple

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon, mixed, valence
from simtheory.contracts.reactive_md.coordination import COS8

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
PREFIX = "2027-01-01_rm46"
REG = "2260debadec1ea40c9b802d65b0655ba0e68ed1516630c4d25aef280b747c33e"
PINS = {
    f"runs/{PREFIX}_REGISTRATION.md": REG,
    # valence.py pin moved to the merged file (PR 151 7f1ba65: docstring/frame-root spelling only;
    # registered hash was acff9c53...; physics byte-identical, outputs reproduce).
    "src/simtheory/contracts/reactive_md/valence.py": "e26f6a481f8436158111b34ae99fef725d7646e5b0666121844053963d4c0f0a",
    "runs/2027-01-01_rm41_rates.tsv": "86d7a2f8d92d3c78be299f78a43fbacaf0ae56e4931c30172f30420638920db3",
    "runs/2027-01-01_rm41_waves.tsv": "1c7a7a5df7c493af8c35cc98f836d22794a5bf58e6ce86f606d3bb7da6199442",
}
Q, U, H, O = b.Q, b.U, b.H, b.O
BOX = 27 * Q
CH4 = (carbon.C, H, H, H, H)
KCAL = 96485.33212331002 / 4184
RT = 8.31446261815324 * 1500 / 4184
Node = tuple[int, int]
Mesh = dict[Node, int]


def check() -> None:
    if (valence.LAW, valence.RULESET) != (27, 0x434D001A):
        raise ValueError("law mismatch")
    for name, pin in PINS.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != pin:
            raise ValueError(f"input mismatch {name}")


def tick(milli: int) -> int:
    return b.nearest(milli * Q, 1000)


class Channel(NamedTuple):
    name: str
    reagent: tuple[int, ...]
    stop: int  # end of the inner scan in milliangstroms
    reference: float
    ref_r: float
    ref_s: float
    angle: float

    @property
    def product_s(self) -> int:
        return b.nearest((74144 if self.name == "H" else 96966) * Q, 100000)


CHANNELS = (
    Channel("OH", (O, H), 1560, 6.30, 1.206, 1.322, 172.5),
    Channel("H", (H,), 1240, 14.82, 1.393, 0.897, 180.0),
    Channel("O", (O,), 1400, 14.081282, 1.288, 1.213, 179.3),
)


class Image(NamedTuple):
    r: int
    s: int
    w: int


def points(c: Channel, p: Image, bend: float = 0.0, arm: int | None = None) -> sub.Vecs:
    """C, H*, three methyl H, X, optional H. Bend is departure from linearity."""
    r, s, w = p
    z = math.radians(bend)
    ca, sa = math.cos(z), math.sin(z)
    x, y = r + round(s * ca), round(s * sa)
    a, d, e = round(-w / 3), round(w * math.sqrt(2) / 3), round(w * math.sqrt(2 / 3))
    xyz = [(0, 0, 0), (r, 0, 0), (a, 2 * d, 0), (a, -d, e), (a, -d, -e), (x, y, 0)]
    if c.name == "OH":
        v = c.product_s if arm is None else arm
        co = COS8 / 1e9
        xyz.append((x - round(v * co * ca), y - round(v * co * sa), round(v * math.sqrt(1 - co**2))))
    return tuple(sub.vector(*(n + BOX // 2 for n in row)) for row in xyz)


def evaluate(sp: tuple[int, ...], xyz: sub.Vecs) -> b.Evaluation:
    return valence.evaluate(sp, mixed.neighbours(BOX, xyz), seed=0, temperature=2000)


def value(c: Channel, p: Image, bend: float = 0.0, arm: int | None = None) -> int:
    return evaluate(CH4 + c.reagent, points(c, p, bend, arm)).potential


def minimum(f: Callable[[int], int], lo: int, hi: int) -> int:
    """Bracket a smooth well to < 0.0000002 Å. Preserve the best sampled tick."""
    if lo >= hi:
        raise ValueError("empty interval")
    samples = {lo: f(lo), hi: f(hi)}
    while hi - lo > 768:
        d = (hi - lo) * 381966 // 1000000
        a, z = lo + d, hi - d
        for t in (a, z):
            if t not in samples:
                samples[t] = f(t)
        if samples[a] <= samples[z]:
            hi = z
        else:
            lo = a
    return min(samples, key=samples.__getitem__)


def fragment(r: int, w: int) -> int:
    return evaluate(CH4, points(CHANNELS[1], Image(r, 3 * Q, w))[:5]).potential


@cache
def methane() -> int:
    return minimum(lambda u: fragment(u, u), tick(1050), tick(1090))


@cache
def relax(r: int) -> int:
    return minimum(lambda w: fragment(r, w), tick(1050), tick(1090))


@cache
def entry(c: Channel, s: int) -> Image:
    w = methane()
    r = minimum(lambda t: value(c, Image(t, s, w)), tick(1040), tick(1240))
    return Image(r, s, w)


def approach(c: Channel) -> list[Image]:
    path = [entry(c, tick(i)) for i in range(1900, c.stop - 1, -5)]
    j = max(range(len(path)), key=lambda i: value(c, path[i]))
    if 0 < j < len(path) - 1:
        s = minimum(lambda t: -value(c, entry(c, t)), path[j + 1].s, path[j - 1].s)
        path.insert(j + int(s < path[j].s), entry(c, s))
    return path


def grid(c: Channel) -> Mesh:
    # Both meshes are subsets of the same integer array (indices in 0.01 Å).
    bottom = 70 if c.name == "H" else 90
    return {
        (i, j): value(c, Image(tick(10 * i), tick(10 * j), relax(tick(10 * i))))
        for i in range(104, 201)
        for j in range(bottom, 191)
    }


def adjacent(n: Node, step: int) -> Iterator[Node]:
    i, j = n
    yield i - step, j
    yield i + step, j
    yield i, j - step
    yield i, j + step


def solve(mesh: Mesh, start: Node, end: Node, step: int = 1) -> tuple[int, list[Node]]:
    """Minimize the maximum node energy, then trace a low-energy connected route.

    A second Dijkstra search below the optimum cap avoids arbitrary excursions on
    the flooded plateau. Its strictly positive edge weights have no scoring role.
    """

    def search(cap: int | None) -> tuple[int, list[Node]]:
        cost = {start: mesh[start] if cap is None else 0}
        queue = [(cost[start], start)]
        prev: dict[Node, Node] = {}
        floor = min(mesh.values())
        while queue:
            d, u = heapq.heappop(queue)
            if d != cost[u]:
                continue
            if u == end:
                route = [u]
                while u != start:
                    u = prev[u]
                    route.append(u)
                return d, route[::-1]
            for v in adjacent(u, step):
                if v not in mesh or (cap is not None and mesh[v] > cap):
                    continue
                trial = max(d, mesh[v]) if cap is None else d + mesh[v] - floor + U // 20
                if v not in cost or trial < cost[v]:
                    cost[v], prev[v] = trial, u
                    heapq.heappush(queue, (trial, v))
        raise ValueError("disconnected grid")

    optimum, _ = search(None)
    _, route = search(optimum)
    if max(mesh[v] for v in route) != optimum:
        raise ArithmeticError("disconnected minimax trace")
    return optimum, route


def join(a: Image, z: Image, stride: int) -> Iterator[Image]:
    n = max((abs(i - j) + stride - 1) // stride for i, j in zip(a, z, strict=True))
    for k in range(1, n + 1):
        yield Image(*(i + b.nearest((j - i) * k, n) for i, j in zip(a, z, strict=True)))


def endpoint(c: Channel, p: Image, product: bool) -> None:
    sp, xyz = CH4 + c.reagent, points(c, p)
    left = {0, 2, 3, 4} if product else set(range(5))
    bonds = {(0, i) for i in left if i}
    if product:
        bonds.add((1, 5))
    if c.name == "OH":
        bonds.add((5, 6))
    if any((i in left) != (j in left) for i, j in mixed.neighbours(BOX, xyz)):
        raise ArithmeticError("fragment contact")
    full = evaluate(sp, xyz)
    energies: list[int] = []
    for side in (sorted(left), sorted(set(range(len(sp))) - left)):
        energies.append(evaluate(tuple(sp[i] for i in side), tuple(xyz[i] for i in side)).potential)
    if set(full.bonds) != bonds or full.potential != sum(energies):
        raise ArithmeticError("fragment identity or zero")


def components(c: Channel, p: Image, zero: int) -> tuple[int, int, int]:
    """A shared H* contributes zero isolated atomic energy. Use exact differences."""
    xyz = points(c, p)
    a = evaluate(CH4, xyz[:5]).potential
    x = evaluate(c.reagent, xyz[5:]).potential
    h_x = evaluate((H, *c.reagent), (xyz[1], *xyz[5:])).potential
    return a + x - zero, h_x - x, value(c, p) - a - h_x


class Rate(NamedTuple):
    n: int
    hits: int
    unresolved: int
    scale_ratio: float
    observed: float
    lo: float
    hi: float


def read_rates() -> dict[str, Rate]:
    with (RUNS / "2027-01-01_rm41_waves.tsv").open() as f:
        waves = [x for x in csv.DictReader(f, delimiter="\t") if x["T_K"] == "1500"]
    out: dict[str, Rate] = {}
    with (RUNS / "2027-01-01_rm41_rates.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["T_K"] != "1500":
                continue
            name = row["X"]
            group = [w for w in waves if w["X"] == name]
            if [int(w["wave"]) for w in group] != list(range(12)) or name in out:
                raise ValueError("RM-41 wave identity")
            offset = 0
            for w in group:
                if int(w["first_i"]) != offset:
                    raise ValueError("RM-41 discontinuous waves")
                offset += int(w["n"])
            for key in ("n", "hits", "returns", "timeout", "span", "ticks"):
                if sum(int(w[key]) for w in group) != int(row[key]):
                    raise ValueError(f"RM-41 inconsistent {key}")
            n, hits = int(row["n"]), int(row["hits"])
            unresolved = int(row["span"]) + int(row["timeout"])
            kref = float(row["k_ref"])
            factor = float(row["scale"]) / kref
            ratio = float(row["ratio"])
            if hits + unresolved + int(row["returns"]) != n or not math.isclose(factor * hits / n, ratio):
                raise ValueError("RM-41 rate identity")
            out[name] = Rate(
                n, hits, unresolved, factor, ratio, float(row["wilson_lo"]) / kref, float(row["wilson_hi"]) / kref
            )
    if set(out) != {c.name for c in CHANNELS}:
        raise ValueError("RM-41 channel identity")
    return out


def predict(barrier: float, ref: float) -> float:
    return math.exp((ref - barrier) / RT)


def limit(rate: Rate) -> float:
    return -math.expm1(math.log(0.05) / rate.n) * rate.scale_ratio


def decide(p: float, rate: Rate) -> str:
    if not math.isfinite(p) or p <= 0:
        raise ValueError("invalid predicted ratio")
    if rate.hits == 0:
        return "FAIL" if p / 2 > limit(rate) else "UNTESTED"
    return "PASS" if 0.5 <= p / rate.observed <= 2 else "FAIL"


def joint(status: list[str]) -> str:
    if "FAIL" in status:
        return "FAIL"
    return "PASS" if status == ["PASS"] * 3 else "INCONCLUSIVE"


def score(c: Channel, barrier: float, rate: Rate) -> tuple[str, str]:
    p = predict(barrier, c.reference)
    prob = p / rate.scale_ratio
    if not 0 < prob < 1:
        raise ValueError("rate outside the incident disk flux")
    high = rate.scale_ratio * (rate.hits + rate.unresolved) / rate.n
    factor = f"{p / rate.observed:.10g}" if rate.hits else "NA"
    upper = "NA" if rate.hits else f"{limit(rate):.10g}"
    decision = decide(p, rate)
    return decision, (
        f"{c.name}\t{rate.n}\t{rate.hits}\t{rate.unresolved}\t{barrier:.9f}\t{c.reference:.6f}\t"
        f"{barrier - c.reference:.9f}\t{p:.10g}\t{rate.observed:.10g}\t{factor}\t{rate.lo:.10g}\t"
        f"{rate.hi:.10g}\t{upper}\t{high:.10g}\t{rate.n * prob:.10g}\t"
        f"{math.exp(rate.n * math.log1p(-prob)):.10g}\t{decision}"
    )


@dataclass
class Result:
    summary: str
    path: list[str]
    probes: list[str]
    score: str
    status: str


def probe(c: Channel, ts: Image, zero: int) -> list[str]:
    base = value(c, ts)
    rows: list[str] = []

    def add(label: str, p: Image, turn: float = 0, arm: int | None = None) -> None:
        e = value(c, p, turn, arm)
        v = "NA" if c.name != "OH" else f"{(c.product_s if arm is None else arm) / Q:.8f}"
        rows.append(
            f"{c.name}\t{label}\t{p.r / Q:.8f}\t{p.s / Q:.8f}\t{p.w / Q:.8f}\t{180 - turn:.4f}\t{v}\t"
            f"{(e - zero) / U * KCAL:.9f}\t{(e - base) / U * KCAL:.9f}"
        )

    add("peak", ts)
    for deg in (5, 15, 30, 45, 60, 75):
        add(f"bend{deg}", ts, deg)
    add("ref_angle", ts, 180 - c.angle)
    add("ref_core", Image(round(c.ref_r * Q), round(c.ref_s * Q), ts.w), 180 - c.angle)
    w = minimum(lambda t: value(c, ts._replace(w=t)), tick(1050), tick(1090))
    add("relax_CH", ts._replace(w=w))
    if c.name == "OH":
        v = minimum(lambda t: value(c, ts._replace(w=w), arm=t), tick(910), tick(1040))
        add("relax_CH_OH", ts._replace(w=w), arm=v)
    for sign in (-1, 1):
        add(f"CH{sign:+d}mA", ts._replace(r=ts.r + sign * tick(1)))
        add(f"HX{sign:+d}mA", ts._replace(s=ts.s + sign * tick(1)))
    return rows


def run(c: Channel, rate: Rate) -> Result:
    w = methane()
    start = Image(w, 3 * Q, w)
    finish = Image(3 * Q, c.product_s, relax(3 * Q))
    endpoint(c, start, False)
    endpoint(c, finish, True)
    zero = value(c, start)
    approach_path = approach(c)
    mesh = grid(c)
    target = (200, 74 if c.name == "H" else 97)
    coarse, _ = solve(mesh, (106, 190), (200, 74 if c.name == "H" else 98), 2)
    fine, _ = solve(mesh, (106, 190), target)
    j = b.nearest(approach_path[-1].r * 100, Q)
    # Restrict continuation to the product side of the registered entry scan.
    cut = c.stop // 10
    lower = {k: v for k, v in mesh.items() if k[1] <= cut}
    _, continuation = solve(lower, (j, cut), target)
    anchors = [("entry", p) for p in approach_path]
    for i, k in continuation:
        r = tick(10 * i)
        anchors.append(("exit", Image(r, tick(10 * k), relax(r))))
    anchors.append(("exit", finish))
    path = [("entry", start)]
    for leg, end in anchors:
        path.extend((leg, pt) for pt in join(path[-1][1], end, Q // 1000))
    energies = [value(c, pt) for _, pt in path]
    index = max(range(len(path)), key=energies.__getitem__)
    ts = path[index][1]
    top = energies[index]
    barrier = (top - zero) / U * KCAL
    status, record = score(c, barrier, rate)
    split = components(c, ts, zero)
    if sum(split) != top - zero:
        raise ArithmeticError("decomposition")
    trace = [
        f"{c.name}\t{i}\t{leg}\t{pt.r}\t{pt.s}\t{pt.w}\t{e}\t{pt.r / Q:.9f}\t{pt.s / Q:.9f}\t"
        f"{pt.w / Q:.9f}\t{(e - zero) / U * KCAL:.9f}"
        for i, ((leg, pt), e) in enumerate(zip(path, energies, strict=True))
    ]
    exit_top = max(e for (leg, _), e in zip(path, energies, strict=True) if leg == "exit")
    numbers = (coarse, fine, top, exit_top, min(energies), energies[-1])
    summary = (
        f"{c.name}\t{len(path)}\t{index}\t{zero}\t{ts.r / Q:.9f}\t{ts.s / Q:.9f}\t{ts.w / Q:.9f}\t180\t"
        f"{c.ref_r:.3f}\t{c.ref_s:.3f}\t{c.angle:.1f}\t"
        + "\t".join(f"{(v - zero) / U * KCAL:.9f}" for v in numbers)
        + "\t"
        + "\t".join(f"{v / U:.10f}" for v in split)
    )
    return Result(summary, trace, probe(c, ts, zero), record, status)


def write(dest: Path, label: str, header: str, lines: list[str]) -> None:
    data = (header.replace(" ", "\t") + "\n" + "\n".join(lines) + "\n").encode()
    name = f"{PREFIX}_{label}.tsv"
    (dest / name).write_bytes(data)
    print(name, len(data), hashlib.sha256(data).hexdigest())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=RUNS)
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=1)
    args = parser.parse_args()
    check()
    print("RM-46 registration SHA-256", REG, flush=True)
    rates = read_rates()
    if args.workers == 1:
        results = [run(c, rates[c.name]) for c in CHANNELS]
    else:
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor(args.workers) as executor:
            results = list(executor.map(run, CHANNELS, [rates[c.name] for c in CHANNELS]))
    args.out.mkdir(parents=True, exist_ok=True)
    write(
        args.out,
        "paths",
        "X i leg r_Q s_Q w_Q energy_U CH_A HX_A spectator_CH_A delta_kcal",
        [row for res in results for row in res.path],
    )
    write(
        args.out,
        "barriers",
        "X images peak_i zero_U CH_A HX_A spectator_CH_A angle_deg ref_CH_A ref_HX_A "
        "ref_angle_deg grid20_kcal grid10_kcal barrier_kcal exit_max_kcal min_kcal product_kcal "
        "distortion_eV association_eV residual_eV",
        [res.summary for res in results],
    )
    write(
        args.out,
        "probes",
        "X probe CH_A HX_A spectator_CH_A angle_deg incoming_OH_A height_kcal change_kcal",
        [row for res in results for row in res.probes],
    )
    write(
        args.out,
        "scores",
        "X n hits unresolved B27_kcal Bref_kcal error_kcal predicted observed predicted_over_observed "
        "wilson_lo wilson_hi zero_upper95 if_all_unresolved expected_hits prob_zero status",
        [res.score for res in results],
    )
    for res in results:
        print(res.summary)
        print(res.score)
    print("RM-46", joint([res.status for res in results]))


if __name__ == "__main__":
    main()
