"""RM-H2O initial conditions, census and off-ledger RM-2 shell estimator."""

from __future__ import annotations

from collections import Counter
from decimal import Decimal
from fractions import Fraction
from itertools import product
from math import isqrt, log, log1p, sqrt
from random import Random
from statistics import mean, stdev
from time import process_time

from simtheory.chem_shell import OFFSETS
from simtheory.contracts import reactive_bend as m
from simtheory.contracts.reactive_bend import MASS, PARAM, Q, S, U, Edge, State, Vector

N = 384
BOX = 24 * Q
SEED = 281228
LABELS = ("H", "O", "H2", "O2", "OH", "H2O", "other_H", "other_O")
WIDTH = (10, 7, 6, 5, 7, 4, 6, 6)
Row = tuple[int, int, int, int]
Counts = tuple[int, ...]


def census(sp: tuple[int, ...], bonds: tuple[Edge, ...]) -> tuple[Counts, list[tuple[int, ...]], Counter[str]]:
    """Return counts, water IDs (O first), and a residual formula/edge-count histogram."""
    linked: dict[int, list[int]] = {}
    for i, j in bonds:
        linked.setdefault(i, []).append(j)
        linked.setdefault(j, []).append(i)
    counts = [0] * 8
    waters: list[tuple[int, ...]] = []
    other: Counter[str] = Counter()
    seen: set[int] = set()
    for i, el in enumerate(sp):
        if i not in linked:
            counts[el] += 1
        elif i not in seen:
            ids = [i]
            seen.add(i)
            degree = 0
            for j in ids:
                degree += len(linked[j])
                for k in linked[j]:
                    if k not in seen:
                        ids.append(k)
                        seen.add(k)
            o = sum(sp[j] for j in ids)
            h = len(ids) - o
            if len(ids) == 2:
                counts[(2, 4, 3)[o]] += 1
            elif h == 2 and o == 1 and degree == 4 and all(
                len(linked[j]) == 2 for j in ids if sp[j] == m.O
            ):
                waters.append(tuple(sorted(ids, key=lambda j: (-sp[j], j))))
                counts[5] += 1
            else:
                counts[6] += h
                counts[7] += o
                other[f"H{h}O{o}/{degree//2}"] += 1
    return tuple(counts), waters, other


def balanced(c: Counts, h: int, o: int) -> bool:
    return c[0]+2*c[2]+c[4]+2*c[5]+c[6] == h and c[1]+2*c[3]+c[4]+c[5]+c[7] == o


def winner(c: tuple[float, ...]) -> str:
    lead = max(c[k] for k in (0, 4, 5))
    leaders = [LABELS[k] for k in (0, 4, 5) if c[k] == lead]
    return leaders[0] if len(leaders) == 1 else "tie"


def genesis() -> State:
    """Integer CLT draws and one common heat multiplier, with no trajectory steps."""
    rng = Random(SEED)
    sites = list(product(range(2, 24, 4), repeat=3))
    rng.shuffle(sites)
    types = [m.H]*128 + [m.O]*64
    rng.shuffle(types)
    sp = tuple(e for e in types for _ in range(2))
    coords: list[Vector] = []
    for site, el in zip(sites, types):
        length = round(Fraction(Decimal(PARAM[2*el][1]))*Q)
        axis = rng.randrange(3)
        for end in (0, 1):
            row = [v*Q for v in site]
            row[axis] += end*length - length//2
            coords.append((row[0], row[1], row[2]))
    raw = [[(sum(rng.randrange(65536) for _ in range(12)) - 393210)
            * isqrt(MASS[e] << 32) for _ in range(3)] for e in sp]
    total = sum(MASS[e] for e in sp)
    com = list(map(sum, zip(*raw)))
    centred = [[p*total - MASS[e]*z for p, z in zip(row, com)] for row, e in zip(raw, sp)]
    x = tuple(coords)
    # Initial molecules are isolated. Each atom feels just one bond.
    f = m.evaluate(sp, m.neighbours(BOX, x))
    lo, hi = 0, 1 << 72
    while hi-lo > 1:
        scale = (lo+hi)//2
        rows = [[m.nearest(p*scale, 1 << 90) for p in row] for row in centred]
        for a, err in enumerate(map(sum, zip(*rows))):
            for i in range(abs(err)):
                rows[i][a] -= 1 if err > 0 else -1
        state = State(BOX, sp, x, tuple((r[0], r[1], r[2]) for r in rows))
        energy = state.energy(f)
        if abs(energy-120) <= Fraction(1, 10**8):
            return state
        if energy > 120:
            hi = scale
        else:
            lo = scale
    raise ArithmeticError("heat scale did not bracket the target")


