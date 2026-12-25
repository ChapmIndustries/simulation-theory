"""Registered UB experiment. Run PYTHONPATH=src python experiments/lattice_em_light_in_plasma.py.

The launch, source, two independent evolutions, root comparisons and balances
are integer operations. Only the off-chain spectral analysis uses real numbers.
"""

from __future__ import annotations

import cmath
import hashlib
import math
from dataclasses import dataclass
from pathlib import Path
from statistics import linear_regression

from simtheory.contracts import lattice_em as em

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-25_light_in_plasma_REGISTRATION.md"
PLAN_SHA256 = "080f71f7a9c87c7fcbff66b20655bb854b86d6a304d124cb528dce85d3b6cd58"
LOW, HIGH = 1 << 28, 1 << 30
MODES = (2, 4, 8, 16, 24)
FREE_TICKS, DRIVE_TICKS = 512, 4096
FREE_WIDTH, DRIVE_WIDTH, HEIGHT = 64, 48, 3
A = 1 << 22
# Quarter period of round(A cos(2 pi j / 64)), endpoints included.
QUARTER = (
    A, 4174107, 4113712, 4013699, 3875032, 3699046, 3487436, 3242241, 2965821,
    2660838, 2330230, 1977181, 1605091, 1217542, 818268, 411114, 0,
)
HALF = (0, 1605091, 2965821, 3875032, A, 3875032, 2965821, 1605091)
SOURCE = HALF + tuple(-v for v in HALF)
FREQ = math.tau / len(SOURCE)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def cosine(j: int) -> int:
    t = abs((j + 32) % 64 - 32)
    return QUARTER[t] if t <= 16 else -QUARTER[32 - t]


