"""Off-ledger canonical sampling for ReactiveMD collisions, RM-15, RM-17, RM-19 and RM-20.

Each reagent is conditioned on inner connected arms (HH < 1.10, OH < 1.30,
OO < 1.60 Å). In HOO the terminal H and O must also be outside the 1.80 Å
stencil, including its one-unit halo. The sampling measure is classical
Cartesian phase space, with no zero-point offset. No temperature, probability,
or floating-point velocity enters an integer fine step.
"""

from __future__ import annotations

from math import cos, exp, isfinite, isqrt, log, pi, sin, sqrt, tau
from random import Random

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import argon
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md.coordination import _well8

KB = 8.617333262145e-5
AMU = float(md.AMU_A2_FS2_IN_EV)
MASS = tuple(m / 1024 for m in b.MASS)
DT = md.DT_FS / 8
BOX = 4096 * b.Q
SP = ((0, 0, 1, 0), (1, 0, 0), (0, 1, 1), (0, 0, 1, 1), (1, 0, 0, 1, 1))
SPLIT = (2, 1, 1, 1, 2)
RADIUS = (4.0, 2.7, 2.9, 4.5, 5.6)
_INNER = (110, 130, 160)
_ORDER = int(b.order(b.S))
_DEPTH = (4.7446, 4.621, 5.213)
_FIT = (4.478, 4.411, 5.117)


def _masses(case: int) -> tuple[float, float, float]:
    sp, n = SP[case], SPLIT[case]
    a = sum(MASS[e] for e in sp[:n])
    c = sum(MASS[e] for e in sp[n:])
    return a, c, a * c / (a + c)


def mean_speed(case: int, temp: int) -> float:
    """Mean relative speed under the Maxwell distribution, Å/fs."""
    return sqrt(8 * KB * temp / (pi * AMU * _masses(case)[2]))


def _accept(g: Random, gap: float, kt: float) -> bool:
    # A violated envelope must never silently saturate the rejection probability.
    if gap < -1e-10:
        raise ArithmeticError("radial envelope")
    return g.random() < exp(-gap / kt)


def _arm(g: Random, kt: float, law: int, kind: int, hoo: bool) -> tuple[b.Vector, float]:
    """Uniform ball gives r² dr dΩ. Return the accepted vector and energy above its envelope floor."""
    reach = b.Q * _INNER[kind]
    while True:
        r = reach / 100 * g.random() ** (1 / 3)
        z, phi = g.uniform(-1, 1), tau * g.random()
        rho = r * sqrt(1 - z * z)
        u = round(rho * cos(phi)), round(rho * sin(phi)), round(r * z)
        s = b.dot(u, u)
        if s == 0 or 10000 * s >= reach**2:
            continue
        if law == 6:
            # Inner HOO has OH order h(S), OO order one and no HOH term.
            order = _ORDER if hoo and kind == 1 else b.S
            v, a, _, _ = b.radial(kind, s)
            # Hermite interpolation can undershoot the analytic minimum by
            # several neV. A constant envelope offset cancels on acceptance.
            gap = b.pair_energy(v, a, order) / b.U + _DEPTH[kind] * (order / b.S) ** 2 + 1e-7
        else:
            length = isqrt(s << 128)
            energy, occ = _well8(kind, length)
            gap = energy / b.S + _FIT[kind]
            if hoo and kind == 1:
                gap -= 2.328 * (1 - occ / b.S)
            if hoo and kind == 2:
                gap = min(gap, _well8(3, length)[0] / b.S + 2.789)
        if _accept(g, gap, kt):
            return u, gap


def _geometry(g: Random, kt: float, law: int, sp: tuple[int, ...]) -> tuple[b.Vector, ...]:
    if len(sp) == 1:
        return (b.ZERO,)
    if len(sp) == 2:
        return (_arm(g, kt, law, sum(sp), False)[0], b.ZERO)
    # Independent isotropic arms give uniform dcos(theta) before weighting.
    # On the nonbridged domain the TRANSFER term vanishes. With OH occupancy p,
    # V+7.200 = [Voh+4.411-2.328(1-p)] + (1-p)(Voo+5.117)
    #           + p(Vradical+2.789+angular). The last two terms together
    # dominate the smaller radial gap, since the angular penalty is nonnegative.
    while True:
        u, oh = _arm(g, kt, law, 1, True)
        v, oo = _arm(g, kt, law, 2, True)
        if 10000 * sum((a - c) ** 2 for a, c in zip(u, v, strict=True)) <= (180 * b.Q + 100) ** 2:
            continue
        if law != 6:
            edges = {(0, 1): u, (1, 2): (-v[0], -v[1], -v[2])}
            gap = md.ATCT.potential(sp, edges) / b.U + 7.200
            if not _accept(g, gap - oh - oo, kt):
                continue
        return u, b.ZERO, v


