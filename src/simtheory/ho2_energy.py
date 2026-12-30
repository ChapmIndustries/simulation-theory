"""Off-ledger internal energies for strict H–O–O triples (RM-14).

Take the in-box centered momenta R+J at one fine phase. Re-evaluate only
the isolated triple for its potential, with zero at separated atoms. This
diagnostic omits cross interactions and never contributes to bath heat.
"""

from __future__ import annotations

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import PEROXIDE

_SP = (b.H, b.O, b.O)
_MASS = tuple(b.MASS[e] for e in _SP)
_TOTAL = sum(_MASS)
_SCALE = 16 * PEROXIDE.N**2 * b.U


def _arm(x: b.Vector, y: b.Vector, box: int) -> b.Vector:
    half = box // 2
    return (
        (x[0] - y[0] + half) % box - half,
        (x[1] - y[1] + half) % box - half,
        (x[2] - y[2] + half) % box - half,
    )


def _kinetic(x: sub.Vecs, p: sub.Vecs) -> tuple[float, float]:
    """Return residual and rigid kinetic energies in eV, rounding only at return."""
    # Multiply COM inertia and angular momentum by total mass M. The pair
    # sums then use only differences, and integer arithmetic retains the
    # smallest principal moment even when the arms are nearly collinear.
    xx = yy = zz = xy = xz = yz = lx = ly = lz = 0
    for i, j in ((0, 1), (1, 2), (0, 2)):
        mi, mj = _MASS[i], _MASS[j]
        w = mi * mj
        a, c, d = x[i][0] - x[j][0], x[i][1] - x[j][1], x[i][2] - x[j][2]
        u, v, t = (mj * s - mi * r for s, r in zip(p[i], p[j], strict=True))
        xx += w * (c * c + d * d)
        yy += w * (a * a + d * d)
        zz += w * (a * a + c * c)
        xy -= w * a * c
        xz -= w * a * d
        yz -= w * c * d
        lx += c * t - d * v
        ly += d * u - a * t
        lz += a * v - c * u

    # rot / den = M times L_cm^T I_cm^+ L_cm.
    aa = yy * zz - yz * yz
    ab = xz * yz - xy * zz
    ac = xy * yz - xz * yy
    den = xx * aa + xy * ab + xz * ac
    if den:
        bb = xx * zz - xz * xz
        bc = xy * xz - xx * yz
        cc = xx * yy - xy * xy
        rot = aa * lx**2 + bb * ly**2 + cc * lz**2 + 2 * (ab * lx * ly + ac * lx * lz + bc * ly * lz)
    else:
        # Linear geometry. L lies perpendicular to the line, where both
        # eigenvalues are trace/2. Coincident sites have L=0 as well.
        den = (xx + yy + zz) or 1
        rot = 2 * (lx**2 + ly**2 + lz**2)

    # Remove translation from the synchronized kinetic numerator. The
    # subcycle convention already includes the kinetic factor of one half.
    whole = sum(b.dot(r, r) * (sub.BASE // m) for r, m in zip(p, _MASS, strict=True))
    cm = sum(sum(axis) ** 2 for axis in zip(*p, strict=True))
    internal = _TOTAL * whole - sub.BASE * cm
    vib = internal * den - sub.BASE * rot
    if den <= 0 or rot < 0 or vib < 0:
        raise ArithmeticError("invalid kinetic projection")
    scale = den * _TOTAL * _SCALE
    return vib / (sub.BASE * scale), rot / scale


def energy(frame: b.State, kick: sub.Vecs, ids: tuple[int, int, int]) -> tuple[float, float, float]:
    """Isolated potential, vibrational KE, rotational KE in eV. IDs are H, central O, terminal O.

    The sum is internal energy relative to separated atoms. The caller
    establishes the strict component. Use the *full* instantaneous kick.
    """
    if len(set(ids)) != 3 or min(ids) < 0 or tuple(frame.species[i] for i in ids) != _SP:
        raise ValueError("expected distinct H,O,O")
    h, center, end = (frame.x[i] for i in ids)
    a = _arm(h, center, frame.box)
    d = _arm(end, center, frame.box)
    # Include the possible H...O taper, even if that edge is not a strict bond.
    edges = {(0, 1): a, (1, 2): (-d[0], -d[1], -d[2]), (0, 2): _arm(h, end, frame.box)}
    potential = PEROXIDE.potential(_SP, edges)
    p = b.plus(tuple(frame.p[i] for i in ids), tuple(kick[i] for i in ids))
    vib, rot = _kinetic((a, b.ZERO, d), p)
    return potential / b.U, vib, rot
