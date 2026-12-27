"""XB-7 research probes. Exact magnetic translations on a fixed LatticeEM snapshot.

Store integer coefficients in channel,y,x,power order. The divisor after
t steps is factor**(t/2) relative to genesis. No block admission changes.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .lattice_em import DIRS, EMState
from .walk_waves import integers, require

H, G = 0x52500004, 0x52500005
COINS = {
    H: ((1, 1, 0, 0), (1, -1, 0, 0), (0, 0, 1, 1), (0, 0, 1, -1)),
    G: ((-1, 1, 1, 1), (1, -1, 1, 1), (1, 1, -1, 1), (1, 1, 1, -1)),
}


def grid(q):
    integers(q)
    require(q in (4, 8, 16, 32), "power-of-two pilot")
    y, x = np.indices((q, q))
    return x - q // 2, y - q // 2


def snapshot(p, q):
    integers(p, q)
    grid(q)
    require(0 <= p <= q, "flux range")
    em = EMState.vacuum(q, q)
    em.bz = [[p] * q for _ in range(q)]
    nxt = em.step()
    require(nxt.grids() == em.grids() and nxt.energy2() == em.energy2(), "unsteady external field")
    require(not any(map(any, em.gauss_residuals())), "external Gauss")
    return em


def links(em, gauge):
    integers(gauge)
    require(gauge in (0, 1), "gauge")
    em.validate()
    q = em.width
    x, y = grid(q)
    require(em.height == q and em.ruleset == 2, "square vacuum")
    require(all(not any(map(any, a)) for a in (em.ex, em.ey, em.pos, em.neg)), "nonmagnetic background")
    p = em.bz[0][0]
    require(0 <= p <= q and all(v == p for row in em.bz for v in row), "uniform flux")
    field = np.asarray(em.bz)
    ax, ay = (-field * y, 0 * x) if gauge else (0 * y, field * x)
    curl = np.roll(ay, -1, axis=1) - ay - np.roll(ax, -1, axis=0) + ax
    require(np.array_equal(curl % q, field % q), "Wilson loop")
    return ax % q, ay % q


def empty(q):
    grid(q)
    return np.zeros((4, q, q, q // 2), dtype=object)


def validate(psi, q):
    require(isinstance(psi, np.ndarray) and psi.dtype == object and
            psi.shape == (4, q, q, q // 2), "integer spinor shape")
    if any(type(n) is not int for n in psi.flat):
        raise TypeError("plain integer coefficients required")


@dataclass(frozen=True)
class Permutation:
    """A stream or frame change is a signed permutation of the integer basis."""
    index: np.ndarray
    minus: np.ndarray

    def __call__(self, a):
        out = np.take(a, self.index)
        out[self.minus] = -out[self.minus]
        return out


def rotation(indices, exponent):
    # Source coefficient j contributes to j+exponent. z^(q/2)=-1.
    d = indices.shape[-1]
    k = np.arange(d) - exponent[..., None]
    perm = np.take_along_axis(indices, k % d, axis=-1)
    sign = np.broadcast_to((k % (2 * d)) >= d, perm.shape)
    require(np.array_equal(np.sort(perm, axis=None), np.arange(perm.size)), "stream bijection")
    perm.flags.writeable = False
    sign.flags.writeable = False
    return Permutation(perm, sign)


def addresses(q):
    return np.arange(2 * q**3).reshape(4, q, q, q // 2)


def frame(p, q):
    integers(p)
    x, y = grid(q)
    return rotation(addresses(q), (-p * x * y)[None, ...])


def mix(a, rule):
    if rule == H:
        e, n, w, s = a
        return np.stack((e + n, e - n, w + s, w - s))
    require(rule == G, "coin")
    return a.sum(axis=0) - 2 * a


class Walk:
    """Compile four nearest-neighbour gathers once. No Fourier operation in step."""
    def __init__(self, em, gauge, rule):
        integers(rule)
        require(rule in COINS, "coin")
        ax, ay = links(em, gauge)
        self.q, self.rule = em.width, rule
        q = self.q
        self.factor = 2 if rule == H else 4
        coin = np.array(COINS[rule])
        require(np.array_equal(coin.T @ coin, self.factor * np.eye(4, dtype=int)), "coin Gram")
        require(np.array_equal(mix(np.eye(4, dtype=object), rule), coin), "coin action")
        idx = addresses(q)
        src = np.empty_like(idx)
        powers = np.empty((4, q, q), dtype=int)
        for d, (dx, dy) in enumerate(DIRS):
            out = d if rule == H else (d + 2) % 4
            src[out] = np.roll(idx[d], (dy, dx), axis=(0, 1))
            edge = (ax, ay)[d % 2]
            powers[out] = np.roll(edge, (dy, dx), axis=(0, 1)) if d < 2 else -edge
        self.stream = rotation(src, powers)

    def step(self, psi):
        validate(psi, self.q)
        return self.stream(mix(psi, self.rule))
