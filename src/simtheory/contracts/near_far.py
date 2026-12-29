"""XB-14 exact extension of XB-13. See CONTRACT_NearFar.md.

The field unit is q=g/Q, the energy and doubled impulse unit is q².
Numerator scales D, 4D², D² as in massive_walker. Only prepared states.
"""

from dataclasses import dataclass
from functools import cache

import numpy as np

from . import massive_walker as mw
from .dipole_recoil import _curl, _dual

CASES = {
    "live4": (4, "live", 128, False),
    "live8": (8, "live", 128, False),
    "powered": (4, "powered", 128, False),
    "neutral": (4, "neutral", 36, False),
    "mirror": (4, "live", 36, False),
    "taper": (4, "live", 36, True),
}


def check(value, tag):
    if not value:
        raise ValueError(tag)


@dataclass(frozen=True)
class State(mw.State):
    Q: int
    width: int
    absorbing: bool
    heat: int
    magnet: int
    layer_p: tuple

    @property
    def cuts(self):
        return (2, 4, 8, 12, 16, 24) if self.width == 128 else (2, 4, 8, 12)


def start(case):
    Q, mode, width, absorbing = CASES[case]
    n = 2*width+7
    e = np.zeros((2, n, n), dtype=object)
    b = np.zeros((n, n), dtype=object)
    e.flags.writeable = b.flags.writeable = False
    zero = (0, 0)
    k = 256*Q**2
    return State(11, mode, 0, (2, 0, 1, -1), 8, k, k if mode == "powered" else 0,
                 0, 0, zero, zero, zero, zero, zero, (0,)*(6 if width == 128 else 4),
                 e, b, Q, width, absorbing, 0, 0, zero)


def validate(s):
    raw = (s.n, s.t, s.Q, s.width, *s.psi, s.D, s.k, s.supply, s.heat, s.magnet,
           *s.layer_p, s.field, s.work, *s.mobile, *s.current, *s.matter,
           *s.field_p, *s.mount, *s.outside)
    if any(type(v) is not int for v in raw) or type(s.absorbing) is not bool:
        raise TypeError("integer ledger")
    check((s.Q, s.mode, s.width, s.absorbing) in CASES.values(), "sector")
    check(s.n == 11 and 0 <= s.t < 216 and s.D > 0 and mw.norm(s.psi) == s.D, "domain")
    check(min(s.k, s.supply, s.field, s.heat) >= 0 and s.k <= 4*s.D**2*s.Q**2, "balances")
    n = 2*s.width+7
    for a, shape in ((s.e, (2, n, n)), (s.b, (n, n))):
        if (type(a) is not np.ndarray or a.dtype != object or a.shape != shape
                or a.flags.writeable or any(type(v) is not int for v in a.flat)):
            raise TypeError("frozen integer mesh")


