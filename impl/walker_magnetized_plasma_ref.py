"""Independent XB-11 reference. Site-major y,x, then port/axis, then power.

Only prepared states. A launch has shape (rows,N,4,2), real/imaginary.
All evolving coefficients are arbitrary-precision integers. Geometry and
permutation indices fit machine integers. There is no simulator dependency.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import isqrt

import numpy as np


def check(ok, what):
    if not np.all(ok):
        raise ArithmeticError(what)


def ahead(a, axis):
    return np.roll(a, -1, axis=1-axis)


def behind(a, axis):
    return np.roll(a, 1, axis=1-axis)


def curl(a):
    x, y = a[:, :, 0], a[:, :, 1]
    return ahead(y, 0) - y - ahead(x, 1) + x


def adjoint(b):
    return np.stack((b - behind(b, 1), behind(b, 0) - b), axis=2)


def div(a):
    x, y = a[:, :, 0], a[:, :, 1]
    return x - behind(x, 0) + y - behind(y, 1)


@lru_cache(maxsize=16)
def enclosures(bits):
    # Consecutive dyadics bracketing sqrt(2+sqrt(2)), sqrt(2),
    # sqrt(2-sqrt(2)). Both outer radicals are irrational.
    s = 1 << bits
    r = isqrt(2*s**4)
    return isqrt(2*s*s+r), isqrt(2*s*s), isqrt(2*s*s-r-1)


def nearest(v, den):
    """Round a real-basis value / den to an integer, ties to even."""
    c, a, b, d = v
    if a == b == d == 0:
        q, r = divmod(c, den)
        return q + int(2*r > den or (2*r == den and q % 2))
    bits = 32
    while True:
        x, y, z = enclosures(bits)
        mid = (c << bits) + a*x + b*y + d*z
        lo = mid + min(a, 0) + min(b, 0) + min(d, 0)
        hi = mid + max(a, 0) + max(b, 0) + max(d, 0)
        scale = den << bits
        lower = (2*lo+scale) // (2*scale)
        upper = (2*hi+scale) // (2*scale)
        if lower == upper:
            return lower
        bits *= 2


def phases(a, den, bias):
    shifts = np.fromiter((nearest(v, den) % 16 for v in a.reshape(-1, 4)),
                         dtype=np.int64, count=a.size//4)
    return (shifts.reshape(bias.shape) + bias) % 16


def twist(z, powers):
    """Multiply by zeta^powers without products of algebraic numbers."""
    src = np.arange(8) - powers[..., None]
    return np.take_along_axis(z, src % 8, axis=-1) * (1 - 2*((src//8) % 2))


def weights(z):
    # Sum the unordered pairs with each positive separation. Separations
    # 5..7 contribute with a minus sign, separation four contributes zero.
    out = np.empty(z.shape[:-1] + (4,), dtype=object)
    out[..., 0] = (z*z).sum(axis=-1)
    for j in (1, 2, 3):
        out[..., j] = ((z[..., j:]*z[..., :-j]).sum(axis=-1)
                       - (z[..., :j]*z[..., -j:]).sum(axis=-1))
    return out


def price(old, hopped):
    # Coefficients at exponents 1..7 of sum conjugate(old)*hopped.
    g = old.reshape(-1, 8).T @ hopped.reshape(-1, 8)
    v = [0] + [g.trace(offset=j)-g.trace(offset=j-8) for j in range(1, 8)]
    return np.array([-v[4-j]-v[4+j] for j in range(4)], dtype=object)


def hop(z, link, previous):
    """Return twice the new spinor in old units and 4d times switch.

    For a switch scatter only the two departures on that physical link.
    Contract their phase differences directly at the two destination ports.
    """
    coin = z.sum(axis=2, keepdims=True) - 2*z
    dest = np.empty_like(z)
    delta = np.zeros(4, dtype=object)
    for i in (0, 1):
        step = link[..., i]
        fwd = coin[:, :, i]
        rev = ahead(coin[:, :, i+2], i)
        dest[:, :, i+2] = behind(twist(fwd, step), i)
        dest[:, :, i] = twist(rev, -step)
        if previous is None:
            continue
        before = previous[..., i]
        mask = step != before
        if mask.any():
            a, b = step[mask], before[mask]
            pos, neg = fwd[mask], rev[mask]
            delta += price(ahead(z[:, :, i+2], i)[mask],
                           twist(pos, a) - twist(pos, b))
            delta += price(z[:, :, i][mask],
                           twist(neg, -a) - twist(neg, -b))
    return dest, delta


def dot(a, b):
    """Sum real-ring products over matching spatial and component indices."""
    g = a.reshape(-1, 4).T @ b.reshape(-1, 4)
    h = g + g.T
    return np.array([2*g.trace()-g[0, 0],
                     h[0, 1]+h[1, 2]+h[2, 3],
                     h[0, 2]+g[1, 1]-g[3, 3]+h[1, 3],
                     h[0, 3]+h[1, 2]-h[2, 3]], dtype=object)


@dataclass(frozen=True)
class Box:
    n: int
    axial: bool
    start: int
    width: int
    inv_u: int
    m: int

    def __post_init__(self):
        if any(type(v) is not int for v in
               (self.n, self.start, self.width, self.inv_u, self.m)):
            raise TypeError("integer box")
        if self.n <= 0 or self.n % 16 or self.inv_u not in (4, 8):
            raise ValueError("grid or density")
        if self.m not in (-8, -4, 0, 4, 8):
            raise ValueError("guide")
        if not 0 <= self.width <= self.n:
            raise ValueError("interval")
        if not -self.n//2 <= self.start < self.n//2:
            raise ValueError("layer")

    @property
    def f(self):
        return self.inv_u * (1 + self.m**2)

    @property
    def repeat(self):
        return self.n if self.axial else 1

    def geometry(self):
        y, x = np.indices((self.n//self.repeat, self.n)) - self.n//2
        layer = x if self.axial else x+y
        inside = (layer-self.start) % self.n < self.width
        active = np.stack([inside & ahead(inside, i) for i in (0, 1)], axis=2)
        return active, np.stack([0*x, x % 16], axis=2)


def turn(a):
    return np.stack((-a[:, :, 1], a[:, :, 0]), axis=2)


def kick(box, active, p, e):
    """Solve for the midpoint sum first. Units on exit are D'."""
    pair = active.all(axis=2)
    f, m = box.f, box.m
    out = f * (p-e)
    out[~active] = 0
    if m and pair.any():
        v = 2*p - e
        total = box.inv_u * m * (m*v + turn(v))
        out[pair] = total[pair] - f*p[pair]

    impulse, both = out - f*(p-e), out + f*p
    if m:
        check(m*impulse[pair] == turn(both)[pair], "midpoint")
    else:
        check(impulse[pair] == 0, "ordinary paired kick")
    check(impulse[active & ~pair[..., None]] == 0, "unpaired kick")
    # At each pair, test the full polynomial, without reduction or
    # summation over sites. Zero factors may be skipped.
    live = pair & (impulse != 0).any(axis=(2, 3))
    if live.any():
        x, y = impulse[live], both[live]
        raw = np.zeros((len(x), 7), dtype=object)
        for j in range(4):
            raw[:, j:j+4] += (x[:, 0, j, None]*y[:, 0]
                               + x[:, 1, j, None]*y[:, 1])
        check(raw == 0, "guide work")
    check(out % box.inv_u == 0, "flux divisibility")
    return out


