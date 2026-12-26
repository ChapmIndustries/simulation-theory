"""Independent scalar CoupledBlock v0.2. Only the four contract texts define it.

EM planes are lists of list rows. Stored walk data and beta are dense tuples
of tuple rows. Maps use (x,y) keys. A route selects input labels in output
order E,N,W,S. Roots are raw bytes. transition() also returns link receipts.
"""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import blake2b
from struct import pack

M = 1 << 32
PLASMA = 0x454D0002
LO, HI, UMAX = -(1 << 63), (1 << 63) - 1, (1 << 64) - 1
ID = (0, 1, 2, 3)
EMPTY = ((0, 0),) * 4


def _need(ok, message):
    if not ok:
        raise ValueError(message)


def _int(v, lo=LO, hi=HI):
    if type(v) is not int:
        raise TypeError("plain integer required")
    if not lo <= v <= hi:
        raise OverflowError((v, lo, hi))
    return v


def _seq(v, n, kind=tuple):
    _need(type(v) is kind and len(v) == n, "invalid sequence")
    return v


def _flat(a, w, h, kind=tuple, lo=LO, hi=HI):
    return tuple(_int(v, lo, hi) for row in _seq(a, h, kind)
                 for v in _seq(row, w, kind))


def _rows(values, w, kind=tuple):
    return kind(kind(values[i:i+w]) for i in range(0, len(values), w))


def _index(key, w, h):
    x, y = _seq(key, 2)
    return _int(y, 0, h-1) * w + _int(x, 0, w-1)


@lru_cache(maxsize=16)
def _adj(w, h):
    return tuple((y*w + (x+1) % w, ((y+1) % h)*w + x,
                  y*w + (x-1) % w, ((y-1) % h)*w + x)
                 for y in range(h) for x in range(w))


def _curl(x, y, adj):
    return tuple(x[i] + y[r] - x[u] - y[i]
                 for i, (r, u, _, _) in enumerate(adj))


def _div(x, y, adj):
    return tuple(x[i] - x[l] + y[i] - y[d]
                 for i, (_, _, l, d) in enumerate(adj))


def _lift(b, w, h):
    ax, ay = [0] * len(b), [0] * len(b)
    for y in range(h):
        for i in range(y*w + 1, (y+1)*w):
            ay[i] = (ay[i-1] + b[i-1]) % 4
    for i in range(w-1, (h-1)*w, w):
        ax[i+w] = (ax[i] - ay[i] - b[i]) % 4
    # The checkpoint validator checks all faces, including the last.
    return _rows(ax, w), _rows(ay, w)


def _norm(z):
    return z[0]*z[0] + z[1]*z[1]


def _weight(site):
    return sum(map(_norm, site))


def _site(site):
    for z in _seq(site, 4):
        for part in _seq(z, 2):
            _int(part, -HI, HI)
    return site


def _phase(z, a):
    x, y = z
    return ((x, y), (-y, x), (-x, -y), (y, -x))[a % 4]


def _coin(site, a, mix):
    s = [_phase(z, a) for z in site]
    if mix:
        for d in (0, 2):
            (x, y), (u, v) = s[d:d+2]
            s[d], s[d+1] = (x+u, y+v), (x-u, y-v)
    return s


def _scale(k, m):
    if k == 0:
        return 0
    _need(m < 64, "nonintegral charge scale")
    unit, remainder = divmod(k, 1 << m)
    _need(remainder == 0, "nonintegral charge scale")
    return unit


def _density(ions, adj):
    return tuple(tuple(min(ions[i], ions[nb[d]]) for i, nb in enumerate(adj))
                 for d in (0, 1))


@dataclass
class EM:
    w: int
    h: int
    tick: int
    ex: list
    ey: list
    bz: list
    pos: list
    neg: list
    px: list
    py: list
    ruleset: int = PLASMA

    @classmethod
    def blank(cls, w, h):
        _int(w, 3, UMAX)
        _int(h, 3, UMAX)
        return cls(w, h, 0, *([[0]*w for _ in range(h)] for _ in range(7)))

    def snapshot(self):
        _int(self.w, 3, UMAX)
        _int(self.h, 3, UMAX)
        _int(self.tick, 0, UMAX)
        _int(self.ruleset, PLASMA, PLASMA)
        fields = self.ex, self.ey, self.bz, self.pos, self.neg, self.px, self.py
        grids = tuple(_flat(a, self.w, self.h, list) for a in fields)
        ions, electrons = grids[3:5]
        _need(min(ions) >= 0 and max(ions) <= M and min(electrons) >= 0, "counts")
        for n, p in zip(_density(ions, _adj(self.w, self.h)), grids[5:]):
            _need(all(v or not z for v, z in zip(n, p)), "inactive momentum")
        return grids


@dataclass(frozen=True, slots=True)
class Walk:
    q: int
    tick: int
    m: int
    n0: int
    links: tuple
    cells: tuple


