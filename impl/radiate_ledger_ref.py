"""Independent v0.1 radiating-walk ledger. No project or array imports.

Coordinates on the wire are indices. Physical coordinates subtract n//2.
Spinors are in the power basis. Real vectors use 1 and z^k + z^(-k).
D scales rho, beta, e, b (excess), a and j. The overlap accounts use
4D and the other accounts use 4D^2. Total excludes the support account.
All state is immutable. Only the transport and Yee stencils steer sites.
"""

from functools import lru_cache
from hashlib import blake2b
from math import isqrt
from struct import Struct
from typing import NamedTuple

RULE = 0x52500008
CONFIG = Struct("<IIIBB")
HEADER = Struct("<32sQI32s72s")
XY = Struct("<II")
U64 = Struct("<Q")
SIGN_SIZE = Struct("<BI")
RESERVED = bytes(72)
MAX_BYTES = 16 << 20
Vector = tuple[int, ...]
Pair = tuple[Vector, Vector]


class Settings(NamedTuple):
    q: int
    n: int
    gauge: int
    feedback: int


class Cell(NamedTuple):
    psi: tuple[Vector, Vector, Vector, Vector]
    rho: Vector
    beta: Vector
    e: Pair
    b: Vector
    a: Pair
    j: Pair
    links: tuple[int, int]


class State(NamedTuple):
    cfg: Settings
    tick: int
    D: int
    k: Vector
    re: Vector
    field: Vector
    support: Vector
    total: Vector
    cells: tuple[Cell, ...]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def settings(c):
    require(type(c) is Settings and all(type(x) is int for x in c), "settings")
    require(c.q in (16, 32) and 0 < c.n <= 256 and c.n % c.q == 0, "mesh")
    require(c.gauge in (0, 1) and c.feedback in (0, 1), "flags")
    return CONFIG.pack(RULE, *c)


def encode(v):
    require(type(v) is int, "non-integer")
    if v == 0:
        return b"\0" * 5
    count = (v.bit_length() + 7) // 8
    return SIGN_SIZE.pack(v < 0, count) + abs(v).to_bytes(count, "little")


def genesis_bytes(c, pairs):
    """Encode a port-major iterable of ungauged Gaussian integer pairs."""
    out = bytearray(settings(c))
    count = 0
    for x, y in pairs:
        count += 1
        require(count <= 4 * c.n**2, "too many ports")
        for v in (x, y):
            require(type(v) is int and v.bit_length() <= 32768, "coefficient")
            out.extend(encode(v))
        require(len(out) <= MAX_BYTES, "oversize")
    require(count == 4 * c.n**2, "missing ports")
    return bytes(out)


def decode(raw):
    require(type(raw) is bytes and CONFIG.size <= len(raw) <= MAX_BYTES, "size")
    rule, *args = CONFIG.unpack_from(raw)
    require(rule == RULE, "rule")
    c = Settings(*args)
    settings(c)
    pos = CONFIG.size

    def take():
        nonlocal pos
        require(pos + 5 <= len(raw), "truncated prefix")
        sign, size = SIGN_SIZE.unpack_from(raw, pos)
        pos += 5
        end = pos + size
        require(sign <= 1 and size <= 4096 and end <= len(raw), "Z range")
        require(raw[end - 1] != 0 if size else sign == 0, "nonminimal Z")
        v = int.from_bytes(raw[pos:end], "little")
        pos = end
        return -v if sign else v

    pairs = tuple((take(), take()) for _ in range(4 * c.n**2))
    require(pos == len(raw), "trailing bytes")
    return c, pairs


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def sub(x, y):
    return tuple(a - b for a, b in zip(x, y))


def scale(m, x):
    return tuple(m * a for a in x)


def four(x, y, z, w):
    return tuple(a + b + c + d for a, b, c, d in zip(x, y, z, w))


def rotate(v, exponent):
    """Multiply by z^exponent in Z[z]/(z^h+1)."""
    quotient, offset = divmod(exponent, len(v))
    if quotient & 1:
        return v[-offset:] + tuple(-a for a in v[:-offset]) if offset else scale(-1, v)
    return tuple(-a for a in v[-offset:]) + v[:-offset] if offset else v


def inner_acc(acc, x, y):
    """Accumulate conjugate(x) y, folding negative exponents once."""
    for i, a in enumerate(x):
        if a:
            for j, b in enumerate(y):
                if b:
                    acc[j-i] += a*b if j >= i else -a*b


