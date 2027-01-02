"""RM-51. Run with chem-audit extras. See runs/2027-01-02_rm51.md."""

from __future__ import annotations

import argparse
import csv
import heapq
import json
import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from types import ModuleType
from typing import Any

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import abstraction, bond_order, co_entry, mixed
from simtheory.contracts.reactive_subcycle import Vecs

REG = "481e3e2cca993f61977982a16f9fb8829e08b9c9a6f93f8c299263888c70be25"
MODEL = "6b103bd99debd8d5f871f31686fa5f590e4fa0b9925f75f73659c8724fd9e61b"
PREFIX = "2027-01-02_rm51"
RUNS = Path(__file__).resolve().parents[1] / "runs"
REF = dict(
    zip(
        "EO EH NO NH WO WH MO CO OO MH EN".split(),
        map(Fraction, "3.69 12.02 4.39 15.20 5.10 21.20 1.27 3.17 3.60 9.70 10.40".split()),
        strict=True,
    )
)
SETS = {
    "requested": list(REF)[:8],
    "out_of_fit": "EO EH NO NH MO OO MH EN".split(),
    "fresh": "NO NH MO OO MH EN".split(),
    "all": list(REF),
}
Q, U, BOX = b.Q, b.U, 20 * b.Q
K = Fraction("96.48533212331") / Fraction("4.184")
Pair = tuple[int, int]
Graph = tuple[Pair, ...]
Row = dict[str, Any]
# Scores and minimax also run in the standard-library-only installation.
try:
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    HAS_NUMPY = False
else:
    HAS_NUMPY = True
    Array = np.ndarray
    X = np.array([1.0, 0.0, 0.0])
    Y = np.array([0.0, 1.0, 0.0])


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(f"RM-51 integrity: {reason}")


def kcal(n: int) -> float:
    return float(K * Fraction(n, U))


