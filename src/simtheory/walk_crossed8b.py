"""Registered XB-8b. Integer state and gates, decimal launch design and display."""

from __future__ import annotations

from decimal import ROUND_HALF_EVEN, Decimal, localcontext
from functools import cache
from hashlib import sha256
from math import factorial, gcd, isqrt
from pathlib import Path

import numpy as np

from simtheory.contracts.walk_crossed import D, Q, RULE, Crossed, shape, twist
from simtheory.contracts.walk_waves import require

from simtheory import walk_crossed8 as xb

PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-27_walk_crossed8b_REGISTRATION.md"
PIN = "bc77b8d900ab18b6f66877c96f4c81a57ec3fb1cace8e3760280d815e7703b34"
PI = Decimal("3.14159265358979323846264338327950288419716939937510")
F, U, GUARD, LIMIT = xb.F, xb.U, 1 << 30, xb.LIMIT
M = 10**6
WIDTH = {64: 10, 32: 14, 24: 16, 16: 20, 8: 28}
BOXES = {64: (4, 8, 16, 32), 32: (8, 16, 32), 24: (32,), 16: (16, 32), 8: (32,)}
SERIES = (64, 32, 16, 8)
fmt = xb.decimal
vec = xb.vector
status = xb.verdict


def freeze(path=PLAN):
    require(sha256(path.read_bytes()).hexdigest() == PIN, "GD registration drift")
    xb.freeze()
    require((RULE, Q, D, F, U) == (0x52500007, 256, 128, 1 << 100, 1 << 160), "units")
    require(max(xb.bounds(k)[1] - xb.bounds(k)[0] for k in range(Q)) < 1 << 16, "roots")


@cache
def design(b, scale):
    """Analytic launch coefficients and Gaussian exponent per squared cell."""
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 60, ROUND_HALF_EVEN
        beta = 2 * PI * b / Q
        levels: list[tuple[int, int]] = []
        sins: list[Decimal] = []
        for j in (0, 1):
            u = (2 * j + 1) * beta / 2
            c = sum(((-u) ** k / factorial(2 * k) for k in range(11)), Decimal(0))
            d = (1 - c * c).sqrt()
            sins.append(d)
            levels.append((round(M * c), round(M * d)))
        m = round(M * (beta / 2).sqrt() * sins[0] / sins[1])
        return beta * 2500 / scale**2, m, tuple(levels)


@cache
def amplitude(b, scale, rho):
    if b * b * rho >= 128**2:
        return 0
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 60, ROUND_HALF_EVEN
        return int((1 << 20) * (-design(b, scale)[0] * rho).exp())


def sites(n):
    for row in range(n):
        for col in range(n):
            yield row, col, col - n // 2, row - n // 2


