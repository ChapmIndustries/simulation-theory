"""BC. From the root run PYTHONPATH=src python -m experiments.spectral_xb34."""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from hashlib import sha256
from math import acos, cos, sqrt, tau
from pathlib import Path

from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF, RationalPhaseWalk
from simtheory.contracts.walk_waves import Box, Edges
from simtheory.spectral import Spectrum, estimate

ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))

from experiments import walk_plasma3 as xb3  # noqa: E402
from experiments import walk_plasma4 as xb4  # noqa: E402
from simtheory.walk_plasma_xb3 import PERIODS as XB3_PERIODS  # noqa: E402

PLAN = ROOT / "runs/2026-12-26_spectral_xb34_REGISTRATION.md"
DIGEST = "8923fde90e932d7f666d9d547e998aeddd00de8a59e19c8b2ced10d244f58d25"
ROOTS3 = "33fa3da40e69aa841abe1448cbbf2699ba3688d71762e9f28afc389831f0610d"
ROOTS4 = "94d0eb348bddcc305d2491ecdb70dc2fc081f2f7c57fad15ccb8c1be3e076506"
Pair = tuple[int, int]


def require(ok: bool, why: str) -> None:
    if not ok:
        raise ValueError(why)


def freeze(path: Path = PLAN) -> None:
    require(sha256(path.read_bytes()).hexdigest() == DIGEST, "BC registration mismatch")
    xb3.freeze()
    xb4.freeze()


