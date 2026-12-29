"""XB-15 free centre for the bound two-bond walk. Prepared states only.

Coordinates (x,y), arrays [y,x]. Mechanical quantities are exact Fractions.
Field denominator F can outlive the spinor denominator D after release.
Monitoring reductions are never inputs to a local proposal.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction as R
from math import gcd
from types import MappingProxyType

import numpy as np

from .dipole_recoil import _accounts, _curl, _div, _dual
from .massive_walker import _guard, _pad, boundary, interior, norm

RULE = "XB15-CIC24-R4096-M16-DRIFT-1"
S = 1 << 24
BINS = 4096
RAY = (2, 0, 1, -1)
ZERO = (R(0), R(0))
END = {"neutral": 216, "frozen": 216, "live": 221, "pulse": 16}
RELEASE = {"live": 217, "pulse": 3, "frozen": 222, "neutral": 222}
Vec = tuple[R, R]
Site = tuple[int, int]
Link = tuple[int, int, int]
Ray = tuple[int, int, int, int]


def check(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def bin_index(k: R, Q: int) -> int:
    return (2*BINS*k.numerator + Q*Q*k.denominator) // (2*Q*Q*k.denominator)


def snapshot(X: Vec) -> Site:
    def rounded(x: R) -> int:
        return (2*S*x.numerator + x.denominator) // (2*x.denominator)

    check(max(map(abs, X)) <= 1, "end of local chart")
    return rounded(X[0]), rounded(X[1])


@dataclass(frozen=True)
class State:
    Q: int
    mode: str
    t: int
    psi: Ray
    D: int
    h: int
    F: int
    X: Vec
    P: Vec
    T: R
    k: R
    H: R
    work: R
    exterior: R
    field_p: Vec
    support: R
    j: Mapping[Link, int]
    e: np.ndarray
    b: np.ndarray

    @property
    def M(self) -> int:
        return 16*self.Q**2

    @property
    def register(self) -> R:
        return R(self.Q**2) if self.mode == "frozen" else self.k


def start(Q: int, mode: str = "live") -> State:
    check(type(Q) is int and Q in (4, 8) and mode in END, "settings")
    e = np.zeros((2, 25, 25), dtype=object)
    b = np.zeros((25, 25), dtype=object)
    e.flags.writeable = b.flags.writeable = False
    return State(Q, mode, 0, RAY, 8, BINS, 8*S*S, ZERO, ZERO, R(0), R(Q*Q),
                 R(0), R(0), R(0), ZERO, R(0), MappingProxyType({}), e, b)


def _validate(s: State) -> None:
    check(type(s.Q) is int and s.Q in (4, 8) and s.mode in END, "settings")
    check(all(type(v) is int for v in (s.t, s.D, s.h, s.F, *s.psi, *s.j.values())), "integers")
    check(all(type(v) is R for v in (*s.X, *s.P, s.T, s.k, s.H, s.work,
                                     s.exterior, *s.field_p, s.support)), "fractions")
    check(0 <= s.t <= END[s.mode] and s.D > 0 and s.F > 0 and s.F % (s.D*S*S) == 0, "scale")
    a, b, c, d = s.psi
    check(norm(s.psi) == s.D and 2*c == a+b and 2*d == b-a, "ray")
    check(s.support == 0 and min(s.k, s.H, s.exterior) >= 0, "support or overdraw")
    check(s.T == (s.P[0]**2+s.P[1]**2)/(2*s.M) and s.k+s.T+s.H == s.Q**2, "energy")
    check(s.P == (-s.field_p[0], -s.field_p[1]), "momentum")
    n = 25 if s.mode == "neutral" else 2*max(12, s.t+5)+1
    for arr, shape in ((s.e, (2, n, n)), (s.b, (n, n))):
        check(type(arr) is np.ndarray and arr.shape == shape and arr.dtype == object
              and not arr.flags.writeable and all(type(v) is int for v in arr.flat), "integer mesh")


def _turn(s: State) -> tuple[Ray, int, int, int]:
    a, b, c, d = s.psi
    if s.t+1 >= RELEASE[s.mode]:
        # (a,-b) annihilates the right output of the east pair. Remove
        # the resulting common positive factor from both pairs exactly.
        check((a*c+b*d, a*d-b*c) == (s.D//4, -s.D//4), "inverse")
        return RAY, 8, 4, -1 if s.t+1 == RELEASE[s.mode] else 0
    h = bin_index(s.register, s.Q)
    z = gcd(11*BINS, h)
    u, v = 2*(11*BINS//z), 2*(h//z)
    psi = (u*a-v*b, v*a+u*b, u*c-v*d, v*c+u*d)
    m = u*u+v*v
    check(norm(psi) == m*s.D and m % 4 == 0, "rotation")
    return psi, m*s.D, m, h


def _weights(z: int) -> tuple[int, int, int]:
    return max(-z, 0), S-abs(z), max(z, 0)


def _heads(psi: Ray, D: int, F: int) -> Site:
    factor = F//(D*S*S)
    return factor*psi[1]**2, factor*(2*psi[3]**2-D//4)


def _source(s: State, psi: Ray, D: int, F: int, X: Vec) -> tuple[dict[Site, int], dict[Site, int], dict[Link, int]]:
    """Signed site charges before/after and link transfers, all at scale F."""
    before: dict[Site, int] = {}
    after: dict[Site, int] = {}
    j: dict[Link, int] = {}
    if s.mode == "neutral":
        return before, after, j
    ax, ay = map(_weights, snapshot(s.X))
    bx, by = map(_weights, snapshot(X))
    l, r = _heads(s.psi, s.D, F)
    u, v = _heads(psi, D, F)

    def add(k: int, x: int, y: int, val: int) -> None:
        j[k, x, y] = j.get((k, x, y), 0) + val

    for i in range(3):
        for h in range(3):
            x, y = i-1, h-1
            add(0, x, y, (u-l)*ax[i]*ay[h])
            add(1, x, y, (v-r)*ax[i]*ay[h])
            for site, old, new in (((x, y), -l-r, -u-v), ((x+1, y), l, u), ((x, y+1), r, v)):
                before[site] = before.get(site, 0) + old*ax[i]*ay[h]
                after[site] = after.get(site, 0) + new*bx[i]*by[h]
    # Net new charge, including countercharge, goes x first then y.
    for x, y, w in ((0, 0, -u-v), (1, 0, u), (0, 1, v)):
        for i in range(3):
            add(0, x-1, y+i-1, w*(ax[0]-bx[0])*ay[i])
            add(0, x, y+i-1, w*(bx[2]-ax[2])*ay[i])
            add(1, x+i-1, y-1, w*(ay[0]-by[0])*bx[i])
            add(1, x+i-1, y, w*(by[2]-ay[2])*bx[i])
    return ({p: n for p, n in before.items() if n}, {p: n for p, n in after.items() if n},
            {edge: n for edge, n in j.items() if n})


def _continuity(old: dict[Site, int], new: dict[Site, int], j: Mapping[Link, int]) -> None:
    dest = old.copy()
    for (k, x, y), amount in j.items():
        head = (x+1, y) if k == 0 else (x, y+1)
        dest[x, y] = dest.get((x, y), 0)-amount
        dest[head] = dest.get(head, 0)+amount
    check({p: n for p, n in dest.items() if n} == new, "continuity")


def _electric_at(e: np.ndarray, i: int, x: int, y: int) -> Site:
    return e[0, i+y, i+x]+e[0, i+y, i+x-1], e[1, i+y, i+x]+e[1, i+y-1, i+x]


def _receipts(e0: np.ndarray, e: np.ndarray, b: np.ndarray, m: int, F: int,
              old: dict[Site, int], j: Mapping[Link, int]) -> tuple[Vec, R]:
    """One stencil per charged site/link, two inward Chebyshev passes."""
    i = len(b)//2
    cells: dict[Site, list[int]] = {}
    for (x, y), charge in old.items():
        ex, ey = _electric_at(e0, i, x, y)
        cells[x, y] = [charge*m*ex, charge*m*ey, 0]
    for (k, x, y), val in j.items():
        loc = cells.setdefault((x, y), [0, 0, 0])
        loc[2] += val*(m*e0[k, i+y, i+x]+e[k, i+y, i+x])
        pair = b[i+y, i+x]+b[i+y-1+k, i+x-k]
        loc[1-k] += (8*k-4)*val*pair
    for _ in range(2):
        acc: dict[Site, list[int]] = {}
        for (x, y), amounts in cells.items():
            p = (x - max(-1, min(x, 1)), y - max(-1, min(y, 1)))
            dst = acc.setdefault(p, [0, 0, 0])
            for k in range(3):
                dst[k] += amounts[k]
        cells = acc
    check(not cells.keys()-{(0, 0)}, "receipt radius")
    a, b1, w = cells.get((0, 0), [0, 0, 0])
    z = 2*F*F
    return (R(a, z), R(b1, z)), R(w, z)


def _field_change(e: np.ndarray, b: np.ndarray, m: int, F: int,
                  j: Mapping[Link, int]) -> Vec:
    """Passive change in P_F, independently grouped by link/face on source patch."""
    i = len(b)//2

    def rho(x: int, y: int) -> int:
        return (e[0, i+y, i+x]-e[0, i+y, i+x-1]+e[1, i+y, i+x]-e[1, i+y-1, i+x])

    a = c = 0
    for x in range(-2, 3):
        for y in range(-2, 3):
            d = rho(x, y)
            a -= m*m*e[0, i+y, i+x]*(d+rho(x+1, y))
            c -= m*m*e[1, i+y, i+x]*(d+rho(x, y+1))
            a -= 4*b[i+y, i+x]*(j.get((1, x, y), 0)+j.get((1, x+1, y), 0))
            c += 4*b[i+y, i+x]*(j.get((0, x, y), 0)+j.get((0, x, y+1), 0))
    return R(a, 2*F*F), R(c, 2*F*F)


def audit(s: State) -> None:
    """Direct field sums with no use of work or impulse history."""
    _validate(s)
    h2, p2 = _accounts(s.e, s.b)
    z = 2*s.F**2
    check(s.H == R(h2, z) and s.field_p == (R(p2[0], z), R(p2[1], z)), "direct field")


def step(s: State) -> State:
    _validate(s)
    check(s.t < END[s.mode], "end")
    psi, D, m, h = _turn(s)
    F = m*s.F
    X = (s.X[0]+s.P[0]/s.M, s.X[1]+s.P[1]/s.M)
    old, new, j = _source(s, psi, D, F, X)
    _continuity(old, new, j)
    grow = int(s.t >= 7 and s.mode != "neutral")
    e0, b0 = _pad(s.e, grow), _pad(s.b, grow)
    i = len(b0)//2
    b = (m//4)*(4*b0-_curl(e0))
    e = m*e0+_dual(b)
    for (k, x, y), amount in j.items():
        e[k, i+y, i+x] -= amount
    check(_guard(e) and _guard(b) and not b.sum(), "boundary or magnetic flux")
    div = _div(e)
    for (x, y), charge in new.items():
        div[i+y, i+x] -= charge
    check(not div.any(), "Gauss")
    kick, work = _receipts(e0, e, b, m, F, old, j)
    P = (s.P[0]+kick[0], s.P[1]+kick[1])
    T = (P[0]**2+P[1]**2)/(2*s.M)
    k1 = s.k+work-(T-s.T)
    if k1 < 0:
        raise ArithmeticError("overdraw")

    # Independent passive checks, no input to the kick, drift or rotation.
    dp = _field_change(e0, b, m, F, j)
    pf = (s.field_p[0]+dp[0], s.field_p[1]+dp[1])
    out = s.exterior+R(boundary(e0, e, b, m, 4), 4*F*F)
    H = out+R(interior(e, b, 4), 4*F*F)
    check(H-s.H == -work, "field work")
    e.flags.writeable = b.flags.writeable = False
    child = State(s.Q, s.mode, s.t+1, psi, D, h, F, X, P, T, k1, H, work, out, pf,
                  s.support, MappingProxyType(j), e, b)
    _validate(child)
    return child
