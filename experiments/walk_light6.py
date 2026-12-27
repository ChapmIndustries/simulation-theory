"""XB-6. Predict a discrete transverse line, measure it and follow a packet."""

from __future__ import annotations

import hashlib
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from decimal import Decimal, localcontext
from functools import cache
from math import acos, asin, atan2, comb, cos, hypot, isfinite, pi, sin, sqrt
from pathlib import Path

import numpy as np

from simtheory.contracts.walk_light import FEEDBACK_OFF, FULL, PHASE_OFF, Light, Mesh, Setup
from simtheory.contracts.walk_waves import Edges, require

REG = Path(__file__).resolve().parents[1] / "runs/2026-12-26_walk_light6_REGISTRATION.md"
DIGEST = "cdb8b79a8ea436f6cfefe2c8f2eb1a8a857a74c80f1d821e3f40c818b4abf270"
G = 355 / 904
MODES = (FULL, FEEDBACK_OFF, PHASE_OFF)
LABELS = ("full", "feedback-off", "phase-off")


def freeze(path: Path = REG) -> None:
    require(hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST, "XB-6 registration mismatch")


@dataclass(frozen=True)
class Case:
    tag: str
    w: int
    h: int
    my: int
    center: float
    s: int = 2
    scale: int = 0  # zero denotes the full mesh, 1 and 2 the two XB-5 stripe amplitudes

    @property
    def k(self) -> tuple[float, float]:
        return 2 * pi / self.w, 2 * pi * self.my / self.h

    @property
    def steps(self) -> int:
        return 80 if self.scale else 64


PLANES = (
    Case("X40", 40, 4, 0, 0.111399019),
    Case("X4", 4, 4, 0, 0.717128699),
    Case("NE", 8, 16, 1, 0.461528003),
    Case("SE", 8, 16, -1, 0.471044731),
)
STRIPES = tuple(
    Case(f"S{s}x{a}", w, w, 1, center, s, a)
    for s, w, center in ((2, 16, 0.301584813), (3, 24, 0.253150166))
    for a in (1, 2)
)
CASES = PLANES + STRIPES


def plasma(s: int) -> float:
    return acos((1 + sqrt(1 - G * s**2 / 64)) / 2)


def vacuum(x: float, y: float) -> float:
    return 2 * asin(hypot(sin(x / 2), sin(y / 2)) / 2)


def secular(x: float, y: float, s: int, omega: float) -> float:
    """Determinant of the centered electric response after eliminating the walk."""
    tx, ty = -2 * sin(y / 2), 2 * sin(x / 2)
    d = -4 * sin(omega / 2) ** 2
    xx, yy, xy = d + tx**2 / 4, d + ty**2 / 4, tx * ty / 4
    c = cos((x - y) / 2)
    for sign in (-1, 1):
        z = cos(omega + sign * (x + y) / 2)
        q = 4 * z * z - 4 * c * z + 2 * c * c - 2
        u, v = -2 * sin((omega + sign * y) / 2), 2 * sin((omega + sign * x) / 2)
        a = G * s**2 / (256 * q)
        xx -= a * u * u
        yy -= a * v * v
        xy -= a * u * v
    return xx * yy - xy * xy


def dual(h: np.ndarray) -> np.ndarray:
    return np.array([1 - 1 / h[1], 1 / h[0] - 1])


