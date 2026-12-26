"""BB independent integer scatter for RationalPhaseWalk v0.2.

Sources for the law: the v0.2 contract and XB-4 registration only.
The three legacy (q,p) inputs are missing there. Require a caller-supplied
profile table for that branch, never infer the profile from a field.
"""
from dataclasses import dataclass
from functools import cached_property
from hashlib import blake2b
from math import prod

Pair = tuple[int, int]
Spin = tuple[Pair, Pair, Pair, Pair]
ZERO = (0, 0)
ONE = (1, 0)
TRITS = tuple(3**j for j in range(17, 5, -1))
D = prod(r*r + 1 for r in TRITS)


def require(ok, what):
    if not ok:
        raise ValueError(what)


def exact_tuple(xs, n):
    return type(xs) is tuple and len(xs) == n


def pair(x):
    return exact_tuple(x, 2) and all(type(v) is int for v in x)


def mul(z, w):
    x, y = z
    a, b = w
    return x*a - y*b, x*b + y*a


def bar(z):
    return z[0], -z[1]


def weight(z):
    return z[0]*z[0] + z[1]*z[1]


def round_even(n, d):
    require(type(n) is int and type(d) is int and d > 0, "ratio")
    k, r = divmod(abs(n), d)
    if 2*r > d or (2*r == d and k % 2):
        k += 1
    return -k if n < 0 else k


def ternary(a):
    """Extract signed digits from least to most significant."""
    require(type(a) is int and abs(a) <= 265720, "phase overflow")
    z = ONE
    for r in TRITS:
        a, digit = divmod(a + 1, 3)
        d = digit - 1
        z = mul(z, (r*r + 1 - 2*d*d, 2*r*d))
    require(a == 0 and weight(z) == D*D, "phase norm")
    return z


def link(h, B, tail, head, F, q=0):
    if q:
        a = round_even(q*h, 904*B)
        z = mul((2*q, a), (2*q, a))
        m = 4*q*q + a*a
    else:
        z = ternary(round_even(3**17*h, 1808*B))
        m = D*F*F
    value = mul(head, mul(z, bar(tail)))
    require(weight(value) == m*m, "link norm")
    return value, m


@dataclass(frozen=True)
class Mesh:
    width: int
    height: int
    diagonal: int = 0

    def __post_init__(self):
        for n in (self.width, self.height):
            require(type(n) is int and n in range(4, 129, 4), "extent")
        require(type(self.diagonal) is int and self.diagonal in (0, 1)
                and (not self.diagonal or self.width == self.height), "quotient")

    @property
    def copies(self):
        return self.height if self.diagonal else 1

    @property
    def size(self):
        return self.width*self.height // self.copies

    def index(self, x, y):
        if self.diagonal:
            return (x-y) % self.width
        return x % self.width + self.width*(y % self.height)

    @cached_property
    def hops(self):
        def around(i):
            y, x = divmod(i, self.width)
            return (self.index(x+1, y), self.index(x, y+1),
                    self.index(x-1, y), self.index(x, y-1))
        return tuple(map(around, range(self.size)))


def div(mesh, a):
    return tuple(a[i][0] + a[i][1] - a[w][0] - a[d][1]
                 for i, (_, _, w, d) in enumerate(mesh.hops))


def curl(mesh, a):
    return tuple(a[r][1] - a[i][1] + a[i][0] - a[u][0]
                 for i, (r, u, _, _) in enumerate(mesh.hops))


def adjoint(mesh, b):
    return tuple((b[i]-b[d], b[w]-b[i])
                 for i, (_, _, w, d) in enumerate(mesh.hops))