@cache
def rings(width, absorbing):
    """Coordinates of non-vacuum faces. The outermost active ring is a mirror."""
    y, x = np.indices((2*width+7,)*2) - (width+3)
    d = np.maximum(abs(2*y+1), abs(2*x+1))//2
    wall = np.where(d == width)
    layer = np.where((d >= 16) & (d < width) & absorbing)
    loss = (((d[layer]-15)**2 + 24)//25).astype(object)
    for a in (*wall, *layer, loss):
        a.flags.writeable = False
    return wall, layer, loss


def scatter(s, m, curl, b):
    """Apply the local change to B before the vacuum drift, in new D units.

    b already contains the vacuum proposal. Addition of delta commutes
    with subtraction of CE/4. No grid-wide value is fed to the stencil.
    """
    wall, layer, loss = rings(s.width, s.absorbing)
    delta_wall = -m*s.b[wall]-b[wall]
    b[wall] += delta_wall
    check(not b[wall].any(), "magnetic wall")
    changes = [(wall, delta_wall)]
    heat = 0
    if s.absorbing:
        check(m % 256 == 0, "layer scale")
        u = (m//256)*(8*s.b[layer]-curl[layer])  # z/32 at new D
        delta = -loss*u
        b[layer] += delta
        heat = 8*((loss*(64-loss)*u) @ u)
        check(np.array_equal(b[layer], (32-loss)*u - (m//8)*curl[layer]), "layer Faraday")
        changes.append((layer, delta))
    mag = px = py = 0
    for (y, x), delta in changes:
        mag += delta.sum()
        px += 4*m*(delta @ (s.e[1, y, x] + s.e[1, y, x+1]))
        py -= 4*m*(delta @ (s.e[0, y, x] + s.e[0, y+1, x]))
    return heat, mag, (px, py)


def fields(s, m, j):
    curl = _curl(s.e)
    b = (m//4)*(4*s.b-curl)
    check(np.array_equal(4*b, m*(4*s.b-curl)), "vacuum Faraday")
    heat, mag, dp = scatter(s, m, curl, b)
    mag += m*s.magnet
    check(b.sum() == mag and heat >= 0, "magnetic source or heat")
    e = m*s.e + _dual(b)
    i = len(b)//2
    e[:, i, i] -= j
    diff = e-m*s.e
    diff[:, i, i] += j
    check(np.array_equal(diff, _dual(b)), "Ampere")
    check(mw._guard(e) and mw._guard(b), "guard")
    return e, b, heat, mag, dp


def coin(s):
    return (256*s.k+2*s.D**2*s.Q**2)//(4*s.D**2*s.Q**2)


def step(s):
    validate(s)
    psi, m = mw.rotate(s.psi, s.n, coin(s))
    if s.absorbing:
        psi, m = tuple(8*v for v in psi), 64*m  # extra dyadic precision only
    D = m*s.D
    check(mw.norm(psi) == D and m % 4 == 0, "norm")
    dp = tuple(a-m*b for a, b in zip(mw.heads(psi), mw.heads(s.psi), strict=True))
    j = (0, 0) if s.mode == "neutral" else dp
    e, b, lost, mag, gain = fields(s, m, j)
    old = mw._charges(s, psi, m, j, e)
    i = len(b)//2
    work = 2*sum(j[k]*(m*s.e[k, i, i]+e[k, i, i]) for k in range(2))
    powered = s.mode == "powered"
    m2 = m*m
    k1 = m2*s.k + (0 if powered else work)
    supply = m2*s.supply + (work if powered else 0)
    if min(k1, supply) < 0:
        raise ArithmeticError("overdraw")
    check(powered or supply == 0, "unexpected support")
    heat = m2*s.heat+lost
    outside = tuple(m2*v + mw.boundary(s.e, e, b, m, r)
                    for v, r in zip(s.outside, s.cuts, strict=True))
    inside = tuple(mw.interior(e, b, r) for r in s.cuts)
    field = m2*s.field-work-lost
    check(min(field, heat, *outside, *inside) >= 0, "shadow")
    for a, c in zip(inside, outside, strict=True):
        check(a+c == field+heat, "cut balance")
    for k in range(1, len(inside)):
        check(inside[k]-inside[k-1] == outside[k-1]-outside[k], "annulus")
    check(field+heat+k1+supply == 4*D**2*s.Q**2*(1+int(powered)), "energy")
    check(20000*field <= 4*D**2*(256*s.Q)**2, "weak field")
    kick = mw._kick(s.e, b, m, j, old)
    matter = tuple(2*D*s.Q**2*x for x in dp)
    pf = tuple(m2*s.field_p[k]+gain[k]-kick[k] for k in range(2))
    layer = tuple(m2*s.layer_p[k]-gain[k] for k in range(2))
    mount = tuple(m2*(s.mount[k]+s.matter[k])+kick[k]-matter[k] for k in range(2))
    check(all(pf[k]+layer[k]+mount[k]+matter[k] == 0 for k in range(2)), "impulse")
    e.flags.writeable = b.flags.writeable = False
    child = State(s.n, s.mode, s.t+1, psi, D, k1, supply, field, work, j, j, matter,
                  pf, mount, outside, e, b, s.Q, s.width, s.absorbing, heat, mag, layer)
    if child.t % 36 == 0:
        mw.audit_full(child)
    return child
