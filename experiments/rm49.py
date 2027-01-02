"""Registered RM-49 or RM-49b (--rm49b). Run at the root with PYTHONPATH=src."""

from __future__ import annotations

import argparse
import hashlib
import math
import random
import struct
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from simtheory.contracts.lattice_em import step_arrays
from simtheory.contracts.lattice_em_3d import RULESET_EDGE_CURL_3D, RULESET_LATTICE_EM_3D, step_vacuum_arrays

REGISTRATION = Path(__file__).resolve().parents[1] / "runs/2027-01-02_rm49_REGISTRATION.md"
PIN = "b982bd2f7bd43bd9b6f18683bb8a7bc727a3f3c153b80ab4a8061631bc01604e"
REGISTRATION_B = REGISTRATION.with_name("2027-01-02_rm49b_REGISTRATION.md")
PIN_B = "5d69b1cd52e5af9b0ab220ad0c60ece28c2ece9b89a992ffe0a8b821c0fdbde2"
Array = NDArray[np.int64]
Fields = tuple[Array, ...]
Direction = tuple[int, int, int]
DIRECTIONS: dict[str, Direction] = {
    "x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1),
    "xy": (1, 1, 0), "yz": (0, 1, 1), "zx": (1, 0, 1),
    "xyz": (1, 1, 1), "x-y+z": (1, -1, 1),
}


def check_pin(edge_law: bool = False) -> None:
    if hashlib.sha256(REGISTRATION.read_bytes()).hexdigest() != PIN:
        raise RuntimeError("registration hash mismatch")
    if edge_law and hashlib.sha256(REGISTRATION_B.read_bytes()).hexdigest() != PIN_B:
        raise RuntimeError("RM-49b registration hash mismatch")


def initial(p: Fields) -> Fields:
    """E = backward curl of a bounded integer potential, B = 0."""
    x, y, z = p
    ex = z - np.roll(z, 1, 1) - y + np.roll(y, 1, 0)
    ey = x - np.roll(x, 1, 0) - z + np.roll(z, 1, 2)
    ez = y - np.roll(y, 1, 2) - x + np.roll(x, 1, 1)
    return (ex, ey, ez, *(np.zeros_like(x) for _ in range(3)))


def measure(d: Direction, m: int, law: int = RULESET_LATTICE_EM_3D) -> tuple[float, list[int]]:
    shape = tuple(48 if i else 3 for i in reversed(d))
    z, y, x = np.indices(shape)
    i = next(j for j, value in enumerate(d) if value)
    p = [np.zeros(shape, dtype=np.int64) for _ in range(3)]
    wave = np.array([round((1 << 42) * math.sin(math.tau * j / 48)) for j in range(48)], dtype=np.int64)
    p[(i + 1) % 3] = wave[(m * (d[0] * x + d[1] * y + d[2] * z)) % 48]
    fields = initial(tuple(p))
    signal: list[int] = []
    for t in range(193):
        if t:
            fields = step_vacuum_arrays(fields, law)
        signal.append(int(fields[(i + 2) % 3][0, 0, 0]))
    numerator = sum(signal[t] * (signal[t - 1] + signal[t + 1]) for t in range(1, 192))
    denominator = 2 * sum(u * u for u in signal[1:-1])
    return math.acos(numerator / denominator), signal


def dispersion(law: int = RULESET_LATTICE_EM_3D) -> bool:
    largest = 0.0
    trace = hashlib.sha256()
    print("D dir m theory_omega measured_omega phase_speed relative_error")
    for name, d in DIRECTIONS.items():
        speeds: dict[int, float] = {}
        for m in (1, 2, 3, 4, 8):
            omega, u = measure(d, m, law)
            trace.update(struct.pack("<193q", *u))
            k = math.tau * m / 48
            norm = k * math.sqrt(sum(a * a for a in d))
            pred = 2 * math.asin(math.sqrt(sum(math.sin(a * k / 2) ** 2 for a in d)) / 2)
            speed = speeds[m] = omega / norm
            error = max(abs(omega / pred - 1), abs(speed / (pred / norm) - 1))
            print(f"D {name} {m} {pred:.15f} {omega:.15f} {speed:.15f} {error:.6g}")
            if not math.isfinite(error):
                return False
            largest = max(largest, error)
        ns = range(1, 5)
        limit = math.fsum(speeds[i] * math.prod(j*j / (j*j - i*i) for j in ns if i != j) for i in ns)
        error = abs(limit / 0.5 - 1)
        print(f"D {name} limit {limit:.15f} {error:.6g}")
        largest = max(largest, error)
    print(f"D max_rel={largest:.12g} signal_sha256={trace.hexdigest()}")
    return largest <= 1e-6


def probe(dim: int, law: int = RULESET_LATTICE_EM_3D) -> Array:
    """Create the doublet by giving one link a kick and undoing it after one tick."""
    shape = (144,) * dim
    f: Fields = tuple(np.zeros(shape, dtype=np.int64) for _ in range(6 if dim == 3 else 5))
    def advance(fields: Fields) -> Fields:
        return step_vacuum_arrays(fields, law) if dim == 3 else step_arrays(fields)

    f[1].flat[0] = 1 << 44
    f = advance(f)
    f[1].flat[0] -= 1 << 44
    series = np.empty((181, 15), dtype=np.int64)
    for t in range(181):
        if t:
            f = advance(f)
        series[t] = f[1].reshape(-1, 144)[0, 20:49:2]
    return series


