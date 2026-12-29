"""NB: independent XB-12 reference from CONTRACT_WalkReaction.md.

Array layout is (y,x,...). A pair of arrays denotes east and north links.
All state numerators are Python integers, including NumPy object arrays.
Only the equations read local data. Checks and readouts never drive a cell.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import isqrt

import numpy as np


def require(condition, label):
    if not np.all(condition):
        raise ArithmeticError(label)


def east(f):
    return np.roll(f, -1, axis=1)


def north(f):
    return np.roll(f, -1, axis=0)


def west(f):
    return np.roll(f, 1, axis=1)


def south(f):
    return np.roll(f, 1, axis=0)


def curl(x, y):
    return east(y) - y - north(x) + x


def adj(b):
    return b - south(b), west(b) - b


def div(x, y):
    return x - west(x) + y - south(y)


def total(f):
    return f.sum(axis=(0, 1))


def field(E, b, mul):
    """4 H and doubled field momentum, all at the square of the divisor."""
    x, y = E
    h4 = 2 * total(mul(x, x) + mul(y, y) + mul(b, 4*b - curl(x, y)))
    px = 4 * total(mul(b, y + east(y)))
    py = -4 * total(mul(b, x + north(x)))
    return h4, np.array([px, py], object)


def loads(E, rho, b1, J, scale, mul):
    """Per-tail L, in new squared units."""
    x, y = E
    i, j = J
    lx = scale**2 * mul(x, rho + east(rho)) + 4*mul(b1, j + east(j))
    ly = scale**2 * mul(y, rho + north(rho)) - 4*mul(b1, i + north(i))
    return np.stack((lx, ly), axis=2)


def cut(Eplus, b1, radius, mul):
    """4 times one signed increment. Index opposite sides periodically."""
    x, y = Eplus
    ny, nx = b1.shape[:2]
    r = radius
    ys = (ny//2 + np.arange(-r, r)) % ny
    xs = (nx//2 + np.arange(-r, r)) % nx
    ans = 0
    for sign in (1, -1):
        i, j = (nx//2 + sign*r) % nx, (ny//2 + sign*r) % ny
        ans += sign * mul(y[ys, i], b1[ys, i] + b1[ys, i-1]).sum(axis=0)
        ans -= sign * mul(x[j, xs], b1[j, xs] + b1[j-1, xs]).sum(axis=0)
    return ans


def times(x, y):
    return x * y


@dataclass(frozen=True)
class Dipole:
    guide: int
    g: int
    t: int
    d: int
    z: np.ndarray
    v: np.ndarray
    E: tuple
    b: np.ndarray
    rho: np.ndarray
    mount: np.ndarray
    flux4: dict

    @classmethod
    def cold(cls, width, guide, g, radii=()):
        if type(g) is not int or type(guide) is not int:
            raise TypeError("integer launch parameters")
        def zero():
            return np.zeros((width, width), object)
        return cls(guide, g, 0, 1, np.zeros(2, object), np.array([1, 0], object),
                   (zero(), zero()), zero(), zero(), np.zeros(2, object),
                   {r: 0 for r in radii})

    def step(self):
        """Return the next value and an audit record. No in-place update."""
        d, g, v, (x, y) = self.d, self.g, self.v, self.E
        o = tuple(n//2 for n in x.shape)
        b4 = 4*self.b - curl(x, y)
        ex, ey = adj(b4)
        ell = (256*(d*d - v@v)) // (d*d)
        a, c = 256*(256 + g*g), self.guide*(512 + ell)
        det = a*a + c*c
        scale = 4*det
        newd = d*scale
        rx = 1024*v[0] + g*(8*x[o] + ex[o])
        ry = 1024*v[1] + g*(8*y[o] + ey[o])
        u = np.array([256*(a*rx - c*ry), 256*(c*rx + a*ry)], object)
        z1, v1 = self.z*scale + u, 2*u - v*scale
        b1 = b4*det
        J = (np.zeros_like(x), np.zeros_like(y))
        J[0][o], J[1][o] = g*u
        E1 = ((4*x + ex)*det - J[0], (4*y + ey)*det - J[1])
        rho1 = self.rho*scale - div(*J)
        L = loads(self.E, self.rho, b1, J, scale, times)
        pivot = 128*(v1 - scale*v)
        support = self.mount*scale**2 + total(L) - pivot*newd
        plus = (E1[0] + x*scale, E1[1] + y*scale)
        W2 = g*(u[0]*plus[0][o] + u[1]*plus[1][o])
        flux = {r: f*scale**2 + cut(plus, b1, r, times)
                for r, f in self.flux4.items()}
        child = Dipole(self.guide, g, self.t+1, newd, z1, v1, E1, b1, rho1,
                       support, flux)

        # Direct readouts, independent of the work and impulse receipts.
        h4, pf = field(E1, b1, times)
        k = 32*(v1@v1)
        require(div(*E1) == rho1, "D Gauss")
        charges = (np.zeros_like(x), np.zeros_like(y))
        charges[0][o], charges[1][o] = g*z1
        require(rho1 == -div(*charges), "D polarization")
        require(h4 + 4*k == 128*newd**2, "D energy")
        require(2*k - 64*scale**2*(v@v) == W2, "D work")
        require(pf + support + 128*v1*newd == [128*newd**2, 0], "D momentum")
        return child, dict(ell=ell, u=u, J=J, L=L, W2=W2, H4=h4, K=k, PF=pf)


# Native complex arrays store h=q/2 coefficients. Real arrays store only the
# independent first r=h/2 in the basis 1, z^k + z^(-k) for 1<=k<r.
def norm(z):
    h = z.shape[-1]
    out = [(z*z).sum(axis=-1)]
    for k in range(1, h//2):
        lo = (z[..., :-k]*z[..., k:]).sum(axis=-1)
        hi = (z[..., :k]*z[..., -k:]).sum(axis=-1)
        out.append(lo - hi)
    return np.stack(out, axis=-1)


def realprod(x, y):
    r = x.shape[-1]
    terms = [x[..., 0]*y[..., 0]]
    terms.extend(x[..., 0]*y[..., k] + y[..., 0]*x[..., k] for k in range(1, r))
    for i in range(1, r):
        for j in range(1, i+1):
            v = x[..., i]*y[..., j]
            if i != j:
                v = v + x[..., j]*y[..., i]
            terms[i-j] += v if i != j else 2*v
            k = i + j
            if k < r:
                terms[k] += v
            elif k > r:
                terms[2*r-k] -= v
    return np.stack(terms, axis=-1)


@lru_cache(maxsize=None)
def cos_bounds(r, bits):
    """Enclose 2cos(k*pi/(2r)) by dyadics via half-angle and recurrence."""
    unit = 1 << bits
    lo = hi = 0
    for _ in range(r.bit_length()-1):
        lo = isqrt((2*unit + lo)*unit)
        hi = isqrt((2*unit + hi)*unit) + 1
    seq = [(2*unit, 2*unit), (lo, hi)]
    for k in range(2, r):
        # cos is positive in the stored range
        l, u = seq[-1]
        seq.append((max(0, lo*l//unit - seq[-2][1]),
                    (hi*u + unit-1)//unit - seq[-2][0]))
    return tuple(seq[:r])


def nearest(row, d, tie):
    x = row[0]
    if not any(row[1:]):
        n, rem = divmod(x, d)
        if 2*rem != d:
            return n + int(2*rem > d)
        return n + {"even": n % 2, "up": 1, "down": 0,
                    "away": int(x > 0), "zero": int(x < 0)}[tie]
    # In this power-of-two basis an irrational component precludes a tie.
    bits = 48
    while True:
        lo = hi = x << bits
        for coeff, (a, b) in zip(row[1:], cos_bounds(len(row), bits)[1:]):
            lo += coeff*(a if coeff > 0 else b)
            hi += coeff*(b if coeff > 0 else a)
        unit = d << bits
        low = (2*lo + unit)//(2*unit)
        if low == (2*hi + unit)//(2*unit):
            return low
        bits *= 2


def quantize(a, d, gain, tie):
    data = (a*gain).reshape(-1, a.shape[-1])
    return np.array([nearest(row, d, tie) for row in data], object).reshape(a.shape[:2])


def phase(z, powers):
    h = z.shape[-1]
    j = np.arange(h) - np.asarray(powers, dtype=np.int64)[..., None]
    p = np.take_along_axis(z, j % h, axis=-1)
    return np.where((j//h) % 2, -p, p)


def coin(psi):
    return psi.sum(axis=2, keepdims=True) - 2*psi


def flip(psi, links):
    # ENWS slots. Opposite reads traverse the conjugate link.
    x, y = links
    return np.stack((phase(east(psi[:, :, 2]), -x),
                     phase(north(psi[:, :, 3]), -y),
                     west(phase(psi[:, :, 0], x)),
                     south(phase(psi[:, :, 1], y))), axis=2)


def mechanics(psi, links):
    chi = flip(coin(psi), links) - coin(flip(psi, links))
    return 64*norm(chi).sum(axis=2)


def oriented(port):
    return np.stack((port[:, :, 0] - port[:, :, 2],
                     port[:, :, 1] - port[:, :, 3]), axis=2)


def matter(psi, d):
    density = norm(psi)
    n = total(density.sum(axis=2))
    require(n[0] == d and not any(n[1:]), "N norm")
    return density.sum(axis=2), -2*oriented(density)


@dataclass(frozen=True)
class Law:
    """Explicit XB-9 conventions missing from the addendum, fixed at launch."""
    bias: tuple
    charge: int = 4
    funded: bool = True
    kick: int = -1             # a' = a + kick*E/4
    gain: int = 1              # signed counts per unit a
    tie: str = "even"


@dataclass(frozen=True)
class Native:
    law: Law
    t: int
    psi: np.ndarray
    d: int
    links: tuple
    a: tuple
    E: tuple
    b: np.ndarray
    rho: np.ndarray
    fixed: np.ndarray
    m: np.ndarray
    bank: np.ndarray
    mount: np.ndarray
    work4: np.ndarray
    flux4: dict

    @classmethod
    def cold(cls, psi, d, law, radii=()):
        h = psi.shape[-1]
        if h < 2 or h & (h-1) or law.charge not in (0, 4) or d <= 0:
            raise ValueError("native launch")
        psi = np.asarray(psi, object).copy()
        n, _ = matter(psi, d)
        z = np.zeros_like(n)
        links = tuple(np.asarray(i, object) % (2*h) for i in law.bias)
        m = mechanics(psi, links)
        return cls(law, 0, psi, d, links, (z, z), (z, z), z, z, -law.charge*n,
                   m, z, np.zeros((2, h//2), object), z,
                   {r: np.zeros(h//2, object) for r in radii})

    def step(self):
        """Propose, audit and atomically accept or reject at the same sites."""
        if self.t >= 124:
            raise ValueError("credit horizon")
        law, psi, d = self.law, self.psi, 4*self.d
        q = 2*psi.shape[-1]
        a = tuple(4*p + law.kick*e for p, e in zip(self.a, self.E))
        b = 4*self.b - curl(*self.E)
        links = tuple((bias + quantize(p, d, law.gain, law.tie)) % q
                      for bias, p in zip(law.bias, a))
        switched = mechanics(psi, links)
        out = coin(psi)
        streams = norm(out)
        f = (streams[:, :, 0] - east(streams[:, :, 2]),
             streams[:, :, 1] - north(streams[:, :, 3]))
        J = tuple(law.charge*i for i in f)
        p1 = flip(out, links)
        m = mechanics(p1, links)
        E = tuple(4*e + c - j for e, c, j in zip(self.E, adj(b), J))
        rho = 4*self.rho - div(*J)
        fixed = 4*self.fixed
        plus = tuple(e1 + 4*e for e1, e in zip(E, self.E))
        w4 = 2*(realprod(J[0], plus[0]) + realprod(J[1], plus[1]))
        delta = w4 - 4*d*(switched - self.m)
        bank = 16*self.bank + delta
        L = loads(self.E, self.rho, b, J, 4, realprod)
        _, oldp = matter(psi, self.d)
        impulse = 2*oriented(streams) - 4*oldp
        mount = 16*self.mount + total(L - d*impulse)
        flux = {r: 16*v + cut(plus, b, r, realprod) for r, v in self.flux4.items()}
        candidate = Native(law, self.t+1, p1, d, links, a, E, b, rho, fixed, m,
                           bank, mount, 16*self.work4 + w4, flux)

        n, newp = matter(p1, d)
        h4, pf = field(E, b, realprod)
        oldh, oldpf = field(self.E, self.b, realprod)
        require(div(*E) == rho, "N Gauss")
        require(rho == law.charge*n + fixed, "N continuity")
        require(total(m) == 4*total(switched), "N transported M")
        require(h4 + total(w4) == 16*oldh, "N work")
        require(d*total(m) + h4 + total(bank)
                == 16*(self.d*total(self.m) + oldh + total(self.bank)), "N energy")
        require(total(newp) == 2*np.stack([total(i) for i in f]), "N crossings")
        require(total(newp) == total(4*oldp + impulse), "N coin")
        require(pf + mount + d*total(newp)
                == 16*(oldpf + self.mount + self.d*total(oldp)), "N momentum")
        admitted = law.funded or not np.any(delta)
        audit = dict(accepted=admitted, candidate=candidate, J=J, W4=w4, L=L,
                     impulse=impulse, H4=h4, PF=pf, PM=total(newp), switched=switched,
                     delta=delta)
        return (candidate if admitted else self), audit
