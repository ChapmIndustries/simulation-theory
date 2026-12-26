"""XB-5: exact coupled histories, then fixed-point spectral measurements."""

from __future__ import annotations

import hashlib
import os
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
from math import comb, isqrt
from pathlib import Path

from simtheory.contracts.walk_light import FEEDBACK_OFF, FULL, PHASE_OFF, Light, Mesh, Setup
from simtheory.contracts.walk_waves import Edges, require

Q = 1 << 80
PI = 0x3243F6A8885A308D3131A  # pi * Q, nearest integer


def div(a: int, b: int) -> int:
    """Nearest integer, ties to even, also for negative a."""
    if b <= 0:
        raise ValueError("positive divisor required")
    q, r = divmod(a, b)
    return q + int(2 * r > b or (2 * r == b and q % 2 != 0))


def _series(x2: int) -> int:
    """Even Taylor series at signed x^2, 16 guard bits. |x| <= 3 in the fits."""
    total = term = Q << 16
    j = 0
    while term:
        j += 2
        term = div(term * x2, j * (j - 1) * Q * Q)
        total += term
    return div(total, 1 << 16)


@lru_cache(maxsize=65536)
def cos(x: int) -> int:
    x = abs((x + PI) % (2 * PI) - PI)
    if abs(2 * x - PI) <= 512:  # cardinal bins, even after multiplying rounded angles
        return 0
    if x > PI // 2:
        return -_series(-((PI - x) ** 2))
    return _series(-x * x)