def lattice(x: Array) -> Vecs:
    return tuple(
        (int(i), int(j), int(k)) for i, j, k in (np.rint(x.reshape(-1, 3) * Q).astype(np.int64) + BOX // 2) % BOX
    )


def real(points: Vecs) -> Array:
    return (np.array(points) - BOX // 2) / Q


def edges(parents: tuple[int, ...]) -> Graph:
    return tuple(sorted((p, i) for i, p in enumerate(parents, 1)))


@dataclass(frozen=True)
class System:
    name: str

    def at(self, points: Vecs, law: ModuleType = co_entry) -> b.Evaluation:
        sp = tuple(map("HONC".index, self.name))
        ids = tuple(1 if z == "N" else i + 10 for i, z in enumerate(self.name))
        ev = law.evaluate(sp, mixed.neighbours(BOX, points), seed=7, temperature=2000, ids=ids)
        require(all(sum(v) == 0 for v in zip(*ev.kick, strict=True)), f"{self.name} net impulse")
        return ev

    def fg(self, x: Array) -> tuple[float, Array]:
        ev = self.at(lattice(x))
        return ev.potential / U, -np.array(ev.kick, dtype=float).ravel() / (1 << 28)

    def residual(self, x: Array) -> float:
        h = 2.0**-14
        a = x.ravel()
        return max(
            abs(self.at(lattice(a + d)).potential - self.at(lattice(a - d)).potential) for d in h * np.eye(a.size)
        ) / (2 * h * U)

    def relax(self, x: Array) -> Array:
        from scipy import optimize

        opt = optimize.minimize(
            self.fg,
            x.ravel(),
            method="L-BFGS-B",
            jac=True,
            options={"maxiter": 800, "ftol": 1e-15, "gtol": 1e-7, "maxls": 40},
        )
        return real(lattice(opt.x))


def isol(name: str, x: Array, links: Graph) -> Array:
    s = System(name)
    p = s.relax(x)
    ev = s.at(lattice(p))
    require(ev.bonds == links and s.residual(p) <= 0.002, f"{name} isolated links or residual: {ev.bonds} vs {links}")
    return p


def orient(p: Array) -> Array:
    p = p - p[0]
    a = p[1] / np.linalg.norm(p[1])
    z = np.cross(a, Y)
    z /= np.linalg.norm(z)
    return real(lattice(p @ np.stack([a, np.cross(z, a), z]).T))


def arms(cosine: float, angles: Iterable[float]) -> Array:
    d = math.sqrt(1 - cosine * cosine)
    return np.array([(cosine, d * math.cos(t), d * math.sin(t)) for t in angles])


def donor(tag: str) -> tuple[str, Array, Graph]:
    a, c, d = arms(-1 / 3, (0, 2 * math.pi / 3, -2 * math.pi / 3))
    z = 0 * X
    if tag == "E":
        u = 1.53 * a
        return (
            "CHHHCHHH",
            np.array([z, 1.09 * X, 1.09 * c, 1.09 * d, u, u - 1.09 * X, u - 1.09 * c, u - 1.09 * d]),
            edges((0, 0, 0, 0, 4, 4, 4)),
        )
    if tag == "W":
        return "HH", np.array([z, 0.74144 * X]), ((0, 1),)
    if tag == "N":
        return "NHHH", np.array([z, 1.02 * X, 1.02 * c, 1.02 * d]), edges((0, 0, 0))
    m = np.array([z, 1.09 * X, 1.09 * c, 1.09 * d, 1.43 * a, 1.43 * a - 0.97 * X])
    if tag == "O":
        return "OHCHHH", m[[4, 5, 0, 1, 2, 3]], edges((0, 0, 2, 2, 2))
    return "CHHHOH", m, edges((0, 0, 0, 0, 4))


def acceptor(tag: str) -> tuple[str, Array, float]:
    if tag == "H":
        return "H", np.zeros((1, 3)), 0.74144
    if tag == "O":
        return "OH", np.vstack([0 * X, 0.97 * arms(-math.cos(math.radians(104.5)), (0,))]), 0.96966
    return "NHH", np.vstack([0 * X, 1.02 * arms(1 / 3, (math.pi / 3, -math.pi / 3))]), 1.02


@dataclass
class Channel:
    key: str
    sys: System
    a: Array
    c: Array
    left: Graph
    right: Graph
    r: int
    s: int

    def pos(self, point: Pair, angle: float = 0.0) -> Array:
        r, s = point
        p = self.a.copy()
        p[1] = r / Q * X
        x = self.c + s / Q * X
        u, v = math.cos(angle), math.sin(angle)
        return np.vstack([p, p[1] + x @ np.array([[u, v, 0], [-v, u, 0], [0, 0, 1]])])

    def ends(self, product: bool) -> Vecs:
        return lattice(self.pos((3 * Q, self.s) if product else (self.r, 3 * Q)))

    def check(self, product: bool) -> int:
        p = self.ends(product)
        n = len(self.a)
        i = [k for k in range(len(p)) if k < n and not (product and k == 1)]
        j = [k for k in range(len(p)) if k not in i]
        ev = self.sys.at(p)
        require(
            ev.bonds == (self.right if product else self.left),
            f"{self.key} detached links {ev.bonds} (product={product})",
        )
        for u, v in mixed.neighbours(BOX, p):
            require((u in i) == (v in i), f"{self.key} cross-fragment contact")
        parts = [System("".join(self.sys.name[k] for k in group)).at(tuple(p[k] for k in group)) for group in (i, j)]
        require(ev.potential == sum(e.potential for e in parts), f"{self.key} detached energy")
        require(
            all(tuple(ev.kick[k] for k in group) == part.kick for group, part in zip((i, j), parts, strict=True)),
            f"{self.key} detached impulse",
        )
        if not product:
            require(self.sys.residual(real(p)) <= 0.002, f"{self.key} reactant residual")
        return ev.potential


def channel(key: str) -> Channel:
    name, start, links = donor(key[0])
    a = orient(isol(name, start, links))
    rad, x, length = acceptor(key[1])
    n = len(a)
    c = isol(rad, x, edges((0,) * (len(rad) - 1)))
    c -= c[0].copy()
    left = links + tuple((n, i) for i in range(n + 1, n + len(rad)))
    right = tuple(sorted((*left[1:], (1, n))))
    return Channel(key, System(name + rad), a, c, left, right, round(a[1, 0] * Q), round(length * Q))


def minimax(r0: int, s0: int, step: int, energy: Callable[[Pair], int]) -> list[Pair]:
    """Dijkstra with maximum edge cost, detachment joins added on both sides."""

    def axis(v: int) -> list[int]:
        return sorted({v, *(b.nearest(m * Q, 1000) for m in range(600, 2161, step) if m * Q >= 1000 * v - 110 * Q)})

    r, s = axis(r0), axis(s0)
    start, end = (r.index(r0), len(s) - 1), (len(r) - 1, s.index(s0))

    def point(ij: Pair) -> Pair:
        return r[ij[0]], s[ij[1]]

    best = {start: energy(point(start))}
    prev: dict[Pair, Pair] = {}
    queue = [(best[start], 0, start)]
    while queue:
        height, _, here = heapq.heappop(queue)
        if height != best[here]:
            continue
        if here == end:
            route = [point(end), (3 * Q, s0)]
            while here != start:
                here = prev[here]
                route.append(point(here))
            return [(r0, 3 * Q), *route[2:][::-1], *route[:2]]
        i, j = here
        for u, v in ((i + 1, j), (i, j - 1), (i, j + 1), (i - 1, j)):
            if not (0 <= u < len(r) and 0 <= v < len(s)) or best.get((u, v), 10**40) <= height:
                continue
            cost = max(height, energy(point((u, v))))
            if cost < best.get((u, v), 10**40):
                prev[u, v] = here
                best[u, v] = cost
                heapq.heappush(queue, (cost, abs(u - end[0]) + abs(v - end[1]), (u, v)))
    raise ValueError("no minimax path")


def fill(route: list[Pair]) -> Iterable[Pair]:
    yield route[0]
    for (u, v), (i, j) in zip(route, route[1:]):
        n = (max(abs(i - u), abs(j - v)) + Q // 1000 - 1) // (Q // 1000)
        for k in range(1, n + 1):
            yield u + b.nearest(k * (i - u), n), v + b.nearest(k * (j - v), n)


def wire(p: Vecs) -> str:
    return json.dumps(p, separators=(",", ":"))


def record(
    sys: System, key: str, route: list[tuple[int, int, int]], p: Vecs, start: Vecs, end: Vecs, coarse: int, fine: int
) -> Row:
    digest = sha256()
    for r, s, e in route:
        digest.update(f"{r}\t{s}\t{e}\n".encode())
    top = max(route, key=lambda t: t[2])
    zero = sys.at(start).potential
    ev = sys.at(p)
    require(ev.potential == top[2], f"{key} crest energy")
    result: Row = dict(
        key=key,
        species=sys.name,
        n=len(route),
        trace=digest.hexdigest(),
        zero_U=zero,
        peak_U=ev.potential,
        end_U=sys.at(end).potential,
        r_Q=top[0],
        s_Q=top[1],
        coarse=kcal(coarse - zero),
        fine=kcal(fine - zero),
        path=kcal(ev.potential - zero),
    )
    for m in (bond_order, abstraction):
        result["at" + str(m.LAW)] = kcal(sys.at(p, m).potential - sys.at(start, m).potential)
    return dict(result, start=wire(start), peak=wire(p), end=wire(end))


def transfer(ch: Channel) -> list[Row]:
    ch.check(False)
    ch.check(True)

    @lru_cache(None)
    def energy(t: Pair) -> int:
        return ch.sys.at(lattice(ch.pos(t))).potential

    rough, fine = [minimax(ch.r, ch.s, d, energy) for d in (40, 20)]
    data = [(r, s, energy((r, s))) for r, s in fill(fine)]
    peak = max(data, key=lambda t: t[2])
    p = lattice(ch.pos(peak[:2]))
    common = (max(map(energy, rough)), max(map(energy, fine)))
    row = record(ch.sys, ch.key, data, p, ch.ends(False), ch.ends(True), *common)
    if ch.key != "WO":
        return [row]
    end = lattice(isol(ch.sys.name, real(ch.ends(True)), ch.right))
    require(all(0 not in edge for edge in mixed.neighbours(BOX, end)), "WH cross-fragment contact")
    require(ch.sys.at(end).potential == System("HOH").at(end[1:]).potential, "WH reference energy")
    return [row, record(ch.sys, "WH", data, p, end, ch.ends(False), *common)]


def hco(r: int, s: int, angle: float = 0.0) -> Array:
    return np.array([[-r / Q * math.cos(angle), r / Q * math.sin(angle), 0.0], 0 * X, s / Q * X])


def association() -> list[Row]:
    from scipy import optimize

    sys = System("HCO")
    lengths = isol("CO", np.array([0 * X, 1.128323 * X]), ((0, 1),))
    start = lattice(hco(3 * Q, round((lengths[1, 0] - lengths[0, 0]) * Q)))
    require(sys.at(start).potential == System("CO").at(start[1:]).potential, "CO reference energy")
    require(sys.at(start).bonds == ((1, 2),) and sys.residual(real(start)) <= 0.002, "CO reactant links or residual")

    @lru_cache(None)
    def at(m: int) -> tuple[int, int, int]:
        r = b.nearest(m * Q, 1000)

        def en(s: float) -> int:
            return sys.at(lattice(hco(r, round(s * Q)))).potential

        opt = optimize.minimize_scalar(
            lambda s: en(s) / U, bounds=(1.0, 1.5), method="bounded", options={"xatol": 1e-8}
        )
        s = min([1.0, float(opt.x), 1.5], key=en)
        return r, round(s * Q), en(s)

    def path(d: int) -> list[tuple[int, int, int]]:
        t = [at(m) for m in range(3000, 999, -d)]
        k = min((j for j, z in enumerate(t) if z[0] <= 1.5 * Q), key=lambda j: t[j][2])
        return t[: k + 1]

    rough, fine = path(10), path(5)
    top = max(fine, key=lambda t: t[2])[0]
    route = sorted(
        {
            *fine,
            *(
                at(m)
                for m in range(round(top * 1000 / Q) - 15, round(top * 1000 / Q) + 16)
                if fine[-1][0] <= b.nearest(m * Q, 1000) <= 3 * Q
            ),
        },
        reverse=True,
    )
    p = lattice(hco(*max(route, key=lambda t: t[2])[:2]))
    end = lattice(hco(*route[-1][:2]))
    require(sys.at(end).bonds == ((0, 1), (1, 2)), "HCO product links")
    return [record(sys, "CO", route, p, start, end, max(t[2] for t in rough), max(t[2] for t in fine))]


def save(dest: Path, tag: str, rows: list[Row]) -> None:
    path = dest / f"{PREFIX}_{tag}.tsv"
    if path.resolve().parent == RUNS:
        raise ValueError("refusing to overwrite committed RM-51 evidence")
    # An empty follow-up still has the primary search schema and replaces stale output.
    columns = (
        list(rows[0])
        if rows
        else (
            "key start delta U residual force status index index2 spectrum spectrum2 "
            "curvature down up down_U up_U Q32 down_Q32 up_Q32"
        ).split()
    )
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, columns, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def paths(dest: Path) -> None:
    rows: list[Row] = []
    for key in REF:
        if key == "WH":
            continue
        new = association() if key == "CO" else transfer(channel(key))
        for row in new:
            print(row["key"], row["path"], row["coarse"], row["fine"], row["trace"], flush=True)
        rows.extend(new)
        save(dest, "paths", rows)


def basis(x: Array) -> Array:
    """Remove rigid translations and rotations, preserving both bends on a line."""
    p = x.reshape(-1, 3)
    motions = np.array(
        [*(np.tile(u, len(p)) for u in np.eye(3)), *(np.cross(p - p.mean(axis=0), u).ravel() for u in np.eye(3))]
    )
    _, sv, v = np.linalg.svd(motions, full_matrices=True)
    return v[sv[sv > 1e-6].size :].T


def modes(sys: System, x: Array, step: float) -> tuple[Array, Array]:
    a = x.ravel()
    v = basis(x)
    h = np.array([sys.fg(a + d)[1] - sys.fg(a - d)[1] for d in step * v.T]) @ v / (2 * step)
    vals, vec = np.linalg.eigh((h + h.T) * 0.5)
    return vals, v @ vec[:, 0]


def solve(sys: System, start: Array) -> Array:
    """Local stationary root in a fixed slice transverse to rigid motions."""
    from scipy import optimize

    v = basis(start)
    p = start.ravel()

    def fun(y: Array) -> Array:
        return sys.fg(p + v @ y)[1] @ v

    def jac(y: Array) -> Array:
        g = fun(y)
        return np.array([(fun(y + d) - g) / 0.00002 for d in 0.00002 * np.eye(y.size)]).T

    out = optimize.root(
        fun,
        np.zeros(v.shape[1]),
        jac=jac,
        method="hybr",
        options={"xtol": 1e-8, "factor": 0.12, "diag": np.ones(v.shape[1]), "maxfev": 90},
    )
    return real(lattice(p + v @ out.x))


def descend(sys: System, x: Array, step: Array) -> tuple[Graph, int, Vecs]:
    """Small monotone steps in the steep region, then local minimization."""
    p = x.ravel() + step
    for _ in range(180):
        e, g = sys.fg(p)
        if max(abs(g)) < 0.0001:
            break
        scale = min(0.02, float(0.025 / np.linalg.norm(g)))
        while scale > 1e-9 and sys.fg(p - scale * g)[0] >= e:
            scale *= 0.5
        if scale <= 1e-9:
            break
        p -= scale * g
    q = lattice(sys.relax(p))
    ev = sys.at(q)
    return ev.bonds, ev.potential, q


def fmt(arr: Array) -> str:
    return ",".join(f"{s:.7g}" for s in arr)


def analyze(sys: System, key: str, label: str, x: Array, zero: int, left: Graph, right: Graph) -> Row:
    p = lattice(x)
    ev = sys.at(p)
    res = sys.residual(x)
    row: Row = dict(
        key=key,
        start=label,
        delta=kcal(ev.potential - zero),
        U=ev.potential,
        residual=res,
        force=max(abs(sys.fg(x)[1])),
        status="residual",
        index="",
        index2="",
        spectrum="",
        spectrum2="",
        curvature="",
        down="",
        up="",
        down_U="",
        up_U="",
        Q32=wire(p),
        down_Q32="",
        up_Q32="",
    )
    if res > 0.002:
        return row
    val, d = modes(sys, x, 0.0002)
    val2, _ = modes(sys, x, 0.0004)
    neg = int(sum(val < -0.01)), int(sum(val2 < -0.01))
    row.update(index=neg[0], index2=neg[1], spectrum=fmt(val), spectrum2=fmt(val2), status="index")
    if neg != (1, 1):
        return row
    cuts = [sys.at(lattice(x.ravel() + t * d)).potential - ev.potential for t in (-0.001, 0.001)]
    row.update(curvature=sum(cuts) / (1e-6 * U), status="curvature")
    if sum(cuts) >= 0:
        return row
    row["status"] = "links"
    for h in (0.03, 0.07):
        if any(sys.at(lattice(x.ravel() + t * d)).potential >= ev.potential for t in (-h, h)):
            continue
        l, e, a = descend(sys, x, -h * d)
        r, f, c = descend(sys, x, h * d)
        row.update(down=str(l), up=str(r), down_U=e, up_U=f, down_Q32=wire(a), up_Q32=wire(c))
        if {l, r} == {left, right} and max(e, f) < ev.potential:
            row["status"] = "connected"
            break
    return row


def guesses(ch: Channel | None, row: Row) -> Iterable[tuple[str, Array]]:
    r, s = int(row["r_Q"]), int(row["s_Q"])
    yield "crest", real(json.loads(row["peak"]))
    if ch is None:
        for a in (25, 55):
            yield f"bent{a}", hco(r, s, math.radians(a))
        return
    for a in (-18, 18):
        yield f"bent{a}", ch.pos((r, s), math.radians(a))
    # Include transfer coordinates independent of the path peak.
    for j, (u, v) in enumerate(((0.18, 0.25), (0.35, 0.12))):
        yield f"inner{j}", ch.pos((ch.r + round(Q * u), ch.s + round(Q * v)))


def saddles(dest: Path, data: list[Row]) -> None:
    results: list[Row] = []
    for row in data:
        key = row["key"]
        if key == "WH":
            continue
        sys = System(row["species"])
        ch = None if key == "CO" else channel(key)
        left = sys.at(tuple(map(tuple, json.loads(row["start"])))).bonds
        right = sys.at(tuple(map(tuple, json.loads(row["end"])))).bonds
        for label, p in guesses(ch, row):
            candidate = solve(sys, p)
            result = analyze(sys, key, label, candidate, int(row["zero_U"]), left, right)
            print(
                key,
                label,
                result["status"],
                result["index"],
                "{:.7g}".format(result["residual"]),
                "{:.7f}".format(result["delta"]),
                flush=True,
            )
            results.append(result)
        save(dest, "roots", results)


def wells(dest: Path) -> None:
    rows: list[Row] = []
    sys = System("COOH")
    fragments = [("CO", 1.128323), ("OH", 0.96966)]
    refs = [lattice(isol(k, np.array([0 * X, d * X]), ((0, 1),))) for k, d in fragments]
    zero = sum(System(k).at(t).potential for (k, _), t in zip(fragments, refs, strict=True))
    for tag, h, r, deg, sig, lit in [("trans", 0.96, 1.34, 127, -1, 29.59), ("cis", 0.97, 1.33, 130, 1, 27.82)]:
        a = math.radians(deg)
        c = math.radians(72)
        start = np.array(
            [
                0 * X,
                1.18 * (math.cos(a) * X + math.sin(a) * Y),
                r * X,
                r * X + h * (math.cos(c) * X + sig * math.sin(c) * Y),
            ]
        )
        for dz in (0.0, 0.02, -0.02):
            xyz = start.copy()
            xyz[3, 2] += dz
            x = sys.relax(xyz)
            q = lattice(x)
            ev = sys.at(q)
            u, v, w = x[1:] - x[0]
            z = float(np.dot(np.cross(v, u), np.cross(v, w)))
            res = sys.residual(x)
            d1, _ = modes(sys, x, 0.0002)
            d2, _ = modes(sys, x, 0.0004)
            ok = ev.bonds == ((0, 1), (0, 2), (2, 3)) and z * sig > 0 and res <= 0.002 and min(d1[0], d2[0]) >= -0.01
            depth = kcal(zero - ev.potential)
            print(tag, dz, ok, depth, z, res, fmt(d1), flush=True)
            rows.append(
                dict(
                    isomer=tag,
                    dz=dz,
                    reference=lit,
                    depth=depth,
                    error=depth - lit,
                    retained=ok,
                    signed=z,
                    bonds=str(ev.bonds),
                    residual=res,
                    spectrum=fmt(d1),
                    spectrum2=fmt(d2),
                    fragments_U=zero,
                    well_U=ev.potential,
                    CO=wire(refs[0]),
                    OH=wire(refs[1]),
                    Q32=wire(q),
                )
            )
    save(dest, "wells", rows)


def read(dest: Path, tag: str) -> list[Row]:
    with (dest / f"{PREFIX}_{tag}.tsv").open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def scores(dest: Path) -> None:
    paths_data = read(dest, "paths")
    paths_by_key = {row["key"]: row for row in paths_data}
    verdicts: list[Row] = []
    roots = read(dest, "roots")
    out: list[Row] = []
    if len(paths_data) != len(REF) or set(paths_by_key) != set(REF) or len(roots) != 48:
        raise ValueError("incomplete RM-51 primary search")
    extra = read(dest, "interior")
    recovered = read(dest, "recovery")
    for method in ("path", "saddle", "expanded", "recovered"):
        trials = roots + extra if method == "expanded" else roots
        if method == "recovered":
            trials = roots + extra + recovered
        errors: dict[str, Fraction] = {}
        for key, ref in REF.items():
            p = paths_by_key[key]
            vals = [
                int(row["U"])
                for row in trials
                if row["key"] == ("WO" if key == "WH" else key) and row["status"] == "connected"
            ]
            if method == "path":
                vals = [int(p["peak_U"])]
            result: Row = dict(method=method, key=key, target=float(ref), estimate="", error="", abs_error="")
            if vals:
                estimate = Fraction(min(vals) - int(p["zero_U"]), U) * K
                errors[key] = abs(estimate - ref)
                result.update(estimate=float(estimate), error=float(estimate - ref), abs_error=float(errors[key]))
            out.append(result)
        for label, keys in SETS.items():
            valid = [errors[k] for k in keys if k in errors]
            # Zero for missing errors gives a rigorous lower bound, never a pass.
            complete = len(valid) == len(keys)
            mae = sum(valid, Fraction()) / len(keys)
            peak = max(valid, default=Fraction())
            verdict = "FAIL"
            if mae <= 3 and peak <= 6:
                verdict = "PASS" if complete else "INCOMPLETE"
            verdicts.append(
                dict(
                    method=method,
                    panel=label,
                    n=len(valid),
                    total=len(keys),
                    metric="exact" if complete else "lower_bound",
                    mae=float(mae),
                    worst=float(peak),
                    verdict=verdict,
                )
            )
            op = "=" if complete else ">="
            print(
                method, label, len(valid), "/", len(keys), f"MAE{op}{float(mae):.8f} max{op}{float(peak):.8f}", verdict
            )
    # Only the primary verified saddles decide the physical gate.
    primary = [v["verdict"] for v in verdicts if v["method"] == "saddle" and v["panel"] in ("requested", "out_of_fit")]
    require(len(primary) == 2, "missing primary panel")
    overall = "FAIL" if "FAIL" in primary else "INCOMPLETE" if "INCOMPLETE" in primary else "PASS"
    save(dest, "scores", out)
    save(dest, "verdicts", verdicts)
    print("physical", overall)


INTERIOR = "e1d66b5b6fbccb7d4c8bfd386e5c66f113e4503ef35e7dfc1c9c1a0474ff5385"


def interior_guesses(ch: Channel, row: Row) -> Iterable[tuple[str, Array]]:
    """Independent gradient roots of the collinear cut to seed a free search."""
    from scipy import optimize

    base = np.array([ch.r, ch.s]) / Q
    peak = np.array([int(row["r_Q"]), int(row["s_Q"])]) / Q
    offsets = (0.05, 0.18, 0.31, 0.44, 0.57)
    seen: list[Array] = []

    def grad(rs: Array) -> Array:
        if not np.all(np.isfinite(rs)) or np.any(rs < 0.45) or np.any(rs > 2.6):
            return np.array([100.0, 100.0])
        p = ch.pos((round(Q * rs[0]), round(Q * rs[1])))
        g = ch.sys.fg(p)[1].reshape(-1, 3)
        force = g[len(ch.a) :, 0].sum()
        return np.array([force + g[1, 0], force])

    for i, u in enumerate(offsets):
        for j, v in enumerate(offsets):
            out = optimize.root(grad, base + [u, v], options={"eps": 1e-10, "maxfev": 70, "factor": 0.12})
            q = out.x
            if max(abs(out.fun)) > 0.001 or min(q - base) < -0.10 or max(q - base) > 0.80:
                continue
            if any(max(abs(q - w)) <= 0.005 for w in seen):
                continue
            h = np.array([grad(q + d) - grad(q - d) for d in np.eye(2) * 0.0002]) / 0.0004
            l, hi = np.linalg.eigvalsh((h + h.T) * 0.5)
            if l >= -0.01 or hi <= 0.01:
                continue
            seen.append(q.copy())
            print(ch.key, i, j, "cut", fmt(q), fmt(np.array([l, hi])), flush=True)
            if max(abs(q - peak)) > 0.01:
                yield f"cut{i}{j}", ch.pos((round(Q * q[0]), round(Q * q[1])))


def additional(dest: Path) -> None:
    require(
        sha256((RUNS / f"{PREFIX}_interior_REGISTRATION.md").read_bytes()).hexdigest() == INTERIOR,
        "interior registration SHA-256",
    )
    print(INTERIOR, flush=True)
    data = read(dest, "paths")
    results: list[Row] = []
    for row in data:
        key = row["key"]
        if key in ("CO", "WH"):
            continue
        ch = channel(key)
        for label, p in interior_guesses(ch, row):
            x = solve(ch.sys, p)
            result = analyze(ch.sys, key, label, x, int(row["zero_U"]), ch.left, ch.right)
            print(key, label, result["status"], result["index"], result["delta"], flush=True)
            results.append(result)
    save(dest, "interior", results)


def account(dest: Path) -> None:
    """Explain the six carbon/nitrogen donor entry peaks in integer energy units."""
    from simtheory.contracts.reactive_md import carbon as ct, valence as v

    results: list[Row] = []
    for row in read(dest, "paths"):
        key, sp = row["key"], row["species"]
        if key not in ("EO", "EH", "NO", "NH", "MO", "MH"):
            continue
        n = len(donor(key[0])[1])
        p: Vecs = tuple(map(tuple, json.loads(row["peak"])))
        z: Vecs = tuple(map(tuple, json.loads(row["start"])))

        def calc(a: Vecs, m: ModuleType, species: str = sp) -> int:
            return System(species).at(a, m).potential

        def difference(m: ModuleType, p: Vecs = p, z: Vecs = z, calc: Callable[..., int] = calc) -> int:
            return calc(p, m) - calc(z, m)

        cost = calc(p[:n], bond_order, sp[:n]) - calc(z[:n], bond_order, sp[:n])
        assoc = calc((p[1], *p[n:]), bond_order, "H" + sp[n:]) - calc(z[n:], bond_order, sp[n:])
        graph = mixed.neighbours(BOX, p)
        kinds = tuple(map("HONC".index, sp))
        amp = {
            (i, j): ct.radial(ct.KINDS[kinds[i]][kinds[j]], math.isqrt(b.dot(d, d)))[1] for (i, j), d in graph.items()
        }
        require(
            {e for e, x in amp.items() if x and (1 in e or e[0] < n <= e[1])} == {(0, 1), (1, n)}, f"{key} active bonds"
        )
        a, x, y = amp[0, 1], amp[1, n], amp.get((n, n + 1), 0)
        # Other heavy ligands can have fractional fullness even in a stable molecule.
        occupancy = sum(
            v.fullness(b.nearest(t * ct.F, v.alpha(ct.KINDS[kinds[0]][kinds[j]])))[0]
            for (i, j), t in amp.items()
            if i == 0 and j != 1 and t
        )
        gain = v.bonus(kinds[0], occupancy)[0]
        mul = ct._mul

        def share(x: int, t: int) -> int:
            return b.nearest(x * ct.F, math.isqrt(t))

        lost_a = (mul(a, gain) - mul(a, mul(gain, share(a, a * a + x * x)))) << 19
        lost_x = (mul(x, share(x, x * x + y * y)) - mul(x, share(x, x * x + y * y + a * a))) << 19
        parent = difference(bond_order)
        delta = difference(abstraction) - parent
        co = difference(co_entry) - parent - delta
        require(cost + assoc + lost_a + lost_x == parent, f"{key} law 28 decomposition")
        require(parent + delta + co == int(row["peak_U"]) - int(row["zero_U"]), f"{key} path energy accounting")
        result = dict(
            key=key,
            distortion=cost,
            HX_association=assoc,
            donor_loss=lost_a,
            acceptor_loss=lost_x,
            law28=parent,
            delta29=delta,
            delta31=co,
            net=parent + delta + co,
        )
        print(key, *(round(kcal(value), 6) for name, value in result.items() if name != "key"))
        results.append(result)
    save(dest, "terms", results)


RECOVERY = "2f05bb2c87293e18848836d1034f068c1c4a540678a6a4a56dcf2c32630e32bb"


def follow(sys: System, start: Array) -> Array:
    """Index-one search with an absolute floor on extremely soft modes."""
    x = start.ravel()
    for _ in range(40):
        gradient = sys.fg(x)[1]
        if max(abs(gradient)) < 0.0001:
            break
        v = basis(x)
        h = np.array([sys.fg(x + d)[1] - sys.fg(x - d)[1] for d in 0.0002 * v.T]) @ v / 0.0004
        vals, directions = np.linalg.eigh((h + h.T) * 0.5)
        w = v @ directions
        curvatures = np.maximum(abs(vals), 0.1)
        curvatures[0] *= -1
        dx = -w @ ((gradient @ w) / curvatures)
        x = x + dx / max(1.0, float(np.linalg.norm(dx) / 0.075))
    return real(lattice(x))


def recovery(dest: Path) -> None:
    require(
        sha256((RUNS / f"{PREFIX}_recovery_REGISTRATION.md").read_bytes()).hexdigest() == RECOVERY,
        "recovery registration SHA-256",
    )
    print(RECOVERY, flush=True)
    more = read(dest, "interior")
    primary = read(dest, "roots")
    require(len(primary) == 48, "expected 48 primary searches")
    done = {row["key"] for row in primary + more if row["status"] == "connected"}
    results: list[Row] = []
    for row in read(dest, "paths"):
        key = row["key"]
        if key in done or key in ("CO", "WH"):
            continue
        ch = channel(key)
        seeds = [(label, p) for label, p in guesses(ch, row) if label.startswith("inner")]
        seeds.append(("late", ch.pos((ch.r + round(Q * 0.53), ch.s + round(Q * 0.01)))))
        seeds.extend((z["start"], real(json.loads(z["Q32"]))) for z in more if z["key"] == key)
        for label, p in seeds:
            x = follow(ch.sys, p)
            item = analyze(ch.sys, key, label, x, int(row["zero_U"]), ch.left, ch.right)
            print(key, label, item["status"], item["index"], item["residual"], item["delta"], flush=True)
            results.append(item)
    save(dest, "recovery", results)


def verify() -> None:
    require(
        sha256((RUNS / f"{PREFIX}_REGISTRATION.md").read_bytes()).hexdigest() == REG, "primary registration SHA-256"
    )
    require(sha256(Path(co_entry.__file__).read_bytes()).hexdigest() == MODEL, "CO_ENTRY SHA-256")
    require(mixed.marks((2,), 7, 2000, (1,)) == (2,), "nitrogen mark")
    print(REG, MODEL, flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stage", choices=("paths", "roots", "wells", "interior", "recovery", "account", "scores", "all"))
    ap.add_argument("--dest", type=Path, default=RUNS.parent / "tmp_rm51")
    args = ap.parse_args()
    verify()
    if args.dest.resolve() == RUNS:
        ap.error("--dest must be outside the committed evidence directory")
    if args.stage != "scores" and not HAS_NUMPY:
        ap.error("install the chem-audit dependencies for numerical searches")
    print("destination", args.dest.resolve(), flush=True)
    args.dest.mkdir(parents=True, exist_ok=True)
    if args.stage in ("paths", "all"):
        paths(args.dest)
    if args.stage in ("wells", "all"):
        wells(args.dest)
    if args.stage in ("roots", "all"):
        saddles(args.dest, read(args.dest, "paths"))
    if args.stage in ("interior", "all"):
        additional(args.dest)
    if args.stage in ("recovery", "all"):
        recovery(args.dest)
    if args.stage in ("account", "all"):
        account(args.dest)
    if args.stage in ("scores", "all"):
        scores(args.dest)


if __name__ == "__main__":
    main()
