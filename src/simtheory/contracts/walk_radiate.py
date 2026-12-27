"""XB-9. A turning walk and vacuum Yee links on one periodic mesh.

Integer spinors use powers 0..q/2-1 of z, z^(q/2)=-1. A real quantity
uses only q/4 entries, c[0]+sum c[k](z^k+z^-k) for k>0.
Time and validation are separate from the neighbour maps below.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from math import isqrt

import numpy as np

from .lattice_em import DIRS
from .walk_magnetic import G, mix
from .walk_waves import integers, require

RULE = 0x52500008


def rot(a, phase):
    """Signed coefficient permutation for each local root of unity."""
    d = a.shape[-1]
    j = np.arange(d) - np.asarray(phase, dtype=int)[..., None] % (2 * d)
    b = np.take_along_axis(a, j % d, axis=-1)
    mask = np.broadcast_to((j % (2 * d)) >= d, b.shape)
    b[mask] = -b[mask]
    return b


def weights(psi):
    """Exact |psi|^2 at each port by negacyclic autocorrelation."""
    d = psi.shape[-1]
    a = psi.reshape(-1, 1, d)
    b = np.concatenate((a, -a), axis=-1).transpose(0, 2, 1)
    out = np.empty((len(a), d // 2), dtype=object)
    for k in range(d // 2):
        out[:, k] = (a @ b[:, k : k + d]).ravel()
    return out.reshape(*psi.shape[:-1], d // 2)


def contract(x, y):
    # Tiling avoids repeatedly traversing entire strided object arrays.
    n, d = x.shape
    out = np.zeros((d, d), dtype=object)
    for i in range(0, n, 512):
        out += x[i : i + 512].T.copy() @ y[i : i + 512].T.copy().T
    return out


def correlation(a, b):
    """Full coefficient vector of sum conjugate(a)*b."""
    d = a.shape[-1]
    x = a.reshape(-1, d)
    y = b.reshape(-1, d)
    v = contract(x, y)
    return np.array([v.trace(k) - v.trace(k - d) for k in range(d)], dtype=object)


def parts(v):
    """Return 2 Re(v) and -2 Im(v) as real coefficient vectors."""
    h = len(v) // 2

    def real(x):
        return x[:h] - np.r_[-x[0], x[:h:-1]]

    return real(v), real(np.r_[-v[h:], v[:h]])


def dot(a, b):
    """Sum of products in the real subring. Expand only after contraction."""
    h = a.shape[-1]
    m = contract(a.reshape(-1, h), b.reshape(-1, h))
    out = np.zeros(h, dtype=object)
    for i, j in np.ndindex(m.shape):
        v = m[i, j]
        if i == 0 or j == 0:
            out[i + j] += v
            continue
        # (z^i+z^-i)(z^j+z^-j) gives the sum and difference cosines.
        out[abs(i - j)] += (2 if i == j else 1) * v
        if i + j < h:
            out[i + j] += v
        if i + j > h:
            out[2 * h - i - j] -= v
    return out


@cache
def cosine(k, q, bits):
    """Outward integer bounds on 2^bits cos(2 pi k/q)."""
    u = 1 << bits
    if k == 0:
        return u, u
    if k == q // 4:
        return 0, 0
    if k > q // 4:
        lo, hi = cosine(q // 2 - k, q, bits)
        return -hi, -lo
    lo, hi = cosine(2 * k, q, bits)
    return isqrt((u + lo) * (u // 2)), 1 + isqrt((u + hi) * (u // 2))


@cache
def embedding(q, bits):
    bounds = [cosine(k, q, bits) for k in range(q // 4)]
    mid = np.array([lo + hi for lo, hi in bounds], dtype=object)
    mid[0] = 1 << bits
    err = np.array([hi - lo for lo, hi in bounds], dtype=object)
    mid.flags.writeable = err.flags.writeable = False
    return mid, err


def quantize(a, den, bits=80):
    """Enclose each real link, refining only at a half-integer boundary."""
    h = a.shape[-1]
    x = a.reshape(-1, h)
    mid, radius = embedding(4 * h, bits)
    v, err = x @ mid, abs(x) @ radius
    unit = den << bits
    k = (v + unit // 2) // unit
    near = abs(v - k * unit) + err >= unit // 2
    for i in np.flatnonzero(near):
        if not x[i, 1:].any():
            k[i] -= k[i] % 2
        else:
            # The real basis is independent over Q. This cannot be a tie.
            k[i] = int(quantize(x[i : i + 1], den, 2 * bits)[0])
    return (k % (4 * h)).astype(int).reshape(a.shape[:-1])


def curl(e):
    x, y = e
    return np.roll(y, -1, 1) - y - np.roll(x, -1, 0) + x


def dual(b):
    return np.stack((b - np.roll(b, 1, 0), np.roll(b, 1, 1) - b))


def div(j):
    x, y = j
    return x - np.roll(x, 1, 1) + y - np.roll(y, 1, 0)


def arrived(w):
    """G reverses slots, so W at the head counts a positive x crossing."""
    e, n, west, south = w
    return 4 * np.stack((np.roll(west, -1, 1) - e, np.roll(south, -1, 0) - n))


def shifts(links):
    x, y = links
    return np.stack((-x, -y, np.roll(x, 1, 1), np.roll(y, 1, 0)))


def hop(psi, powers):
    raw = mix(psi, G)
    incoming = np.empty_like(raw)
    for i, (dx, dy) in enumerate(DIRS):
        incoming[(i + 2) % 4] = np.roll(raw[i], (dy, dx), axis=(0, 1))
    return rot(incoming, powers)


def switching(psi, old, new):
    """Independently scatter just the changed links at fixed old state.

    Return 4 D' L. The factor four outside parts accounts for the new
    denominator and the unnormalised Grover coin.
    """
    h = psi.shape[-1] // 2
    delta = np.zeros(2 * h, dtype=object)
    for axis in (0, 1):
        y, x = np.nonzero(old[axis] != new[axis])
        if not len(x):
            continue
        head = ((y + axis) % psi.shape[1], (x + 1 - axis) % psi.shape[2])
        tail = (y, x)
        before, after = old[axis, y, x], new[axis, y, x]
        for i, start, end, sign in ((axis, tail, head, 1), (axis + 2, head, tail, -1)):
            src = psi[:, start[0], start[1]]
            out = src.sum(0) - 2 * src[i]
            diff = rot(out, sign * after) - rot(out, sign * before)
            delta += correlation(psi[(i + 2) % 4, end[0], end[1]], diff)
    return 4 * parts(delta)[1]


def shadow(e, b):
    """2 D^2 times energy above uniform bias."""
    return dot(e, e) + dot(b, 4 * b - curl(e))


@dataclass(frozen=True)
class Slice:
    t: int
    d: int
    psi: np.ndarray
    rho: np.ndarray
    beta: np.ndarray
    e: np.ndarray
    b: np.ndarray
    a: np.ndarray
    j: np.ndarray
    links: np.ndarray
    k: np.ndarray  # 4 D K
    re: np.ndarray  # 4 D Re <U>
    field: np.ndarray  # 4 D^2 H_excess
    support: np.ndarray  # 4 D^2 S
    total: np.ndarray  # conserved numerator in current units

    def __post_init__(self):
        for value in vars(self).values():
            if isinstance(value, np.ndarray):
                value.flags.writeable = False


class Radiator:
    """Prepared states only. No external snapshot import or ledger codec."""

    def __init__(self, q, n, gauge, on):
        integers(q, n, gauge)
        require(q in (16, 32) and n > 0 and n % q == 0, "flux bundle")
        require(gauge in (0, 1) and type(on) is bool, "mode or gauge")
        self.q, self.n, self.gauge, self.on = q, n, gauge, on
        y, x = np.indices((n, n)) - n // 2
        self.frame = (-x * y) % q
        self.bias = np.stack((-y, 0 * x) if gauge else (0 * y, x)) % q
        require(bool(np.all(curl(self.bias) % q == 1)), "bias flux")
        self.frame.flags.writeable = self.bias.flags.writeable = False

    def start(self, psi):
        n, h = self.n, self.q // 4
        require(type(psi) is np.ndarray and psi.dtype == object and psi.shape == (4, n, n, 2 * h), "shape")
        if any(type(k) is not int for k in psi.flat):
            raise TypeError("integer spinor")
        require(not psi[..., 1:h].any() and not psi[..., h + 1 :].any(), "Gaussian launch")
        d = sum(v * v for v in psi.flat)
        require(d > 0, "empty launch")
        p = rot(psi, self.frame[None]) if self.gauge else psi.copy()
        rho = 4 * weights(p).sum(0)
        b = np.zeros_like(rho)
        e = np.stack((b, b))
        z = np.zeros(h, dtype=object)
        re, k = parts(correlation(p, hop(p, shifts(self.bias))))
        # Raw hop = 2 U, hence parts gives 4 D times the overlap components.
        s = Slice(0, d, p, rho, -rho, e, b, e, e, self.bias, k, re, z, z, d * k)
        self.audit(s)
        return s

    def audit(self, s):
        norm = s.rho.sum((0, 1))
        require(norm[0] == 4 * s.d and not norm[1:].any(), "norm")
        require(np.array_equal(div(s.e), s.rho + s.beta), "Gauss")
        require(not s.b.sum((0, 1)).any(), "flux")
        require(np.array_equal(curl(s.a), s.b), "potential curl")
        require(np.array_equal(s.field + s.d * s.k + s.support, s.total), "joint energy")

    def step(self, s):
        d = 4 * s.d
        a = 4 * s.a - s.e
        b = 4 * s.b - curl(s.e)
        links = (self.bias + quantize(a, d)) % self.q if self.on else self.bias
        p = hop(s.psi, shifts(links))
        w = weights(p)
        rho, j = 4 * w.sum(0), arrived(w)
        require(np.array_equal(rho + div(j), 4 * s.rho), "continuity")
        e = 4 * s.e + dual(b) - j
        require(np.array_equal(e - 4 * s.e + j, dual(b)), "Ampere")
        require(np.array_equal(4 * (b - 4 * s.b), -curl(4 * s.e)), "Faraday")
        require(np.array_equal(a - 4 * s.a, -s.e), "kick")
        work = 2 * dot(j, e + 4 * s.e)
        field = 2 * shadow(e, b)
        require(np.array_equal(field - 16 * s.field, -work), "field work")
        r, u = parts(correlation(s.psi, p))
        re, k = 4 * r, 4 * u
        switch = switching(s.psi, s.links, links)
        require(np.array_equal(k - 4 * s.k, switch), "walker work")
        support = 16 * s.support + work - d * switch
        child = Slice(s.t + 1, d, p, rho, 4 * s.beta, e, b, a, j, links, k, re, field, support, 16 * s.total)
        self.audit(child)
        return child