def edge(i: int, j: int) -> Edge:
    return (i, j) if i < j else (j, i)


class Shell:
    """RM-2 proposal, generalized to mixed species with exact local PE differences."""

    def __init__(self, start: State, energy: Fraction, paired: bool):
        self.sp = start.species
        self.x = list(start.x) if paired else [
            (a*Q, b*Q, c*Q) for a, b, c in list(product(range(1, 24, 3), repeat=3))[:N]
        ]
        self.energy = energy * U
        self.w = 2*Q
        self.nc = BOX//(self.w+1)
        self.factor = BOX**3 / ((N-1)*(2*self.w+1)**3)
        self.cells: dict[Vector, set[int]] = {}
        self.adj: list[set[int]] = [set() for _ in self.x]
        for i, pos in enumerate(self.x):
            self.cells.setdefault(self.cell(pos), set()).add(i)
        self.edges = m.neighbours(BOX, self.x)
        self.rows: dict[Edge, Row] = {}
        for (i, j), d in self.edges.items():
            self.adj[i].add(j)
            self.adj[j].add(i)
            self.rows[i, j] = m.radial(self.sp[i]+self.sp[j], m.dot(d, d))
        self.pe = m.terms(self.sp, self.edges, self.rows)[0]

    def cell(self, point: Vector) -> Vector:
        x, y, z = point
        return x*self.nc//BOX, y*self.nc//BOX, z*self.nc//BOX

    def query(self, i: int, point: Vector) -> tuple[int, dict[Edge, Vector]]:
        """Count the whole proposal cube, including points outside the radial cutoffs."""
        a, b, c = self.cell(point)
        n = self.nc
        x, y, z = point
        hits = 0
        new: dict[Edge, Vector] = {}
        for u, v, w in OFFSETS:
            for j in self.cells.get(((a+u)%n, (b+v)%n, (c+w)%n), ()):
                if j == i:
                    continue
                xx, yy, zz = self.x[j]
                dx = (x-xx+BOX//2)%BOX - BOX//2
                dy = (y-yy+BOX//2)%BOX - BOX//2
                dz = (z-zz+BOX//2)%BOX - BOX//2
                if max(abs(dx), abs(dy), abs(dz)) <= self.w:
                    hits += 1
                    if dx*dx+dy*dy+dz*dz <= self.w**2:
                        new[edge(i, j)] = (dx, dy, dz) if i < j else (-dx, -dy, -dz)
        return hits, new

    def change(self, i: int, new: dict[Edge, Vector]) -> tuple[int, dict[Edge, Row]]:
        # Changing i can screen an HH pair between two of its neighbours.
        # All changed weights have both endpoints in core. An affected pair
        # touches core, and both endpoint stars include every screening O.
        core = {i} | self.adj[i] | {a+b-i for a, b in new}
        stars = core | {j for k in core for j in self.adj[k]}
        # A screening triangle can close between two outermost vertices.
        halo = stars | {j for k in stars for j in self.adj[k]}
        keys = {(k, j) for k in halo for j in self.adj[k] if j > k and j in halo}
        ds = {e: self.edges[e] for e in keys}
        rows = {e: self.rows[e] for e in keys}
        before = m.terms(self.sp, ds, rows)[0]
        for j in self.adj[i]:
            del ds[edge(i, j)], rows[edge(i, j)]
        add = {e: m.radial(self.sp[e[0]]+self.sp[e[1]], m.dot(d, d)) for e, d in new.items()}
        ds.update(new)
        rows.update(add)
        return m.terms(self.sp, ds, rows)[0] - before, add

    def attempt(self, rng: Random) -> bool:
        i = rng.randrange(N)
        if rng.randrange(2):
            j = rng.randrange(N-1)
            centre = self.x[j+(j >= i)]
            q = [(x+rng.randint(-self.w, self.w)) % BOX for x in centre]
            point = (q[0], q[1], q[2])
        else:
            point = (rng.randrange(BOX), rng.randrange(BOX), rng.randrange(BOX))
        old_hits, _ = self.query(i, self.x[i])
        hits, new = self.query(i, point)
        delta, add = self.change(i, new)
        kinetic = self.energy - self.pe
        if kinetic <= delta:
            return False
        ratio = ((1.5*(N-1)-1)*log((kinetic-delta)/kinetic)
                 + log1p(self.factor*old_hits) - log1p(self.factor*hits))
        if ratio < 0 and log(1-rng.random()) >= ratio:
            return False
        self.cells[self.cell(self.x[i])].remove(i)
        self.cells.setdefault(self.cell(point), set()).add(i)
        self.x[i] = point
        for j in self.adj[i]:
            self.adj[j].remove(i)
            del self.edges[edge(i, j)], self.rows[edge(i, j)]
        self.adj[i] = {a+b-i for a, b in new}
        for j in self.adj[i]:
            self.adj[j].add(i)
        self.edges.update(new)
        self.rows.update(add)
        self.pe += delta
        return True

    def sample(self) -> Counts:
        ds = m.neighbours(BOX, self.x)
        rows = {e: m.radial(self.sp[e[0]]+self.sp[e[1]], m.dot(d, d)) for e, d in ds.items()}
        pe, orders = m.terms(self.sp, ds, rows)
        if self.pe != pe or self.pe != m.terms(self.sp, self.edges, self.rows)[0]:
            raise ArithmeticError("shell potential mismatch")
        bonds = tuple((i, j) for (i, j), b in orders.items()
                      if b > S//2 and 10000*m.dot(ds[i, j], ds[i, j]) < (PARAM[self.sp[i]+self.sp[j]][3]*Q)**2)
        counts = census(self.sp, bonds)[0]
        if not balanced(counts, 256, 128):
            raise ArithmeticError("shell census mismatch")
        return counts


def averages(rows):
    return [mean(col) for col in zip(*rows)]


def chain(seed: int):
    cpu = process_time()
    s = genesis()
    e0 = s.energy(m.evaluate(s.species, m.neighbours(BOX, s.x)))
    gas = Shell(s, e0, bool(seed % 2))
    rng = Random(seed)
    samples: list[Counts] = []
    accepted = 0
    for t in range(1, 230401):
        accepted += gas.attempt(rng)
        if t > 76800 and t % 384 == 0:
            samples.append(gas.sample())
    return (dict(seed=seed, accepted=accepted, samples=len(samples), counts=averages(samples),
                 first=averages(samples[:200]), last=averages(samples[200:])), process_time()-cpu)


def forecast(rows):
    if [r["seed"] for r in rows] != list(range(78100, 78106)) or any(r["samples"] != 400 for r in rows):
        raise ValueError("incomplete grid")
    s = genesis()
    e0 = s.energy(m.evaluate(s.species, m.neighbours(BOX, s.x)))
    values = [r["counts"] for r in rows]
    mu = averages(values)
    split = [x-y for x, y in zip(averages(values[1::2]), averages(values[::2]))]
    shift = [x-y for x, y in zip(averages([r["last"] for r in rows]), averages([r["first"] for r in rows]))]
    return dict(genesis=s.root().hex(), E0=str(e0), labels=LABELS, chains=rows, prediction=mu,
                winner=winner(tuple(mu)), se=[stdev(col)/sqrt(6) for col in zip(*values)],
                paired_minus_separated=split, last_minus_first=shift,
                bands=[[max(0, x-w), x+w] for x, w in zip(mu, WIDTH)],
                P=all(2*abs(d) <= w for d, w in zip(split, WIDTH)))
