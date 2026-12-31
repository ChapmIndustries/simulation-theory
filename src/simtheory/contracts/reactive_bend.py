"""ReactiveMD v0.2. An integer potential and its graph-coordinate differences."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
from functools import cache
from hashlib import blake2b
from itertools import combinations, product
from math import isqrt

RULESET = 0x434D0002
Q = 1 << 32
U = 1 << 59
S = 1 << 96
MASS = (1032, 16383)
H, O = 0, 1
STRENGTH = 22859298
# (D, r_e, omega_e, on, off), last two in hundredths of an angstrom
PARAM = (("4.7446", "0.74144", "4401.21", 110, 170),
         ("4.621", "0.96966", "3737.76", 130, 180),
         ("5.213", "1.20752", "1580.19", 160, 200))
R2 = (96966 * Q) ** 2 // 100000**2
Vector = tuple[int, int, int]
Edge = tuple[int, int]
ZERO = (0, 0, 0)


def nearest(x: int, m: int) -> int:
    q, r = divmod(x, m)
    return q + int(2 * r > m or (2 * r == m and q % 2 == 1))


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]


@cache
def table(kind: int):
    """Unswitched Morse values and derivatives per 1/200 Å. No ambient context."""
    with localcontext(Context(prec=70, rounding=ROUND_HALF_EVEN)):
        de, re, nu, _, off = PARAM[kind]
        dd, rr = Decimal(de), Decimal(re)
        h, o = Decimal("1.00794"), Decimal("15.9994")
        mu = (h / 2, h * o / (h + o), o / 2)[kind]
        pi = Decimal("3.14159265358979323846264338327950288")
        a = (2*pi*Decimal("2.99792458e10")*Decimal(nu)*Decimal("1e-10")
             * (mu*Decimal("1.66053906660e-27")/(2*dd*Decimal("1.602176634e-19"))).sqrt())
        knots = []
        for k in range(2 * off + 1):
            g = (-a * (Decimal(k) / 200 - rr)).exp()
            v, w = dd*g*g, 2*dd*g
            knots.append(tuple(int((z*S).to_integral_value()) for z in
                               (v, -a*v/100, w, -a*w/200)))
        return tuple(knots)


def hermite(y, dy, z, dz, t):
    a = 2*(y-z) + dy + dz
    b = 3*(z-y) - 2*dy - dz
    return y + (((dy + (((b + ((a*t) >> 96))*t) >> 96))*t) >> 96)


def taper(r100, lo, hi):
    """One to zero, r100 = floor(100 r S) or a scaled radius times 100."""
    if r100 <= lo*S:
        return S
    if r100 >= hi*S:
        return 0
    t = (r100-lo*S) // (hi-lo)
    return S - ((t**3 * (10*S*S - 15*t*S + 6*t*t)) >> 384)


def radial(kind, s):
    """s = integer squared separation. Return VR, VA, W, HH screening onset."""
    r100 = 100 * isqrt(s << 128)
    lo, hi = PARAM[kind][3:]
    w = taper(r100, lo, hi)
    if not w:
        return (0, 0, 0, 0)
    k, t = divmod(2*r100, S)
    knots = table(kind)
    v, dv, a, da = knots[k]
    z, dz, b, db = knots[k+1]
    vr = (hermite(v, dv, z, dz, t) * w) >> 96
    va = (hermite(a, da, b, db, t) * w) >> 96
    return (vr, va, w, S-taper(r100, 100, 135) if kind == 0 else 0)


def order(x, strength=STRENGTH):
    if x <= 0:
        return S
    ramp = (2*x*x >> 96) if x < S//4 else x-S//8
    return isqrt((S**3) // (S + ((strength*ramp) >> 24)))


def pair_energy(v, a, b):
    return nearest(v - ((a*b) >> 96), S//U)


def angle(a, b, wa, wb):
    """Integer energy for one O centre. R2 is in lattice units squared."""
    c = 4 * R2 * dot(a, b) * S // ((dot(a, a)+R2)*(dot(b, b)+R2))
    e = c + (25038*S // 100000)
    return nearest(437 * wa * wb * e**2 * U, 200 * S**4)


def terms(species, edges, values, owners=None):
    """Energy and effective pair orders. The input graph may include zero edges."""
    oxygen = {}
    for (i, j), (_, _, w, _) in values.items():
        if w and species[i] != species[j]:
            o, h = (i, j) if species[i] == O else (j, i)
            d = edges[i, j]
            arm = tuple(-x for x in d) if i == o else d
            oxygen.setdefault(o, {})[h] = (arm, w)

    energy = 0
    shared = {}
    for o, arms in sorted(oxygen.items()):
        for i, j in combinations(sorted(arms), 2):
            a, wa = arms[i]
            b, wb = arms[j]
            if owners is None or o in owners:
                energy += angle(a, b, wa, wb)
            if (i, j) in values:
                shared[i, j] = shared.get((i, j), S) * (S - (wa*wb >> 96)) >> 96

    z, data = {}, {}
    for (i, j), (v, a, w, onset) in values.items():
        if not w:
            continue
        if (i, j) in shared:
            f = S - ((onset*(S-shared[i, j])) >> 96)
            v, a, w = v*f >> 96, a*f >> 96, w*f >> 96
        if species[i] == species[j] == O:
            w *= 2
        z[i] = z.get(i, 0) + w
        z[j] = z.get(j, 0) + w
        data[i, j] = v, a, w

    orders = {}
    for (i, j), (v, a, w) in data.items():
        bi = order(z[i] - w - species[i]*S)
        bj = order(z[j] - w - species[j]*S)
        b = bi*bj >> 96
        orders[i, j] = b
        if owners is None or i in owners:
            energy += pair_energy(v, a, b)
    return energy, orders


def potential(species, edges):
    """Reference U with independent integer edge arguments, in units 1/U eV."""
    values = {e: radial(species[e[0]] + species[e[1]], dot(d, d))
              for e, d in edges.items()}
    return terms(species, edges, values)[0]


def neighbours(box, positions, cutoff=2*Q+1):
    """Cell-local pair discovery. The default retains the one-unit stencil halo."""
    count = box // cutoff
    cells: dict[tuple[int, ...], list[int]] = {}
    half = box // 2
    edges: dict[Edge, tuple[int, ...]] = {}
    for j, p in enumerate(positions):
        key = tuple(x*count // box for x in p)
        keys = [sorted({(x+i) % count for i in (-1, 0, 1)}) for x in key]
        for cell in product(*keys):
            for i in cells.get(cell, ()):
                d = tuple((x-y+half) % box - half for x, y in zip(positions[i], p))
                if dot(d, d) <= cutoff**2:
                    edges[i, j] = d
        cells.setdefault(key, []).append(j)
    return dict(sorted(edges.items()))


@dataclass(frozen=True)
class Evaluation:
    potential: int
    kick: tuple[Vector, ...]
    bonds: tuple[Edge, ...]


def evaluate(species, edges, owners=None):
    """Vary one edge at a time. Only that radial row needs refreshing."""
    edges = dict(edges)
    values = {e: radial(species[e[0]] + species[e[1]], dot(d, d))
              for e, d in edges.items()}
    base, orders = terms(species, edges, values)
    kick = [[0]*3 for _ in species]
    bonds = []
    for edge, d in list(edges.items()):
        i, j = edge
        if owners is not None and i not in owners and j not in owners:
            continue
        kind = species[i] + species[j]
        on, off = PARAM[kind][3:]
        s = dot(d, d)
        if 10000*s < (on*Q)**2 and orders.get(edge, 0) > S//2:
            bonds.append(edge)
        if 10000*s > (off*Q+100)**2:
            continue
        original = values[edge]
        for axis in range(3):
            if not d[axis] and kind != 1:
                continue  # only OH edges have oriented angular dependence
            pair = []
            for sign in (-1, 1):
                x = list(d)
                x[axis] += sign
                edges[edge] = tuple(x)
                values[edge] = radial(kind, dot(x, x))
                pair.append(terms(species, edges, values)[0])
            jolt = pair[0] - pair[1]
            kick[i][axis] += jolt
            kick[j][axis] -= jolt
        edges[edge], values[edge] = d, original
    return Evaluation(base, tuple((k[0], k[1], k[2]) for k in kick), tuple(sorted(bonds)))


def local_evaluation(box, species, x):
    """Simultaneous map of wallet cells. Only diagnostics reduce globally."""
    n = box // (7*Q)
    if n <= 3:  # the 27 periodic cells cover the box
        return evaluate(species, neighbours(box, x))
    cells = {}
    for i, p in enumerate(x):
        cells.setdefault(tuple(a*n//box for a in p), []).append(i)
    kicks = [ZERO]*len(x)
    bonds = []
    total = 0
    for key, home in cells.items():
        ids = sorted(i for near in product(*[[(a+k) % n for k in (-1, 0, 1)] for a in key])
                     for i in cells.get(near, ()))
        own = set(home)
        owners = {i for i, j in enumerate(ids) if j in own}
        local = tuple(species[i] for i in ids)
        edges = neighbours(box, tuple(x[i] for i in ids))
        f = evaluate(local, edges, owners)
        for i in owners:
            kicks[ids[i]] = f.kick[i]
        bonds.extend((ids[i], ids[j]) for i, j in f.bonds if i in owners)
        vals = {e: radial(local[e[0]]+local[e[1]], dot(d, d)) for e, d in edges.items()}
        total += terms(local, edges, vals, owners)[0]
    return Evaluation(total, tuple(kicks), tuple(sorted(bonds)))


def move(x, p, species, box, sign):
    result = []
    for r, v, el in zip(x, p, species):
        dr = tuple(nearest(a, MASS[el]) for a in v)
        if dot(dr, dr) > Q**2:
            raise ValueError("drift exceeds one angstrom")
        result.append(tuple((a + sign*b) % box for a, b in zip(r, dr)))
    return tuple(result)


def plus(x, y, sign=1):
    return tuple(tuple(a + sign*b for a, b in zip(u, v)) for u, v in zip(x, y))


@dataclass(frozen=True)
class State:
    box: int
    species: tuple[int, ...]
    x: tuple[Vector, ...]
    p: tuple[Vector, ...]
    tick: int = 0

    def __post_init__(self):
        if type(self.box) is not int or not 7*Q <= self.box < 2**63 or self.box % 2:
            raise ValueError("invalid box")
        if type(self.tick) is not int or not 0 <= self.tick < 2**64:
            raise ValueError("invalid tick")
        if any(type(t) is not tuple for t in (self.species, self.x, self.p)):
            raise TypeError("immutable tuples required")
        if not len(self.x) == len(self.p) == len(self.species):
            raise ValueError("shape mismatch")
        if any(type(e) is not int or e not in (H, O) for e in self.species):
            raise ValueError("invalid element")
        for vectors, lo, hi in ((self.x, 0, self.box), (self.p, -2**63, 2**63)):
            for v in vectors:
                if type(v) is not tuple or len(v) != 3 or any(
                        type(a) is not int or not lo <= a < hi for a in v):
                    raise ValueError("invalid vector")

    def root(self):
        h = blake2b(digest_size=32, person=b"st-chem-bend")
        for n in (RULESET, self.box, self.tick, len(self.species)):
            h.update(n.to_bytes(8, "little"))
        h.update(bytes(self.species))
        for vs in (self.x, self.p):
            for v in vs:
                for a in v:
                    h.update(a.to_bytes(8, "little", signed=True))
        return h.digest()

    def momentum(self):
        return tuple(sum(v[k] for v in self.p) for k in range(3))

    def forces(self):
        return local_evaluation(self.box, self.species, self.x)

    def energy(self, f):
        after = plus(self.p, f.kick)
        kinetic = sum(Fraction(dot(a, b), 4*MASS[e])
                      for a, b, e in zip(self.p, after, self.species))
        return (f.potential + kinetic) / U

    def step(self):
        return self._advance(self.forces())

    def _advance(self, f):
        p = plus(self.p, f.kick)
        return State(self.box, self.species, move(self.x, p, self.species, self.box, 1),
                     p, self.tick+1)

    def unstep(self):
        x = move(self.x, self.p, self.species, self.box, -1)
        f = local_evaluation(self.box, self.species, x)
        return State(self.box, self.species, x, plus(self.p, f.kick, -1), self.tick-1)


def error_bound(species, p, f, g):
    """Rigorous one-step bound, p is the shared half-step momentum."""
    residual = 4*(g.potential-f.potential)
    norm = 0
    for e, v, a, b in zip(species, p, f.kick, g.kick):
        for x, j, k in zip(v, a, b):
            residual += nearest(x, MASS[e])*(j+k)
            norm += abs(j+k)
    return Fraction(2*abs(residual)+norm, 8*U)


def apply_block(state, ticks, reference, band):
    """All-or-nothing audit at both endpoints and all interior times."""
    if type(ticks) is not int or ticks < 0 or type(reference) not in (int, Fraction) or (
            type(band) not in (int, Fraction) or band < 0):
        raise ValueError("invalid audit")
    s = state
    for t in range(ticks+1):
        f = s.forces()
        if s.species != state.species or s.momentum() != state.momentum():
            raise ValueError("identity failure")
        if abs(s.energy(f)-reference) > band:
            raise ValueError("energy band")
        if t != ticks:
            s = s._advance(f)
    return s
