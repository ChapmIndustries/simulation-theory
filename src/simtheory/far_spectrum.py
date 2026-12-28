"""XB-9g. Tone filters, outgoing resolvent, continuum and calorimeter observables."""

import math
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory import far_field as ff
from simtheory import far_source as fs
from simtheory.contracts.walk_radiate import cosine, curl
from simtheory.local_radiation import require

PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-28_walk_radiate9g_REGISTRATION.md"
PIN = "1947c37f8347e8fb0f65f1cd135b837ad03d2fdf49e08f623cdfe5342a91ec32"
SOURCE = "f665da6c17e1484d90c0046ce6766c2c032b4b47e9dad4b77e1cfc90ac3181b1"
MODES = (4, 6, 12, 18, 24, 29)
CUTS = ff.CUTS
END, HALF = 1984, 2304
LABELS = ("total", "E", "N", "W", "S", "NE", "NW", "SW", "SE")
REFERENCE = (0.08729706761, 0.08729693478, 0.08729661453)
PI = math.pi


def freeze():
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "XB-9g registration")
    fs.freeze()
    ff.domain(HALF, END, 213, CUTS)
    require(8 + fs.N + 2 < fs.BOX // 2 and fs.RADIUS + 1 < min(CUTS), "support")


def basis(key, path):
    if key == "P":
        point = np.zeros((2, 8, 8), dtype=object)
        point[0, 4, 4] = 1
        return [point], 1
    require(key == "W", "source")
    rows = fs.load(path, SOURCE)
    for i, p in enumerate(fs.P):
        rows[i] = rows[i] * p
    return rows, fs.UNIT * fs.PEAK


@cache
def phase(j):
    k = abs((j + 64) % 128 - 64)
    return Q(sum(cosine(k, 128, 80)), 2**81)


def tone(m, lag):
    if lag < 0:
        return Q(0)
    ramp = ((1 - phase(lag)) / 2) ** 2 if lag < 64 else Q(1)
    return ramp * phase(m * lag)


def omega(m):
    return 2 * PI * m / 128


def window(m, r):
    w = omega(m)
    d = 4 * math.sin(w / 2)**2
    u = d if d < 1 else d - 1
    axis = 2 * math.sin(w) / math.sqrt(u * (1 - u))
    diagonal = 4 * math.sin(w) / math.sqrt(d * (2 - d))
    tau = math.ceil(r * max(axis, diagonal))
    require(tau + 800 <= END, "ring-down")
    return tau + np.arange(289, 801)


def rel(x, ref):
    n = np.linalg.norm(ref)
    require(n > 0 and np.isfinite(n), "vanishing reference")
    return float(np.linalg.norm(x - ref) / n)


def phasor(rows, m):
    """Direct fundamental of the causal current after all taps settle."""
    w = omega(m)
    ticks = np.arange(1, len(rows)+1)
    t = np.arange(len(rows)+64, len(rows)+192)
    filt = np.array([float(tone(m, lag)) for lag in range(t[-1]+1)])
    # Project the actually driven plateau. No spatial reduction in a source.
    direct = (2 / len(t)) * np.exp(1j*w*t) @ filt[t[:, None]-ticks]
    j = np.exp(1j*w*ticks) @ rows.reshape(len(rows), -1)
    drift = rel(direct @ rows.reshape(len(rows), -1), j)
    return j.reshape(rows.shape[1:]), float(np.vdot(j, j).real), drift


def elliptic(w):
    """Point law by K(m)=pi/(2 AGM(1,sqrt(1-m)))."""
    a, b = 1.0, abs(1 - 4 * math.sin(w/2)**2)
    require(0 < w < PI/2 and b > 1e-14, "regular shell")
    for _ in range(12):
        a, b = (a+b)/2, math.sqrt(a*b)
    return math.sin(w) / (4*a)


def bins(edge):
    """Last coordinate runs upward on E,W and rightward on N,S."""
    r = edge.shape[1] // 2
    require(edge.shape == (4, 2*r) and r > 0 and r % 2 == 0, "edge grid")
    sides = edge.sum(axis=1)
    lo = edge[:, :r//2].sum(axis=1)
    hi = edge[:, -r//2:].sum(axis=1)
    corners = (hi[0]+hi[1], lo[1]+hi[2], lo[2]+lo[3], hi[3]+lo[0])
    return np.r_[sides.sum(), sides, corners]


def powers(fields):
    m, b = fields
    return bins((m * b.conj()).real / 8)


def gauss(panels):
    x, w = np.polynomial.legendre.leggauss(16)
    grid = ((np.arange(panels)[:, None] + (x+1)/2) / panels).ravel()
    return grid, np.tile(w/(2*panels), panels)


def continuum(j, w):
    """Independent angular integral for point samples at link midpoints."""
    h = j.shape[-1] // 2
    grid = np.arange(-h, h)
    q, weight = gauss(16)

    def integral(theta0, span):
        theta = theta0 + span * (q - 0.5)
        x, y = np.cos(theta), np.sin(theta)
        ex = np.exp(-2j*w*np.outer(x, grid))
        ey = np.exp(-2j*w*np.outer(y, grid))
        jx, jy = [(ey @ a * ex).sum(axis=1) for a in j]
        transverse = x*jy*np.exp(-1j*w*y) - y*jx*np.exp(-1j*w*x)
        return w * span / (4*PI) * (weight @ abs(transverse)**2)

    s = [integral(i*PI/2, PI/2) for i in range(4)]
    c = [integral(i*PI/2+PI/4, PI/2-2*math.atan(0.5)) for i in range(4)]
    return np.r_[sum(s), s, c]


def resolvent(w, panels):
    """k, lambda, weight*g_0. Stabilize the branch via cos(k*)-cos(k)."""
    d = 4 * math.sin(w/2)**2
    star = 2*math.asin(math.sqrt(d if d < 1 else d-1))
    x, g = gauss(panels)
    for width in (-star, PI-star):
        step = width*x*x
        k = star + step
        change = 2*np.sin(star+step/2)*np.sin(step/2)
        sign = 1 if d < 1 else -1
        half_a = sign + change
        radical = np.sqrt(abs(change * (2*sign+change)))
        if width * sign < 0:
            lam = half_a + 1j * radical
            delta = -2j * radical
        else:
            lam = 1 / (half_a + sign * radical)
            delta = 2 * sign * radical
        scale = (2 * abs(width) * x * g) / (2*PI*delta)
        for polarity in (1, -1):
            yield polarity * k, lam, scale


def green(j, w, cuts, panels):
    """Sommerfeld integral of the discrete Green function, no time stepping."""
    f = curl(j)
    h = len(f) // 2
    require(not f[[0, -1]].any() and not f[:, [0, -1]].any() and h < min(cuts), "source halo")
    u = np.arange(-h, h)
    z = np.exp(1j*w)
    outputs = {r: np.zeros((2, 4, 2*r), dtype=complex) for r in cuts}
    radius = max(cuts)
    for k, lam, weight in resolvent(w, panels):
        # The source is entirely on one side of every detector.
        # All normal distances are nonnegative even for evanescent modes.
        for start in range(0, len(k), 512):
            sl = slice(start, start+512)
            l = lam[sl]
            phase_in = np.exp(-1j*np.outer(k[sl], u))
            phase_out = np.exp(1j*np.outer(k[sl], np.arange(-radius, radius)))
            x, y = phase_in @ f, phase_in @ f.T
            coeff = np.stack(((1+z)/(1-z)*(1-l), 1+l)) * weight[sl]
            leading = l[:, None] ** (min(cuts)-1-u)
            trailing = l[:, None] ** (min(cuts)+u)
            moment = np.stack([(a*b).sum(axis=1) for a, b in
                               ((x, leading), (y, leading), (x, trailing), (y, trailing))])
            for r in cuts:
                modes = coeff[:, None, :] * moment[None, :, :] * l**(r-min(cuts))
                outputs[r] += modes @ phase_out[:, radius-r:radius+r]
    return outputs


def vec(a):
    return " ".join(f"{v:.12g}" for v in a)


def forecast(path, output):
    freeze()
    data = {"pin": np.array(PIN)}
    print("power order", *LABELS)
    for key in ("P", "W"):
        raw, d = basis(key, path)
        rows = np.array(raw, dtype=float) / float(d)
        del raw
        for m in MODES:
            name = f"{key}{m}"
            w = omega(m)
            j, drive, drift = phasor(rows, m)
            coarse, fine = (green(j, w, CUTS, n) for n in (96, 192))
            cont = continuum(j, w)
            data[name] = np.r_[drive, drift, cont]
            print(name, "omega", w, "L", drive, "plateau_rel", drift, "continuum", vec(cont))
            for r in CUTS:
                ticks = window(m, r)
                out = f"{name}_{r}"
                p = powers(fine[r])
                data[out] = fine[r]
                data[out+"_coarse"] = powers(coarse[r])
                err = np.max(abs((powers(coarse[r])-p)/p))
                print(out, ticks[0], ticks[-1], "quad_rel", err, "forecast", vec(p))
            if key == "P":
                print("elliptic", elliptic(w))
    with output.open("xb") as f:
        np.savez(f, **data)  # type: ignore[arg-type]
    print("forecast sha256", sha256(output.read_bytes()).hexdigest())