def initial(density: int, mode: int | None) -> em.EMState:
    """None denotes a cold start for the driven run. No predicted frequency enters genesis."""
    width = DRIVE_WIDTH if mode is None else FREE_WIDTH
    s = em.EMState.vacuum(width, HEIGHT, em.RULESET_PLASMA)
    for j in range(HEIGHT):
        s.pos[j] = [density] * width
        s.neg[j] = [density] * width
        if mode is not None:
            for x in range(width):
                t = mode * x
                e = cosine(t)
                s.ey[j][x] = e
                s.py[j][x] = em.round_half_even_div(e + 4 * cosine(t - 16), 2)
                s.bz[j][x] = em.round_half_even_div(cosine(t + mode) - e + 3 * cosine(t + mode // 2), 8)
    return s


def audit_state(s: em.EMState, replay: em.EMState, density: int) -> bytes:
    """Full grid and root checks, including the header, fixed background and transverse symmetry."""
    tag = f"tick {s.tick}"
    root = s.state_root()  # validates domain, including nonnegative counts
    require(s == replay and root == replay.state_root(), f"A3 mismatch at {tag}")
    total = s.height * s.width * density
    require(s.token_totals() == (total, total) and s.pos == s.neg == [[density] * s.width] * s.height,
            f"A1 or local count mismatch at {tag}")
    require(not any(map(any, s.gauss_residuals())), f"A2 mismatch at {tag}")
    require(not any(map(any, s.ex + s.px)), f"longitudinal component at {tag}")
    for grid in (s.ey, s.py, s.bz):
        require(all(row == grid[0] for row in grid), f"row symmetry lost at {tag}")
    return root


def nearest(value: int, error: int, divisor: int) -> bool:
    """Test a rounded quotient by its signed remainder, independent of the stepping routine."""
    return 2 * abs(error) < divisor or (2 * abs(error) == divisor and value % 2 == 0)


def audit_step(s: em.EMState, t: em.EMState, drive: int, old_d: list[int]) -> tuple[list[int], int]:
    """Both states have already passed full row symmetry. One row therefore checks every link."""
    m = em.MASS
    e, b, p = s.ey[0], s.bz[0], s.py[0]
    new_b, new_p = t.bz[0], t.py[0]
    defects = []
    change = 0
    for x, field in enumerate(e):
        db = new_b[x] - b[x]
        residual = e[(x + 1) % s.width] - field + 4 * db
        # Subtract the imposed source as well as the magnetic curl before inferring the grant.
        flux = t.ey[0][x] - field - new_b[x - 1] + new_b[x] - (drive if x == 0 else 0)
        d = m * flux - s.pos[0][x] * new_p[x]
        if not (new_p[x] == p[x] - field and nearest(-db, residual, 4)
                and nearest(flux, d, m) and abs(flux) <= s.neg[0][x]):
            raise RuntimeError(f"kick, Faraday or unlimited grant violated at tick {s.tick}, x={x}")
        defects.append(d)
        change += m * (new_b[x] + b[x]) * residual + field * (d + old_d[x])
    return defects, s.height * change


@dataclass
class Trace:
    electric: list[list[int]]
    peak_drift: float
    final_root: str
    root_digest: str


def evolve(density: int, mode: int | None) -> Trace:
    driven = mode is None
    ticks = DRIVE_TICKS if driven else FREE_TICKS
    s = initial(density, mode)
    arrays = em.to_arrays(s)
    digest = hashlib.sha256()
    digest.update(audit_state(s, em.from_arrays(arrays, 0), density))
    fields = [s.ey[0]]
    defects = [0] * s.width
    first = previous = peak = error = work = old_drive = 0
    for n in range(ticks):
        drive = SOURCE[n % len(SOURCE)] if driven else 0
        sheet = em.SheetDrive(0, drive) if driven else None
        t = s.step(sheet=sheet)
        arrays = em.step_arrays(arrays, sheet=sheet)
        root = audit_state(t, em.from_arrays(arrays, n + 1), density)
        digest.update(root)
        defects, rounding = audit_step(s, t, drive, defects)
        energy = em.total_shadow_energy(s, t)
        if n == 0:
            first = energy
        else:
            supplied = em.MASS * (old_drive + drive) * sum(row[0] for row in s.ey)
            require(energy - previous == rounding + supplied, f"work balance failed at tick {n}")
            work += supplied
        peak = max(peak, abs(energy))
        error = max(error, abs(energy - first - work))
        previous, old_drive = energy, drive
        fields.append(t.ey[0])
        s = t
    scale = peak if driven else first
    require(scale > 0 and 1000 * error <= scale, f"energy gate failed: error={error} scale={scale}")
    return Trace(fields, error / scale, root.hex(), digest.hexdigest())


def measure_mode(rows: list[list[int]], mode: int) -> tuple[float, float, float]:
    """Estimate frequency, reverse/forward ratio and minimum signed rotation without using N."""
    width = len(rows[0])
    phase = [cmath.exp(-1j * math.tau * mode * x / width) for x in range(width)]
    z = [2 * sum(v * q for v, q in zip(row, phase, strict=True)) / (width * A) for row in rows]
    cross = sum(z[n].conjugate() * (z[n - 1] + z[n + 1]) for n in range(1, len(z) - 1))
    w = math.acos(cross.real / (2 * sum(abs(v) ** 2 for v in z[1:-1])))
    forward = abs(sum(v * cmath.exp(1j * w * n) for n, v in enumerate(z)))
    reverse = abs(sum(v * cmath.exp(-1j * w * n) for n, v in enumerate(z)))
    turn = min(-(z[n].conjugate() * z[n + 1]).imag for n in range(len(z) - 1))
    return w, reverse / forward, turn


def transfer(rows: list[list[int]]) -> list[complex]:
    """Window the pre-update field and the exact discrete source on the same ticks."""
    ticks = len(rows) - 1
    weights = [math.sin(math.pi * n / ticks) ** 6 * cmath.exp(1j * FREQ * n) for n in range(ticks)]
    norm = sum(v * SOURCE[n % len(SOURCE)] for n, v in enumerate(weights))
    return [sum(v * rows[n][x] for n, v in enumerate(weights)) / norm for x in range(len(rows[0]))]


def predicted_transfer(density: int) -> list[complex]:
    delta = density / em.MASS - 4 * math.sin(FREQ / 2) ** 2
    half = DRIVE_WIDTH // 2
    d = 1 - cmath.exp(1j * FREQ)
    if delta > 0:
        a = 2 * math.asinh(math.sqrt(delta))
        scale = 2 * d / (math.sinh(a) * math.sinh(half * a))
        return [scale * math.cosh(a * (x - half)) for x in range(DRIVE_WIDTH)]
    k = 2 * math.asin(math.sqrt(-delta))
    scale = -2 * d / (math.sin(k) * math.sin(half * k))
    return [scale * math.cos(k * (x - half)) for x in range(DRIVE_WIDTH)]


def fit_length(values: list[complex]) -> tuple[float, float]:
    logged = [math.log(abs(v)) for v in values[1:9]]
    slope, intercept = linear_regression(range(1, 9), logged)
    residual = max(abs(y - intercept - x * slope) for x, y in enumerate(logged, 1))
    return -1 / slope, residual


def check_mode(rows: list[list[int]], mode: int, density: int) -> None:
    w, ratio, turn = measure_mode(rows, mode)
    s = math.sin(math.pi * mode / FREE_WIDTH)
    expected = 2 * math.asin(math.sqrt(density / em.MASS + s * s) / 2)
    error = w / expected - 1
    print(f"  target={expected:.15f} measured={w:.15f} rel={error:+.6e} R={ratio:.8f} min_turn={turn:.8f}")
    require(abs(error) <= 2e-5 and ratio <= 0.20 and turn > 0.10, "frequency or direction failed")


def check_drive(rows: list[list[int]], density: int) -> None:
    t = transfer(rows)
    predicted = predicted_transfer(density)
    require(all(cmath.isfinite(v) for v in t), "nonfinite transfer")
    error = max(abs(v - p) for v, p in zip(t, predicted, strict=True))
    far = abs(t[DRIVE_WIDTH // 2])
    print(f"  |T0|={abs(t[0]):.12g} |T8/T0|={abs(t[8]/t[0]):.12g} |T24|={far:.12g} max_abs_err={error:.8g}")
    require(error <= 0.0002, "complex response failed")
    if density == LOW:
        require(far > 1, "above-cutoff control failed")
        return
    length, residual = fit_length(t)
    expected = 1.624526248828019
    rel = length / expected - 1
    print(f"  length_target={expected:.15f} length={length:.12f} rel={rel:+.6e} max_log_res={residual:.8g}")
    print("  |T[0..8]|", " ".join(f"{abs(v):.9g}" for v in t[:9]))
    require(all(abs(t[x]) > abs(t[x + 1]) for x in range(8)), "attenuation is not monotone")
    require(abs(rel) <= 0.002 and residual <= 0.005 and far < 0.0001, "cutoff or decay fit failed")


def main() -> None:
    sha = hashlib.sha256(PLAN.read_bytes()).hexdigest()
    require(sha == PLAN_SHA256, "registration changed")
    print(f"registration_sha256={sha}")
    completed: dict[tuple[int, int | None], int] = {}
    for density in (LOW, HIGH):
        for mode in (*MODES, None):
            print(f"N={density} mode={mode if mode is not None else 'drive'}", flush=True)
            run = evolve(density, mode)
            case = density, mode
            require(case not in completed, "duplicate case")
            completed[case] = len(run.electric)
            if mode is None:
                check_drive(run.electric, density)
            else:
                check_mode(run.electric, mode, density)
            print(f"  states={len(run.electric)} peak_drift={run.peak_drift:.6e} final={run.final_root}")
            print(f"  roots_sha256={run.root_digest}")
    expected = {(n, m): 4097 if m is None else 513
                for n in (268435456, 1073741824) for m in (2, 4, 8, 16, 24, None)}
    require(completed == expected, "incomplete registration or incorrect duration")
    states = sum(completed.values())
    drives = sum(m is None for _, m in completed)
    print(f"PASS {len(completed) - drives} traveling modes + {drives} drives, "
          f"{states} states, {states - len(completed)} transitions")
    print("A1 A2 grids roots kick rounding work=exact, limited grants=0")


if __name__ == "__main__":
    main()