@dataclass(frozen=True)
class Setup:
    mesh: Mesh
    p: int
    s: int
    mode: int
    frames: tuple[Pair, ...]
    F: int
    pulse: tuple[Pair, ...]
    q: int = 0

    def __post_init__(self):
        require(type(self.mesh) is Mesh, "mesh")
        require(all(type(v) is int for v in (self.p, self.s, self.mode, self.F, self.q)),
                "integer parameters")
        require(8 <= self.p <= 64 and self.s in (1, 2, 3) and self.mode in (0, 1, 2)
                and 0 < self.F < 65536 and self.q >= 0, "parameter range")
        require(exact_tuple(self.frames, self.mesh.size)
                and all(pair(g) and weight(g) == self.F**2 for g in self.frames), "frames")
        require(exact_tuple(self.pulse, self.mesh.size)
                and all(pair(e) and max(map(abs, e)) <= 1 << self.p for e in self.pulse),
                "pulse")
        if self.q:
            require(self.mesh == Mesh(4, 4) and self.F == 1 and self.frames == (ONE,)*16
                    and self.pulse == ((1, -1),)*16, "compatibility preparation")

    @property
    def C(self):
        return self.s**2 << (self.p-8)

    def start(self, *, profiles=()):
        def inject(i, g):
            y, x = divmod(i, self.mesh.width)
            a = mul(g, (ONE, (0, 1), (-1, 0), (0, -1))[(x-y) % 4])
            b = a[1], -a[0]
            return a, b, a, b
        n = self.mesh.size
        state = Slice(self, 0, self.F, tuple((x*self.F**2, y*self.F**2)
                                             for x, y in self.pulse),
                      (0,)*n, (ZERO,)*n,
                      tuple(inject(i, g) for i, g in enumerate(self.frames)))
        state.audit(profiles=profiles)
        return state


