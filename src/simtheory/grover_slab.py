"""Registered Grover slab launch, observation and scattering functions."""
from __future__ import annotations

import cmath
import math
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory.contracts import walk_radiate as xb
from simtheory.contracts.walk_waves import require

PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-28_grover_slab_REGISTRATION.md"
PIN = "28fb4a050075229e21bb8f0455695a8e910075a9ddb1212b5183c2300a379367"
FROZEN = "32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9"
TONES = (.318332, .435702, .754034, .965094)
N, FIRST, END, SLAB = 1120, 192, 512, 23
JOBS = ((0, 0, False), (3, 0, False), (5, 0, False), (5, 256, True),
        (5, 256, False), (5, 512, False), (5, 1024, False))

LAUNCH = (
    (30, -116, -106, -12, -40, -19, -25, 46),
    (480, -1343, -972, 78, -382, -149, -411, 483),
    (3623, -8950, -5227, 1485, -2333, -677, -3473, 2751),
    (17927, -43020, -20433, 10486, -10945, -2685, -20433, 10486),
    (68330, -170669, -64662, 51536, -45111, -10486, -97589, 27955),
    (211129, -602118, -172533, 206235, -176851, -43020, -413896, 35128),
    (421125, -1714497, -328960, 617332, -603990, -170669, -1441530, -156491),
    (49858, -3440939, -307879, 1146106, -1603586, -602118, -3736873, -1146106),
    (-2587970, -3664153, 112580, 597704, -2713337, -1714497, -6245446, -3231285),
    (-6979546, 630679, 177346, -1691880, -1240436, -3440939, -5004549, -3490015),
    (-5979467, 6159990, -170731, -820582, 4729845, -3664153, 311969, 1985924),
    (2343276, 5870992, 2152101, 6159990, 7923063, 630679, 2152101, 6159990),
    (10320740, 1932363, 2869416, -828682, 1675264, 6159990, -1624047, 11676862),
    (3566753, -277978, 4861754, 9382971, -8279512, 5870992, 2128980, -6650197),
    (623856, -509490, 8185, 1090626, -3926773, 1932363, 521821, -1303381),
    (-216609, -251602, -771665, 136963, -1557803, -277978, 247315, -136963),
    (-182781, -85389, -462855, 54186, -349930, -509490, 2044, 138382),
    (-72235, -24280, -164814, 39034, -37523, -251602, -44055, 81725),
    (-21986, -6494, -44605, 18277, 4901, -85389, -26023, 26585),
    (-6055, -1801, -10351, 6494, 3804, -24280, -10351, 6494),
    (-1430, -490, -1917, 1746, 1097, -5543, -3094, 1095),
    (-257, -116, -245, 323, 170, -901, -651, 83),
    (-30, -15, -16, 32, 10, -84, -79, -6),
)


def freeze(path=PLAN):
    require(sha256(path.read_bytes()).hexdigest() == PIN, "registration changed")
    require(sha256(Path(xb.__file__).read_bytes()).hexdigest() == FROZEN, "XB-9 changed")
    require(27 + END + 2 < N // 2 - 2, "light cone")


def launch(pinned=False):
    p = np.zeros((4, 1, N, 8), object)
    if pinned:
        p[1, 0, N // 2, 0], p[3, 0, N // 2, 0] = 1, -1
    else:
        for x, row in enumerate(LAUNCH, N // 2 - 11):
            for i in range(4):
                p[i, 0, x, 0], p[i, 0, x, 4] = row[2 * i:2 * i + 2]
    return p


def guard(g, s):
    for a in (s.psi, s.rho, s.beta, s.j, s.e, s.b, s.a, s.p, s.charge, s.heat, s.links - g.bias):
        axis = -2 if a is not None and a.ndim >= 3 and a.shape[-1] in (4, 8) else -1
        require(not a.take([0, 1, -2, -1], axis=axis).any(), "guard")


def values(a, d):
    mid, _ = xb.embedding(16, 128)
    return np.asarray((a @ mid) / (d << 128), float)


def fingerprint(h, a):
    """Canonical signed binary integers with length prefix, fixed shape/order."""
    buf: bytearray = bytearray()
    for x in a.flat:
        x = int(x)
        size = (x.bit_length() + 8) // 8
        buf.extend(size.to_bytes(2, "little"))
        buf.extend(x.to_bytes(size, "little", signed=True))
    h.update(buf)


def observe(s, t):
    # Two cut fluxes, old Y for the transfer, old centered y momenta,
    # then both current components including all x between the cuts.
    i = N // 2 + np.array([20, 28])
    j = slice(N // 2 + SLAB, N // 2 + SLAB + 5)
    strip = slice(N // 2 + 20, N // 2 + 30)
    old = values(s.e[1, 0, i + 1], s.den)
    return np.r_[values(t.b[0, i], t.den), old + values(t.e[1, 0, i + 1], t.den),
                 old, values(2 * s.p[1, 0, j] - s.e[1, 0, j], 2 * s.den),
                 values(t.j[:, 0, strip], t.d).ravel()]


def predict(w, length, nu=0.0):
    """Right-to-left matching. Return R, T, A and (at zero rate) dA/dnu."""
    z = cmath.exp(-1j * w)
    k = 2 * math.asin(2 * math.sin(w / 2))
    v = cmath.exp(1j * k)
    c = 2 + 4 * (z - 1)**2 / z + (1 - nu / 2) * (z - 1) / (z - 1 + nu)
    a, b = 1, v
    power = 0.0
    for _ in range(length):
        power += abs(a)**2
        a, b = c * a - b, a
    inc = (b - a / v) / (v - 1 / v)
    r, t = abs(a / inc - 1)**2, abs(1 / inc)**2
    return r, t, 1 - r - t, power * t / (2 * math.tan(w / 2) * math.sin(k))


def lock(data, w):
    ns = np.arange(FIRST, END)
    weight = np.sin(np.pi * (ns - FIRST) / (END - FIRST - 1))**6
    weight /= weight.sum()
    return 2 * (weight * np.exp(1j * w * ns)) @ (data - weight @ data)


def flux(a, i):
    return (a[i] * a[i + 2].conjugate()).real / 2