def weight(v):
    acc = [0] * len(v)
    inner_acc(acc, v, v)
    return tuple(4 * x for x in acc[:len(v)//2])


def parts(acc):
    # The unnormalised transport is 2U. Recover -2 Im and 2 Re
    # by i(A - A*) and A + A*, respectively.
    h = len(acc)
    r = h // 2
    k = tuple(-acc[r+j] - acc[r-j] for j in range(r))
    re = (2 * acc[0],) + tuple(acc[j] - acc[h-j] for j in range(1, r))
    return k, re


def product_acc(acc, x, y):
    """Add x*y in the real basis. C_i C_j = C_|i-j| + C_(i+j)."""
    r = len(x)
    if not any(x) or not any(y):
        return
    for j, b in enumerate(y):
        acc[j] += x[0] * b
    for i in range(1, r):
        a = x[i]
        if a:
            acc[i] += a * y[0]
            for j in range(1, r):
                if y[j]:
                    v = a * y[j]
                    acc[abs(i-j)] += 2*v if i == j else v
                    if i+j < r:
                        acc[i+j] += v
                    elif i+j > r:
                        acc[2*r-i-j] -= v


@lru_cache(maxsize=16)
def bounds(r, bits):
    """Enclose 2 cos(2 pi k/q) in dyadic intervals by half angles."""
    unit = 1 << bits
    lo = hi = 0  # q=4
    for _ in range(r.bit_length() - 1):
        lo = isqrt(unit * (2 * unit + lo))
        hi = isqrt(unit * (2 * unit + hi)) + 1
    out = [(2*unit, 2*unit), (lo, hi)]
    while len(out) < r:
        # C_(j+1) = C_1 C_j - C_(j-1), nonnegative in this range.
        a, b = out[-1]
        c, d = out[-2]
        out.append((max(0, lo*a//unit - d), (hi*b + unit-1)//unit - c))
    return tuple(out)


def nearest(p, d):
    n, remainder = divmod(p, d)
    return n + int(2*remainder > d or (2*remainder == d and n % 2 == 1))


def phase(a, d):
    """Nearest-even in the distinguished real embedding, no float cutoff."""
    tail = 2 * sum(map(abs, a[1:]))
    left = nearest(a[0] - tail, d)
    if left == nearest(a[0] + tail, d):
        return left
    # A genuine tie has zero nonconstant coefficients by basis
    # independence, hence was already resolved by the first interval.
    bits = 48
    while True:
        low = high = a[0] << bits
        for coeff, (l, u) in zip(a[1:], bounds(len(a), bits)[1:]):
            low += coeff * (l if coeff >= 0 else u)
            high += coeff * (u if coeff >= 0 else l)
        left = nearest(low, d << bits)
        if left == nearest(high, d << bits):
            return left
        bits *= 2


@lru_cache(maxsize=8)
def geometry(q, n, gauge):
    adjacent = []
    bias = []
    frame = []
    for i in range(n*n):
        y, x = divmod(i, n)
        adjacent.append((y*n + (x+1) % n, (i+n) % (n*n),
                         y*n + (x-1) % n, (i-n) % (n*n)))
        x -= n//2
        y -= n//2
        bias.append(((-y) % q, 0) if gauge else (0, x % q))
        frame.append((-gauge*x*y) % q)
    for i, (east, north, _, _) in enumerate(adjacent):
        circulation = bias[i][0] + bias[east][1] - bias[north][0] - bias[i][1]
        require(circulation % q == 1, "static flux")
        x = i % n - n//2
        require((frame[east] - frame[i]) % q == bias[i][0], "east frame")
        require((x + frame[north] - frame[i]) % q == bias[i][1], "north frame")
    for j in range(n):
        require(sum(bias[j*n+x][0] for x in range(n)) % q == 0, "x loop")
        require(sum(bias[y*n+j][1] for y in range(n)) % q == 0, "y loop")
    return tuple(adjacent), tuple(bias), tuple(frame)


def curl(f, i, east, north):
    return sub(add(f[i][0], f[east][1]), add(f[north][0], f[i][1]))


def div(f, i, west, south):
    return sub(add(*f[i]), add(f[west][0], f[south][1]))


def outgoing(p):
    s = four(*p)
    return tuple(tuple(x - 2*y for x, y in zip(s, v)) for v in p)


def overlap(spin, links, adj):
    """Compute an observable on a slice independently of its predecessor."""
    acc = [0] * len(spin[0][0])
    for i, p in enumerate(spin):
        if not any(map(any, p)):
            continue
        for port, v in enumerate(outgoing(p)):
            j = adj[i][port]
            exponent = links[i][port] if port < 2 else -links[j][port-2]
            inner_acc(acc, spin[j][port ^ 2], rotate(v, exponent))
    return parts(acc)


def prepare(token):
    c, pairs = decode(token)
    q, n, gauge, _ = c
    adj, bias, frame = geometry(q, n, gauge)
    r = q//4
    z = (0,) * r
    zeros = (z, z)
    spin = []
    cells = []
    D = 0
    for i in range(n*n):
        ports = []
        density = 0
        for p in range(4):
            x, y = pairs[p*n*n + i]
            density += x*x + y*y
            bare = (x,) + z[1:] + (y,) + z[1:]
            ports.append(rotate(bare, frame[i]))
        D += density
        rho = (4*density,) + z[1:]
        spin.append(tuple(ports))
        cells.append(Cell(spin[-1], rho, scale(-1, rho), zeros, z, zeros, zeros, bias[i]))
    require(D > 0, "zero launch")
    k, re = overlap(spin, bias, adj)
    return State(c, 0, D, k, re, z, z, scale(D, k), tuple(cells))


def advance(s):
    """Advance a prepared or authenticated slice. Use Chain for untrusted input."""
    c = s.cfg
    q, n, gauge, feedback = c
    adj, bias, _ = geometry(q, n, gauge)
    r = q//4
    D = 4*s.D
    require(s.tick < (1 << 64) - 1, "height overflow")
    e0 = [p.e for p in s.cells]
    a, b, links = [], [], []
    for i, p in enumerate(s.cells):
        east, north, _, _ = adj[i]
        b.append(sub(scale(4, p.b), curl(e0, i, east, north)))
        a.append(tuple(sub(scale(4, u), v) for u, v in zip(p.a, p.e)))
        if feedback:
            links.append(tuple((x + phase(v, D)) % q for x, v in zip(bias[i], a[i])))
        else:
            links.append(bias[i])

    # Scatter both directions of each unoriented edge. Keep the local
    # change of overlap from switched links separate from the new energy.
    out = [outgoing(p.psi) for p in s.cells]
    arrivals = [[None]*4 for _ in s.cells]
    crossing = []
    diff = [0] * (2*r)
    charge = [(0,)*r] * (n*n)
    for i, p in enumerate(s.cells):
        currents = []
        for axis, head in enumerate(adj[i][:2]):
            rev = axis + 2
            t = links[i][axis]
            fwd = rotate(out[i][axis], t)
            back = rotate(out[head][rev], -t)
            arrivals[head][rev] = fwd
            arrivals[i][axis] = back
            plus = weight(fwd)
            minus = weight(back)
            currents.append(sub(plus, minus))
            charge[head] = add(charge[head], plus)
            charge[i] = add(charge[i], minus)
            old = p.links[axis]
            if old != t:
                inner_acc(diff, s.cells[head].psi[rev], sub(fwd, rotate(out[i][axis], old)))
                inner_acc(diff, p.psi[axis], sub(back, rotate(out[head][rev], -old)))
        crossing.append(tuple(currents))

    spin = list(map(tuple, arrivals))
    k, re = overlap(spin, links, adj)
    dk, dr = parts(diff)
    L = scale(4, dk)
    require(k == add(scale(4, s.k), L) and re == scale(4, add(s.re, dr)), "overlap")
    electric = []
    for i, (_, _, west, south) in enumerate(adj):
        kick = (sub(b[i], b[south]), sub(b[west], b[i]))
        electric.append(tuple(sub(add(scale(4, e), u), j)
                              for e, u, j in zip(e0[i], kick, crossing[i])))

    energy = [0]*r
    work = [0]*r
    cells = []
    for i, p in enumerate(s.cells):
        east, north, west, south = adj[i]
        beta = scale(4, p.beta)
        require(curl(a, i, east, north) == b[i], "Faraday")
        require(add(charge[i], div(crossing, i, west, south)) == scale(4, p.rho),
                "continuity")
        require(div(electric, i, west, south) == add(charge[i], beta), "Gauss")
        for u, v, j in zip(electric[i], p.e, crossing[i]):
            product_acc(energy, u, u)
            product_acc(work, add(u, scale(4, v)), j)
        product_acc(energy, b[i], sub(scale(4, b[i]), curl(electric, i, east, north)))
        cells.append(Cell(spin[i], charge[i], beta, electric[i], b[i],
                          a[i], crossing[i], links[i]))
    require(tuple(map(sum, zip(*charge))) == (4*D,) + (0,)*(r-1), "norm")
    require(not any(map(sum, zip(*b))), "excess flux")
    field = scale(2, energy)
    W = scale(2, work)
    support = add(scale(16, s.support), sub(W, scale(D, L)))
    total = add(field, scale(D, k))
    require(add(field, W) == scale(16, s.field), "field work")
    require(add(total, support) == scale(16, add(s.total, s.support)), "balance")
    return State(c, s.tick+1, D, k, re, field, support, total, tuple(cells))


def digest(tag, raw):
    return blake2b(raw, person=tag, digest_size=32).digest()


def vectors(length, items):
    result = bytearray()
    for vec in items:
        require(type(vec) is tuple and len(vec) == length, "vector shape")
        if not any(vec) and all(type(v) is int for v in vec):
            result.extend(bytes(5*length))
        else:
            for v in vec:
                result.extend(encode(v))
    return bytes(result)


def records(s):
    require(type(s) is State and type(s.tick) is int and 0 <= s.tick < 2**64, "tick")
    prefix = settings(s.cfg)
    n, q = s.cfg.n, s.cfg.q
    r = q//4
    require(type(s.cells) is tuple and len(s.cells) == n*n and s.D > 0, "shape")
    yield prefix + U64.pack(s.tick) + encode(s.D) + vectors(r, s[3:8])
    for i, p in enumerate(s.cells):
        require(type(p) is Cell and type(p.psi) is tuple and len(p.psi) == 4, "ports")
        require(all(type(v) is tuple and len(v) == 2 for v in (p.e, p.a, p.j, p.links)),
                "edge shape")
        require(all(type(x) is int and 0 <= x < q for x in p.links), "link")
        real = (p.rho, p.beta, *p.e, p.b, *p.a, *p.j)
        yield (XY.pack(i % n, i // n) + vectors(2*r, p.psi)
               + vectors(r, real) + bytes(p.links))


def snapshot(s):
    return b"".join(records(s))


def root(s):
    rows = records(s)
    prefix = next(rows)
    layer = [digest(b"st-rad-leaf", row) for row in rows]
    while len(layer) > 1:
        layer = [digest(b"st-rad-node", x+y) for x, y in zip(layer[::2], layer[1::2])] + (
            layer[-1:] if len(layer) % 2 else [])
    return digest(b"st-rad-root", prefix + layer[0])


def block_hash(header):
    require(type(header) is bytes and len(header) == HEADER.size, "header length")
    return digest(b"st-block", header)


def make_header(parent, tick, state_root):
    require(type(parent) is bytes and len(parent) == 32, "parent")
    require(type(state_root) is bytes and len(state_root) == 32, "state root")
    require(type(tick) is int and 0 <= tick < 2**64, "height")
    return HEADER.pack(parent, tick, RULE, state_root, RESERVED)


def commitment(token):
    return digest(b"st-rad-genesis", token)


class Chain(NamedTuple):
    """Keep the accepted headers trusted. Treat the snapshot as detached."""
    token: bytes
    headers: tuple[bytes, ...]
    state: State

    @classmethod
    def start(cls, token, trusted_root):
        state = prepare(token)
        h = make_header(commitment(token), 0, trusted_root)
        require(root(state) == trusted_root, "genesis root")
        return cls(token, (h,), state)

    def accept(self, child, claim=None):
        """Validate against the last trusted header, returning a new chain."""
        tip = self.headers[-1]
        parent = block_hash(tip)
        prev, height, rule, prev_root, extra = HEADER.unpack(tip)
        require(rule == RULE and height == self.state.tick and extra == RESERVED, "tip")
        require(root(self.state) == prev_root, "predecessor")
        if height == 0:
            require(prev == commitment(self.token) and self.state == prepare(self.token),
                    "genesis binding")
        require(type(child) is bytes and len(child) == HEADER.size, "child")
        proposed_root = HEADER.unpack(child)[3]
        require(child == make_header(parent, height+1, proposed_root), "child metadata")
        candidate = advance(self.state)
        require(child == make_header(parent, height+1, root(candidate)), "child root")
        if claim is not None:
            require(type(claim) is bytes and snapshot(candidate) == claim, "claim")
        return Chain(self.token, self.headers + (child,), candidate)


def replay(token, trusted_root, headers, *, length=None, tip=None):
    """Verify a genesis-inclusive history, with optional external pins."""
    chain = Chain.start(token, trusted_root)
    seq = iter(headers)
    first = next(seq, None)
    require(type(first) is bytes and first == chain.headers[0], "genesis header")
    for h in seq:
        chain = chain.accept(h)
    require(length is None or (type(length) is int and len(chain.headers) == length), "length")
    require(tip is None or (type(tip) is bytes and block_hash(chain.headers[-1]) == tip), "tip")
    return chain
