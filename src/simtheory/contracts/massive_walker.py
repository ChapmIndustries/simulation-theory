"""XB-13. A bound, four-amplitude walk with finite internal energy.

Prepared states only. Per-tick scales D, 4D² and D² respectively for
charge/fields, energy and doubled impulse in units g, g², g² (g=1/256).
The grid omits identically zero exterior cells. No floats in this law.
"""

from dataclasses import dataclass
from math import gcd

import numpy as np

from .dipole_recoil import _accounts, _curl, _div, _dual

MODES = ("live", "powered", "neutral", "frozen")
CUTS = (8, 16)


def _check(cond, message):
    if not cond:
        raise ValueError(message)


def norm(psi):
    a, b, c, d = psi
    return a*a + b*b + 2*(c*c + d*d)


def heads(psi):
    return psi[1]**2, 2*psi[3]**2


def rotate(psi, n, h):
    """Return a ray and the ratio of new to old squared norm."""
    z = gcd(256*n, h)
    u, v = 2*(256*n//z), 2*(h//z)
    a, b, c, d = psi
    return (u*a-v*b, v*a+u*b, u*c-v*d, v*c+u*d), u*u + v*v


@dataclass(frozen=True)
class State:
    n: int
    mode: str
    t: int
    psi: tuple
    D: int
    k: int
    supply: int
    field: int
    work: int
    mobile: tuple
    current: tuple
    matter: tuple
    field_p: tuple
    mount: tuple
    outside: tuple
    e: np.ndarray
    b: np.ndarray


def start(n, mode="live"):
    if type(n) is not int or n not in (11, 14) or mode not in MODES:
        raise ValueError("settings")
    # Keep both cuts in the allocated patch even at t=0.
    e = np.zeros((2, 39, 39), dtype=object)
    b = np.zeros((39, 39), dtype=object)
    e.flags.writeable = b.flags.writeable = False
    zero = (0, 0)
    return State(n, mode, 0, (2, 0, 1, -1), 8, 256, 256 if mode == "powered" else 0,
                 0, 0, zero, zero, zero, zero, zero, zero, e, b)


def _settings(s):
    values = (s.n, s.t, *s.psi, s.D, s.k, s.supply, s.field, s.work,
              *s.current, *s.mobile, *s.matter, *s.field_p, *s.mount, *s.outside)
    if any(type(x) is not int for x in values):
        raise TypeError("integer state")
    _check(s.n in (11, 14) and s.mode in MODES and 0 <= s.t < 240, "domain")
    _check(s.D > 0 and norm(s.psi) == s.D, "parent norm")
    _check(0 <= s.k <= 4*s.D**2 and s.supply >= 0, "parent fuel")
    n = 2*max(19, s.t+3)+1 if s.mode in ("live", "powered") else 39
    for a, shape in ((s.e, (2, n, n)), (s.b, (n, n))):
        if (type(a) is not np.ndarray or a.shape != shape or a.dtype != object or a.flags.writeable
                or any(type(v) is not int for v in a.flat)):
            raise TypeError("frozen integer mesh")


def _pad(a, width):
    if not width:
        return a
    # np.pad can put fixed-width NumPy scalars into an object halo.
    n = len(a[-1]) + 2*width
    out = np.zeros((*a.shape[:-2], n, n), dtype=object)
    out[..., width:-width, width:-width] = a
    return out


def _guard(a):
    return not (a[..., :2, :].any() or a[..., -2:, :].any() or
                a[..., :, :2].any() or a[..., :, -2:].any())


def _fields(s, m, j):
    # One extra ring per tick after the initial patch. The clamp and
    # neutral vacuum are invariant zero outside the initial patch.
    pad = int(s.t >= 16 and s.mode in ("live", "powered"))
    e0, b0 = _pad(s.e, pad), _pad(s.b, pad)
    i = len(b0)//2
    b = (m//4)*(4*b0 - _curl(e0))
    e = m*e0 + _dual(b)
    e[:, i, i] -= j
    _check(_guard(e) and _guard(b), "guard")
    _check(not b.sum(), "magnetic flux")
    _check(np.array_equal(4*b, m*(4*b0-_curl(e0))), "Faraday")
    diff = e - m*e0
    diff[:, i, i] += j
    _check(np.array_equal(diff, _dual(b)), "Ampere")
    return e0, e, b


def _rho(px, py, D, mode):
    # Mobile plus initial countercharge. In frozen mode a second, impressed
    # pair supplies the negative of that entire changing distribution.
    if mode in ("neutral", "frozen"):
        return (0, 0, 0)
    return (D//4 - px - py, px, py - D//4)


def _charges(s, psi, m, j, e):
    opx, opy = heads(s.psi)
    npx, npy = heads(psi)
    old = _rho(opx, opy, s.D, s.mode)
    new = _rho(npx, npy, m*s.D, s.mode)
    x, y = j
    _check(tuple(a-m*b for a, b in zip(new, old, strict=True)) == (-x-y, x, y), "continuity")
    rho = _div(e)
    i = rho.shape[0]//2
    rho[i, i] -= new[0]
    rho[i, i+1] -= new[1]
    rho[i+1, i] -= new[2]
    _check(not rho.any(), "Gauss")
    return old


def _kick(e0, b, m, j, old):
    """Sum local Lorentz receipts, skipping zero charge and current sites."""
    i = len(b)//2
    ans = []
    for k, (dy, dx) in enumerate(((0, 1), (1, 0))):
        electric = sum(q*(e0[k, y, x] + e0[k, y-dy, x-dx])
                       for q, (y, x) in zip(old, ((i, i), (i, i+1), (i+1, i)), strict=True))
        magnetic = (4-8*k)*j[1-k]*(b[i, i] + b[i-dy, i-dx])
        ans.append(m*m*electric + magnetic)
    return tuple(ans)


def interior(e, b, r):
    """4 D² H for square faces [-r,r)². Assign half of each shared edge."""
    i = len(b)//2
    a, c = slice(i-r, i+r), slice(i-r+1, i+r+1)
    bottom, top = e[0, a, a], e[0, c, a]
    left, right = e[1, a, a], e[1, a, c]
    f = b[a, a]
    curl = right-left-top+bottom
    return sum((v*v).sum() for v in (bottom, top, left, right)) + (f*(8*f-2*curl)).sum()


def boundary(e0, e, b, m, r):
    """Signed increment, same units as interior()."""
    i = len(b)//2
    a = slice(i-r, i+r)
    value = 0
    for side in (-1, 1):
        p = i + side*r
        y = m*e0[1, a, p] + e[1, a, p]
        x = m*e0[0, p, a] + e[0, p, a]
        value += side*(y @ (b[a, p-1]+b[a, p]) - x @ (b[p-1, a]+b[p, a]))
    return value


def audit_full(s):
    """Independent whole-grid shadow and momentum, with no work history."""
    h2, p = _accounts(s.e, s.b)
    _check(s.field == 2*h2 and s.field_p == p, "direct field accounts")


def step(s):
    """Every state-changing input below is a site value or nearest neighbour."""
    _settings(s)
    h = (256*s.k + 2*s.D**2)//(4*s.D**2)
    psi, m = rotate(s.psi, s.n, h)
    D = m*s.D
    _check(norm(psi) == D and m % 4 == 0, "unitary")
    dp = tuple(x-m*y for x, y in zip(heads(psi), heads(s.psi), strict=True))
    mobile = (0, 0) if s.mode == "neutral" else dp
    clamp = tuple(-v for v in mobile) if s.mode == "frozen" else (0, 0)
    j = tuple(mobile[k]+clamp[k] for k in range(2))
    e0, e, b = _fields(s, m, j)
    old = _charges(s, psi, m, j, e)
    i = len(b)//2
    work = 2*sum(j[k]*(m*e0[k, i, i]+e[k, i, i]) for k in range(2))
    powered = s.mode == "powered"
    k1 = m*m*s.k + (0 if powered else work)
    supply = m*m*s.supply + (work if powered else 0)
    if min(k1, supply) < 0:
        raise ArithmeticError("overdraw")
    _check(powered or supply == 0, "external work")
    outside = tuple(m*m*last + boundary(e0, e, b, m, r)
                    for r, last in zip(CUTS, s.outside, strict=True))
    inner = tuple(interior(e, b, r) for r in CUTS)
    _check(min(*outside, *inner) >= 0, "negative shadow")
    _check(inner[1]-inner[0] == outside[0]-outside[1], "annulus")
    field = inner[0]+outside[0]
    _check(field == m*m*s.field-work, "field work")
    _check(field+k1+supply == 4*D**2*(1+int(powered)), "joint energy")
    _check(2*field*10000 <= 4*D**2*256**2, "weak energy")
    kick = _kick(e0, b, m, j, old)
    matter = tuple(2*D*x for x in dp)
    pf = tuple(m*m*s.field_p[k] - kick[k] for k in range(2))
    mount = tuple(m*m*s.mount[k] + kick[k] - (matter[k]-m*m*s.matter[k]) for k in range(2))
    _check(all(pf[k]+matter[k]+mount[k] == 0 for k in range(2)), "joint momentum")
    e.flags.writeable = b.flags.writeable = False
    child = State(s.n, s.mode, s.t+1, psi, D, k1, supply, field, work, mobile, j, matter,
                  pf, mount, outside, e, b)
    if child.t % 40 == 0:
        audit_full(child)
    return child
