"""VA preregistered measurements. Run PYTHONPATH=src python experiments/lattice_em_magnetized.py."""

from __future__ import annotations

import cmath
import hashlib
import math
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from simtheory.contracts import lattice_em_magnetized as mag
from simtheory.contracts.lattice_em import MASS as M

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-25_magnetized_plasma_REGISTRATION.md"
PLAN_SHA256 = "c60179eab047fe434b095cdb10d3919d34d4507a1b3f4d4c62d56e8ac6942755"
# Row, 8t, 16u. Exact dyadics even in genesis. C4 puts the entire field in bz.
ROWS = (
    ("C1", 1, 4),
    ("C2", 2, 4),
    ("C3", -2, 4),
    ("C4", 4, 4),
    ("C5", 8, 4),
    ("U1", 0, 4),
    ("U2", 1, 1),
    ("U3", 2, 4),
    ("U4", -2, 4),
    ("U5", 2, 8),
    ("U6", 4, 16),
    ("U7", 4, 4),
    ("F1", 2, 4),
    ("F2", -4, 8),
)


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def cyclotron(z: list[complex]) -> float:
    products = [x.conjugate() * y for x, y in zip(z, z[1:])]
    cross = math.fsum(v.imag for v in products)
    dot = math.fsum(v.real for v in products)
    require(math.hypot(dot, cross) > 0, "empty rotation")
    return math.atan2(cross, dot)


def upper_hybrid(e: list[int]) -> float:
    d = [v - u for u, v in zip(e, e[1:])]
    denominator = 2 * sum(v * v for v in d[1:-1])
    require(denominator > 0, "empty longitudinal signal")
    return math.acos(sum(b * (a + c) for a, b, c in zip(d, d[1:], d[2:])) / denominator)


def circular(e: list[complex]) -> tuple[tuple[float, float], float]:
    """Two free, signed modes. No use of the expected frequencies."""

    def inner(u: list[complex], v: list[complex]) -> complex:
        return sum((a.conjugate() * b for a, b in zip(u, v, strict=True)), 0j)

    x, y, w = e[1:-1], e[:-2], e[2:]
    xx, yy, xy = inner(x, x).real, inner(y, y).real, inner(x, y)
    xw, yw = inner(x, w), inner(y, w)
    det = xx * yy - abs(xy) ** 2
    require(det > 1e-12 * xx * yy, "singular two-mode fit")
    a = (yy * xw - xy * yw) / det
    b = (xx * yw - xy.conjugate() * xw) / det
    d = cmath.sqrt(a * a + 4 * b)
    roots = ((a - d) / 2, (a + d) / 2)
    require(all(cmath.isfinite(r) for r in roots), "nonfinite eigenvalue")
    lo, hi = sorted(cmath.phase(r) for r in roots)
    return (lo, hi), max(abs(abs(r) - 1) for r in roots)