def _fragment(
    g: Random, kt: float, law: int, sp: tuple[int, ...], center: b.Vector, speed: float
) -> tuple[list[b.Vector], list[b.Vector]]:
    """Project the independent Maxwell velocities onto zero internal COM motion.

    This samples both rotation and vibration, including the instantaneous
    moment of inertia. Only rigid translation is removed from each reagent.
    """
    offsets = _geometry(g, kt, law, sp)
    m = [b.MASS[e] for e in sp]
    total = sum(m)
    xyz = [[0] * 3 for _ in sp]
    mom = [[0] * 3 for _ in sp]
    for k in range(3):
        origin = b.nearest(sum(w * d[k] for w, d in zip(m, offsets, strict=True)), total)
        v = [g.gauss(0, sqrt(kt / (AMU * MASS[e]))) for e in sp]
        shift = (speed if k == 0 else 0.0) - sum(w * t for w, t in zip(m, v, strict=True)) / total
        for i, w in enumerate(m):
            xyz[i][k] = center[k] + offsets[i][k] - origin
            mom[i][k] = round(16 * w * b.Q * md.DT_FS * (v[i] + shift))
    return [(x, y, z) for x, y, z in xyz], [(x, y, z) for x, y, z in mom]


def sample(law: int, case: int, temp: int, seed: int, bmax: float) -> tuple[b.State, float, float]:
    """Return a staggered N=8 frame, impact in Å and incident energy in eV.

    Cases in order are HH|OH, O|HH, H|OO, H|HOO, OH|HOO. The first fragment
    approaches along +x. Speed is sampled from flux-weighted Maxwell, so
    the rate estimator multiplies probability by area and mean_speed once.
    """
    if law not in (6, 8, 9, 10, 11, 12, 13, 14, 17) or not 0 <= case < len(SP) or not isfinite(temp) or temp <= 0:
        raise ValueError("law, case or temperature")
    if not 0 < bmax <= RADIUS[case]:
        raise ValueError("impact disk outside launch sphere")
    g = Random(seed)
    sp, n = SP[case], SPLIT[case]
    ma, mb, mu = _masses(case)
    kt = KB * temp
    impact = bmax * sqrt(g.random())
    energy = -kt * (log(1 - g.random()) + log(1 - g.random()))
    speed = sqrt(2 * energy / (AMU * mu))
    az = tau * g.random()
    dx = sqrt(RADIUS[case] ** 2 - impact**2)
    mid = BOX // 2
    center = mid - round(dx * b.Q), mid + round(impact * cos(az) * b.Q), mid + round(impact * sin(az) * b.Q)
    x, p = _fragment(g, kt, law, sp[:n], center, speed * mu / ma)
    y, q = _fragment(g, kt, law, sp[n:], (mid, mid, mid), -speed * mu / mb)
    pos, full = tuple(x + y), p + q
    if any(i < n <= j for i, j in b.neighbours(BOX, pos)):
        raise ArithmeticError("nonisolated launch")
    # Correct the total integer rounding residual before staggering R = Psync - J.
    px, py, pz = zip(*full[:-1], strict=True)
    full[-1] = -sum(px), -sum(py), -sum(pz)
    frame = b.State(BOX, sp, pos, tuple(full))
    if law in (12, 13) and case == 4:
        # The five-site term has longer OH support than neighbours().
        # Every active role assignment must cross the initial split.
        for a in range(n):
            for c in range(n, len(sp)):
                if sp[a] != sp[c] and 10000 * sum((pos[a][k] - pos[c][k])**2 for k in range(3)) <= (245*b.Q+100)**2:
                    raise ArithmeticError("OH capture support at launch")
    if law == 17 and case == 3:
        # The launch sphere must clear the midpoint attraction including
        # both independent one-quantum derivative probes.
        d = tuple(2*h-a-c for h, a, c in zip(pos[0], pos[2], pos[3], strict=True))
        if sum(x*x for x in d) <= (8*b.Q+1)**2:
            raise ArithmeticError("singlet capture support at launch")
    if law == 11:
        f = md.COUPLED.forces(frame)
    elif law == 10:
        f = md.TRANSFER_SADDLE.forces(frame)
    else:
        f = frame.forces() if law == 6 else md.ATCT.forces(frame) if law == 8 else md.TRANSFER.forces(frame)
    return b.State(BOX, sp, pos, b.plus(frame.p, f.kick, -1)), impact, energy


