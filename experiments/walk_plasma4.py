"""XB-4. From the repository root run PYTHONPATH=src python experiments/walk_plasma4.py."""

from __future__ import annotations

import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import product
from math import comb
from pathlib import Path

from simtheory.contracts.rational_phase_walk import (
    BASE_Q,
    FEEDBACK_OFF,
    FULL,
    SETTINGS,
    RationalPhaseWalk,
)
from simtheory.contracts.walk_waves import Box, D, Mesh, Setup, bar, mul, require

T, W, BITS = 136, 32, 48
PERIODS = ((37502, 37503), (37800, 37801), (35932, 35933), (28960, 28961))  # milliticks
# cos(pi*j/32) in 2^-30 units on one quadrant and cos(k) in 2^-50 units.
# Independent Taylor enclosures in test_walk_plasma4 certify the rounding.
QUADRANT = (
    1073741824,
    1068571464,
    1053110176,
    1027506862,
    992008094,
    946955747,
    892783698,
    830013654,
    759250125,
    681174602,
    596538995,
    506158392,
    410903207,
    311690799,
    209476638,
    105245103,
    0,
)
COS_K = (1125899906842624, 1104266055838614, 1040195879588265, 936151559033908)
Samples = tuple[tuple[int, ...], ...]


def pattern(m: int) -> tuple[int, ...]:
    if m not in range(4):
        raise ValueError("wave number")
    pulse = []
    for r in range(W):
        j = (2 * r + 1) * m % (2 * W)
        j = min(j, 2 * W - j)
        pulse.append(QUADRANT[j] if j <= W // 2 else -QUADRANT[W - j])
    return tuple(pulse)


@cache
def reference(m: int) -> tuple[Samples, Samples]:
    """Both poles plus the static particular solution. Round only after spatial scaling."""
    w = pattern(m)
    c = Fraction(COS_K[m], 1 << 50)
    a = Fraction(355 * 9, 904 * 64) * (1 + c) / 2
    f = [Fraction(1), Fraction(1), 1 - a, 1 - a * (1 + 2 * c)]
    while len(f) <= T:
        f.append(2 * c * (f[-1] + f[-3]) - (2 * c * c + a) * f[-2] - f[-4] + 2 * (1 - c) ** 2)

    def floors(x: Fraction) -> tuple[int, ...]:
        numerator = x.numerator << (BITS - 30)
        return tuple(v * numerator // x.denominator for v in w)

    return tuple(map(floors, f)), tuple(floors(f[t - 1] - f[t]) for t in range(1, T + 1))


def error_ppt(actual: Samples, target: Samples) -> int:
    """Ceil of an upper bound on relative squared error. The gate is exactly 2,500,000,000 ppt."""
    error = power = 0
    for row, ref in zip(actual, target, strict=True):
        for x, y in zip(row, ref, strict=True):
            error += (abs(x - y) + 1) ** 2
            power += max(0, abs(y) - 1) ** 2
    if not power:
        raise ValueError("zero reference power")
    return (10**12 * error + power - 1) // power


def timing(projection: tuple[int, ...]) -> tuple[int, Fraction | None]:
    """Centered differences at t=9..127 after a symmetric 16th-order binomial filter."""
    y = [sum(comb(16, j) * (projection[t + j - 7] - projection[t + j - 9]) for j in range(17)) for t in range(9, T - 8)]
    times = [t + Fraction(a, a - b) for t, (a, b) in enumerate(zip(y, y[1:]), 9) if a > 0 >= b]
    count = len(times)
    return count, (times[-1] - times[0]) / (count - 1) if count >= 2 else None


def period_ok(m: int, count: int, period: Fraction | None) -> bool:
    lo, hi = PERIODS[m]
    return count >= 3 and period is not None and 249 * hi <= 250000 * period <= 251 * lo


def timing_order(periods: list[Fraction | None]) -> bool:
    valid = [p for p in periods if p is not None]
    return len(periods) == len(valid) == 4 and valid[1] > valid[0] > valid[2] > valid[3]


@dataclass(frozen=True)
class Reading:
    count: int
    period: Fraction | None
    field_ppt: int
    current_ppt: int
    restored: bool


def observe(m: int, mode: int, fields: Samples, currents: Samples) -> Reading:
    """Apply the very same restoration test to the full history and both controls."""
    if mode not in range(3) or len(fields) != T + 1 or len(currents) != T:
        raise ValueError("incomplete history or invalid mode")
    w = pattern(m)
    projection = tuple(sum(a * b for a, b in zip(w, row, strict=True)) for row in fields)
    count, period = timing(projection)
    e, j = reference(m)
    er, jr = error_ppt(fields[1:], e[1:]), error_ppt(currents, j)
    restored = period_ok(m, count, period) and max(er, jr) <= 10**12 // 400
    return Reading(count, period, er, jr, restored)


PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-26_walk_plasma4_REGISTRATION.md"
DIGEST = "236d07dd3773705d4c0ee3762cf007e9aa4d5c97d6a4032a42b6cf4f4166059c"
MODES = ("full", "feedback-off", "phase-off")
JOBS = tuple(product(range(4), range(3)))


def freeze(path: Path = PLAN) -> None:
    require(hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST, "registration mismatch")


def legacy() -> tuple[int, str]:
    """Compare all grid coordinates and re-encode just the legacy projection."""
    stream = hashlib.sha256()
    count = 0
    for (q, p), s, mode in product(SETTINGS, range(1, 4), range(3)):
        grid = Setup(Mesh(4, 4), p, s, mode, ((1, 0),) * 16, 1, ((1, -1),) * 16, q).start()
        old = RationalPhaseWalk.start(s, q, p, mode)
        work = impulse = 0
        ticks = T if (q, p, s, mode) == (BASE_Q, 17, 3, FULL) else 8
        for t in range(ticks + 1):
            if t:
                prev, grid, old = grid, grid.step(), old.step()
                f = grid.B // prev.B
                j = grid.j[0][0]
                if mode != FEEDBACK_OFF:
                    work = f * f * work + (f * prev.e[0][0] + grid.e[0][0]) * j
                impulse = f * (impulse + prev.j[0][0]) - j
            projected = RationalPhaseWalk(
                s, q, p, mode, grid.t, grid.L, grid.e[0][0], grid.v[0][0], work, impulse, grid.psi[0]
            )
            for i, o in enumerate(grid.psi):
                require(o.psi == old.site(i % 4, i // 4) and grid.j[i] == old.current, "legacy channels")
                require(
                    grid.e[i] == (old.U, -old.U) and grid.v[i] == (old.V, -old.V) and not grid.b[i], "legacy fields"
                )
            require(grid.B == old.B and projected == old and projected.state_root() == old.state_root(), "legacy bytes")
            stream.update(projected.state_root())
            count += 1
    return count, stream.hexdigest()


def curl_case() -> None:
    mesh = Mesh(4, 4)
    pulse = ((1, 0),) + ((0, 0),) * 15
    frames = tuple((3, 4) if (i % 4 + i // 4) % 2 else (5, 0) for i in range(16))
    plain = Setup(mesh, 14, 3, FULL, ((1, 0),) * 16, 1, pulse).start()
    gauged = Setup(mesh, 14, 3, FULL, frames, 5, pulse).start()
    _, links, den = plain.kick()
    loop = mul(mul(links[0][0], links[1][1]), bar(mul(links[4][0], links[0][1])))
    require(loop != (den**4, 0), "trivial plaquette")
    for t in range(9):
        if t:
            plain, gauged = plain.step(), gauged.step()
        if t == 1:
            for i, b in enumerate(plain.b):
                require(b << 16 == plain.B * (int(i == 12) - int(i == 0)), "curl impulse")
        factor = 5 ** (2 * t)
        ratio = (5 * factor) ** 2
        require(gauged.B == ratio * plain.B, "frame scale")
        for i, g in enumerate(frames):
            for a, bpair in zip(plain.psi[i].psi, gauged.psi[i].psi, strict=True):
                ux, uy = mul(a, g)
                require((ux * factor, uy * factor) == bpair, "gauge covariance")
            require(gauged.b[i] == ratio * plain.b[i], "magnetic covariance")
            for x, y in ((plain.e, gauged.e), (plain.j, gauged.j), (plain.v, gauged.v)):
                require(y[i] == (ratio * x[i][0], ratio * x[i][1]), "edge covariance")


@dataclass(frozen=True)
class Row:
    job: tuple[int, int]
    fields: Samples
    currents: Samples
    constant: bool
    active: bool
    roots: bytes
    bits: int


def launch(m: int, mode: int, diagonal: int = 1) -> Box:
    w = pattern(m)
    mesh = Mesh(W, W, diagonal)
    pulse = []
    for i in range(len(mesh.near)):
        r = (i % W - i // W) % W
        pulse.append((w[r], -w[r - 1]))
    return Setup(mesh, 44, 3, mode, ((1, 0),) * len(pulse), 1, tuple(pulse)).start()


def measure(job: tuple[int, int]) -> Row:
    m, mode = job
    grid = launch(m, mode)
    roots = bytearray()
    fields, currents = [], []
    active = False
    constant = True
    expected = 1
    for t in range(T + 1):
        if t:
            grid = grid.step()
            expected *= D
        require(grid.t == t and grid.L == expected and len(grid.e) == W and not any(grid.b), "wave sector")
        for r, (x, y) in enumerate(grid.e):
            require(y == -grid.e[r - 1][0] and grid.j[r][1] == -grid.j[r - 1][0], "longitudinal current")
            require(grid.v[r][1] == -grid.v[r - 1][0], "longitudinal phase")
            constant &= x == grid.cfg.pulse[r][0] * (grid.B >> 44)
            active |= grid.j[r][0] != 0
        fields.append(tuple((x << (14 + BITS)) // grid.B for x, _ in grid.e))
        if t:
            currents.append(tuple((x << (14 + BITS)) // grid.B for x, _ in grid.j))
        roots.extend(grid.state_root())
    return Row(job, tuple(fields), tuple(currents), constant, active, bytes(roots), grid.L.bit_length())


def show(period: Fraction | None) -> str:
    if period is None:
        return "-"
    whole, frac = divmod((period * 10**9) // 1, 10**9)
    return f"{whole}.{frac:09d}"


def score(rows: list[Row]) -> bool:
    require(tuple(row.job for row in rows) == JOBS, "history matrix")
    roots = hashlib.sha256()
    full = {row.job[0]: row.currents for row in rows if row.job[1] == FULL}
    periods = []
    passed = True
    print("m mode crossings ticks e_ppt j_ppt constant active restored L_bits gate")
    for row in rows:
        m, mode = row.job
        require(len(row.roots) == (T + 1) * 32 and row.bits == 59494, "root count or storage")
        roots.update(row.roots)
        out = observe(m, mode, row.fields, row.currents)
        if mode == FULL:
            periods.append(out.period)
            ok = out.restored and row.active and not row.constant
        else:
            ok = (
                not out.restored
                and row.constant
                and out.count == 0
                and out.period is None
                and row.active == (mode == FEEDBACK_OFF)
                and full[m] != row.currents
            )
        passed &= ok
        print(
            m,
            MODES[mode],
            out.count,
            show(out.period),
            out.field_ppt,
            out.current_ppt,
            int(row.constant),
            int(row.active),
            int(out.restored),
            row.bits,
            "PASS" if ok else "FAIL",
        )
    order = timing_order(periods)
    print("order=" + ("PASS" if order else "FAIL"), f"roots_sha256={roots.hexdigest()}")
    return passed and order


def main() -> int:
    freeze()
    print(f"XB-4 registration_sha256={DIGEST}", flush=True)
    curl_case()
    n, digest = legacy()
    require(n == 371, "legacy count")
    print(f"curl_gauge=PASS legacy_slices={n} legacy_roots_sha256={digest}", flush=True)
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        rows = list(pool.map(measure, JOBS))
    ok = score(rows)
    print("XB-4=" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
