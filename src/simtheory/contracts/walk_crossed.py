"""XB-8. A G walker in a fixed, uniform LatticeEM vacuum.

Order E,N,W,S then y,x,power. Time t means the number of completed hops.
The divisor on a state at t is 2**t times its launch divisor. Validation
and background compilation are separate from local coin and transport.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .lattice_em import DIRS, EMState
from .walk_magnetic import G, Permutation, grid, mix, rotation
from .walk_waves import integers, require

RULE = 0x52500007
Q = 256
D = Q // 2


def shape(n: int):
    grid(n)
    return (4, n, n, D)


def snapshot(n: int, e: int, b: int) -> EMState:
    """A magnetic count spans four electric counts in Faraday's law."""
    integers(n, e, b)
    grid(n)
    require(-D <= e < D and -D <= b < D and b * n % Q == 0, "flux or phase domain")
    em = EMState.vacuum(n, n)
    em.ex = [[4 * e] * n for _ in range(n)]
    em.bz = [[b] * n for _ in range(n)]
    em.validate()
    nxt = em.step()
    require(nxt.grids() == em.grids() and nxt.energy2() == em.energy2(), "moving background")
    require(not any(map(any, em.gauss_residuals())), "Gauss residual")
    return em


def clock(t: int) -> None:
    integers(t)
    require(t >= 0, "negative tick")


def twist(a, k):
    """Multiply by z**k, z**128=-1. No coefficient leaves its cell."""
    sign, offset = divmod(k % Q, D)
    out = np.roll(a, offset, axis=-1)
    part = out[..., offset:] if sign else out[..., :offset]
    np.negative(part, out=part)
    return out


@dataclass(frozen=True)
class Crossed:
    n: int
    e: int
    b: int
    gauge: int
    _magnetic: Permutation = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        integers(self.gauge)
        require(self.gauge in (0, 1), "gauge")
        em = snapshot(self.n, self.e, self.b)
        require(em.ex[0][0] == 4 * self.e and em.bz[0][0] == self.b, "field calibration")
        coin = mix(np.eye(4, dtype=object), G)
        require(np.array_equal(coin.T @ coin, 4 * np.eye(4, dtype=int)), "coin Gram")
        ids = self.addresses()
        src, phase = np.empty_like(ids), np.empty(ids.shape[:-1], dtype=int)
        edges = self.links(0)
        for d, (dx, dy) in enumerate(DIRS):
            dest = (d + 2) % 4
            src[dest] = np.roll(ids[d], (dy, dx), axis=(0, 1))
            edge = edges[d % 2]
            phase[dest] = np.roll(edge, (dy, dx), axis=(0, 1)) if d < 2 else -edge
        object.__setattr__(self, "_magnetic", rotation(src, phase))

    def addresses(self):
        return np.arange(4 * self.n**2 * D).reshape(shape(self.n))

    def frame(self):
        """Transform gauge A to B irrespective of this instance's gauge."""
        x, y = grid(self.n)
        return rotation(self.addresses(), (-self.b * x * y)[None, ...])

    def links(self, t: int):
        clock(t)
        x, y = grid(self.n)
        ax = -self.b * y if self.gauge else 0 * y
        ay = 0 * x if self.gauge else self.b * x
        return (ax - self.e * (t % Q)) % Q, ay % Q

    def stream(self, a, t: int):
        """Apply the phased reversing shift to validated outgoing data."""
        clock(t)
        out = self._magnetic(a)
        k = self.e * t
        if k % Q:
            out[2] = twist(out[2], -k)  # arrived from west
            out[0] = twist(out[0], k)
        return out

    def step(self, psi, t: int):
        clock(t)
        require(type(psi) is np.ndarray and psi.dtype == object and psi.shape == shape(self.n), "spinor")
        if any(type(v) is not int for v in psi.flat):
            raise TypeError("plain integer coefficients only")
        return self.stream(mix(psi, G), t)