def radius(n, b, scale):
    moment = total = 0
    for _, _, x, y in sites(n):
        rho = x * x + y * y
        a2 = amplitude(b, scale, rho) ** 2
        moment += rho * a2
        total += a2
    return isqrt(moment * F**2 // total)


def packet(walk, scale=100):
    """Scale in percent. The electric case uses a single travelling mode."""
    require(walk.gauge == 0 and scale > 0, "launch frame or width")
    b = walk.b
    a = np.zeros(shape(walk.n), dtype=object)
    if not b:
        for row, col, x, y in sites(walk.n):
            xb.add(a[0, row, col], 32 * x + 64 * y, 1)
        a[1:] = a[0]
        with localcontext() as ctx:
            ctx.prec = 60
            re, im = (round((1 << 30) * (Decimal(i) / 8).sqrt()) for i in (1, 7))
        shifted = walk.stream(a, 0)
        return (1 << 30) * a - re * shifted - im * twist(shifted, 64)
    _, m, levels = design(b, scale)
    for j, (re, im) in enumerate(levels):
        h = np.zeros_like(a)
        for row, col, x, y in sites(walk.n):
            amp = amplitude(b, scale, x * x + y * y)
            k = b * x * y // 2
            site = h[0, row, col]
            xb.add(site, k, (m * x if j else M) * amp)
            if j:
                xb.add(site, k + 64, -m * y * amp)
        h[1:] = h[0]
        shifted = walk.stream(h, 0)
        a += M * h - re * shifted - im * twist(shifted, 64)
    return a


def envelope(b):
    """Return signed sine offset, four positive limits, and capped net bound."""
    ce, se = xb.root(b // 8)
    cb, sb = xb.root(b)
    with localcontext() as ctx:
        ctx.prec = 60
        beta = int(F * 2 * PI * b / Q)
    root_beta = isqrt(beta * F)
    sine = F - 8 * se * F // sb
    a = beta * beta // (4 * F)
    d = beta * root_beta // (5 * F)
    t = 4 * (U - ce) * root_beta // sb
    v = (U - cb) * root_beta // (2 * sb)
    cap = min(abs(sine) + a + d + t + v, F // 3, beta * root_beta // (2 * F))
    return sine, a, d, t, v, cap


def curve(k):
    c, s = xb.root(k)
    return -s * F // isqrt(4 * U * U - c * c)


def rate(errors):
    """Return conservative product test and descriptive base-two log slopes."""
    if min(errors) <= GUARD:
        return False, "unresolved", "unresolved"
    a, b, c, d = errors
    g = GUARD
    falling = all(x - y > 2 * g for x, y in zip(errors, errors[1:]))
    lower = (a - g) ** 3 * (b - g) >= (1 << 10) * (c + g) * (d + g) ** 3
    upper = (a + g) ** 3 * (b + g) <= (1 << 20) * (c - g) * (d - g) ** 3
    with localcontext() as ctx:
        ctx.prec = 40
        logs = [Decimal(x).ln() / Decimal(2).ln() for x in errors]
        p = (3 * logs[0] + logs[1] - logs[2] - 3 * logs[3]) / 10
        adjacent = ",".join(f"{x - y:.6f}" for x, y in zip(logs, logs[1:]))
    return falling and lower and upper, f"{p:.6f}", adjacent


def period(j):
    """Infer a period from the current alone, separately return the lag-256 defect."""
    require(len(j) == 512, "two cycles")
    costs = {h: sum((j[i + h] - j[i]) ** 2 for i in range(192)) for h in range(128, 321)}
    best = min(costs, key=costs.__getitem__)
    other = min(cost for h, cost in costs.items() if not 254 <= h <= 258)
    resolved = 254 <= best <= 258 and costs[best] + 2 * (F**2 >> 57) < other
    defect = max(abs(j[i + 256] - j[i]) for i in range(256))
    return best, defect, resolved


def trajectory(n, e, b, scale, stop):
    """Yield physical current, decomposition, and overlap on each completed hop."""
    freeze()
    wa = Crossed(n, e, b, 0)
    a = packet(wa, scale)
    if b:
        wb = Crossed(n, e, b, 1)
        frame = wa.frame()
        other = frame(a)
    trace0 = xb.trace(a)
    co, si = np.array([xb.root(k) for k in range(D)], dtype=object).T
    den = 0
    prev = None
    for t in range(stop + 1):
        if t:
            a = wa.step(a, t - 1)
        xb.check_links(wa, t)
        if b:
            if t:
                other = wb.step(other, t - 1)
            xb.check_links(wb, t)
            require(np.array_equal(frame(a), other), "gauge conversion")
        require(xb.trace(a) == trace0 << (2 * t), "trace")
        p, r = a @ co, a @ si
        weights = (p * p + r * r).sum(axis=(1, 2))
        total = sum(weights)
        if not t:
            den = total
            require(den > 0 and trace0 * U * U <= 1024 * den, "conditioning")
        norm = den << (2 * t)
        require(abs(total - norm) * F <= (LIMIT - GUARD) * norm, "physical norm")
        x, y = xb.current(weights, norm) if t else (0, 0)
        terms: tuple[int, ...] = ()
        if b:
            cur = xb.observe((p, r), t, e, norm)
            if t:
                terms = xb.correction(prev, cur, e, b)
                require(abs(sum(terms) - y) + GUARD <= LIMIT, "translation identity")
            prev = cur
            overlap = cur[0]
        else:
            overlap = xb.overlap(p, r, *xb.root(-e * t), norm)  # type: ignore[call-arg]  # two components in the root pair
        yield t, x, y, terms, overlap


def magnetic(n, b, scale):
    path = [(0,) * 7]
    for t, x, y, terms, _ in trajectory(n, b // 8, b, scale, 168 if scale == 100 else 120):
        if t:
            path.append(tuple(v + z for v, z in zip(path[-1], (x, y, *terms), strict=True)))
    return path


def split(b, velocity):
    """Keep the gradient and loss separate before testing their cancellation."""
    x, y, first, endpoint, time, link, h = velocity
    sine, a, d, t, v, cap = envelope(b)
    delta = 8 * y + F
    loss = 8 * first + F - sine
    gradient = 8 * h
    residual = loss + gradient
    boundary = 8 * endpoint
    parts = (sine, residual, boundary, 8 * time, 8 * link)
    require(abs(sum(parts) - delta) + GUARD <= LIMIT, "integrated identity")
    gates = (("A", residual, a), ("D", boundary, d), ("T", 8 * time, t), ("B", 8 * link, v), ("net", delta, cap))
    failed = [name for name, value, limit in gates if abs(value) + GUARD > limit]
    return delta, delta - boundary, loss, gradient, parts, failed


def crossed():
    rows: dict[tuple[int, int, int, int], tuple[int, ...]] = {}
    passed = True
    for b, boxes in BOXES.items():
        print(f"b={b} e={b // 8} limits(S,a,d,t,v,cap)={vec(envelope(b))}")
        for n in boxes:
            for scale in (100, 80, 125) if n == b == 16 else (100,):
                path = magnetic(n, b, scale)
                windows = {WIDTH[b]}
                if scale == 100:
                    windows.add(28)
                    if n == b == 16:
                        windows.update((16, 24))
                print(
                    f" L={n} s%={scale} rms={fmt(radius(n, b, scale))} hops={len(path) - 1} frame,trace,norm,identity=PASS"
                )
                for w in sorted(windows):
                    velocity = xb.velocity(xb.centres(path, w), w)
                    raw, minus, loss, h, parts, failed = split(b, velocity)
                    rows[n, b, scale, w] = (*velocity[:2], raw, minus)
                    scored = scale == 100 and w == WIDTH[b]
                    if scored:
                        passed &= not failed
                    mark = ("FAIL:" + ",".join(failed) if failed else "PASS") if scored else "diag"
                    print(f"  w={w} V={vec(velocity[:2])} delta={fmt(raw)} delta-D={fmt(minus)} matched={mark}")
                    print(f"   S,A,D,T,B={vec(parts)} loss,H/r={vec((loss, h))}")

    def change(label, ref, new):
        a, z = rows[ref], rows[new]
        print(f"{label} dV={vec((z[0] - a[0], z[1] - a[1]))}")

    for b, boxes in BOXES.items():
        for n in boxes[1:]:
            change(f"box b={b} L={boxes[0]}->{n}", (boxes[0], b, 100, WIDTH[b]), (n, b, 100, WIDTH[b]))
    for scale in (80, 125):
        change(f"packet L=b=16 s%=100->{scale}", (16, 16, 100, 20), (16, 16, scale, 20))
    for w in (16, 24, 28):
        change(f"window L=b=16 w=20->{w}", (16, 16, 100, 20), (16, 16, 100, w))
    print(f"matched envelopes {status(passed)}")
    for fixed in (False, True):
        for common in (False, True):
            for k in (2, 3):
                sample = [rows[32 if fixed else Q // b, b, 100, 28 if common else WIDTH[b]] for b in SERIES]
                errors = tuple(abs(item[k]) for item in sample)
                ok, p, pairs = rate(errors)
                scored = not common and k == 2
                if scored:
                    passed &= ok
                label = "L32" if fixed else "diagonal"
                policy = "w28" if common else "matched"
                print(
                    f"rate {label} {policy} {'raw' if k == 2 else 'minusD'} abs={vec(errors)} p={p} adjacent={pairs} "
                    f"gate={status(ok) if scored else 'diag'}"
                )
    return passed


def phase_distance(c, index):
    return max(abs(x - y * F // U) for x, y in zip(c, xb.root(index), strict=True))


def electric(e):
    j: list[int] = []
    returns: list[int] = []
    peak = 0
    for t, x, _, _, c in trajectory(8, e, 0, 100, 512):
        peak = max(peak, phase_distance(c, -32 - e * t))
        diff = phase_distance(c, -32)
        if t and diff + GUARD <= LIMIT:
            returns.append(t)
        elif t:
            require(diff > LIMIT + GUARD, "unresolved return")
        if t:
            j.append(x)
    expected = Q // gcd(Q, abs(e))
    checks = {"phase": peak + GUARD <= LIMIT, "return": returns == list(range(expected, 513, expected))}
    err = max(abs(x - curve(32 + e * t)) for t, x in enumerate(j))
    change = j[32] - j[0]
    checks["curve"] = 20 * (err + GUARD) <= F if e else err + GUARD <= F >> 25
    if e:
        best, defect, resolved = period(j)
        checks["change"] = 25 * (change + GUARD) < -2 * F if e > 0 else 4 * (change - GUARD) > F
        checks["period"] = resolved
        checks["lag"] = 50 * (defect + GUARD) <= 3 * F
        summary = f"returns={returns} current_period={best} max_lag256={fmt(defect)}"
    else:
        summary = f"fixed_slices={len(returns) + 1} current_period=static"
    print(f"electric L=8 b=0 e={e:+d} {summary} phase_err_F={peak} trace,norm=PASS")
    print(f" Jx(1+32i)={vec(j[::32])} min,max={vec((min(j), max(j)))}")
    print(
        f" change32={fmt(change)} curve_max={fmt(err, 12)} "
        + " ".join(f"{name}={status(ok)}" for name, ok in checks.items())
    )
    return all(checks.values())


def main():
    freeze()
    print(f"XB-8b rule={RULE:#x} registration_sha256={PIN} target=-0.12500000")
    drift = crossed()
    bloch = [electric(e) for e in (1, -1, 0)]
    print(f"XB-8b drift={status(drift)} electric={status(all(bloch))} conjunction={status(drift and all(bloch))}")
    return 0