def launch(name: str, t8: int, u16: int) -> mag.MagnetizedState:
    field = t8 * (M // 16)
    circuit = {"C": mag.RETURN_XY, "U": mag.RETURN_Y, "F": mag.FREE}[name[0]]
    s = mag.MagnetizedState.vacuum(4, 3, bz0=0 if name == "C4" else field, circuit=circuit)
    for j in range(3):
        s.pos[j] = [u16 * (M // 16)] * 4
        s.neg[j] = s.pos[j][:]
        s.px[j] = [40 * 2**20 if name == "U7" else 2**26] * 4
        if name == "C4":
            s.bz[j] = [field] * 4
    return s


def stress(name: str) -> mag.MagnetizedState:
    if name == "D2":
        s = mag.MagnetizedState.vacuum(3, 3)
        s.pos = [[M] * 3 for _ in range(3)]
        s.neg[1][1] = 5
        s.px[1][1], s.py[1][1], s.px[1][0], s.py[0][1] = 2, 2, -2, -2
        return s
    s = mag.MagnetizedState.vacuum(5, 4)
    for k in range(20):
        j, i = divmod(k, 5)
        s.pos[j][i] = (2 + k % 3) * 2**28
        s.ex[j][i] = (k % 5 - 2) * 100003
        s.ey[j][i] = (k % 7 - 3) * 131071
        s.bz[j][i] = (k % 9 - 4) * 2**23
        s.px[j][i] = (k % 4 - 2) * 700001
        s.py[j][i] = (k % 6 - 3) * 900001
    for j in range(4):
        for i in range(5):
            div = s.ex[j][i] - s.ex[j][i - 1] + s.ey[j][i] - s.ey[j - 1][i]
            s.neg[j][i] = s.pos[j][i] - div
    return s


@dataclass
class Trace:
    pxpy: list[complex]
    electric: list[complex]
    ex: list[int]
    bits: int = 1
    drift: Fraction = Fraction(0)
    capped: int = 0
    bent: int = 0
    changes: int = 0


def run(name: str, start: mag.MagnetizedState, steps: int, transcript) -> Trace:
    trace = Trace([], [], [])
    s, replay = start.copy(), start.copy()
    h0 = mag.shadow_energy(start)
    require(h0 > 0, "nonpositive initial shadow")
    for n in range(steps + 1):
        tag = f"{name} n={n}"
        root = s.state_root()
        require(s.tick == n and s == replay and replay.state_root() == root, tag + " replay")
        transcript.update(root)
        trace.bits = max(trace.bits, max(q.bit_length() for row in s.scale for q in row))
        if name != "D2":
            require(not any(any(row) for row in s.gauss_residuals()), tag + " Gauss")
        if not name.startswith("D"):
            require(s.pos == start.pos and s.neg == start.neg and s.bz == start.bz, tag + " background")
            require(all(v == g[0][0] for g in s.grids() for row in g for v in row), tag + " nonuniform")
            x, y, q = s.px[0][0], s.py[0][0], s.scale[0][0]
            trace.pxpy.append(complex(x / q, y / q))
            trace.ex.append(s.ex[0][0])
            trace.electric.append(complex(s.ex[0][0], s.ey[0][0]))
            if name.startswith("C"):
                require(s.ex[0][0] == s.ey[0][0] == 0, tag + " E not shorted")
                require(x * x + y * y == (q * start.px[0][0]) ** 2, tag + " kinetic change")
            if name.startswith("U"):
                require(s.ey[0][0] == 0, tag + " transverse E")
            if name == "U7" and 1 <= n <= 6:
                coef = (6, -4, -10, -6, 4, 10)[n - 1]
                require(10 * x == coef * start.px[0][0] * q, tag + " wrong x")
            if (name == "C5" and n == 4) or (name == "U7" and n == 6):
                require(s.grids() == start.grids(), tag + " failed cycle")
        if n == steps:
            break
        t, replay = s.step(), replay.step()
        audit = mag.audit_block(s, t)
        trace.drift = max(trace.drift, abs(audit.after - h0) / h0)
        trace.capped += audit.capped
        trace.bent += audit.bent
        trace.changes += int(s.bz != t.bz)
        require(audit.circuit == 0, tag + " source work")
        if name != "D2":
            require(audit.capped == 0, tag + " cap")
        if not name.startswith("D"):
            require(trace.drift <= Fraction(5, 100000), tag + " drift")
            if name == "U7" or name.startswith("C"):
                require(audit.after == h0, tag + " exact H")
        s = t
    if name == "D1":
        require(trace.changes > 0 and trace.bent > 0, "D1 lacks changing B or magnetic force")
    if name == "D2":
        require(any(any(row) for row in s.gauss_residuals()), "D2 unexpectedly neutral")
        require((s.ex[1][1], s.ey[1][1], -s.ex[1][0], -s.ey[0][1]) == (2, 2, 1, 0), "D2 priority")
        require(s.neg == [[0, 0, 0], [1, 0, 2], [0, 2, 0]] and trace.capped == 2, "D2 arrivals")
    return trace


def spectrum(name: str, t: float, u: float, trace: Trace) -> float:
    modulus = 0.0
    tol = 5e-7
    target: tuple[float, ...]
    measured: tuple[float, ...]
    if name.startswith("C"):
        target, measured = (2 * math.atan(t),), (cyclotron(trace.pxpy),)
        tol = 2e-13
    elif name.startswith("U"):
        target = (math.acos((1 - t * t - u / 2) / (1 + t * t)),)
        measured = (upper_hybrid(trace.ex),)
    else:
        split = math.acos((1 - u / 2) / math.sqrt(1 + t * t))
        target = (math.atan(t) - split, math.atan(t) + split)
        measured, modulus = circular(trace.electric)
    require(math.isfinite(modulus) and modulus <= 5e-7, name + " modulus")
    errors = []
    for expected, actual in zip(target, measured, strict=True):
        err = abs(expected - actual)
        print(
            f"{name} {expected: .15f} {actual: .15f} {err:.3e} {modulus:.3e} {float(trace.drift):.3e} {trace.bits:4d}"
        )
        require(math.isfinite(actual) and err <= tol, name + " frequency")
        errors.append(err)
    return max(errors)


def main() -> None:
    digest = hashlib.sha256(PLAN.read_bytes()).hexdigest()
    require(digest == PLAN_SHA256, "registration hash mismatch")
    print(f"registration SHA-256 {digest}")
    print("id predicted          measured           abs_error max_|r|-err max_dH/H0 bits")
    transcript = hashlib.sha256()
    require(
        tuple(a for a, _, _ in ROWS)
        == tuple(f"{c}{i + 1}" for c, k in (("C", 5), ("U", 7), ("F", 2)) for i in range(k)),
        "missing row",
    )
    for name, t8, u16 in ROWS:
        trace = run(name, launch(name, t8, u16), 256, transcript)
        spectrum(name, t8 / 8, u16 / 16, trace)
    for name, ticks in (("D1", 12), ("D2", 1)):
        trace = run(name, stress(name), ticks, transcript)
        print(
            f"{name} steps={ticks} B_changed_steps={trace.changes} bent_pairs={trace.bent} "
            f"capped={trace.capped} max_dH/H0={float(trace.drift):.3e} bits={trace.bits}"
        )
    print(f"root transcript SHA-256 {transcript.hexdigest()}")
    print(
        f"PASS {len(ROWS) + 2} rows, {len(ROWS) * 256 + 13} blocks: tokens, Gauss, Lorentz, "
        "no magnetic work, shadow balance and replay exact"
    )


if __name__ == "__main__":
    main()