@dataclass(frozen=True)
class Slice:
    box: Box
    tick: int
    d: int
    D: int
    active: np.ndarray
    bias: np.ndarray
    psi: np.ndarray
    rho: np.ndarray
    beta: np.ndarray
    j: np.ndarray
    links: np.ndarray
    e: np.ndarray
    b: np.ndarray
    a: np.ndarray
    p: np.ndarray
    c: np.ndarray
    k: np.ndarray
    support: np.ndarray
    initial: np.ndarray

    @classmethod
    def prepare(cls, box, launch):
        active, bias = box.geometry()
        data = np.asarray(launch, dtype=object)
        if data.shape != active.shape[:2] + (4, 2):
            raise ValueError("expected y,x,port,real/imaginary")
        if any(type(x) is not int for x in data.flat):
            raise TypeError("Gaussian integer launch")
        z = np.zeros(data.shape[:-1] + (8,), dtype=object)
        z[..., ::4] = data
        d = box.repeat * (data*data).sum()
        if not d:
            raise ValueError("empty launch")
        rho = 4 * weights(z).sum(axis=2)
        vector = np.zeros(active.shape + (4,), dtype=object)
        scalar = np.zeros_like(rho)
        nxt, _ = hop(z, bias, None)
        k = box.repeat * price(z, nxt)
        state = cls(box, 0, d, d, active, bias, z, rho, -rho, vector.copy(),
                    bias.copy(), vector.copy(), scalar, vector.copy(),
                    vector.copy(), scalar.copy(), k, k*0, 4*d*k)
        state.audit()
        return state

    def accounts(self):
        """All balances in units of 1/(16 D^2), including both kinetic parts."""
        r = 8*self.box.repeat
        field = r*(dot(self.e, self.e) + dot(self.b, 4*self.b-curl(self.e)))
        kin = (r//self.box.inv_u)*dot(self.p, self.p)
        correction = -(r//self.box.inv_u)*dot(self.p, self.e)
        walk = (4*self.D**2//self.d)*self.k
        return dict(field=field, square=kin, stagger=correction, walk=walk,
                    support=self.support, plasma=kin+correction,
                    total=walk+self.support+field+kin+correction)

    def audit(self):
        check(self.box.repeat*self.rho.sum(axis=(0, 1)) == [4*self.d, 0, 0, 0],
              "norm")
        check(self.D % self.d == 0, "divisors")
        check(div(self.e) == (self.D//self.d)*(self.rho+self.beta)+self.c,
              "Gauss")
        check(curl(self.a) == self.b, "flux")
        check(self.b.sum(axis=(0, 1)) == 0, "net flux")
        check(self.c.sum(axis=(0, 1)) == 0, "net plasma charge")
        check(self.p[~self.active] == 0, "closed link")
        for v in self.p, self.c:
            check(64*abs(v).sum(axis=-1) < (self.D << 32), "stock")
        check(self.accounts()["total"] == self.initial, "energy")

    def step(self):
        f, r = self.box.f, self.box.repeat
        D, d = f*self.D, 4*self.d
        a = (f//4)*(4*self.a-self.e)
        b = (f//4)*(4*self.b-curl(self.e))
        links = phases(a, D, self.bias)
        psi, change = hop(self.psi, links, self.links)
        w = weights(psi)
        rho = 4*w.sum(axis=2)
        j = 4*np.stack([ahead(w[:, :, i+2], i)-w[:, :, i]
                        for i in (0, 1)], axis=2)
        check(rho - 4*self.rho == -div(j), "walker continuity")
        p = kick(self.box, self.active, self.p, self.e)
        flow = p//self.box.inv_u
        e = f*self.e + adjoint(b) - (D//d)*j + flow
        c = f*self.c + div(flow)

        # K' from unitarity. The switch only uses changed crossings.
        k = 4*r*price(self.psi, psi)
        switch = 4*r*change
        check(k-4*self.k == switch, "switch")
        work = (8*r*(D//d))*dot(j, f*self.e+e)
        s = f*f*self.support + work - (4*D**2//d)*switch
        new = Slice(self.box, self.tick+1, d, D, self.active, self.bias,
                    psi, rho, 4*self.beta, j, links, e, b, a, p, c, k, s,
                    f*f*self.initial)
        new.audit()
        return new