@dataclass(frozen=True)
class Spin:
    """Exact EN Bloch coordinates, following the XB-3 nonlinear cross-check.

    The v0.1 constructor fixes U0=1. Evolve either sign here without
    changing the contract or manufacturing an inadmissible checkpoint.
    """

    H: int
    u: int
    h: int
    x: int
    y: int
    z: int

    @classmethod
    def start(cls, p: int, sign: int) -> Spin:
        require(sign in (-1, 1), "pulse sign")
        return cls(1 << p, sign, 0, 0, -(1 << p), 0)

    def step(self, s: int, q: int, mode: int) -> Spin:
        h = self.h - (0 if mode == PHASE_OFF else 355 * self.u)
        den = 904 * self.H
        k, r = divmod(q * abs(h), den)
        a = k + int(2 * r > den or (2 * r == den and k % 2))
        require(a <= q // 256, "Bloch angle")
        if h < 0:
            a = -a
        b, c = 4 * q * q - a * a, 4 * q * a
        real, imag, scale = b * b - c * c, 2 * b * c, b * b + c * c
        x = imag * self.y - real * self.z
        y = imag * self.z + real * self.y
        z = scale * self.x
        require(z % 128 == 0, "Bloch current units")
        u = scale * self.u - (0 if mode == FEEDBACK_OFF else s * s * (z // 128))
        return Spin(scale * self.H, u, scale * h, x, y, z)


@dataclass
class Sign:
    """Count failed comparisons for one observable, including both axes."""

    bad: int = 0
    first: str = "-"
    modal: int = 0
    reflected: int = 0
    slices: int = 0

    def check(self, t: int, plus: Edges, minus: Edges, weights: Edges) -> None:
        size = len(weights)
        require(len(plus) == len(minus) == size > 0, "edge count")
        require(t == self.slices, "sign check out of order")
        self.slices += 1
        projection = [0, 0]
        for r, (p, n, w) in enumerate(zip(plus, minus, weights, strict=True)):
            for axis in (0, 1):
                mismatch = p[axis] + n[axis]
                if mismatch:
                    self.bad += 1
                    if self.first == "-":
                        self.first = f"{t}/{'xy'[axis]}{r}/{'+' if mismatch > 0 else '-'}"
                    projection[axis] += w[axis] * mismatch
                mirror = (2 * axis - 1 - r) % size
                self.reflected += int(p[axis] + minus[mirror][axis] != 0)
        self.modal += sum(v != 0 for v in projection)


@dataclass
class Record:
    name: str
    mode: int
    roots: bytearray = field(default_factory=bytearray)
    electric: Sign = field(default_factory=Sign)
    velocity: Sign = field(default_factory=Sign)
    fit: Spectrum | None = None
    free: Spectrum | None = None

    def finish(self, series: list[Pair], ticks: int) -> Record:
        require(len(self.roots) == 32 * (ticks + 1), "incomplete root stream")
        require(self.electric.slices == self.velocity.slices == ticks + 1, "missing sign check")
        if self.mode == FULL:
            require(len(series) == ticks + 1 and series[0][0] == series[0][1] > 0, "field samples")
            self.fit = estimate(series, locked=True)
            self.free = estimate(series)
        return self


def both(x: int) -> Edges:
    return ((x, -x),)


def uniform(job: xb3.Job) -> Record:
    i, s, mode = job
    label, q, p, _ = xb3.CASES[i]
    row = Record(f"XB3-{label}-s{s}", mode)
    grid = RationalPhaseWalk.start(s, q, p, mode)
    pos, neg = Spin.start(p, 1), Spin.start(p, -1)
    series = []
    for t in range(xb3.T + 1):
        if t:
            grid = grid.step()
            pos, neg = pos.step(s, q, mode), neg.step(s, q, mode)
        require(grid.t == t and grid.B == pos.H << t and pos.H == neg.H, "uniform scales")
        require((grid.U, grid.V) == (pos.u << t, pos.h << t), "positive Bloch field or phase")
        jx, jy = grid.current
        require(jx == -jy and 128 * jx == s * s * pos.z << t, "positive Bloch velocity")
        row.electric.check(t, both(pos.u), both(neg.u), both(1))
        row.velocity.check(t, both(pos.z), both(neg.z), both(1))
        row.roots.extend(grid.state_root())
        if mode == FULL:
            series.append((grid.U << p, grid.B))
        else:
            require(pos.u << p == pos.H and -neg.u << p == neg.H, "uniform control")
    return row.finish(series, xb3.T)


def reversed_pulse(grid: Box) -> Box:
    pulse = tuple((-x, -y) for x, y in grid.cfg.pulse)
    return replace(grid.cfg, pulse=pulse).start()


def wave(job: Pair) -> Record:
    m, mode = job
    row = Record(f"XB4-m{m}", mode)
    pos = xb4.launch(m, mode)
    neg = reversed_pulse(pos)
    weights = pos.cfg.pulse
    power = sum(x * x for x, _ in weights)
    series = []
    for t in range(xb4.T + 1):
        if t:
            pos, neg = pos.step(), neg.step()
        require(pos.t == neg.t == t and pos.B == neg.B and len(weights) == xb4.W, "wave scales")
        require(not any(pos.b) and not any(neg.b), "longitudinal sector")
        row.electric.check(t, pos.e, neg.e, weights)
        # Box.v is the link coordinate. The velocity is j/(B n), n=9/64 for both.
        row.velocity.check(t, pos.j, neg.j, weights)
        row.roots.extend(pos.state_root())
        if mode == FULL:
            dot = sum(w * x for (w, _), (x, _) in zip(weights, pos.e, strict=True))
            series.append((dot << 44, pos.B * power))
        else:
            for g in (pos, neg):
                scale = g.B >> 44
                require(
                    all((a * scale, b * scale) == e for (a, b), e in zip(g.cfg.pulse, g.e, strict=True)), "wave control"
                )
    return row.finish(series, xb4.T)


def theory(s: int, m: int) -> tuple[float, float]:
    c = cos(tau * m / 32)
    a = (355 / 904) * (s * s / 64) * (1 + c) / 2
    d = sqrt(2 - c * c - a)
    return acos((c + d) / 2), acos((c - d) / 2)


def gates(fit: Spectrum, bounds: Pair, target: float) -> tuple[bool, bool]:
    lo, hi = bounds
    slow = lo / 1000 < fit.period < hi / 1000 and fit.slow_amplitude >= 0.1
    fast = abs(fit.fast - target) <= 0.0001 and fit.fast_amplitude >= max(0.001, 5 * fit.rms)
    return slow, fast


def ideal(s: int, m: int, waves: bool) -> tuple[float, float]:
    """Original timing operations on the tangent with and without the beat. Descriptive."""
    slow, _ = theory(s, m)
    if waves:
        fields, _ = xb4.reference(m)
        w = xb4.pattern(m)
        projection = tuple(sum(a * b for a, b in zip(v, w, strict=True)) for v in fields)
        single = tuple(round((1 << 60) * cos(slow * (t + 0.5))) for t in range(xb4.T + 1))
        two, one = xb4.timing(projection)[1], xb4.timing(single)[1]
        if two is None or one is None:
            raise ValueError("ideal wave timing")
        return float(two), float(one)

    def measure(signal: tuple[int, ...]) -> float:
        times = [xb3.crossing(t, x, y) for t, (x, y) in enumerate(zip(signal, signal[1:])) if x > 0 >= y]
        period = xb3.mean_interval(times)
        if period is None:
            raise ValueError("ideal uniform timing")
        return period[0] / period[1]

    tangent = (1 << xb3.BITS, *xb3.tangent(s)[0])
    cosine = tuple(round((1 << 60) * cos(slow * (t + 0.5))) for t in range(xb3.T + 1))
    return measure(tangent), measure(cosine)


def flag(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def score(rows3: list[Record], rows4: list[Record]) -> bool:
    cases3 = [(f"XB3-{xb3.CASES[i][0]}-s{s}", mode, s, 0, XB3_PERIODS[s - 1]) for i, s, mode in xb3.JOBS]
    cases4 = [(f"XB4-m{m}", mode, 3, m, xb4.PERIODS[m]) for m, mode in xb4.JOBS]
    for label, rows, cases, count, ticks, pin in (
        ("XB3", rows3, cases3, 27, 1024, ROOTS3),
        ("XB4", rows4, cases4, 12, 136, ROOTS4),
    ):
        require(len(rows) == len(cases) == count, "history count")
        stream = sha256()
        for row, case in zip(rows, cases, strict=True):
            require((row.name, row.mode) == case[:2] and len(row.roots) == 32 * (ticks + 1), "history matrix")
            stream.update(row.roots)
        require(stream.hexdigest() == pin, "positive root mismatch")
        print(label, f"slices={count * (ticks + 1)} roots_sha256={pin}")
    rows = rows3 + rows4
    print("case P_locked P_free fast_rad target_rad abs_S abs_F rms slow fast")
    slow = fast = fits = 0
    for row, (_, mode, s, m, bounds) in zip(rows, cases3 + cases4, strict=True):
        if mode != FULL:
            continue
        f = row.fit
        if f is None or row.free is None:
            raise ValueError("missing spectrum")
        target = theory(s, m)[1]
        a, b = gates(f, bounds, target)
        slow += a
        fast += b
        fits += 1
        print(
            row.name,
            f"{f.period:.9f} {row.free.period:.9f} {f.fast:.9f} {target:.9f}",
            f"{f.slow_amplitude:.7f} {f.fast_amplitude:.7f} {f.rms:.6e}",
            flag(a),
            flag(b),
        )
    require(fits == 13, "full count")
    print("ideal_timing P_both P_slow_only P_pole")
    for waves in (False, True):
        for i in range(4) if waves else range(1, 4):
            s, m = (3, i) if waves else (i, 0)
            two, one = ideal(s, m, waves)
            print(f"XB4-m{m}" if waves else f"XB3-s{s}", f"{two:.9f} {one:.9f} {tau / theory(s, m)[0]:.9f}")
    print("case mode E_bad E_first v_bad v_first modal_bad reflected_bad")
    same = modal = reflected = 0
    for row in rows:
        e, v = row.electric, row.velocity
        same += e.bad + v.bad == 0
        modal += e.modal + v.modal == 0
        reflected += e.reflected + v.reflected == 0
        print(
            row.name, xb3.MODES[row.mode], e.bad, e.first, v.bad, v.first, e.modal + v.modal, e.reflected + v.reflected
        )
    p1 = slow == fast == 13
    ok = p1 and same == modal == reflected == 39
    print(f"integrity=PASS constant={len(rows) - fits}/26 slow={slow}/13 fast={fast}/13 P1={flag(p1)}")
    print(f"same_edge={same}/39 modal={modal}/39 reflected={reflected}/39 P2={flag(same == modal == reflected == 39)}")
    print("BC_strict=" + flag(ok))
    return ok


def main() -> int:
    freeze()
    print(f"BC registration_sha256={DIGEST}", flush=True)
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        rows3 = list(pool.map(uniform, xb3.JOBS))
        rows4 = list(pool.map(wave, xb4.JOBS))
    return 0 if score(rows3, rows4) else 1


if __name__ == "__main__":
    sys.exit(main())
