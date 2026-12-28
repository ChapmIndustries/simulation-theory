"""Independent integer XB-9 box ledger. No project imports.

Sites are indexed by y*n+x. Each site has four spinors in E,N,W,S
order. An edge pair lives at its tail. All exposed states are immutable.
The physical update is local. Only the audits and commitments reduce
over the box.
"""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import blake2b
from math import isqrt
from struct import Struct, pack

RULE = 0x52500008
SET = Struct("<IIIBB")
LIMIT = 16 << 20
HEADER = Struct("<32sQI32s72s")
ZERO = bytes(72)


class Invalid(ValueError):
    """Bad wire data, claim or chain linkage."""


def require(ok, reason):
    if not ok:
        raise Invalid(reason)


def check(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


@dataclass(frozen=True)
class Box:
    q: int
    n: int
    gauge: int
    feedback: int

    def __post_init__(self):
        require(all(type(x) is int for x in (self.q, self.n, self.gauge, self.feedback))
                and self.q in (16, 32) and 0 < self.n <= 256 and not self.n % self.q
                and self.gauge in (0, 1) and self.feedback in (0, 1), "settings")

    def wire(self):
        return SET.pack(RULE, self.q, self.n, self.gauge, self.feedback)


def z(x):
    if type(x) is not int:
        raise Invalid("integer required")
    if not x:
        return b"\0" * 5
    size = (x.bit_length() + 7) // 8
    return pack("<BI", x < 0, size) + abs(x).to_bytes(size, "little")


def token(box, pairs):
    """Pairs are the ungauged Re,Im integers in port-major order."""
    require(len(pairs) == 4 * box.n**2, "slot count")
    data = bytearray(box.wire())
    nonzero = False
    for u, v in pairs:
        for val in (u, v):
            require(type(val) is int and val.bit_length() <= 32768, "launch integer")
            data.extend(z(val))
            require(len(data) <= LIMIT, "genesis size")
            nonzero |= val != 0
    require(nonzero, "empty launch")
    return bytes(data)


def decode(data):
    require(type(data) is bytes and SET.size <= len(data) <= LIMIT, "genesis size")
    rule, *params = SET.unpack_from(data)
    require(rule == RULE, "rule")
    box = Box(*params)
    pos = SET.size

    def read():
        nonlocal pos
        require(pos + 5 <= len(data), "short Z")
        sign = data[pos]
        size = int.from_bytes(data[pos+1:pos+5], "little")
        pos += 5
        end = pos + size
        require(sign <= 1 and size <= 4096 and end <= len(data), "bad Z")
        require(data[end-1] != 0 if size else not sign, "noncanonical Z")
        mag = int.from_bytes(data[pos:end], "little")
        pos = end
        return -mag if sign else mag

    pairs = tuple((read(), read()) for _ in range(4 * box.n**2))
    require(pos == len(data), "trailing data")
    require(any(u or v for u, v in pairs), "empty launch")
    return box, pairs


def plus(x, y):
    return tuple(a+b for a, b in zip(x, y))


def minus(x, y):
    return tuple(a-b for a, b in zip(x, y))


def times(c, x):
    return tuple(c*a for a in x)


def phase(p, exponent):
    """Multiply by zeta**exponent using zeta**len(p) = -1."""
    turns, j = divmod(exponent, len(p))
    if j:
        p = times(-1, p[-j:]) + p[:-j]
    return times(-1, p) if turns % 2 else p


def correlate(out, x, y):
    """Accumulate conj(x)*y in the power basis."""
    m = len(x)
    for r, a in enumerate(x):
        if a:
            for s, b in enumerate(y):
                if b:
                    if s < r:
                        out[m+s-r] -= a*b
                    else:
                        out[s-r] += a*b


def projections(c):
    """Return -2 Im and 2 Re of the raw (unhalved coin) inner product."""
    h = len(c) // 2
    k = (-2*c[h],) + tuple(-c[h-i]-c[h+i] for i in range(1, h))
    re = (2*c[0],) + tuple(c[i]-c[-i] for i in range(1, h))
    return k, re


def charge(p):
    h = len(p) // 2
    if not any(p):
        return (0,)*h
    c = [0]*len(p)
    correlate(c, p, p)
    return times(4, c[:h])


def product(out, x, y, scale=1):
    """Accumulate scale*x*y in the real basis 1, C1, ..., C(h-1)."""
    h = len(out)
    for i, a in enumerate(x):
        if not a:
            continue
        for j, b in enumerate(y):
            if not b:
                continue
            v = scale*a*b
            if not i or not j:
                out[i+j] += v
                continue
            out[abs(i-j)] += 2*v if i == j else v
            if i+j < h:
                out[i+j] += v
            elif i+j > h:
                out[2*h-i-j] -= v


def nearest(a, d):
    n, r = divmod(a, d)
    return n + int(2*r > d or (2*r == d and n % 2))


@lru_cache(maxsize=64)
def bounds(h, scale):
    """Outward brackets for scale*C_j. Positive half-angle branches."""
    def bracket(j):
        if j == h:
            return 0, 0
        if j > h:
            lo, hi = bracket(2*h-j)
            return -hi, -lo
        lo, hi = bracket(2*j)
        a, b = scale*(2*scale+lo), scale*(2*scale+hi)
        return isqrt(a), isqrt(b-1)+1

    return tuple(bracket(j) for j in range(1, h))


def rounded(x, d):
    if not any(x[1:]):
        return nearest(x[0], d)
    # Independence of the real basis excludes rational ties in this branch.
    bits = 32
    while True:
        scale = 1 << bits
        low = high = x[0]*scale
        for v, (a, b) in zip(x[1:], bounds(len(x), scale)):
            low += v*(a if v >= 0 else b)
            high += v*(b if v >= 0 else a)
        r = nearest(low, scale*d)
        if r == nearest(high, scale*d):
            return r
        bits *= 2


@lru_cache(maxsize=4)
def neighbors(n):
    return tuple((y*n+(x+1)%n, ((y+1)%n)*n+x,
                  y*n+(x-1)%n, ((y-1)%n)*n+x)
                 for y in range(n) for x in range(n))


def centered(n, i):
    return i % n - n//2, i // n - n//2


def connection(box, potential, d):
    result = []
    for i, (ax, ay) in enumerate(potential):
        x, y = centered(box.n, i)
        u, v = (-y, 0) if box.gauge else (0, x)
        if box.feedback:
            u += rounded(ax, d)
            v += rounded(ay, d)
        result.append((u % box.q, v % box.q))
    return tuple(result)


def curl(f, i, nbr):
    east, north, _, _ = nbr
    return plus(minus(f[i][0], f[north][0]), minus(f[east][1], f[i][1]))


def div(f, i, nbr):
    _, _, west, south = nbr
    return plus(minus(f[i][0], f[west][0]), minus(f[i][1], f[south][1]))


def hop(box, psi, links, previous=None):
    """Scatter the four outgoing coins. Price changed hops on the old spinor."""
    m = box.q // 2
    zero = (0,)*m
    dest = [[zero]*4 for _ in psi]
    switch = [0]*m
    for i, nbr in enumerate(neighbors(box.n)):
        slots = psi[i]
        if not any(map(any, slots)):
            continue
        gross = tuple(map(sum, zip(*slots)))
        for port, target in enumerate(nbr):
            coin = minus(gross, times(2, slots[port]))
            if not any(coin):
                continue
            tail, sign = (i, 1) if port < 2 else (target, -1)
            axis = port % 2
            angle = links[tail][axis]
            arrival = phase(coin, sign*angle)
            dest[target][port ^ 2] = arrival
            if previous is not None and previous[tail][axis] != angle:
                old = phase(coin, sign*previous[tail][axis])
                correlate(switch, psi[target][port ^ 2], minus(arrival, old))
    return tuple(map(tuple, dest)), times(4, projections(switch)[0])


def overlap(psi, arrived):
    c = [0]*len(psi[0][0])
    for before, after in zip(psi, arrived):
        for p, r in zip(before, after):
            if any(p) and any(r):
                correlate(c, p, r)
    return projections(c)


def density(weights):
    return tuple(tuple(map(sum, zip(*site))) for site in weights)


@dataclass(frozen=True)
class Slice:
    box: Box
    tick: int
    d: int
    k: tuple
    re: tuple
    field: tuple
    support: tuple
    total: tuple
    psi: tuple
    rho: tuple
    beta: tuple
    e: tuple
    b: tuple
    a: tuple
    j: tuple
    links: tuple


def prepare(data):
    box, pairs = decode(data)
    h, n = box.q // 4, box.n
    d = sum(u*u+v*v for u, v in pairs)
    psi = []
    for i in range(n*n):
        x, y = centered(n, i)
        slots = []
        for port in range(4):
            u, v = pairs[port*n*n+i]
            p = (u,) + (0,)*(h-1) + (v,) + (0,)*(h-1)
            slots.append(phase(p, -x*y) if box.gauge else p)
        psi.append(tuple(slots))
    psi = tuple(psi)
    rho = density(tuple(tuple(map(charge, s)) for s in psi))
    beta = tuple(times(-1, x) for x in rho)
    zero = (0,)*h
    check(tuple(map(sum, zip(*rho))) == (4*d,)+zero[1:], "initial norm")
    edges = ((zero, zero),)*(n*n)
    links = connection(box, edges, d)
    k, re = overlap(psi, hop(box, psi, links)[0])
    return Slice(box, 0, d, k, re, zero, zero, times(d, k), psi, rho,
                 beta, edges, (zero,)*(n*n), edges, edges, links)

def step(s):
    box, d = s.box, 4*s.d
    grid = neighbors(box.n)
    zero = (0,)*(box.q//4)
    a = tuple(tuple(minus(times(4, u), v) for u, v in zip(ax, ex))
              for ax, ex in zip(s.a, s.e))
    b = tuple(minus(times(4, s.b[i]), curl(s.e, i, nbr))
              for i, nbr in enumerate(grid))
    links = connection(box, a, d)
    psi, switch = hop(box, s.psi, links, s.links)
    weights = tuple(tuple(map(charge, ports)) for ports in psi)
    rho = density(weights)
    beta = tuple(times(4, v) for v in s.beta)
    current, electric = [], []
    for i, (east, north, west, south) in enumerate(grid):
        jx = minus(weights[east][2], weights[i][0])
        jy = minus(weights[north][3], weights[i][1])
        current.append((jx, jy))
        electric.append((
            minus(plus(times(4, s.e[i][0]), minus(b[i], b[south])), jx),
            minus(plus(times(4, s.e[i][1]), minus(b[west], b[i])), jy)))
    e, j = tuple(electric), tuple(current)

    # These reductions check the completed update. None selects a hop.
    check(tuple(map(sum, zip(*rho))) == (4*d,)+zero[1:], "norm")
    check(tuple(map(sum, zip(*b))) == zero, "net flux")
    work, energy = list(zero), list(zero)
    for i, nbr in enumerate(grid):
        check(curl(a, i, nbr) == b[i], "potential")
        check(plus(rho[i], div(j, i, nbr)) == times(4, s.rho[i]), "continuity")
        check(div(e, i, nbr) == plus(rho[i], beta[i]), "Gauss")
        for old, new, flow in zip(s.e[i], e[i], j[i]):
            product(work, flow, plus(times(4, old), new), 2)
            product(energy, new, new, 2)
        product(energy, b[i], b[i], 8)
        product(energy, b[i], curl(e, i, nbr), -2)

    # Unitarity lets us measure the new overlap on adjacent slices.
    k, re = (times(4, v) for v in overlap(s.psi, psi))
    field = tuple(energy)
    support = minus(plus(times(16, s.support), work), times(d, switch))
    total = plus(plus(field, times(d, k)), support)
    check(k == plus(times(4, s.k), switch), "phase work")
    check(field == minus(times(16, s.field), work), "field work")
    check(total == times(16, s.total), "joint balance")
    return Slice(box, s.tick+1, d, k, re, field, support, total,
                 psi, rho, beta, e, b, a, j, links)


def digest(tag, data):
    return blake2b(data, person=tag, digest_size=32).digest()


def records(s):
    """Yield record 1 then the cell records. Cache encodings only within a slice."""
    n, h = s.box.n, s.box.q//4

    @lru_cache(maxsize=4096)
    def vector(v, size=h):
        require(len(v) == size, "vector length")
        return b"".join(map(z, v))

    yield (s.box.wire() + pack("<Q", s.tick) + z(s.d) +
           b"".join(vector(v) for v in (s.k, s.re, s.field, s.support, s.total)))
    for i in range(n*n):
        edges = (*s.e[i], s.b[i], *s.a[i], *s.j[i])
        yield (pack("<II", i % n, i // n)
               + b"".join(vector(p, 2*h) for p in s.psi[i])
               + b"".join(vector(v) for v in (s.rho[i], s.beta[i], *edges))
               + bytes(s.links[i]))
    vector.cache_clear()


def snapshot(s):
    return b"".join(records(s))


def tree(nodes):
    while len(nodes) > 1:
        end = len(nodes) - len(nodes) % 2
        nodes = [digest(b"st-rad-node", nodes[i]+nodes[i+1])
                 for i in range(0, end, 2)] + nodes[end:]
    return nodes[0]


def root(s):
    it = records(s)
    prefix = next(it)
    return digest(b"st-rad-root", prefix + tree([digest(b"st-rad-leaf", c) for c in it]))


def header(parent, height, commitment):
    require(type(parent) is bytes and len(parent) == 32
            and type(commitment) is bytes and len(commitment) == 32, "digest width")
    return HEADER.pack(parent, height, RULE, commitment, ZERO)


def block_hash(wire):
    require(type(wire) is bytes and len(wire) == HEADER.size, "header width")
    return digest(b"st-block", wire)


def genesis(data, trusted):
    require(type(trusted) is bytes and len(trusted) == 32, "trust anchor")
    s = prepare(data)
    require(root(s) == trusted, "untrusted genesis")
    return s, header(digest(b"st-rad-genesis", data), 0, trusted)


def produce(s, parent_hash):
    child = step(s)
    return child, header(parent_hash, child.tick, root(child))


@dataclass(frozen=True)
class Chain:
    """Persistent history. Extend only from this object's accepted tip."""
    data: bytes
    history: tuple
    state: Slice

    @classmethod
    def start(cls, data, trusted):
        s, first = genesis(data, trusted)
        return cls(data, (first,), s)

    def accept(self, wire, claim=None, predecessor=None):
        s = self.state if predecessor is None else predecessor
        prev = self.history[-1]
        height = len(self.history)
        require(type(s) is Slice and s.tick == height-1, "predecessor height")
        if height == 1:
            fresh, first = genesis(self.data, HEADER.unpack(prev)[3])
            require(first == prev and s == fresh, "preparation")
        require(s == self.state and root(s) == HEADER.unpack(prev)[3], "predecessor")
        require(type(wire) is bytes and len(wire) == HEADER.size, "child size")
        link, tick, law, _, reserved = HEADER.unpack(wire)
        require(law == RULE and tick == height and reserved == ZERO, "child fields")
        parent = block_hash(prev)
        require(link == parent, "parent")
        child, expected = produce(s, parent)
        require(expected == wire, "child root")
        if claim is not None:
            require(type(claim) is bytes and snapshot(child) == claim, "claim")
        return Chain(self.data, self.history + (expected,), child)
