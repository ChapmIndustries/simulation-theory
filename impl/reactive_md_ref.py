"""Independent reading of CONTRACT_ReactiveMD_v0.1.md. Standard library only.

Coordinates use U units per angstrom. All state and force operations are
integer. Decimal is confined to constructing lookup tables. Atom indices
are persistent, including in the sign convention of the last division.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
from functools import cache
from hashlib import blake2b
from itertools import product
from math import isqrt
from struct import pack

U = 1 << 20
Q = 1 << 24
C = 22859298
MASS = (1032, 16383)
MASS_CODES = (0, 1)
RULE = 0x434D0001
# Pair index is the sum of the two element codes.
SPEC = (
    ("4.7446", "0.74144", "1.94504", "1.10", "1.70"),
    ("4.621", "0.96966", "2.29588", "1.30", "1.80"),
    ("5.213", "1.20752", "2.65434", "1.60", "2.00"),
)
OFF = tuple(int(Fraction(row[-1]) ** 2 * U) for row in SPEC)
Vec = tuple[int, int, int]


def checked(n: int, bits: int = 62) -> int:
    if abs(n) >= 1 << bits:
        raise OverflowError((bits, n))
    return n


def scaled(a, b):
    return checked(a * b) // Q


def even(p, m):
    whole, remainder = divmod(p, m)
    return whole + int(2 * remainder > m or (2 * remainder == m and whole % 2))


@dataclass(frozen=True, slots=True)
class Frame:
    L: int
    e: tuple[int, ...]
    X: tuple[Vec, ...]
    P: tuple[Vec, ...]
    tick: int = 0

    def __post_init__(self):
        if type(self.L) is not int or self.L <= 0 or self.L % 2:
            raise ValueError("positive even L required")
        if type(self.tick) is not int or not 0 <= self.tick < 2**64:
            raise ValueError("tick outside uint64")
        checked(self.L)
        if any(type(seq) is not tuple for seq in (self.e, self.X, self.P)):
            raise TypeError("use immutable tuples")
        for kind, x, p in zip(self.e, self.X, self.P, strict=True):
            if type(kind) is not int or kind not in MASS_CODES:
                raise ValueError("unknown element")
            if type(x) is not tuple or type(p) is not tuple or len(x) != 3 or len(p) != 3:
                raise ValueError("expected triples")
            for pos, mom in zip(x, p):
                if type(pos) is not int or not 0 <= pos < self.L or type(mom) is not int:
                    raise ValueError("invalid coordinate or momentum")
                checked(mom)

    def root(self):
        h = blake2b(digest_size=32, person=b"st-chem-root")
        h.update(pack("<4Q", RULE, self.L, self.tick, len(self.e)))
        h.update(bytes(self.e))
        for field in (self.X, self.P):
            for row in field:
                h.update(pack("<3q", *row))
        return h.digest()


@cache
def table(kind):
    """Rows are VR, VA, VR_s, VA_s, W, W_s, including the upper guard."""
    with localcontext(Context(prec=40, rounding=ROUND_HALF_EVEN)):
        depth, r0, a, start, stop = map(Decimal, SPEC[kind])
        span = stop - start
        low = Decimal("0.1")

        def pieces(r):
            t = max(Decimal(0), min(Decimal(1), (r - start) / span))
            w = 1 - t**3 * (10 - 15*t + 6*t*t)
            wr = -30 * (t * (1-t))**2 / span
            g = (-a * (r - r0)).exp()
            return depth * g * g, 2 * depth * g, w, wr

        rows = []
        for k in range(OFF[kind] // 1024 + 2):
            r = (Decimal(k) / 1024).sqrt()
            rep, att, w, wr = pieces(r)
            dr, da, dw, dwr = (rep, att, w, wr) if r >= low else pieces(low)
            scale = 2 * max(r, low)
            row = (rep * w, att * w, dr * (dwr - 2*a*dw) / scale,
                   da * (dwr - a*dw) / scale, w, wr / scale)
            rows.append(tuple(checked(round(v * Q)) for v in row))
        return tuple(rows)


def lookup(kind, sigma):
    k, rem = divmod(sigma, 1024)
    lo, hi = table(kind)[k:k+2]
    return tuple(checked(v + checked((u-v) * rem) // 1024) for v, u in zip(lo, hi))


def order(x):
    """Return b and its signed derivative. Input x is BEFORE the ramp."""
    delta = Q // 4
    if x <= 0:
        return Q, 0
    if x < delta:
        height, grad = x*x // (2*delta), x*Q // delta
    else:
        height, grad = x - delta//2, Q
    y = Q*Q // checked(Q + scaled(height, C))
    b = isqrt(y * Q)
    slope = scaled(grad, C)
    cube = scaled(scaled(b, b), b)
    return b, -(checked(cube * slope) // (2*Q))


@dataclass(frozen=True, slots=True)
class Pair:
    i: int
    j: int
    dx: Vec
    kind: int
    sigma: int
    vr: int
    va: int
    dr: int
    da: int
    w: int
    dw: int

    @property
    def units(self):
        return 2 if self.kind == 2 else 1


def pairs(f):
    """Build 2 A or larger search bins. Periodic aliases are visited once.

    A direct edge crosses at most one such bin. Three successive edge
    passes read at most 6 A from an impulse's owner in the old snapshot.
    """
    n = max(1, f.L // (2 * U))
    bins = defaultdict(list)
    half = f.L // 2
    for j, x in enumerate(f.X):
        here = tuple(v * n // f.L for v in x)
        axes = [sorted({(v+d) % n for d in (-1, 0, 1)}) for v in here]
        for cell in product(*axes):
            for i in bins.get(cell, ()):
                dx = tuple((a-b+half) % f.L - half for a, b in zip(f.X[i], x))
                if any(abs(t) >= 2*U for t in dx):
                    continue
                sigma = sum(t*t for t in dx) // U
                kind = f.e[i] + f.e[j]
                if sigma < OFF[kind]:
                    yield Pair(i, j, dx, kind, sigma, *lookup(kind, sigma))
        bins[here].append(j)


def census(f, select=None):
    """HH, OH, OO edge counts. Default is the interaction graph only.

    v0.1 supplies no binary chemical bond definition. A reader can supply
    an explicit predicate on (Frame, Pair) for a different observation.
    """
    counts = Counter(p.kind for p in pairs(f) if select is None or select(f, p))
    return tuple(counts[i] for i in range(3))


@dataclass(frozen=True, slots=True)
class Kick:
    impulse: tuple[Vec, ...]
    potential: int
    edges: tuple[Pair, ...]
    # One entry per edge. The correction includes the outer floor.
    correction: tuple[int, ...]


def evaluate(f):
    edges = tuple(pairs(f))
    z = [0] * len(f.e)
    for p in edges:
        for i in (p.i, p.j):
            z[i] = checked(z[i] + p.units * p.w)

    sums = [0] * len(f.e)
    terms = []
    energy = 0
    for p in edges:
        u = p.units * p.w
        # For element code e, valence - 1 is exactly e.
        bi, hi = order(z[p.i] - u - f.e[p.i]*Q)
        bj, hj = order(z[p.j] - u - f.e[p.j]*Q)
        weight = scaled(bi, bj)
        li = scaled(scaled(p.va, bj), hi)
        lj = scaled(scaled(p.va, bi), hj)
        sums[p.i] = checked(sums[p.i] + li)
        sums[p.j] = checked(sums[p.j] + lj)
        energy = checked(energy + checked(p.vr - scaled(weight, p.va)))
        terms.append((weight, li, lj))

    impulses = [[0, 0, 0] for _ in f.e]
    corrections = []
    for p, (weight, li, lj) in zip(edges, terms, strict=True):
        other = checked((sums[p.i] - li) + (sums[p.j] - lj))
        corr = scaled(p.units * p.dw, other)
        corrections.append(corr)
        D = checked(p.dr - scaled(weight, p.da) - corr, 40)
        for axis, distance in enumerate(p.dx):
            J = checked(distance * D) // (1 << 27)
            impulses[p.i][axis] = checked(impulses[p.i][axis] - J)
            impulses[p.j][axis] = checked(impulses[p.j][axis] + J)
    return Kick(tuple(map(tuple, impulses)), energy, edges, tuple(corrections))


def _drift(f, sign):
    return tuple(tuple(checked(x + sign * even(p, MASS[k])) % f.L
                       for x, p in zip(pos, mom))
                 for k, pos, mom in zip(f.e, f.X, f.P))


def _kick(f, sign, force):
    return tuple(tuple(checked(p + sign * j) for p, j in zip(mom, impulse))
                 for mom, impulse in zip(f.P, force.impulse, strict=True))


def step(f):
    kicked = replace(f, P=_kick(f, 1, evaluate(f)))
    return replace(kicked, X=_drift(kicked, 1), tick=f.tick + 1)


def unstep(f):
    if f.tick == 0:
        raise ValueError("no predecessor before genesis")
    prior = replace(f, X=_drift(f, -1), tick=f.tick - 1)
    return replace(prior, P=_kick(prior, -1, evaluate(prior)))


def energy_ev(f):
    """Position-time energy using the two half-step momenta, in exact eV."""
    force = evaluate(f)
    after = _kick(f, 1, force)
    total = Fraction(force.potential, Q)
    for k, old, new in zip(f.e, f.P, after):
        dot = checked(sum(checked(a*b) for a, b in zip(old, new)))
        total += Fraction(dot, 2 * MASS[k] * 2**36)
    return total


def apply_block(f, ticks, band_ev):
    """Audit every position time against the input energy, inclusive band."""
    if type(ticks) is not int or ticks < 0 or type(band_ev) not in (int, Fraction) or band_ev < 0:
        raise ValueError("nonnegative tick count and exact band required")
    start = energy_ev(f)
    for _ in range(ticks):
        f = step(f)
        if abs(energy_ev(f) - start) > band_ev:
            raise ValueError("energy band exceeded")
    return f