def radiation(law: int = RULESET_LATTICE_EM_3D) -> bool:
    passed = True
    t = np.arange(181)
    weights = np.where(t <= 120, 1.0, (1 + np.cos(math.pi * (t - 120) / 60)) / 2)
    x = np.log(np.arange(20, 49, 2))
    dx = x - x.mean()
    for dim, target in ((3, -1.0), (2, -0.5)):
        s = probe(dim, law)
        print(f"R dim={dim} traces_sha256={hashlib.sha256(s.astype('<i8').tobytes()).hexdigest()}")
        for omega in (0.32, 0.44):
            amplitude = np.abs((weights * np.exp(-1j * omega * t)) @ s)
            log_a = np.log(amplitude)
            dy = log_a - log_a.mean()
            slope = float((dx @ dy) / (dx @ dx))
            residual = dy - slope * dx
            r2 = float(1 - (residual @ residual) / (dy @ dy))
            passed &= math.isfinite(r2) and abs(slope - target) <= 0.10 and r2 >= 0.98
            print(f"R dim={dim} omega={omega} slope={slope:.12f} r2={r2:.12f}")
            print("R amplitudes", *(f"{v:.10g}" for v in amplitude))
    return passed


def face_counts(f: Fields, g: Fields) -> tuple[int, int, int]:
    """Independent forward differences. For |field| <= 2^59, |c+4dB| <= 12*2^59."""
    ex, ey, ez, bx, by, bz = f
    c = np.stack((
        np.roll(ez, -1, 1) - ez - np.roll(ey, -1, 0) + ey,
        np.roll(ex, -1, 0) - ex - np.roll(ez, -1, 2) + ez,
        np.roll(ey, -1, 2) - ey - np.roll(ex, -1, 1) + ex,
    ))
    db = np.stack(g[3:]) - np.stack((bx, by, bz))
    q, r = np.divmod(c, 4)
    rounded = q + ((r > 2) | ((r == 2) & ((q & 1) == 1)))
    return (int(np.count_nonzero(r)), int(np.count_nonzero(c + 4 * db)),
            int(np.count_nonzero(db + rounded)))


def energy(law: int = RULESET_LATTICE_EM_3D) -> bool:
    rng = random.Random(49)
    p = tuple(np.array([rng.randrange(-(1 << 25), 1 << 25) for _ in range(720)],
                       dtype=np.int64).reshape(8, 9, 10) for _ in range(3))
    f = initial(p)
    start = peak = loc = s = 0
    trace = hashlib.sha256()
    edge_law = law == RULESET_EDGE_CURL_3D
    minima = [3 * f[0].size] * 3
    counts = hashlib.sha256()
    # Sums and dot products can exceed int64. Object products and reductions
    # below use Python integers. Check the divergence range before taking differences.
    for n in range(100_000):
        g = step_vacuum_arrays(f, law)
        if n == 0:
            check_divergence(f, edge_law)
        check_divergence(g, edge_law)
        if edge_law:
            a, b, c = face_counts(f, g)
            counts.update(f"{a} {b} {c}\n".encode("ascii"))
            minima = [min(x, y) for x, y in zip(minima, (a, b, c), strict=True)]
        s = sum(int((a.astype(object) * b.astype(object)).sum()) for a, b in zip(f[:3], g[:3], strict=True))
        s += 4 * sum(int((b.astype(object) ** 2).sum()) for b in g[3:])
        trace.update(f"{s}\n".encode("ascii"))
        if n == 0:
            start = s
        if abs(s - start) > peak:
            peak, loc = abs(s - start), n
        f = g
    print(f"H S0={start} S99999={s} delta={s-start} end_rel={(s-start)/start:.12g}")
    print(f"H abs_peak={peak} at_n={loc} peak_rel={peak/start:.12g} divE=0 boundaries=100001")
    print("H energy_sha256=" + trace.hexdigest())
    passed = start > 0 and peak * 1000 < start
    if edge_law:
        print("H", "PASS" if passed else "FAIL")
        print("M divB=0 boundaries=100001 ticks=100000 minima(inexact,defect,different)=", *minima)
        print("M counts_sha256=" + counts.hexdigest(), "PASS" if min(minima) > 0 else "FAIL")
    return passed and min(minima) > 0


def check_divergence(f: Fields, magnetic: bool = False) -> None:
    if any(int(a.max()) > 1 << 59 or int(a.min()) < -(1 << 59) for a in (f if magnetic else f[:3])):
        raise OverflowError("divergence check out of range")
    if np.any(sum(a - np.roll(a, 1, 2 - i) for i, a in enumerate(f[:3]))):
        raise ArithmeticError("nonzero divergence")
    if magnetic and np.any(sum(np.roll(a, -1, 2 - i) - a for i, a in enumerate(f[3:]))):
        raise ArithmeticError("nonzero magnetic divergence")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rm49b", action="store_true", help="run the registered edge-curl law")
    edge_law = parser.parse_args().rm49b
    law = RULESET_EDGE_CURL_3D if edge_law else RULESET_LATTICE_EM_3D
    check_pin(edge_law)
    print("RM-49b" if edge_law else "RM-49", PIN_B if edge_law else PIN, "numpy", np.__version__)
    results: list[bool] = []
    for panel in (dispersion, radiation, energy):
        results.append(panel(law))
        print(panel.__name__, "PASS" if results[-1] else "FAIL", flush=True)
    check_pin(edge_law)
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