@dataclass(frozen=True)
class Slice:
    setup: Setup
    t: int
    L: int
    e: tuple[Pair, ...]
    b: tuple[int, ...]
    v: tuple[Pair, ...]
    psi: tuple[Spin, ...]

    @cached_property
    def B(self):
        return (self.L*self.L) << (self.setup.p + self.t)

    @cached_property
    def weights(self):
        return tuple(tuple(map(weight, site)) for site in self.psi)

    @cached_property
    def rho(self):
        return tuple(self.setup.C*sum(w) for w in self.weights)

    @cached_property
    def compensation(self):
        if self.setup.mode != 1:
            return (0,)*self.setup.mesh.size
        return tuple(self.setup.s**2*self.B//64 - r for r in self.rho)

    def crossings(self):
        m, c, w = self.setup.mesh, self.setup.C, self.weights
        return tuple((c*(w[r][0]-w[i][2]), c*(w[u][1]-w[i][3]))
                     for i, (r, u, _, _) in enumerate(m.hops))

    @cached_property
    def energy2(self):
        """Twice staggered energy times B^2, including all translates."""
        m = self.setup.mesh
        return m.copies * sum(weight(e) + b*(4*b-k)
                              for e, b, k in zip(self.e, self.b, curl(m, self.e), strict=True))

    def audit(self, *, profiles=()):
        a = self.setup
        require(type(a) is Setup and type(self.t) is int and 0 <= self.t <= 136
                and type(self.L) is int and self.L > 0, "clock or scale")
        if a.q:
            require(exact_tuple(profiles, 3) and all(pair(z) for z in profiles)
                    and len(set(profiles)) == 3 and (a.q, a.p) in profiles, "legacy inputs")
            require(self.L.bit_length() == 1+2*self.t*a.q.bit_length(), "legacy L")
        else:
            require(self.L == a.F*(D*a.F*a.F)**self.t, "common L")
        m = a.mesh
        for xs, valid in ((self.b, lambda x: type(x) is int), (self.e, pair),
                          (self.v, pair), (self.psi, lambda z: exact_tuple(z, 4)
                                          and all(pair(c) for c in z))):
            require(exact_tuple(xs, m.size) and all(map(valid, xs)), "slice layout")
        require(sum(self.b) == 0, "magnetic flux")
        if a.mode == 2:
            require(not any(v != ZERO for v in self.v), "phase-off")
        else:
            require(curl(m, self.v) == tuple(1420*b for b in self.b), "curl of angle")
        n = a.s**2*self.B//64
        require(m.copies*sum(self.rho) == n*m.width*m.height, "total norm")
        for i, (g, init) in enumerate(zip(div(m, self.e), div(m, a.pulse), strict=True)):
            require(g == init*(self.B >> a.p) - n + self.rho[i] + self.compensation[i],
                    f"Gauss site {i}")

    def root(self):
        ctx = blake2b(digest_size=32, person=b"st-rphase-wave02")

        def put(x):
            size = (x.bit_length()+7)//8
            ctx.update(bytes([int(x < 0)]) + size.to_bytes(4, "little"))
            ctx.update(abs(x).to_bytes(size, "little"))

        a = self.setup
        for x in (0x52500002, a.mesh.width, a.mesh.height, a.mesh.diagonal,
                  a.p, a.s, a.mode, a.q, a.F, self.t, self.L):
            put(x)
        for i, site in enumerate(self.psi):
            for x, y in (a.frames[i], a.pulse[i], self.e[i], self.v[i], *site):
                put(x)
                put(y)
            put(self.b[i])
        return ctx.digest()


def audit_step(old, new, j):
    """Audit a pair of individually checked slices and the observed current."""
    a = old.setup
    m = a.mesh
    require(new.setup == a and new.t == old.t+1, "successor")
    f, rem = divmod(new.B, old.B)
    require(not rem and new.L % old.L == 0 and f == 2*(new.L//old.L)**2, "rescale")
    require(exact_tuple(j, m.size) and all(map(pair, j)) and j == new.crossings(),
            "signed current")
    for i, net in enumerate(div(m, j)):
        require(new.rho[i] - f*old.rho[i] + net == 0, f"continuity site {i}")
        require(new.compensation[i] - f*old.compensation[i]
                == (net if a.mode == 1 else 0), f"compensator site {i}")
    for d in range(2):
        momentum = a.C*sum(w[d]-w[d+2] for w in new.weights)
        require(m.copies*momentum == m.copies*sum(z[d] for z in j), "momentum")
    work2 = 0
    response = adjoint(m, new.b)
    for i, rotation in enumerate(curl(m, old.e)):
        require(4*new.b[i] == f*(4*old.b[i]-rotation), f"Faraday site {i}")
        for d in range(2):
            source = 0 if a.mode == 1 else j[i][d]
            before = f*old.e[i][d]
            after = new.e[i][d]
            require(after == before + response[i][d] - source, f"Ampere site {i}")
            kick = 0 if a.mode == 2 else 355*before
            require(new.v[i][d] == f*old.v[i][d]-kick, f"kick site {i}")
            work2 += (before+after)*source
    require(new.energy2 - f*f*old.energy2 + m.copies*work2 == 0, "staggered work")


def advance(old, *, profiles=()):
    """Advance by scattering each old sender into four distinct output slots."""
    old.audit(profiles=profiles)
    require(old.t < 136, "time limit")
    a = old.setup
    m = a.mesh
    h = tuple(tuple(v if a.mode == 2 else v-355*e for v, e in zip(vs, es, strict=True))
              for vs, es in zip(old.v, old.e, strict=True))
    links = []
    M = None
    for i, targets in enumerate(m.hops):
        row = []
        for d, head in enumerate(targets[:2]):
            z, den = link(h[i][d], old.B, a.frames[i], a.frames[head], a.F, a.q)
            require(M is None or M == den, "nonuniform denominator")
            M = den
            row.append(z)
        links.append(row)

    f = 2*M*M
    out = [[None]*4 for _ in range(m.size)]
    for i, targets in enumerate(m.hops):
        for d, dest in enumerate(targets):
            left, right = old.psi[i][d & 2:(d & 2)+2]
            sign = 1 if d % 2 == 0 else -1
            coin = left[0]+sign*right[0], left[1]+sign*right[1]
            phase = links[i][d] if d < 2 else bar(links[dest][d-2])
            out[dest][d] = mul(coin, phase)

    psi = tuple(map(tuple, out))
    # New arrivals already carry the full denominator, including the coin.
    j = tuple((a.C*(weight(psi[r][0])-weight(psi[i][2])),
               a.C*(weight(psi[u][1])-weight(psi[i][3])))
              for i, (r, u, _, _) in enumerate(m.hops))
    b = []
    for x, k in zip(old.b, curl(m, old.e), strict=True):
        update, rem = divmod(f*k, 4)
        require(not rem, "Faraday divisibility")
        b.append(f*x-update)
    e = tuple(tuple(f*old.e[i][d] + force[d] - (0 if a.mode == 1 else j[i][d])
                    for d in range(2)) for i, force in enumerate(adjoint(m, b)))
    new = Slice(a, old.t+1, old.L*M, e, tuple(b), tuple((f*x, f*y) for x, y in h), psi)
    new.audit(profiles=profiles)
    audit_step(old, new, j)
    return new, j
