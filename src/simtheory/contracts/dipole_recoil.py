"""XB-12 reduced dipole. The only charged links share the central tail.

Prepared states only. The object arrays contain unbounded Python integers.
All reductions are checks or passive receipts, never inputs to a field map.
"""

from __future__ import annotations

from math import gcd

import numpy as np

MASS = 64


def _check(condition, why):
    if not condition:
        raise ValueError(why)


def _curl(e):
    x, y = e
    return np.roll(y, -1, 1) - y - np.roll(x, -1, 0) + x


def _dual(b):
    return np.stack((b - np.roll(b, 1, 0), np.roll(b, 1, 1) - b))


def _div(e):
    x, y = e
    return x - np.roll(x, 1, 1) + y - np.roll(y, 1, 0)


def _deposit(n, pair):
    a = np.zeros((2, n, n), dtype=object)
    a[:, n // 2, n // 2] = pair
    return a


def _norm(v):
    return v[0] * v[0] + v[1] * v[1]


def _level(v, d):
    r = d * d - _norm(v)
    _check(r >= 0, "speed exceeds launch bound")
    return 256 * r // (d * d)


def _midpoint(bias, q, level, v, e, db):
    """Return scale, midpoint numerator, and reduced numerator/denominator of 2B.

    db is C* b' in units of 1/(4d). Eliminate the current in Ampere:
    ((4m+q^2) I - 2B R) u = 4m v + q (2E + C* b'), u=(v+v')/2.
    Only the two electric links and their adjacent new faces enter.
    """
    c = bias * (512 + level)
    h = 256
    g = gcd(c, h)
    c, h = c // g, h // g
    a = (4 * MASS + q * q) * h
    x, y = (16 * MASS * v[k] + q * (8 * e[k] + db[k]) for k in range(2))
    u = (h * (a * x - c * y), h * (c * x + a * y))
    return 4 * (a * a + c * c), u, c, h


def _accounts(e, b):
    """Direct whole-mesh shadow (twice H) and doubled field momentum."""
    x, y = e
    energy = (x * x).sum() + (y * y).sum() + (b * (4 * b - _curl(e))).sum()
    px = 4 * (b * (y + np.roll(y, -1, 1))).sum()
    py = -4 * (b * (x + np.roll(x, -1, 0))).sum()
    return energy, (px, py)


def _impulse(e, b1, j, scale):
    """YA v0.4 local Lorentz transfers. Old E,rho and new b,J.

    The electric products use the old denominator squared. The magnetic
    products already use the new one. Keep the sum as a passive receipt.
    """
    x, y = e
    rho = _div(e)
    lx = scale**2 * (x * (rho + np.roll(rho, -1, 1))).sum()
    ly = scale**2 * (y * (rho + np.roll(rho, -1, 0))).sum()
    lx += 4 * (b1 * (j[1] + np.roll(j[1], -1, 1))).sum()
    ly -= 4 * (b1 * (j[0] + np.roll(j[0], -1, 0))).sum()
    return lx, ly


class Dipole:
    """Local velocity and displacement on two links, coupled to vacuum Yee.

    e,b,v,z have denominator d. Field, kinetic and last-step work have
    denominator 2*d**2. pfield and support count doubled momentum over
    d**2. The immobile constraints have no energy account or work term.
    """

    def __init__(self, bias, charge, n=160):
        if any(type(x) is not int for x in (bias, charge, n)):
            raise TypeError("integer settings")
        _check(bias in (15, 20) and charge in (0, 1) and n >= 3, "dipole settings")
        self.bias, self.charge, self.n = bias, charge, n
        self.t, self.d = 0, 1
        self.v, self.z = (1, 0), (0, 0)
        self.e = np.zeros((2, n, n), dtype=object)
        self.b = np.zeros((n, n), dtype=object)
        self.e.flags.writeable = self.b.flags.writeable = False
        self.field, self.kinetic, self.work = 0, MASS, 0
        self.pfield = self.support = (0, 0)

    @property
    def level(self):
        return _level(self.v, self.d)

    def step(self):
        """Build and audit a complete successor before committing it."""
        n, q, i = self.n, self.charge, self.n // 2
        scalars = (self.bias, q, n, self.t, self.d, *self.v, *self.z, self.field,
                   self.kinetic, *self.pfield, *self.support, self.work)
        if any(type(x) is not int for x in scalars):
            raise TypeError("integer state")
        _check(self.bias in (15, 20) and q in (0, 1) and n >= 3 and self.d > 0, "settings")
        for grid, shape in ((self.e, (2, n, n)), (self.b, (n, n))):
            if (type(grid) is not np.ndarray or grid.dtype != object or grid.shape != shape
                    or grid.flags.writeable or any(type(x) is not int for x in grid.flat)):
                raise TypeError("frozen integer grid")

        b4 = 4 * self.b - _curl(self.e)
        db = _dual(b4)
        scale, u, c, h = _midpoint(self.bias, q, self.level, self.v,
                                   self.e[:, i, i], db[:, i, i])
        d = scale * self.d
        v = tuple(2 * u[k] - scale * self.v[k] for k in range(2))
        z = tuple(scale * self.z[k] + u[k] for k in range(2))
        _level(v, d)
        j = _deposit(n, (q * u[0], q * u[1]))
        b = (scale // 4) * b4
        e = (scale // 4) * (4 * self.e + db) - j

        dv = tuple(v[k] - scale * self.v[k] for k in range(2))
        esum = tuple(e[k, i, i] + scale * self.e[k, i, i] for k in range(2))
        for k, ru in enumerate((-u[1], u[0])):
            _check(2 * h * MASS * dv[k] == c * ru + h * q * esum[k], "force")
        rho = _div(e)
        _check(not (rho + q * _div(_deposit(n, z))).any(), "Gauss")
        _check(not (rho - scale * _div(self.e) + _div(j)).any(), "continuity")
        _check(b.sum() == 0, "magnetic flux")

        field, pf = _accounts(e, b)
        kinetic = MASS * _norm(v)
        work = sum(j[k, i, i] * esum[k] for k in range(2))
        _check(field >= 0 and field - scale**2 * self.field == -work, "field work")
        _check(kinetic - scale**2 * self.kinetic == work, "kinetic work")
        _check(field + kinetic == MASS * d**2, "joint energy")

        impulse = _impulse(self.e, b, j, scale)
        # Each constraint takes its local L. Only the pivot also takes
        # the opposite mechanical impulse. Neither can supply work.
        support = tuple(scale**2 * self.support[k] + impulse[k] - 2 * MASS * d * dv[k]
                        for k in range(2))
        for k in range(2):
            _check(pf[k] - scale**2 * self.pfield[k] == -impulse[k], "field impulse")
            _check(pf[k] + support[k] + 2 * MASS * d * v[k] ==
                   (2 * MASS * d**2 if k == 0 else 0), "joint momentum")

        e.flags.writeable = b.flags.writeable = False
        self.t, self.d, self.v, self.z = self.t + 1, d, v, z
        self.e, self.b = e, b
        self.field, self.kinetic, self.work = field, kinetic, work
        self.pfield, self.support = pf, support
