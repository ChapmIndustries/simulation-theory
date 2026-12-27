"""Registered XB-8. Integer dynamics, integer root bounds and integer gates."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from functools import cache
from hashlib import sha256
from math import isqrt
from pathlib import Path

import numpy as np

from simtheory.contracts.walk_crossed import D, Q, RULE, Crossed, shape
from simtheory.contracts.walk_waves import require

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-27_walk_crossed8_REGISTRATION.md"
PIN = "eaf6f44c8177d5f5db7c05c57292d96006c49522c2c323bae30ef8d255e228b4"
CASES = (
    (16, 1, 16),
    (16, 2, 16),
    (16, -1, 16),
    (16, 1, -16),
    (32, 1, 8),
    (16, 0, 16),
    (32, 0, 8),
    (16, 1, 0),
    (16, 0, 0),
)
U = 1 << 160  # root units
F = 1 << 100  # reported quantities, before decimal rendering
GUARD = F >> 72
LIMIT = F >> 60


def freeze():
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "registration drift")


@cache
def bounds(k):
    """Enclose U*cos(2*pi*k/Q) by integer half-angle recursion."""
    k %= Q
    if k > D:
        return bounds(Q - k)
    if k > Q // 4:
        lo, hi = bounds(D - k)
        return -hi, -lo
    if k == 0:
        return U, U
    if k == Q // 4:
        return 0, 0
    lo, hi = bounds(2 * k)
    return isqrt((U + lo) * (U // 2)), 1 + isqrt((U + hi) * (U // 2))


def root(k):
    return bounds(k)[0], bounds(Q // 4 - k)[0]


def add(a, j, v):
    sign, k = divmod(j % Q, D)
    a[k] += -v if sign else v


def launch(walk):
    n, b = walk.n, walk.b
    require(walk.gauge == 0, "prepare in A")
    a = np.zeros(shape(n), dtype=object)
    if not b:
        a[:, n // 2, n // 2, 0] = 1
        return a
    m, levels = (274, ((907, 422), (729, 685))) if n == 16 else (187, ((952, 306), (859, 513)))
    for level, (re, im) in enumerate(levels):
        h = np.zeros_like(a)
        for row in range(n):
            for col in range(n):
                x, y = col - n // 2, row - n // 2
                r2 = x * x + y * y
                amp = ((1 << 16) * (2 * n - 3) ** r2) // (2 * n) ** r2
                j = b * x * y // 2
                site = h[:, row, col]
                if level:
                    add(site[0], j, m * x * amp)
                    add(site[0], j + Q // 4, -m * y * amp * (1 if b > 0 else -1))
                else:
                    add(site[0], j, 1000 * amp)
                site[1:] = site[0]
        sh = walk.stream(h, 0)
        a += 1000 * h - re * sh - im * np.concatenate((-sh[..., D // 2 :], sh[..., : D // 2]), axis=-1)
    return a


def check_links(walk, t):
    ax, ay = walk.links(t)
    bx, by = walk.links(t + 1)
    curl = ax + np.roll(ay, -1, 1) - np.roll(ax, -1, 0) - ay
    require(np.all((curl - walk.b) % Q == 0), "space loop")  # type: ignore[arg-type]  # scalar np.bool_
    require(np.all((ax - bx - walk.e) % Q == 0) and np.all((ay - by) % Q == 0), "time loop")  # type: ignore[arg-type]  # scalar np.bool_


def trace(a):
    q = a.ravel()
    return q @ q


def overlap(p, r, c, s, den):
    """<p+i r,T(p+i r)> in F units, T a positive X hop with phase (c+i s)/U."""
    x, y = np.roll(p, 1, -1), np.roll(r, 1, -1)
    re = (p * x + r * y).sum()
    im = (p * y - r * x).sum()
    return ((re * c - im * s) * F // (den * U), (im * c + re * s) * F // (den * U))


def observe(a, t, e, den):
    # type: (tuple[np.ndarray, np.ndarray], int, int, int) -> tuple
    """Use unscaled launch norm shifted by 2*t. Nothing here feeds the walk."""
    co, si = root(-e * t)
    c = overlap(*a, co, si, den)
    p, r = (v.sum(axis=0) - 2 * v[1::2] for v in a)  # raw N,S departures
    kp = overlap(p, r, co, si, 4 * den)
    x, y = np.roll(p, 1, -1), np.roll(r, 1, -1)
    dp, dr = U * p - co * x + si * y, U * r - co * y - si * x
    north, south = (dp * dp + dr * dr).sum(axis=(1, 2))
    return c, kp, (north - south) * F // (8 * den * U * U)


def correction(prev, cur, e, b):
    (c, kp, h), cp = prev, cur[0]
    ce, se = root(e)
    cb, sb = root(b)
    require(abs(sb) > U // 8, "small divisor")
    return (-se * cp[0] // sb, -U * (cp[1] - c[1]) // sb, (U - ce) * cp[1] // sb, (cb - U) * kp[1] // sb, h)


def current(weights, den):
    east, north, west, south = weights
    return (west - east) * F // den, (south - north) * F // den


def centres(path, w):
    """Two box averages. Path can have any number of components."""
    return [
        tuple(
            sum(row[k] for u in range(w) for row in path[j * 2 * w + u : j * 2 * w + u + w]) // (w * w)
            for k in range(len(path[0]))
        )
        for j in range(3)
    ]


def velocity(m, w, i=0, j=2):
    return tuple((y - x) // (2 * w * (j - i)) for x, y in zip(m[i], m[j], strict=True))


def gate(v, e, b, half):
    """Use strict inwards margins for every measured threshold."""
    x, y = v
    if not b:
        return max(abs(x), abs(y)) + GUARD <= LIMIT
    if e == 0:
        return 500 * (max(abs(x), abs(y)) + GUARD) <= (2 if half else 1) * F
    error = max(abs(b * x), abs(b * y + e * F))
    return (5 if half else 10) * (error + abs(b) * GUARD) <= abs(e) * F


def orbit(path, w):
    residual = []
    for t in range(w // 2, 6 * w - w // 2 + 1):
        segment = path[t - w // 2 : t + w // 2 + 1]
        residual.append(tuple(path[t][k] - sum(p[k] for p in segment) // (w + 1) for k in range(2)))
    radii = [isqrt(x * x + y * y) for x, y in residual]
    ok = min(radii) >= F // 4 + GUARD
    turns = 0
    for (x, y), (u, v) in zip(residual, residual[1:]):
        ok &= min(abs(y), abs(v)) > GUARD and x * u + y * v > 1024 * F * GUARD
        if (y <= 0 < v) or (v <= 0 < y):
            det = x * v - y * u
            ok &= abs(det) > 1024 * F * GUARD
            if y <= 0 < v and det > 0:
                turns += 1
            elif v <= 0 < y and det < 0:
                turns -= 1
    return (ok and abs(turns) >= 3, turns, min(radii), max(radii))


def decimal(x, digits=8):
    a, b = divmod((abs(x) * 10**digits + F // 2) // F, 10**digits)
    return ("-" if x < 0 else "") + f"{a}.{b:0{digits}d}"


def vector(v):
    return "(" + ",".join(map(decimal, v)) + ")"


def verdict(ok):
    return "PASS" if ok else "FAIL"


def measure(case):
    freeze()
    n, e, b = case
    w = 20 if n == 16 else 28
    wa, wb = (Crossed(n, e, b, g) for g in (0, 1))
    frame = wa.frame()
    a = launch(wa)
    other = frame(a)
    basis = np.array([root(k) for k in range(D)], dtype=object).T
    require(max(bounds(k)[1] - bounds(k)[0] for k in range(Q)) < 1 << 16, "root enclosure")
    tr = trace(a)
    path = [(0,) * 7]
    top = norm_err = budget_err = 0
    probe = None
    prev = None
    den = 0
    for t in range(6 * w + 1):
        if t:
            a = wa.step(a, t - 1)
            other = wb.step(other, t - 1)
        for walk in (wa, wb):
            check_links(walk, t)
        require(np.array_equal(frame(a), other), "frame mismatch")
        require(trace(a) == tr << (2 * t), "trace norm")
        p, r = (a @ col for col in basis)
        rho = p * p + r * r
        weights = rho.sum(axis=(1, 2))
        total = sum(weights)
        if not t:
            den = total
            require(den > 0 and tr * U * U <= 1024 * den, "ill-conditioned launch")
        actual = den << (2 * t)
        norm_err = max(norm_err, (abs(total - actual) * F + actual - 1) // actual)
        cur = observe((p, r), t, e, actual) if b else None
        if t:
            x, y = current(weights, actual)
            top = max(top, abs(x), abs(y))
            terms = correction(prev, cur, e, b) if b else (0,) * 5
            if b:
                budget_err = max(budget_err, abs(sum(terms) - y))
            path.append(tuple(u + v for u, v in zip(path[-1], (x, y, *terms), strict=True)))
        if not b and t == 3:
            probe = rho[2, n // 2, n // 2 + 1] * F // actual
        prev = cur
    m = centres(path, w)
    v = velocity(m, w)
    halves = [velocity(m, w, j, j + 1)[:2] for j in range(2)]
    drift = gate(v[:2], e, b, False) and all(gate(h, e, b, True) for h in halves)
    audit = max(norm_err, budget_err) + GUARD <= LIMIT
    lines = [
        f"L={n} e={e} b={b} hops={6 * w} V={vector(v[:2])} halves={' '.join(map(vector, halves))}",
        " M " + " ".join(vector(c[:2]) for c in m),
        f" P every {w // 2} " + " ".join(vector(pt[:2]) for pt in path[:: w // 2]),
    ]
    if b:
        extra, turns, small, big = orbit(path, w)
        lines.append(
            f" corrections={vector(v[2:])} winding={turns} radius={vector((small, big))} orbit={verdict(extra)}"
        )
    else:
        sn = root(e)[1]
        want = (U * U + sn * sn) * F // (16 * U * U)
        extra = max(top, abs(probe - want)) + GUARD <= LIMIT
        lines.append(f" west3={decimal(probe, 12)} expected={decimal(want, 12)} null={verdict(extra)}")
    lines.append(f" frame=exact trace=exact norm_and_budget={verdict(audit)} drift={verdict(drift)}")
    return audit and drift and extra, "\n".join(lines)


def main():
    freeze()
    print(f"XB-8 rule={RULE:#x} registration_sha256={PIN} gauges=2")
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(measure, CASES))
    for _, record in results:
        print(record)
    passed = all(ok for ok, _ in results)
    print(f"XB-8 {verdict(passed)} cases={sum(ok for ok, _ in results)}/{len(CASES)}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
