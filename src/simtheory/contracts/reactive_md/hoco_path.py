"""HOCO_PATH (20). HOCO_SADDLE (law 19) plus a local four-site HOCO basin term.

Registration and static construction: runs/2026-12-31_rm27c_REGISTRATION.md and
runs/2026-12-31_rm27c_path_REGISTRATION.md. Experimental (RM-27c registered FAIL on
the slope gate). Law 19's chain terms and the frame mechanics come from hoco_saddle.py
and carbon.py; this module only adds the basin motif.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md.carbon import (
    MASS,
    Boundary,
    C,
    CarbonLaw,
    CarbonReceipt,
    F,
    Frame,
    _mul,
)
from simtheory.contracts.reactive_md.hoco_saddle import _ANGLES, HALO, HocoLaw, _corrected

# RM-27c. All constants come from the frozen static construction.
PATH_ID, PATH_RULESET, PATH_DOMAIN = 20, 0x434D0013, b"st-chem-v19"
PATH_PARAMS = (
    117630346, 133927676, 96068227, -60313029, 30614576, 8323027563, 3809264977, 5094114694, 1370803613, 461122454,
    118149153, 132640570, 97020803, -64658574, 31068248, 7870252435, 3029567736, 4653855421, 1604522593, 574674757,
    -87985768, 4450946, -38141681, -613222, 1650788,
    112942951, 212971580, 96742378, -55016935, 5170371,
    116518619, 120788115, 133120463, -92021102, 42386662,
    -1586602142,
)
PATH_COEFF = tuple(b.nearest(v * F, 10**8) for v in PATH_PARAMS)
# Oriented edges at (carbon, terminal O, attached O, H).
_EDGES = ((1, 0), (2, 0), (3, 2), (3, 0), (2, 1), (3, 1))
_RISE = ((80, 95), (85, 100), (55, 70), (128, 161), (158, 198), (133, 165))
_TAPER = ((142, 165), (165, 204), (110, 132))


def _div(a: int, d: int) -> int:
    return b.nearest(a*F, d)


def _rise(x: int, lo: int, hi: int) -> tuple[int, int]:
    a, z = b.nearest(lo*F, 100), b.nearest(hi*F, 100)
    if x <= a:
        return 0, 0
    if x >= z:
        return F, 0
    t = _div(x-a, z-a)
    return _mul(_mul(t, t), 3*F-2*t), b.nearest(6*t*(F-t), z-a)


def _basin(x: tuple[int, ...]) -> tuple[int, list[int]]:
    """Valence energy and its derivatives in r,s,h,c,d,g (Q40)."""
    a = PATH_COEFF
    c, d, g = x[3:]
    m, n = F-_mul(c, c), F-_mul(d, d)
    p = _mul(m, n)
    if p < b.nearest(F, 25):
        den, slope = b.nearest(F, 10)+b.nearest(5*p, 2), 5*F//2
    else:
        den = isqrt(p*F)
        slope = _div(F//2, den)
    z = min(F, max(-F, _div(g-_mul(c, d), den)))
    v, dz = a[24], 0
    for k in range(23, 19, -1):
        dz = v + _mul(z, dz)
        v = a[k] + _mul(z, v)
    v += a[35]
    alpha, da = _rise(x[1], 138, 204)
    beta, db = _rise(x[2], 99, 132)
    mix = b.nearest(F+z, 2)
    grad = [0]*6
    for i in range(5):
        rest = a[i]+_mul(mix, a[i+10]-a[i])
        stiffness = a[i+5]+_mul(mix, a[i+15]-a[i+5])
        # Shift the rest lengths and bends along the opening channels.
        rs = a[i+25]-rest if i in (0, 3, 4) else 0
        rest += _mul(alpha, rs)
        rh = a[i+30]-rest if i != 2 else 0
        y = x[i]-rest-_mul(beta, rh)
        half = b.nearest(_mul(y, y), 2)
        cost = _mul(stiffness, half)
        weight = F
        if y > 0 and i in (1, 2):
            depth = (4+i)*F//4
            scale = _div(depth, depth+cost)
            cost = _mul(cost, scale)
            weight = _mul(scale, scale)
        v += cost
        gy = _mul(_mul(stiffness, y), weight)
        grad[i] += gy
        grad[2] -= _mul(gy, _mul(db, rh))
        gr = gy if i == 2 else _mul(gy, F-beta)
        grad[1] -= _mul(gr, _mul(da, rs))
        if i in (0, 3, 4):
            gr = _mul(gr, F-alpha)
        dz += b.nearest(_mul(_mul(half, weight), a[i+15]-a[i+5])-_mul(gr, a[i+10]-a[i]), 2)
    grad[5] = _div(dz, den)
    dp = _mul(_mul(grad[5], z), slope)
    grad[3] += _mul(dp, _mul(2*c, n))-_mul(grad[5], d)
    grad[4] += _mul(dp, _mul(2*d, m))-_mul(grad[5], c)
    return v, grad


def _motif(vectors: sub.Vecs, atoms: tuple[int, ...], kicks: list[list[int]]) -> int:
    """Replace only the isolated four-site component, weighting all its forces."""
    u, v, w = vectors
    pos = (b.ZERO, u, v, sub.vector(*(v[k]+w[k] for k in range(3))))
    vec = tuple(sub.vector(*(pos[i][k]-pos[j][k] for k in range(3))) for i, j in _EDGES)
    lengths = tuple(isqrt(b.dot(d, d)) for d in vec)
    radii = tuple(r << 8 for r in lengths)
    windows: list[tuple[int, int]] = []
    for j, r in enumerate(radii):
        win, dw = _rise(r, *_RISE[j])
        if j < 3 and win == F:
            down, ds = _rise(r, *_TAPER[j])
            win, dw = F-down, -ds
        if not win:
            return 0
        windows.append((win, dw))
    # Compute the unwrapped isolated motif in canonical order. No external
    # atom and no path correction is read in this call.
    edges = {(j, i): sub.vector(*(-x for x in d)) for (i, j), d in zip(_EDGES, vec, strict=True)}
    old = _corrected((C, b.O, b.O, b.H), edges, {0, 1, 2, 3})
    x = radii[:3]+tuple(max(-F, min(F, b.nearest(b.dot(vec[i], vec[j])*F, lengths[i]*lengths[j])))
                        for i, j in _ANGLES)
    val, grad = _basin(x)
    val -= old.potential >> 19
    radial = grad[:3]+[0]*3
    weight = F
    for j, (win, dw) in enumerate(windows):
        if win != F or dw:
            radial = [_mul(g, win) for g in radial]
            radial[j] += _mul(val, dw)
            val, weight = _mul(val, win), _mul(weight, win)
    # Round three scaled kicks. C absorbs the exact opposite sum.
    for i in range(1, 4):
        for k in range(3):
            drop = _mul(old.kick[i][k], weight)
            kicks[atoms[i]][k] -= drop
            kicks[atoms[0]][k] += drop
    unit = [[b.nearest(t*F, r) for t in d] for d, r in zip(vec, lengths, strict=True)]
    for i, (head, tail) in enumerate(_EDGES):
        for k in range(3):
            g = _mul(radial[i], unit[i][k])
            for l, (s, t) in enumerate(_ANGLES, 3):
                if i in (s, t):
                    dc = unit[s+t-i][k]-_mul(x[l], unit[i][k])
                    g += _div(_mul(_mul(grad[l], weight), dc), x[i])
            pulse = b.nearest(-g, 4096)
            kicks[atoms[head]][k] += pulse
            kicks[atoms[tail]][k] -= pulse
    return val


def _path_evaluate(sp: air.Species, edges: dict[b.Edge, b.Vector], owners: set[int]) -> b.Evaluation:
    return _corrected(sp, edges, owners, _motif)


@dataclass(frozen=True, slots=True)
class PathFrame(Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (PATH_DOMAIN, PATH_RULESET, PATH_ID)

    def forces(self) -> b.Evaluation:
        return air._local(self.species, self.x, self.box, _path_evaluate, HALO)


@dataclass(frozen=True, slots=True)
class PathBoundary(Boundary):
    frame_type: ClassVar[type[Frame]] = PathFrame


@dataclass(frozen=True, slots=True)
class PathReceipt(CarbonReceipt):
    domain: ClassVar[bytes] = PATH_DOMAIN
    ruleset: ClassVar[int] = PATH_RULESET
    boundary_type: ClassVar[type[Boundary]] = PathBoundary


@dataclass(frozen=True, slots=True)
class PathLaw(CarbonLaw):
    ID = PATH_ID
    RULESET = PATH_RULESET
    DOMAIN = PATH_DOMAIN
    State: ClassVar[type[Boundary]] = PathBoundary
    Receipt: ClassVar[type[CarbonReceipt]] = PathReceipt
    FrameType: ClassVar[type[Frame]] = PathFrame
    neighbours = staticmethod(HocoLaw.neighbours)

    @staticmethod
    def potential(species: air.Species, edges: dict[b.Edge, b.Vector]) -> int:
        if type(species) is not tuple or any(type(s) is not int or not 0 <= s < len(MASS) for s in species):
            raise ValueError("carbon species")
        return _path_evaluate(species, edges, set(range(len(species)))).potential


HOCO_PATH = PathLaw()
