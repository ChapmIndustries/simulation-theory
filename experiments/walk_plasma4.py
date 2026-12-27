"""XB-4. From the repository root run PYTHONPATH=src python experiments/walk_plasma4.py."""

from __future__ import annotations

import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from simtheory.contracts.rational_phase_walk import (
    BASE_Q,
    FEEDBACK_OFF,
    FULL,
    SETTINGS,
    RationalPhaseWalk,
)
from simtheory.contracts.walk_waves import D, Mesh, Setup, bar, mul, require
from simtheory.walk_plasma_xb4 import (
    BITS,
    DIGEST,
    JOBS,
    MODES,
    PERIODS,
    T,
    W,
    Samples,
    freeze,
    launch,
    pattern,
    reference,
    timing,
)

# Keep the original runner interface for the independent checks and fixture builder.
from simtheory.walk_plasma_xb4 import COS_K as COS_K, PLAN as PLAN, QUADRANT as QUADRANT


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
