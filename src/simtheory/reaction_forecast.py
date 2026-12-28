"""Prospective XB-12 observer. No fields, measured currents or transition calls.

Use the XB-7 two-mode preparation, then the extended-source power shell
of runs/2026-12-28_walk_radiate9g_REGISTRATION.md. All floating point
operations here are outside the state. Power is in Yee shadow units/tick.
"""

import math

import numpy as np

from simtheory.contracts.lattice_em import DIRS
from simtheory.contracts.walk_magnetic import grid
from simtheory.radiate_metrics import XB7
from simtheory.walk_landau7 import TAU, angles, normalized, project


def phasor(q):
    """Peak link current, indexed by tail, in the exp(-i omega t) convention.

    Repeat the design part of walk_landau7.packet before rounding or adding
    the two levels. If F is the uniform-coin lift, S the magnetic flip-flop
    shift and G the Grover reflection, SG takes F to SF and SF to
    2 cos(theta) SF - F. Thus F - z SF has eigenvalue z=exp(+i theta).
    For equal-amplitude normalized levels, each outgoing port has weight
    |(r0 z0^t + r1 z1^t)/sqrt(2)|^2. Its AC part has peak r0 conj(r1)
    since theta1 > theta0. A one-tick change of time origin contributes
    only a common phase. The charge is four. Streaming phases drop out.

    The preparation is on the magnetic cell. Embed that one tile in the
    plane before pairing the two directions of each link. This retains
    boundary emissions and supplies zero incoming current from outside.
    The fixed two-level shape is a hypothesis about the native launch.
    """
    if type(q) is not int or q not in XB7:
        raise ValueError("XB-7 flux denominator")
    x, y = grid(q)
    f0 = normalized(project((x == 0) & (y == 0), 0))
    candidates = [project((np.sin(TAU*x/q) + h*1j*np.sin(TAU*y/q)) * f0, 1) for h in (-1, 1)]
    f1 = normalized(max(candidates, key=np.linalg.norm))
    theta = angles(1, q)
    raw = []
    for j, f in enumerate((f0, f1)):
        shifted = np.empty((4, q, q), dtype=complex)
        for d, (dx, dy) in enumerate(DIRS):
            part = f * np.exp(1j * dy * TAU*x/q) / 2
            shifted[(d + 2) % 4] = np.roll(part, (dy, dx), (0, 1))
        mode = normalized(f[None] / 2 - np.exp(1j * theta[j]) * shifted)
        raw.append(mode.sum(axis=0) / 2 - mode)
    peak = np.pad(4 * raw[1].conj() * raw[0], ((0, 0), (1, 1), (1, 1)))
    return np.stack((peak[0] - np.roll(peak[2], -1, 1), peak[1] - np.roll(peak[3], -1, 0)))


def shell(current, omega, panels=256):
    """XB-9g outgoing total for any distributed peak phasor below the saddle.

    Integrate (pi sin omega/2) |C J(k)|^2/(4s) delta(s-D) d^2k/(2pi)^2.
    Here s=u+v, u=sin^2(kx/2), v=sin^2(ky/2) and D=4 sin^2(omega/2).
    On each of four sign branches the change u=D sin^2(t), v=D-u
    leaves 2 dt/sqrt((1-u)(1-v)). Take equal midpoint panels on
    [0,pi/2]. Coherently sum all links before squaring the forward curl.
    """
    if not 0 < omega < math.pi / 3 or type(panels) is not int or panels < 1:
        raise ValueError("lower band and positive midpoint count required")
    j = np.asarray(current, dtype=complex)
    if j.ndim != 3 or j.shape[0] != 2 or not j.size or not np.isfinite(j).all():
        raise ValueError("expected finite (2, height, width) phasor")
    d = 4 * math.sin(omega / 2)**2
    dt = math.pi / (2 * panels)
    u = d * np.sin((np.arange(panels) + 0.5) * dt)**2
    v = d - u
    kx = 2 * np.arcsin(np.sqrt(u))
    ky = 2 * np.arcsin(np.sqrt(v))
    jac = 1 / np.sqrt((1 - u) * (1 - v))
    total = 0.0
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        ex = np.exp(-1j * sx * np.outer(kx, np.arange(j.shape[2])))
        ey = np.exp(-1j * sy * np.outer(ky, np.arange(j.shape[1])))
        jx, jy = np.einsum("ri,cij,rj->cr", ey, j, ex)
        curl = (1 - np.exp(1j * sy * ky)) * jx + (np.exp(1j * sx * kx) - 1) * jy
        total += float(np.sum(jac * abs(curl)**2 / (4 * d)))
    return total * math.sin(omega) * dt / (4 * math.pi)


def point(omega, panels=256):
    """Return (analytic point coefficient, same-shell unit x-link integral).

    K(D(2-D)) = pi/(2 AGM(1,1-D)) below the saddle, parameter convention.
    Both numbers use peak current amplitude one, not RMS amplitude one.
    """
    value = shell([[[1]], [[0]]], omega, panels)
    a, b = 1.0, 1 - 4 * math.sin(omega / 2)**2
    for _ in range(20):
        a, b = (a + b) / 2, math.sqrt(a * b)
    return math.sin(omega) / (4 * a), value


def forecast(q, panels=256):
    """Radiated power at the published XB-7 frequency for flux 1/q."""
    drive = phasor(q)
    return shell(drive, TAU / XB7[q][0], panels)