def sample_argon(case: int, temp: int, seed: int, side: int) -> tuple[argon.Frame, float, float]:
    """Case 5. Keep the case-2 draw and sample translation and Ar separately."""
    if case != argon.CASE or type(side) is not int or side not in argon.SIDES:
        raise ValueError("argon case or side")
    bare, impact, energy = sample(9, 2, temp, seed, RADIUS[2])
    box = side * b.Q
    pos = [sub.vector(*(a - BOX // 2 + box // 2 for a in v)) for v in bare.x]
    g = Random(seed + 2000000000000000000)
    while len(pos) < len(argon.SPECIES):
        point = sub.vector(*(g.randrange(box) for _ in range(3)))
        if all(not argon.near(i, argon.delta(point, r, box)) for i, r in enumerate(pos)):
            pos.append(point)

    # Give HOO a single Maxwell COM velocity. Subtract the seven-body
    # mass-weighted mean from that and the four independent Ar velocities.
    masses = argon.MASSES
    momenta = list(b.plus(bare.p, md.TRANSFER.forces(bare).kick)) + [b.ZERO] * 4
    for k in range(3):
        def velocity(mass: int) -> float:
            return g.gauss(0, sqrt(KB * temp * 1024 / (AMU * mass)))

        v = [velocity(sum(masses[:3]))] * 3 + [velocity(m) for m in masses[3:]]
        mean = sum(m*u for m, u in zip(masses, v, strict=True)) / sum(masses)
        for i, mass in enumerate(masses):
            p = list(momenta[i])
            p[k] += round(16 * mass * b.Q * md.DT_FS * (v[i] - mean))
            momenta[i] = sub.vector(*p)
    momenta[-1] = sub.vector(*(-sum(p[k] for p in momenta[:-1]) for k in range(3)))
    frame = argon.Frame(box, tuple(pos), tuple(momenta))
    return argon.Frame(box, frame.x, b.plus(frame.p, frame.forces().kick, -1)), impact, energy

# Law 15 has its own frame, so case 5 remains the isolated Ar experiment.
AIR_SPECIES = {6: (b.O, air.N, air.N), 7: (air.N, b.O, b.O)}
REVERSE_AIR = {6: (air.N, air.N, b.O), 7: (b.O, b.O, air.N)}
AIR_RADIUS = 3


def air_mu(case: int, *, reverse: bool = False) -> float:
    a, d, e = (REVERSE_AIR if reverse else AIR_SPECIES)[case]
    m, n = air.MASS[a], air.MASS[d] + air.MASS[e]
    return m * n / (1024 * (m + n))


def sample_air(
    case: int, temp: int, seed: int, *, reverse: bool = False,
) -> tuple[air.Frame, float, float, float, float]:
    """RM-23 measure for atom + diatom, including a mass-centered NO target."""
    if type(case) is not int or case not in AIR_SPECIES or type(temp) is not int or temp <= 0 or type(seed) is not int:
        raise ValueError("air launch")
    if type(reverse) is not bool:
        raise ValueError("air direction")
    sp = (REVERSE_AIR if reverse else AIR_SPECIES)[case]
    _, d, e = sp
    m, n = air.MASS[d], air.MASS[e]
    g = Random(seed)
    kt = KB * temp
    impact = AIR_RADIUS * sqrt(g.random())
    energy = -kt * (log(1 - g.random()) + log(1 - g.random()))
    az = tau * g.random()
    dx = sqrt(AIR_RADIUS**2 - impact**2)
    mid = BOX // 2
    atom = mid - round(dx*b.Q), mid + round(impact*cos(az)*b.Q), mid + round(impact*sin(az)*b.Q)
    kind = air.KINDS[d][e]
    de, _, _, inner, _ = air.PARAM[kind]
    while True:
        r = inner / 100 * g.random() ** (1/3)
        z, phi = g.uniform(-1, 1), tau*g.random()
        rho = r * sqrt(1 - z*z)
        u = round(rho*cos(phi)*b.Q), round(rho*sin(phi)*b.Q), round(r*z*b.Q)
        sq = b.dot(u, u)
        if not 0 < 10000*sq < (inner*b.Q)**2:
            continue
        rep, att, _, _ = air.radial(kind, isqrt(sq))
        gap = (rep-att)/air.F + float(de) + 1e-6
        if _accept(g, gap, kt):
            break
    origin = sub.vector(*(mid - b.nearest(m * v, m + n) for v in u))
    x = atom, sub.vector(*(v+w for v,w in zip(origin,u,strict=True))), origin
    if any(i == 0 for i, _ in b.neighbours(BOX, x)):
        raise ArithmeticError("nonisolated air launch")
    # Relative-coordinate form of subtracting the internal COM velocity.
    red = m * n / (1024 * (m + n))
    vr = tuple(g.gauss(0, sqrt(kt / (AMU * red))) for _ in range(3))
    internal = AMU * red * sum(v*v for v in vr) / 2
    momentum = sqrt(2 * energy * air_mu(case, reverse=reverse) / AMU)
    unit = 16 * b.Q * md.DT_FS
    p0 = round(1024 * momentum * unit), 0, 0
    p1 = sub.vector(*(
        round(unit * (1024 * red * v - (1024 * m / (m+n) * momentum if k == 0 else 0)))
        for k, v in enumerate(vr)
    ))
    p2 = sub.vector(*(-v-w for v,w in zip(p0,p1,strict=True)))
    frame = air.Frame(BOX, sp, x, (p0, p1, p2))
    p = b.plus(frame.p, frame.forces().kick, -1)
    return air.Frame(BOX, sp, x, p), impact, energy, internal, gap