def sin(x: int) -> int:
    return cos(PI // 2 - x)


def cosh(x: int) -> int:
    return _series(x * x)


def _zero(f: Callable[[int], int], lo: int, hi: int) -> int:
    """Bisect a bracket with one crossing down to consecutive fixed-point values."""
    a, b = f(lo), f(hi)
    if not a or not b:
        return lo if not a else hi
    if a * b > 0:
        raise ValueError("unbracketed root")
    while hi - lo > 1:
        mid = (lo + hi) // 2
        y = f(mid)
        if y == 0:
            return mid
        if (y < 0) == (a < 0):
            lo, a = mid, y
        else:
            hi, b = mid, y
    return lo if abs(a) <= abs(b) else hi


def acos(x: int) -> int:
    return _zero(lambda a: cos(a) - x, 0, PI)


def acosh(x: int) -> int:
    return _zero(lambda a: cosh(a) - x, 0, 3 * Q)


def _poly(s: int, u: int, c: int) -> int:
    """P(u,c) times 904 * 64 * Q^3. Exact sign at rounded arguments."""
    return 904 * 64 * (u - Q - c) * (u * u - 4 * Q * Q + 4 * c * c) + 355 * s * s * c * u * Q


def roots(s: int, c: int) -> tuple[int, int, int]:
    """Temporal roots on the registered rings. Split at extrema of the cubic."""
    if c == 0:
        return -2 * Q, Q, 2 * Q
    b = 4 * (c * c - Q * Q) + div(355 * s * s * c * Q, 904 * 64)
    d = isqrt((Q + c) ** 2 - 3 * b)
    left, right = (Q + c - d) // 3, (Q + c + d) // 3

    def f(u: int) -> int:
        return _poly(s, u, c)

    return _zero(f, -2 * Q, left), _zero(f, left, right), _zero(f, right, 2 * Q)


def prediction(s: int, w: int, m: int, mode: int) -> int:
    c = cos(div(2 * PI * m, w))
    u = roots(s, c)[-1] if mode == 0 else Q + c
    return acos(div(u, 2))


def plasma(s: int) -> int:
    return prediction(s, 1, 0, 0)


def cutoff(s: int, upper: bool) -> int:
    """Isolate the unique long-wave spatial pole C in [3/4,5/4]."""
    u = 2 * cos(div(PI, 9 if upper else 40))
    c = _zero(lambda x: _poly(s, u, x), 3 * Q // 4, 5 * Q // 4)
    return acos(c) if upper else acosh(c)


REG = Path(__file__).resolve().parents[1] / "runs/2026-12-26_walk_light5_REGISTRATION.md"
DIGEST = "16f33bc642babcf6a574c71e23fb34caf39d2b4e76bd8bba5f1155a61abd650a"
MODES = (FULL, FEEDBACK_OFF, PHASE_OFF)
NAMES = ("full", "feedback-off", "phase-off")
STANDING = tuple((s, w, m) for s in (2, 3) for w, m in ((24, 1), (16, 1), (24, 2)))
DRIVEN = tuple((s, upper) for s in (2, 3) for upper in (False, True))
Series = tuple[int, ...]
History = tuple[Series, ...]


def freeze(path: Path = REG) -> None:
    require(hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST, "XB-5 registration mismatch")


def pattern(w: int, m: int) -> Series:
    return tuple(cos(div(2 * PI * m * r, w)) for r in range(w))


def launch(s: int, w: int, m: int, mode: int) -> Light:
    a = tuple(div(v << 32, Q) for v in pattern(w, m)) if m else (0,) * w
    pulse = tuple((a[(x + y) % w], -a[(x + y) % w]) for y in range(w) for x in range(w))
    return Light.start(Setup(Mesh(w, w), 44, s, mode, ((1, 0),) * (w * w), 1, pulse), stripe=1)


def sheets(t: int, upper: bool) -> Edges:
    def h(r: int) -> int:
        return comb(8, (r + 4) % 24)

    angle = div(t * PI, 9 if upper else 40)
    out = []
    for r in range(24):
        v = h(r - 4) * cos(angle) - h(r) * sin(angle) if upper else h(r) * sin(angle)
        x = div(v << 24, Q)
        out.append((x, -x))
    return tuple(out)


def read(grid: Light) -> Series:
    for a in (grid.e, grid.v, grid.j):
        require(all(x == -y for x, y in a), "polarization")
    require(all(rho == grid.cfg.s**2 * (grid.B >> 6) for rho in grid.rho), "transverse density")
    return tuple(div((x << 12) * Q, grid.B) for x, _ in grid.e)


def inner(a: Series, b: Series) -> int:
    return sum(x * y for x, y in zip(a, b, strict=True))


def fit(data: History, basis: tuple[Series, ...]) -> tuple[int, History]:
    """One or two real basis vectors shared by all channels. Return fractional SSE and coefficients in Q."""
    a = basis[0]
    b = basis[1] if len(basis) == 2 else (0,) * len(a)
    aa, ab = inner(a, a), inner(a, b)
    bb = inner(b, b) if len(basis) == 2 else 1
    det = aa * bb - ab * ab
    power = sum(inner(y, y) for y in data)
    require(det > 0 and power > 0, "singular or empty fit")
    explained, coeff = 0, []
    for y in data:
        u, v = inner(a, y), inner(b, y)
        x, z = u * bb - v * ab, v * aa - u * ab
        explained += x * u + z * v
        coeff.append((div(x * Q, det), div(z * Q, det)))
    return Q - div(explained * Q, det * power), tuple(coeff)


def search(data: History, below: bool = False) -> tuple[int, int, History]:
    """No pole frequency or spatial prediction is passed to this minimizer."""
    width = len(data[0])
    offsets = range(-(width // 2), width // 2 + 1)

    def evaluate(x: int) -> tuple[int, History]:
        if below:
            return fit(data, (tuple(cosh(x * j) for j in offsets),))
        return fit(data, (tuple(cos(x * j) for j in offsets), tuple(sin(x * j) for j in offsets)))

    lo, hi = (2, 100) if below else (10, 160)
    grid = [div(i * Q, 200) for i in range(lo, hi + 1)]
    index = min(range(len(grid)), key=lambda i: evaluate(grid[i])[0])
    left, right = grid[max(index - 1, 0)], grid[min(index + 1, len(grid) - 1)]
    while (right - left) * 10**9 > Q:
        u, v = (2 * left + right) // 3, (left + 2 * right) // 3
        if evaluate(u)[0] <= evaluate(v)[0]:
            right = v
        else:
            left = u
    x = (left + right) // 2
    loss, coeff = evaluate(x)
    return x, loss, coeff


def standing_fit(data: History, profile: Series) -> tuple[int, int, int]:
    require(len(data) == 81, "standing window")
    norm = inner(profile, profile)
    raw = tuple(inner(row, profile) for row in data)
    power = sum(inner(row, row) for row in data)
    require(power * norm > 0, "empty standing wave")
    outside = Q - div(Q * inner(raw, raw), power * norm)
    weights = tuple(comb(12, i) for i in range(13))
    y = tuple(div(inner(weights, raw[j : j + 13]) * Q, norm << 12) for j in range(69))
    freq, loss, _ = search((y,))
    return freq, loss, outside


def harmonic(y: Series, basis: History) -> tuple[int, int]:
    """Rational normal equations for fixed-point columns. Retain only the drive coefficients."""
    n = len(basis)
    gram = [[Fraction(inner(a, b)) for b in basis] + [Fraction(inner(a, y))] for a in basis]
    for j in range(n):
        pivot = gram[j][j]
        require(pivot > 0, "dependent columns")
        row = [a / pivot for a in gram[j]]
        for i in range(n):
            if i != j:
                gram[i] = [x - gram[i][j] * z for x, z in zip(gram[i], row, strict=True)]
        gram[j] = row
    return round(gram[0][-1] * Q), round(gram[1][-1] * Q)


def extract(data: History, s: int, upper: bool) -> History:
    """Fit in the real spatial Fourier basis, then return the smoothed complex phasor as two rows."""
    require(len(data) == 128 and all(len(row) == 24 for row in data), "drive window")
    out = [[0] * 24 for _ in range(2)]
    omega = div(PI, 9 if upper else 40)
    for m in range(13):
        k = div(2 * PI * m, 24)
        basis = []
        for a in (omega, *(acos(div(u, 2)) for u in roots(s, cos(k)))):
            basis.append(tuple(cos(t * a) for t in range(1, 129)))
            if a not in (0, PI):
                basis.append(tuple(sin(t * a) for t in range(1, 129)))
        for trig in (cos,) if m in (0, 12) else (cos, sin):
            vector = tuple(trig(k * r) for r in range(24))
            norm = inner(vector, vector)
            y = tuple(div(inner(row, vector) * Q, norm) for row in data)
            for channel, alpha in zip(out, harmonic(y, tuple(basis)), strict=True):
                for r, p in enumerate(vector):
                    channel[r] += alpha * p
    return tuple(
        tuple(div(sum(comb(4, j) * a[(r + j - 2) % 24] for j in range(5)), 16 * Q) for r in range(24)) for a in out
    )


def spatial_fit(channels: History, upper: bool) -> tuple[int, int, int, bool]:
    lo, end = (10, 19) if upper else (6, 19)
    x, y = (a[lo:end] for a in channels)
    rate, loss, ((a, b), (c, d)) = search((x, y), below=not upper)
    if upper:
        plus, minus = (a + d) ** 2 + (c - b) ** 2, (a - d) ** 2 + (c + b) ** 2
        flow = inner(x[:-1], y[1:]) - inner(y[:-1], x[1:])
        return rate, loss, isqrt(minus * Q * Q // max(1, plus)), plus > 16 * minus and flow > 0
    edge, center = x[0] ** 2 + y[0] ** 2, x[6] ** 2 + y[6] ** 2
    return rate, loss, isqrt(center * Q * Q // max(1, edge)), edge > center


def fmt(value: int) -> str:
    a, b = divmod(div(abs(value) * 10**9, Q), 10**9)
    return ("-" if value < 0 else "") + f"{a}.{b:09d}"


def verdict(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def standing(job: tuple[int, int, int]) -> tuple[list[str], bytes, bool]:
    s, w, m = job
    grids = [launch(s, w, m, mode) for mode in MODES]
    data: list[list[Series]] = [[], [], []]
    active, magnetic = [False] * 3, [False] * 3
    equal, different = True, False
    roots_hash = hashlib.sha256()
    for t in range(81):
        if t:
            grids = [g.step() for g in grids]
        for mode, g in enumerate(grids):
            require(g.t == t and len(g.e) == w, "standing clock")
            data[mode].append(read(g))
            active[mode] |= any(x for x, _ in g.j)
            magnetic[mode] |= any(g.b)
            roots_hash.update(g.state_root())
        full, off, plain = grids
        equal &= off.e == plain.e and off.b == plain.b and off.B == plain.B
        different |= full.e != off.e or full.b != off.b
    lines = []
    ok = equal and different
    for mode in MODES:
        pred = prediction(s, w, m, mode)
        freq, loss, leak = standing_fit(tuple(data[mode]), pattern(w, m))
        err = div(abs(freq - pred) * Q, pred)
        good = (
            200 * abs(freq - pred) <= pred
            and 400 * max(loss, leak) <= Q
            and magnetic[mode]
            and active[mode] == (mode != PHASE_OFF)
        )
        ok &= good
        lines.append(
            f"{s} {w} {m} {NAMES[mode]} {fmt(pred)} {fmt(freq)} {fmt(err)} "
            f"{fmt(isqrt(loss * Q))} {fmt(isqrt(leak * Q))} {int(active[mode])} {int(magnetic[mode])} {verdict(good)}"
        )
    lines.append(
        f"controls s={s} W={w} m={m} equal={int(equal)} different={int(different)} {verdict(equal and different)}"
    )
    return lines, roots_hash.digest(), ok


def driven(job: tuple[int, bool]) -> tuple[list[str], bytes, bool]:
    s, upper = job
    g = launch(s, 24, 0, FULL)
    roots_hash = hashlib.sha256(g.state_root())
    data = []
    for t in range(1, 129):
        g = g.step(sheets(t, upper))
        require(g.t == t, "drive clock")
        roots_hash.update(g.state_root())
        data.append(read(g))
    rate, loss, ratio, shape = spatial_fit(extract(tuple(data), s, upper), upper)
    pred = cutoff(s, upper)
    omega = div(PI, 9 if upper else 40)
    wp = plasma(s)
    ref = pred if upper else rate  # relative length error is |pred/rate - 1|
    err = div(abs(rate - pred) * Q, ref)
    good = (omega > wp if upper else omega < wp) and shape and loss * 2500 <= Q and 50 * abs(rate - pred) <= ref

    def observable(x: int) -> int:
        return x if upper else div(isqrt(Q * Q // 2) * Q, x)

    name = "k" if upper else "length"
    line = (
        f"{s} {name} {fmt(wp)} {fmt(omega)} {fmt(observable(pred))} {fmt(observable(rate))} "
        f"{fmt(err)} {fmt(isqrt(loss * Q))} {fmt(ratio)} {int(shape)} {verdict(good)}"
    )
    return [line], roots_hash.digest(), good


def main() -> int:
    freeze()
    print(f"XB-5 registration_sha256={DIGEST}", flush=True)
    digest = hashlib.sha256()
    passed = True
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        drives = [pool.submit(driven, job) for job in DRIVEN]
        waves = [pool.submit(standing, job) for job in STANDING]
        for jobs, title in (
            (waves, "s W m mode omega_pred omega_fit rel_error time_rms space_rms J B gate"),
            (
                drives,
                "s observable omega_p drive predicted measured rel_error rms center/edge_or_reverse/forward shape gate",
            ),
        ):
            print(title)
            for future in jobs:
                lines, stream, ok = future.result()
                print(*lines, sep="\n", flush=True)
                passed &= ok
                digest.update(stream)
    print(f"exact_ticks={18 * 80 + 4 * 128} roots_sha256={digest.hexdigest()}")
    print("XB-5=" + verdict(passed))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