@dataclass(frozen=True, slots=True)
class Layer:
    mix: bool = False
    routes: dict | None = None

    def table(self, w, h):
        _need(type(self.mix) is bool, "mix bit")
        routes = {} if self.routes is None else self.routes
        _need(type(routes) is dict, "route map")
        out = [ID] * (w*h)
        for xy, perm in routes.items():
            p = tuple(_int(d, 0, 3) for d in _seq(perm, 4))
            _need(len(set(p)) == 4, "route is not a permutation")
            out[_index(xy, w, h)] = p
        return out


@dataclass(frozen=True, slots=True)
class Receipt:
    current: tuple  # (Jx,Jy), each a tuple of rows
    flux: tuple     # (Fx,Fy)
    walk_work: int
    plasma_work: int


def _send(sites, q, adj, links, tau, mix, routes, scale):
    """Scatter both charge and amplitude from the sender, before gathering."""
    incoming = [[None]*4 for _ in sites]
    j = [[0]*len(sites) for _ in range(2)]
    for i, nbr in enumerate(adj):
        coin = _coin(sites[i], q*tau[i], mix)
        for d, dst in enumerate(nbr):
            axis = d % 2
            owner, sign = (i, 1) if d < 2 else (dst, -1)
            z = coin[routes[i][d]]
            j[axis][owner] += sign * scale * _norm(z)
            incoming[dst][d] = _phase(z, q*sign*links[axis][owner])
    return tuple(map(tuple, incoming)), j


def _nearest(product):
    a, b = divmod(abs(product), M)
    a += int(2*b > M or (2*b == M and a % 2 == 1))
    return -a if product < 0 else a


def _plasma(grids, adj, density):
    """One old-stock budget per donor, no reuse of incoming tokens."""
    impulse, requests = [], []
    for e, p, n in zip(grids[:2], grids[5:], density):
        kicked = tuple(v-z if count else 0 for v, z, count in zip(p, e, n))
        impulse.append(kicked)
        requests.append(tuple(_nearest(c*v) for c, v in zip(n, kicked)))
    flux = [[0]*len(adj) for _ in range(2)]
    for i, (_, _, left, down) in enumerate(adj):
        budget = grids[4][i]
        for axis, owner, sign in ((0, i, 1), (1, i, 1), (0, left, -1), (1, down, -1)):
            ask = sign*requests[axis][owner]
            if ask > 0:
                grant = min(budget, ask)
                flux[axis][owner] = sign*grant
                budget -= grant
    return impulse, flux


def _energy(g, adj, density):
    ex, ey, b = g[:3]
    field = sum(x*x + y*y + z*(4*z-c)
                for x, y, z, c in zip(ex, ey, b, _curl(ex, ey, adj)))
    return M*field + sum(n*v*(v-e) for d in (0, 1)
                         for n, v, e in zip(density[d], g[5+d], g[d]))


def _audit_work(old, new, adj, density, j, f):
    walk = plasma = 0
    for d in (0, 1):
        for i, n in enumerate(density[d]):
            e = old[d][i]
            p1 = new[5+d][i]
            _need(not n or p1 + e == old[5+d][i], "impulse")
            pair = e + new[d][i]
            walk -= M * pair * j[d][i]
            plasma += pair * (M*f[d][i] - n*p1)
    delta = _energy(new, adj, density) - _energy(old, adj, density)
    _need(walk + plasma == delta, "signed work")
    return walk, plasma


