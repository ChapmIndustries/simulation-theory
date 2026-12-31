"""RM-27 product energies. Diagnostic only, with no changes to the integrator."""

from __future__ import annotations

from fractions import Fraction
from functools import cache
from math import sqrt, tau

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import AMU_A2_FS2_IN_EV
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_subcycle import Vecs, vector

# NIST CCCBDB CO2 harmonic wavenumbers in cm^-1. The bend is doubly degenerate.
ZPE = (1351 + 2396 + 2 * 672) * 0.5 * 6.62607015e-34 * 29979245800 / 1.602176634e-19
_CO2 = (c.C, b.O, b.O)
_M = tuple(c.MASS[s] for s in _CO2)
_S = sum(_M)
_H = c.MASS[b.H]
_UNIT = 1024 * b.U


@cache
def _minimum() -> int:
    r = b.nearest(116 * b.Q, 100)
    return c.CARBON.potential(_CO2, {(0, 1): (r, 0, 0), (0, 2): (-r, 0, 0)})


def _cross(a: b.Vector, d: b.Vector) -> b.Vector:
    x, y, z = a
    u, v, w = d
    return y * w - z * v, z * u - x * w, x * v - y * u


def _rotation(frame: c.Frame, p: Vecs) -> Fraction:
    """Mass-weighted projection onto the two transverse rigid rotations."""
    half = frame.box // 2
    x = tuple(vector(*((a - d + half) % frame.box - half for a, d in zip(row, frame.x[0], strict=True)))
              for row in frame.x[:3])
    axis = vector(*(x[1][k] - x[2][k] for k in range(3)))
    if axis == b.ZERO:
        raise ValueError("undefined O-O axis")
    normal = _cross(axis, x[1])
    if normal == b.ZERO:
        normal = _cross(axis, (1, 0, 0) if axis[1:] != (0, 0) else (0, 1, 0))
    # Keep a common coordinate multiplier S, which cancels in L^2/I.
    center = vector(*(sum(m * row[k] for m, row in zip(_M, x, strict=True)) for k in range(3)))
    r = tuple(vector(*(_S * row[k] - center[k] for k in range(3))) for row in x)
    rot = Fraction()
    # The normal generates in-plane velocities and the second axis generates
    # out-of-plane velocities. These projections are therefore orthogonal.
    for direction in (normal, _cross(axis, normal)):
        basis = tuple(_cross(direction, row) for row in r)
        angular = sum(b.dot(u, v) for u, v in zip(basis, p, strict=True))
        inertia = sum(m * b.dot(u, u) for m, u in zip(_M, basis, strict=True))
        rot += Fraction(angular**2, inertia)
    return rot


def partition(frame: c.Frame) -> tuple[float, float, float]:
    """Return CO2 vibration, transverse rotation and H–CO2 translation in eV.

    Velocities use the full frame kick at this tick. Potential uses isolated
    CO2, excluding any residual interaction with H. At an early exit this
    is an instantaneous projection, which can still change during separation.
    """
    if frame.species != (*_CO2, b.H):
        raise ValueError("expected C,O,O,H")
    # p is staggered, a complete step contributes twice the tabulated kick.
    centered: Vecs = b.plus(frame.p, frame.forces().kick)
    p = centered[:3]
    total = vector(*(sum(row[k] for row in p) for k in range(3)))
    relative = vector(*(_H * total[k] - _S * centered[3][k] for k in range(3)))
    trans = Fraction(b.dot(relative, relative), _S * _H * (_S + _H))
    internal = sum(Fraction(b.dot(v, v), m) for v, m in zip(p, _M, strict=True))
    internal -= Fraction(b.dot(total, total), _S)
    rot = _rotation(frame, p)
    potential = c.CARBON.potential(_CO2, b.neighbours(frame.box, frame.x[:3]))
    vib = (internal - rot) / _UNIT + Fraction(potential - _minimum(), b.U)
    return float(vib), float(rot / _UNIT), float(trans / _UNIT)


WAVES = (1351, 2396, 672)
FLOORS = tuple(ZPE * v / 5091 for v in (1351, 2396, 2*672))


def modes(frame: c.Frame) -> tuple[float, float, float]:
    """Supplementary local harmonic projection. Return symmetric, antisymmetric and bend-pair eV."""
    if frame.species != (*_CO2, b.H):
        raise ValueError("expected C,O,O,H")
    p = b.plus(frame.p, frame.forces().kick)[:3]
    rot = _rotation(frame, p)
    half = frame.box//2
    a, d = (vector(*((u-v+half) % frame.box-half for u, v in zip(x, frame.x[0], strict=True)))
            for x in frame.x[1:3])
    # Both coordinates and their velocities are doubled here.
    axis = vector(*(u-v for u, v in zip(a, d, strict=True)))
    mid = vector(*(u+v for u, v in zip(a, d, strict=True)))
    va = tuple(Fraction(v-w, _M[1]) for v, w in zip(p[1], p[2], strict=True))
    vm = tuple(Fraction(v+w, _M[1])-Fraction(2*u, _M[0]) for u, v, w in zip(*p, strict=True))
    md = 2*_M[1]
    mb = Fraction(md*_M[0], _S)
    squared = b.dot(axis, axis)
    ks = md*b.dot(va, axis)**2/(4*squared)
    axial = b.dot(vm, axis)
    # Of the two rotation axes only the plane normal contributes to the
    # axial projection of the midpoint velocity. Total rigid K uses both.
    normal = _cross(axis, mid)
    if normal != b.ZERO:
        u, w = _cross(normal, axis), _cross(normal, mid)
        rate = (md*b.dot(va, u) + mb*b.dot(vm, w))/(md*b.dot(u, u) + mb*b.dot(w, w))
        axial -= rate*b.dot(w, axis)
    ka = mb*axial**2/(4*squared)
    kb = (md*b.dot(va, va)+mb*b.dot(vm, vm))/4 - rot - ks - ka
    if kb < 0:
        raise ArithmeticError("negative bending kinetic energy")
    half_len = sqrt(squared)/(2*b.Q)
    perp_sq = b.dot(normal, normal)/(squared*4*b.Q**2)
    parallel = b.dot(axis, mid)/(sqrt(squared)*2*b.Q)

    def energy(k: Fraction, disp2: float, mass: int | Fraction, wave: int) -> float:
        omega = tau*2.99792458e-5*wave
        return float(k/_UNIT) + .5*float(AMU_A2_FS2_IN_EV)*float(mass)/1024*omega**2*disp2

    return (energy(ks, (half_len-1.16)**2, md, WAVES[0]), energy(ka, parallel**2, mb, WAVES[1]),
            energy(kb, perp_sq, mb, WAVES[2]))