def tangent(x: float, y: float, s: int, mode: int) -> np.ndarray:
    """Columns of the 13-component tangent, using positive-link tails throughout."""
    h = np.exp(1j * np.array([x, y]))

    def coin(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        signs = np.array([-1, 1])
        return (a.sum() + signs * (b[0] - b[1])) / 2, (b.sum() - signs * (a[0] - a[1])) / 2

    def advance(state: np.ndarray) -> np.ndarray:
        e, theta, mag = state[:2], state[2:4], state[4]
        ap, bp, am, bm = state[5:].reshape(4, 2)
        p, q = coin(ap, bp)
        r, u = coin(am, bm)
        kick = theta - (0 if mode == PHASE_OFF else G) * e
        current = (0 if mode == FEEDBACK_OFF else s**2 / 128) * (p - h * r)
        mag -= ((h[0] - 1) * e[1] - (h[1] - 1) * e[0]) / 4
        out = e + dual(h) * mag - current
        return np.r_[out, kick, mag, p / h, (q + kick) / h, h * r, h * u - kick]

    return np.array([advance(row) for row in np.eye(13, dtype=complex)]).T


@cache
def pole(case: Case) -> float:
    """Find the registered root two ways, independent of the measured spectrum."""

    def det(w: float) -> float:
        return secular(*case.k, case.s, w)

    lo, hi = case.center - 0.0002, case.center + 0.0002
    roots = np.linalg.eigvals(tangent(*case.k, case.s, FULL))
    hits = [float(np.angle(z)) for z in roots if abs(abs(z) - 1) < 1e-8 and lo < np.angle(z) < hi]
    require(len(hits) == 1 and det(lo) * det(hi) < 0, "ambiguous pole")
    for _ in range(48):
        mid = (lo + hi) / 2
        if det(mid) * det(lo) <= 0:
            hi = mid
        else:
            lo = mid
    require(abs(hi - hits[0]) < 1e-9 and abs(det(hi)) < 1e-10, "dispersion mismatch")
    return hi


def reference(case: Case, mode: int) -> list[float]:
    matrix = tangent(*case.k, case.s, mode)
    pol = dual(np.exp(1j * np.array(case.k)))
    state = np.r_[pol, np.zeros(11)]
    result = []
    for _ in range(case.steps + 1):
        result.append(float((np.vdot(pol, state[:2]) / np.vdot(pol, pol)).real))
        state = matrix @ state
    return result


@dataclass(frozen=True)
class Line:
    frequency: float
    modulus: float
    amplitude: float
    rms: float

    def sound(self) -> bool:
        return abs(self.modulus - 1) <= 0.01 and self.amplitude >= 0.1 and self.rms <= 0.02


def spectral(trace: list[float]) -> Line:
    """Matrix pencil. Receives only samples, including the two endpoints."""
    y = np.array(trace, dtype=float)
    m = len(y) // 2
    require(len(y) == 2 * m + 1 and m >= 3 and np.isfinite(y).all() and np.any(y), "invalid samples")
    block = np.lib.stride_tricks.sliding_window_view(y, m + 1)
    left, values, right = np.linalg.svd(block[:-1], full_matrices=False)
    rank = int(np.count_nonzero(values > 0.001 * values[0]))
    pencil = (left[:, :rank].T @ block[1:] @ right[:rank].T) / values[:rank]
    z = np.linalg.eigvals(pencil).astype(complex)
    basis = z[None, :] ** np.arange(len(y))[:, None]
    coeff = np.linalg.lstsq(basis, y, rcond=None)[0]
    rms = float(np.linalg.norm(basis @ coeff - y) / np.linalg.norm(y))
    candidates = [
        Line(float(np.angle(v)), float(abs(v)), float(abs(a)), rms)
        for v, a in zip(z, coeff, strict=True)
        if 0.02 <= np.angle(v) <= 1.2
    ]
    require(bool(candidates), "missing positive line")
    return min(candidates, key=lambda f: (-f.amplitude, f.frequency))


@dataclass(frozen=True)
class Prediction:
    omega: float
    ref: Line

    @property
    def bounds(self) -> tuple[float, float]:
        return 0.9995 * self.ref.frequency, 1.0005 * self.ref.frequency

    def accepts(self, fit: Line) -> bool:
        lo, hi = self.bounds
        return lo <= fit.frequency <= hi and all(
            f.sound() and abs(f.frequency - self.omega) <= 0.005 * self.omega for f in (self.ref, fit)
        )


def predict(case: Case, mode: int) -> Prediction:
    return Prediction(pole(case) if mode == FULL else vacuum(*case.k), spectral(reference(case, mode)))


def speed(mode: int) -> float:
    k = pi / 8
    if mode != FULL:
        return sin(k) / (2 * sqrt(2) * sin(vacuum(k, k)))
    w = pole(STRIPES[0])
    u, c, alpha = 2 * cos(w), cos(k), G * 4 / 64
    pc = -(u**2 - 4 + 4 * c**2) + 8 * c * (u - 1 - c) + alpha * u
    pu = u**2 - 4 + 4 * c**2 + 2 * u * (u - 1 - c) + alpha * c
    return -pc * sin(k) / (2 * sqrt(2) * sin(w) * pu)


def predictions() -> dict[tuple[str, int], Prediction]:
    freeze()
    print("XB-6 registration_sha256=" + DIGEST)
    print("case mode pole F_linear bracket_low bracket_high")
    table = {}
    for case in CASES:
        for mode in MODES:
            pred = predict(case, mode)
            table[case.tag, mode] = pred
            a, b = pred.bounds
            print(f"{case.tag} {LABELS[mode]} {pred.omega:.9f} {pred.ref.frequency:.9f} {a:.9f} {b:.9f}")
    print(f"packet predictions full={speed(FULL):.9f} vacuum={speed(FEEDBACK_OFF):.9f}", flush=True)
    return table


@cache
def cosine(j: int, w: int) -> Decimal:
    """Deterministic pulse synthesis. Do not put platform libm in the state hash."""
    if not 0 <= j < w:
        return cosine(j % w, w)
    with localcontext() as ctx:
        ctx.prec = 60
        x = Decimal("6.28318530717958647692528676655900576839433879875021164194989") * min(j, w - j) / w
        total = term = Decimal(1)
        for a in range(2, 100, 2):
            term *= -x * x / (a * (a - 1))
            total += term
        return total


def stripe(values: list[int]) -> Edges:
    return tuple((a, -a) for a in values)


@cache
def packet(t: int) -> Edges:
    """Pulse at genesis, applied currents at later ticks. The field subtracts those."""
    if t not in (0, 5, 10):
        return ((0, 0),) * 128
    with localcontext() as ctx:
        ctx.prec = 55
        values = []
        for r in range(128):
            a = sum(comb(8, j - 4) * cosine(j * (r - 24) - (32 if t == 5 else 0), 128) for j in range(4, 13))
            values.append(round(a * ((-2 if t == 5 else 1) << 22)))
    return stripe(values)


def start(case: Case | None, mode: int) -> Light:
    if case is None or case.scale:
        w = case.w if case else 128
        s = case.s if case else 2
        mesh = Mesh(w, w)
        row = stripe([case.scale * round((1 << 32) * cosine(r, w)) for r in range(w)]) if case else packet(0)
        pulse = tuple(row[(x + y) % w] for y in range(w) for x in range(w))
        reduced = 1
    else:
        w, h, s = case.w, case.h, case.s
        mesh = Mesh(w, h)
        p = tuple(round((1 << 32) * cosine(x * h + case.my * y * w, w * h)) for y in range(h) for x in range(w))
        pulse = tuple(mesh.dual(p, i) for i in range(w * h))
        reduced = 0
    require(all(mesh.div(pulse, i) == 0 for i in range(len(pulse))), "longitudinal input")
    return Light.start(Setup(mesh, 44, s, mode, ((1, 0),) * len(pulse), 1, pulse), stripe=reduced)


def project(case: Case, grid: Light) -> tuple[complex, complex]:
    """Return orthogonal transverse and longitudinal electric amplitudes."""
    x, y = case.k
    p = dual(np.exp(1j * np.array([x, y])))
    if grid.stripe:
        weights = np.exp(-1j * x * np.arange(case.w))
    else:
        sites = np.arange(case.w * case.h)
        weights = np.exp(-1j * (x * (sites % case.w) + y * (sites // case.w)))
    field = weights @ np.array([(a / grid.B, b / grid.B) for a, b in grid.e])
    return complex(np.vdot(p, field)), complex(p[0] * field[1] - p[1] * field[0])


def moment(e: list[float]) -> complex:
    power = np.square(e)
    require(len(e) == 128 and np.isfinite(power).all() and power.sum() > 0, "bad packet")
    return complex(power @ np.exp(2j * pi * np.arange(128) / 128) / power.sum())


def track(centers: list[complex]) -> tuple[float, float]:
    require(len(centers) == 51 and all(isfinite(abs(z)) and z != 0 for z in centers), "packet window")
    angles = np.unwrap([atan2(z.imag, z.real) for z in centers])
    positions = angles * (128 / (2 * pi * sqrt(2)))
    ticks = np.arange(-25, 26)
    return float(ticks @ positions / (ticks @ ticks)), min(map(abs, centers))


@dataclass
class History:
    tag: str
    ticks: int
    traces: list[list[float]]
    mixing: list[float]
    centers: list[list[complex]]
    current: list[bool]
    magnetic: list[bool]
    equal: bool
    different: bool
    roots: bytes

    def controls(self) -> bool:
        return self.equal and self.different and self.current == [True, True, False] and self.magnetic == [True] * 3


def measure(case: Case | None) -> History:
    """One triplet in lockstep. Only production Light ever propagates contract state."""
    freeze()
    grids = [start(case, mode) for mode in MODES]
    steps = case.steps if case else 64
    h = History(case.tag if case else "packet", 0, [], [], [[], [], []], [False] * 3, [False] * 3, True, False, b"")
    samples: list[list[tuple[complex, complex]]] = [[], [], []]
    digest = hashlib.sha256()
    for t in range(steps + 1):
        if t:
            source = None if case else packet(t)
            grids = [grid.step(source) for grid in grids]
            h.ticks += len(grids)
        full, off, phase = grids
        h.equal &= off.e == phase.e and off.b == phase.b and off.work == phase.work == 0
        h.different |= full.e != off.e or full.b != off.b
        for mode, grid in enumerate(grids):
            require(grid.t == t and grid.cfg.mode == mode, "mode or time")
            digest.update(grid.state_root())
            h.current[mode] |= any(a != 0 or b != 0 for a, b in grid.j)
            h.magnetic[mode] |= any(grid.b)
            if case:
                samples[mode].append(project(case, grid))
            elif t >= 14:
                h.centers[mode].append(moment([a / grid.B for a, _ in grid.e]))
    if case:
        for row in samples:
            norm = row[0][0]
            require(norm != 0 and len(row) == steps + 1, "missing transverse signal")
            h.traces.append([(a / norm).real for a, _ in row])
            h.mixing.append(sqrt(sum(abs(b) ** 2 for _, b in row) / sum(abs(a) ** 2 for a, _ in row)))
    h.roots = digest.digest()
    return h


def smooth(e0: list[float], s: int, steps: int, linear: bool = False) -> list[list[float]]:
    """Offline stripe comparator. Only the response to the link angle is idealized."""
    w = len(e0)
    e = np.array(e0)
    b, d = np.zeros(w), np.zeros(w)
    x, y, z = np.zeros((2, w)), np.ones((2, w)), np.zeros((2, w))
    rows = [list(e0)]

    def shift(a: np.ndarray) -> np.ndarray:
        return np.stack([np.roll(a[0], 1), np.roll(a[1], -1)])

    for _ in range(steps):
        d = d + G * e
        j = (s**2 / 256) * (x[0] + x[1])
        if linear:
            x, z = shift(-z + 2 * d), shift(x)
        else:
            c, f = np.cos(2 * d), np.sin(2 * d)
            x, y, z = shift(-z * c + y * f), shift(z * f + y * c), shift(x)
        b = b + (np.roll(e, -1) - e) / 2
        e = e + b - np.roll(b, 1) - j
        rows.append(e.tolist())
    return rows


def ideal_trace(case: Case, linear: bool) -> list[float]:
    require(case.scale > 0, "stripe required")
    pulse = [v / (1 << 44) for v, _ in start(case, FULL).e[: case.w]]
    waveform = np.array(smooth(pulse, case.s, case.steps, linear))
    projection = waveform @ np.cos(2 * pi * np.arange(case.w) / case.w)
    return (projection / projection[0]).tolist()


@dataclass(frozen=True)
class Residual:
    finite: float
    quantized: float
    total: float
    dw_finite: float
    dw_quantized: float


def residual(case: Case, actual: list[float]) -> Residual:
    lin = ideal_trace(case, True)
    require(max(abs(a - b) for a, b in zip(lin, reference(case, FULL), strict=True)) < 1e-10, "stripe tangent")
    nonlinear = ideal_trace(case, False)

    def rms(a: list[float], b: list[float]) -> float:
        return sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=True)) / len(a))

    f = spectral(nonlinear).frequency
    return Residual(
        rms(nonlinear, lin),
        rms(actual, nonlinear),
        rms(actual, lin),
        f - spectral(lin).frequency,
        spectral(actual).frequency - f,
    )


def packet_gate(v: float, concentration: float, mode: int) -> bool:
    target = speed(mode)
    return concentration >= 0.70 and v > 0 and abs(v - target) <= 0.03 * target


def split_gate(delta: float) -> bool:
    target = pole(PLANES[3]) - pole(PLANES[2])
    return abs(delta - target) <= 0.05 * target


def scaling_gate(ratio: float) -> bool:
    return 3.8 <= ratio <= 4.2


def flag(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def score(rows: list[History], table: dict[tuple[str, int], Prediction]) -> bool:
    require([h.tag for h in rows] == [c.tag for c in CASES] + ["packet"], "incomplete or unordered jobs")
    ticks = sum(h.ticks for h in rows)
    require(ticks == 1920 and all(len(h.roots) == 32 for h in rows), "incomplete records")
    ok = True
    frequencies = {}
    print("case mode F_actual rel_pole rel_window rms amp modulus L_over_T gate")
    for case, row in zip(CASES, rows[:-1], strict=True):
        require(len(row.traces) == len(row.mixing) == 3 and row.ticks == 3 * case.steps, "missing history")
        for mode in MODES:
            pred = table[case.tag, mode]
            require(len(row.traces[mode]) == case.steps + 1, "sample count")
            fit = spectral(row.traces[mode])
            f = fit.frequency
            frequencies[case.tag, mode] = f
            err = abs(f - pred.omega) / pred.omega
            window = abs(f - pred.ref.frequency) / pred.ref.frequency
            passed = pred.accepts(fit)
            ok &= passed
            print(
                f"{case.tag} {LABELS[mode]} {f:.9f} {err:.8f} {window:.8f} {fit.rms:.7f} "
                f"{fit.amplitude:.6f} {fit.modulus:.7f} {row.mixing[mode]:.6f} {flag(passed)}"
            )

    delta = frequencies["SE", FULL] - frequencies["NE", FULL]
    target = pole(PLANES[3]) - pole(PLANES[2])
    print(
        f"SE-NE predicted={target:.9f} measured={delta:.9f} rel={abs(delta - target) / target:.7f} {flag(split_gate(delta))}"
    )
    ok &= split_gate(delta)
    print("packet mode speed min_resultant rel gate")
    speeds = []
    for mode in MODES:
        v, r = track(rows[-1].centers[mode])
        speeds.append(v)
        passed = packet_gate(v, r, mode)
        ok &= passed
        print(f"packet {LABELS[mode]} {v:.9f} {r:.7f} {abs(v - speed(mode)) / speed(mode):.7f} {flag(passed)}")
    slower = speeds[0] < min(speeds[1:])
    print(f"packet slower={int(slower)} {flag(slower)}")
    ok &= slower
    print("case rms_smooth rms_ternary rms_total dw_smooth dw_ternary")
    errors = {}
    for case, row in zip(STRIPES, rows[len(PLANES) : -1], strict=True):
        r0 = residual(case, row.traces[FULL])
        errors[case.s, case.scale] = r0
        print(
            f"{case.tag} {r0.finite:.6e} {r0.quantized:.6e} {r0.total:.6e} {r0.dw_finite:+.3e} {r0.dw_quantized:+.3e}"
        )
    for s in (2, 3):
        a, b = errors[s, 1], errors[s, 2]
        ratio = b.finite / a.finite
        passed = scaling_gate(ratio)
        ok &= passed
        print(f"double s={s} smooth={ratio:.5f} ternary={b.quantized / a.quantized:.6f} {flag(passed)}")
    for h in rows:
        passed = h.controls()
        ok &= passed
        jbits = "".join(str(int(b)) for b in h.current)
        mbits = "".join(str(int(b)) for b in h.magnetic)
        print(f"controls {h.tag} equal={int(h.equal)} different={int(h.different)} J={jbits} B={mbits} {flag(passed)}")
    digest = hashlib.sha256(b"".join(h.roots for h in rows)).hexdigest()
    print(f"exact_ticks={ticks} roots_sha256={digest}")
    print("XB-6=" + flag(ok))
    return ok


def main() -> int:
    table = predictions()
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        rows = list(pool.map(measure, (*CASES, None)))
    return 0 if score(rows, table) else 1


if __name__ == "__main__":
    raise SystemExit(main())
