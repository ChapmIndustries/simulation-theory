"""CB reference for RationalPhaseWalk 0x52500003. Standard library only.

Inputs to this implementation: the v0.3 text and the registered XB-5
protocol. Its own Setup takes a full rectangular tuple even for stripes.
Start with Light.start and advance only through Light.step. No ledger,
production types, or experiment helpers are required.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from hashlib import blake2b
from math import prod

RULE = 0x52500003
FULL, FEEDBACK_OFF, PHASE_OFF = range(3)
RADII = tuple(3**j for j in range(17, 5, -1))
D = prod(1 + r*r for r in RADII)
Pair = tuple[int, int]
Links = tuple[Pair, ...]
Spin = tuple[Pair, Pair, Pair, Pair]
ZERO = (0, 0)
I_POWERS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def mul(a, b):
    x, y = a
    u, v = b
    return (x*u - y*v, x*v + y*u)


def bar(a):
    return a[0], -a[1]


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1]


def nearest(n, d):
    """Symmetric ties to even, d positive."""
    q, r = divmod(abs(n), d)
    q += int(2*r > d or (2*r == d and q % 2))
    return -q if n < 0 else q


@lru_cache(maxsize=4096)
def rotor(index):
    require(abs(index) <= 265720, "phase range")
    z = (1, 0)
    for r in RADII:
        index, trit = divmod(index + 1, 3)
        d = trit - 1
        z = mul(z, (r*r + 1 - 2*d*d, 2*r*d))
    require(index == 0 and dot(z, z) == D*D, "phase product")
    return z


def encode(x):
    raw = abs(x).to_bytes((abs(x).bit_length() + 7)//8, "little")
    return bytes([int(x < 0)]) + len(raw).to_bytes(4, "little") + raw


def pairs(array, n, limit):
    require(type(array) is tuple and len(array) == n, "pair count")
    for pair in array:
        require(type(pair) is tuple and len(pair) == 2, "pair shape")
        require(all(type(x) is int and abs(x) <= limit for x in pair),
                "component type or range")


@dataclass(frozen=True, slots=True)
class Setup:
    W: int
    H: int
    p: int
    s: int
    mode: int
    F: int
    pulse: Links
    frame: Links
    q: int = 0


@dataclass(frozen=True, slots=True)
class Grid:
    W: int
    H: int
    stripe: int
    p: int
    s: int
    mode: int
    F: int
    pulse: Links
    frame: Links
    # East, north, west, south index for each representative.
    nbr: tuple[tuple[int, int, int, int], ...]

    @classmethod
    def make(cls, cfg, stripe):
        require(type(cfg) is Setup, "setup")
        w, h = cfg.W, cfg.H
        require(all(type(k) is int for k in (w, h, stripe, cfg.p, cfg.s,
                                              cfg.mode, cfg.F, cfg.q)), "integer")
        require(all(4 <= a <= 128 and a % 4 == 0 for a in (w, h)), "dimensions")
        require(8 <= cfg.p <= 64 and 1 <= cfg.s <= 3 and cfg.q == 0, "parameters")
        require(cfg.mode in (FULL, FEEDBACK_OFF, PHASE_OFF), "mode")
        require(1 <= cfg.F < 65536, "denominator")
        pairs(cfg.pulse, w*h, 1 << cfg.p)
        pairs(cfg.frame, w*h, cfg.F)
        require(all(dot(z, z) == cfg.F**2 for z in cfg.frame), "frame norm")
        require(stripe in (0, 1) and (not stripe or w == h), "stripe")
        if stripe:
            for i in range(w*h):
                y, x = divmod(i, w)
                r = (x+y) % w
                require(cfg.frame[i] == cfg.frame[r] and cfg.pulse[i] == cfg.pulse[r],
                        "stripe lift")
        n = w if stripe else w*h

        def at(x, y):
            return (x+y) % w if stripe else x % w + w*(y % h)

        table = []
        for i in range(n):
            y, x = divmod(i, w)
            table.append((at(x+1, y), at(x, y+1), at(x-1, y), at(x, y-1)))
        return cls(w, h, stripe, cfg.p, cfg.s, cfg.mode, cfg.F,
                   cfg.pulse[:n], cfg.frame[:n], tuple(table))

    @property
    def C(self):
        return self.s**2 << (self.p - 8)

    @property
    def copies(self):
        return self.W if self.stripe else 1

    def divergence(self, a):
        return tuple(a[i][0] + a[i][1] - a[l][0] - a[d][1]
                     for i, (_, _, l, d) in enumerate(self.nbr))

    def curl(self, a):
        return tuple(a[i][0] + a[r][1] - a[u][0] - a[i][1]
                     for i, (r, u, _, _) in enumerate(self.nbr))

    def adjoint(self, b):
        # Scatter each oriented plaquette around its boundary.
        x = list(b)
        y = [-z for z in b]
        for i, (r, u, _, _) in enumerate(self.nbr):
            y[r] += b[i]
            x[u] -= b[i]
        return tuple(zip(x, y))


def coin(row):
    out = []
    for (x, y), (a, b) in (row[:2], row[2:]):
        out.extend(((x+a, y+b), (x-a, y-b)))
    return out


def scatter(grid, old, h, B):
    """Visit one positive link at a time and transport both ways."""
    sent = [coin(row) for row in old]
    arrivals = [[None]*4 for _ in sent]
    for i, nbr in enumerate(grid.nbr):
        for axis, head in enumerate(nbr[:2]):
            k = nearest(RADII[0] * h[i][axis], 1808*B)
            frame = mul(grid.frame[head], bar(grid.frame[i]))
            link = mul(frame, rotor(k))
            if axis and grid.stripe:
                link = -link[0], -link[1]
            arrivals[head][axis] = mul(link, sent[i][axis])
            arrivals[i][axis+2] = mul(bar(link), sent[head][axis+2])
    return tuple(map(tuple, arrivals))


def measure(grid, psi):
    weights = [tuple(dot(z, z) for z in row) for row in psi]
    C = grid.C
    rho = tuple(C*sum(row) for row in weights)
    j = tuple((C*(weights[r][0]-weights[i][2]),
               C*(weights[u][1]-weights[i][3]))
              for i, (r, u, _, _) in enumerate(grid.nbr))
    for a in range(2):
        require(sum(pair[a] for pair in j) ==
                C*sum(row[a]-row[a+2] for row in weights), "impulse")
    return rho, j


def field_energy(grid, e, b):
    return grid.copies * sum(dot(E, E) + H*(4*H-c)
                             for E, H, c in zip(e, b, grid.curl(e), strict=True))


@dataclass(frozen=True, slots=True)
class Light:
    grid: Grid
    t: int
    L: int
    work: int
    external: int
    e: Links
    v: Links
    psi: tuple[Spin, ...]
    b: tuple[int, ...]
    B: int
    rho: tuple[int, ...]
    j: Links
    energy: int

    @classmethod
    def start(cls, cfg, stripe=0):
        g = Grid.make(cfg, stripe)
        n = len(g.nbr)
        rows = []
        for i, z in enumerate(g.frame):
            y, x = divmod(i, g.W)
            a = mul(z, I_POWERS[(x-y) % 4])
            rows.append((a, (a[1], -a[0]))*2)
        psi = tuple(rows)
        e = tuple((x*g.F**2, y*g.F**2) for x, y in g.pulse)
        b = (0,)*n
        rho, j = measure(g, psi)
        state = cls(g, 0, g.F, 0, 0, e, (ZERO,)*n, psi, b,
                    g.F**2 << g.p, rho, j, field_energy(g, e, b))
        state.check()
        return state

    def check(self):
        g = self.grid
        unit = self.B >> g.p
        require(sum(self.rho)*64 == self.B*g.s**2*len(g.nbr), "norm")
        require(sum(self.b) == 0, "flux")
        if g.mode == PHASE_OFF:
            require(not any(x or y for x, y in self.v), "phase off")
        else:
            require(g.curl(self.v) == tuple(1420*z for z in self.b), "circulation")
        for charge, de, dp in zip(self.rho, g.divergence(self.e),
                                  g.divergence(g.pulse), strict=True):
            excess = 0 if g.mode == FEEDBACK_OFF else charge - 4*g.C*unit
            require(de == dp*unit + excess, "Gauss")
        initial = g.copies * sum(dot(a, a) for a in g.pulse)
        require(self.energy + self.work + self.external == initial*unit**2, "energy")

    def step(self, source=None):
        g = self.grid
        require(self.t < 136, "horizon")
        n = len(g.nbr)
        if source is None:
            source = (ZERO,)*n
        pairs(source, n, 1 << g.p)
        require(not any(g.divergence(source)), "source divergence")
        kick = 0 if g.mode == PHASE_OFF else 355
        h = tuple((x-kick*u, y-kick*w) for (x, y), (u, w) in zip(self.v, self.e))
        psi = scatter(g, self.psi, h, self.B)
        rho, j = measure(g, psi)
        M = D*g.F**2
        f = 2*M*M
        B = self.B*f
        unit = B >> g.p
        v = tuple((x*f, y*f) for x, y in h)
        curl = g.curl(self.e)
        b = tuple((4*z-c)*(f//4) for z, c in zip(self.b, curl))
        response = g.adjoint(b)
        div_j = g.divergence(j)
        e = []
        work = external = 0
        for i, (_, _, left, down) in enumerate(g.nbr):
            require(rho[i]+div_j[i] == f*self.rho[i], "continuity")
            require(4*b[i] == 4*f*self.b[i] - f*curl[i], "Faraday")
            a = ZERO if g.mode == FEEDBACK_OFF else j[i]
            drive = source[i][0]*unit, source[i][1]*unit
            old_x, old_y = f*self.e[i][0], f*self.e[i][1]
            x = old_x + response[i][0] - a[0] - drive[0]
            y = old_y + response[i][1] - a[1] - drive[1]
            e.append((x, y))
            require((x-old_x+a[0]+drive[0], y-old_y+a[1]+drive[1]) ==
                    (b[i]-b[down], b[left]-b[i]), "Ampere")
            require((v[i][0]+kick*old_x, v[i][1]+kick*old_y) ==
                    (f*self.v[i][0], f*self.v[i][1]), "kick")
            pair = x+old_x, y+old_y
            work += dot(pair, a)
            external += dot(pair, drive)
        state = Light(g, self.t+1, self.L*M, self.work*f*f+g.copies*work,
                      self.external*f*f+g.copies*external, tuple(e), v, psi, b,
                      B, rho, j, field_energy(g, e, b))
        state.check()
        return state

    def integers(self):
        g = self.grid
        yield from (RULE, g.W, g.H, g.stripe, g.p, g.s, g.mode, g.F,
                    self.t, self.L, self.work, self.external)
        for i in range(len(g.nbr)):
            for pair in (g.frame[i], g.pulse[i], self.e[i], self.v[i], *self.psi[i]):
                yield from pair
            yield self.b[i]

    def root(self):
        digest = blake2b(digest_size=32, person=b"st-walk-light03")
        for value in self.integers():
            digest.update(encode(value))
        return digest.digest()