@dataclass(frozen=True, slots=True, init=False)
class BackreactingBlock:
    w: int
    h: int
    walk: Walk
    units: int
    background: tuple
    _g: tuple

    def __init__(self, em, walk, units, background):
        _need(type(em) is EM and type(walk) is Walk, "checkpoint types")
        grids = em.snapshot()
        w, h = em.w, em.h
        adj = _adj(w, h)
        _int(walk.q)
        _need(_int(walk.tick, 0, UMAX) == em.tick, "clock skew")
        _int(walk.m, 0, walk.tick)
        _int(walk.n0, 1, UMAX)
        k = _scale(_int(units), walk.m)
        ax, ay = (_flat(p, w, h, tuple, 0, 3) for p in _seq(walk.links, 2))
        _need(all((v-b) % 4 == 0 for v, b in zip(_curl(ax, ay, adj), grids[2])),
              "magnetic curl")
        weights = tuple(_weight(_site(s)) for row in _seq(walk.cells, h)
                        for s in _seq(row, w))
        total = sum(weights)
        # Bound the shift before evaluating it on untrusted uint64 headers.
        _need(total.bit_length() == walk.n0.bit_length() + walk.m and
              total == walk.n0 << walk.m, "raw norm")
        _need(k*total == units*walk.n0, "total walk charge")
        beta = _flat(background, w, h)
        _need(sum(beta) == -units*walk.n0, "background total")
        for b, a in zip(beta, weights):
            _need(b == 0 or (units != 0 and b % units == 0 and b*units < 0),
                  "invalid background entry")
            _need(em.tick != 0 or b == -units*a, "wrong injection")
        for name, value in (("w", w), ("h", h), ("walk", walk), ("units", units),
                            ("background", background), ("_g", grids)):
            object.__setattr__(self, name, value)
        _need(not any(any(row) for row in self.gauss_residuals()), "joint Gauss")

    @classmethod
    def start(cls, em, cells, charge=1, *, units, links=None):
        _need(type(em) is EM and type(cells) is dict, "injection types")
        g = em.snapshot()
        _need(em.tick == 0, "genesis only")
        _int(units)
        w, h = em.w, em.h
        if links is None:
            links = _lift(g[2], w, h)
        sites = [EMPTY]*(w*h)
        for xy, v in cells.items():
            sites[_index(xy, w, h)] = _site(v)
        weights = list(map(_weight, sites))
        walk = Walk(charge, 0, 0, sum(weights), links, _rows(sites, w))
        return cls(em, walk, units, _rows([-units*v for v in weights], w))

    @property
    def em(self):
        return EM(self.w, self.h, self.walk.tick,
                  *(_rows(g, self.w, list) for g in self._g))

    def gauss_residuals(self):
        div = _div(*self._g[:2], _adj(self.w, self.h))
        k = _scale(self.units, self.walk.m)
        beta = _flat(self.background, self.w, self.h)
        weights = (_weight(s) for row in self.walk.cells for s in row)
        return _rows([v - p + e - k*a - b for v, p, e, a, b in
                      zip(div, self._g[3], self._g[4], weights, beta)], self.w)

    def energy(self):
        adj = _adj(self.w, self.h)
        return _energy(self._g, adj, _density(self._g[3], adj))

    def step(self, layer, temporal=None):
        return self.transition(layer, temporal)[0]

    def transition(self, layer, temporal=None):
        w, h, old, g = self.w, self.h, self.walk, self._g
        adj = _adj(w, h)
        _need(type(layer) is Layer, "expected Layer")
        routes = layer.table(w, h)
        tau = (0,)*(w*h) if temporal is None else _flat(temporal, w, h, tuple, 0, 3)
        _need(all(e % 4 == 0 for a in g[:2] for e in a), "old E outside sector")
        b1 = tuple(b-c//4 for b, c in zip(g[2], _curl(*g[:2], adj)))
        a1 = []
        for d, plane in enumerate(old.links):
            a = _flat(plane, w, h, tuple, 0, 3)
            a1.append(tuple((a[i] - g[d][i]//4 + tau[nb[d]] - tau[i]) % 4
                            for i, nb in enumerate(adj)))

        m1 = old.m + int(layer.mix)
        k0, k1 = _scale(self.units, old.m), _scale(self.units, m1)
        sites = tuple(s for row in old.cells for s in row)
        arrived, j = _send(sites, old.q, adj, a1, tau, layer.mix, routes, k1)
        for s0, s1, out in zip(sites, arrived, _div(*j, adj)):
            _need(k1*_weight(s1) - k0*_weight(s0) + out == 0, "local continuity")

        n = _density(g[3], adj)
        p1, f = _plasma(g, adj, n)
        e1 = [[], []]
        for i, (_, _, left, down) in enumerate(adj):
            for d, curl_t in enumerate((b1[i]-b1[down], b1[left]-b1[i])):
                e1[d].append(g[d][i] + curl_t + f[d][i] - j[d][i])
        neg1 = [v-out for v, out in zip(g[4], _div(*f, adj))]
        tick = old.tick + 1
        em = EM(w, h, tick, *(_rows(v, w, list) for v in (*e1, b1, g[3], neg1, *p1)))
        walk = Walk(old.q, tick, m1, old.n0, tuple(_rows(v, w) for v in a1),
                    _rows(arrived, w))
        child = BackreactingBlock(em, walk, self.units, self.background)
        _need(child._g[3] == g[3] and sum(child._g[4]) == sum(g[4]), "tokens")
        _need((child.walk.tick, child.walk.m, child.walk.q, child.walk.n0,
               child.units, child.background) ==
              (old.tick+1, old.m+int(layer.mix), old.q, old.n0,
               self.units, self.background), "history")
        work = _audit_work(g, child._g, adj, n, j, f)
        return child, Receipt(tuple(_rows(v, w) for v in j),
                              tuple(_rows(v, w) for v in f), *work)

    def em_root(self):
        digest = blake2b(digest_size=32, person=b"st-em-root")
        digest.update(pack("<4Q", PLASMA, self.w, self.h, self.walk.tick))
        for a in self._g:
            digest.update(pack(f"<{len(a)}q", *a))
        return digest.digest()

    def v01_root(self):
        old = self.walk
        digest = blake2b(self.em_root(), digest_size=32, person=b"st-coupled-v01")
        digest.update(pack("<qQQQ", old.q, old.tick, old.m, old.n0))
        ax, ay = old.links
        for y, row in enumerate(old.cells):
            for x, site in enumerate(row):
                digest.update(pack("<BB8q", ax[y][x], ay[y][x],
                                   *(v for pair in site for v in pair)))
        return digest.digest()

    def state_root(self):
        digest = blake2b(self.v01_root(), digest_size=32, person=b"st-coupled-v02")
        digest.update(pack("<q", self.units))
        for row in self.background:
            digest.update(pack(f"<{self.w}q", *row))
        return digest.digest()
