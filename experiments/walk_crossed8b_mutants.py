"""Mutate GD in memory. Each clean observation must match an independent probe."""

from __future__ import annotations

import runpy
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from math import cos, sin, sqrt, tau
from pathlib import Path
from types import ModuleType

import numpy as np

from simtheory.contracts.walk_crossed import Crossed

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/simtheory/walk_crossed8b.py"
F = 1 << 100
# name, probe, unique source fragment, replacement
EDITS = (
    ("constant-width", "mag", "2500 / scale**2", "2500 / 100**2"),
    ("wide-disk", "mag", "rho >= 128**2", "rho > 128**2"),
    ("double-phase", "mag", "b * x * y // 2", "b * x * y"),
    ("reverse-vortex", "mag", "-m * y * amp", "m * y * amp"),
    ("no-excitation", "mag", "m * x if j", "0 if j"),
    ("swap-levels", "mag", "2 * j + 1", "3 - 2 * j"),
    ("wrong-kx", "plane", "32 * x + 64 * y", "-32 * x + 64 * y"),
    ("flat-y", "plane", "32 * x + 64 * y", "32 * x"),
    ("wrong-band", "plane", "30) * a - re * shifted - im", "30) * a - re * shifted + im"),
    ("linear-sine", "caps", "F - 8 * se * F // sb", "0"),
    ("double-time", "caps", "4 * (U - ce)", "8 * (U - ce)"),
    ("electric-as-link", "caps", "(U - cb)", "(U - ce)"),
    ("loose-net", "caps", "F // 3, beta", "F // 2, beta"),
    ("endpoint-limit", "caps", "5 * F)", "4 * F)"),
    ("add-endpoint", "budget", "delta - boundary", "delta + boundary"),
    ("silent-endpoint", "budget", '("D", boundary, d)', '("D", 0, d)'),
    ("absolute-loss", "budget", '("A", residual, a)', '("A", loss, a)'),
    ("allow-reversal", "rate", "return falling and lower", "return lower"),
    ("no-lower", "rate", "falling and lower and upper", "falling and upper"),
    ("no-upper", "rate", "falling and lower and upper", "falling and lower"),
    ("no-margin", "rate", "g = GUARD", "g = 0"),
    ("force-clock", "lag", "min(costs, key=costs.__getitem__)", "256"),
    ("narrow-lag", "lag", "254 <= best <= 258", "254 <= best <= 255"),
    ("short-lag", "lag", "j[i + 256]", "j[i + 128]"),
    ("early-defect", "lag", "i in range(256)", "i in range(192)"),
    ("group-sign", "velocity", "return -s * F", "return s * F"),
    ("group-gap", "velocity", "4 * U * U - c * c", "4 * U * U + c * c"),
    ("clock-sign", "drive", "c, -32 - e * t", "c, -32 + e * t"),
    ("half-return", "drive", "expected = Q // gcd", "expected = 128 // gcd"),
    ("no-ramp", "drive", "curve(32 + e * t)", "curve(32)"),
    ("wrong-kick", "drive", "j[32] - j[0]", "j[0] - j[32]"),
)


def close(left, right):
    return all(abs(x / F - y) < 2e-14 for x, y in zip(left, right, strict=True))


def probe(m, key, oracle):
    if key in ("mag", "plane"):
        b, scale = (32, 125) if key == "mag" else (0, 100)
        return np.array_equal(m.packet(Crossed(8, b // 8 or 1, b, 0), scale), oracle(8, b, scale))
    if key == "caps":
        a = tau / 4
        return close(
            m.envelope(64),
            (1 - 8 * sin(a / 8), a * a / 4, a**1.5 / 5, 4 * (1 - cos(a / 8)) * sqrt(a), sqrt(a) / 2, 1 / 3),
        )
    if key == "budget":
        # Loss almost cancelled by the gradient, but a 3% endpoint at b=8 must fail.
        y, endpoint, h = -97 * F // 800, 3 * F // 800, -F // 64
        raw, corrected, _, _, _, failed = m.split(8, (0, y, y - endpoint - h, endpoint, 0, 0, h))
        return close((raw, corrected), (0.03, 0)) and failed == ["D"]
    if key == "rate":
        matrix = (
            ((64, 16, 8, 2), True),
            ((64, 8, 12, 2), False),
            ((32, 16, 8, 7), False),
            ((128, 16, 4, 1), False),
            ((8, 4, 2, 1), False),
        )
        return all(m.rate(tuple(x * F // 1024 for x in row))[0] == ok for row, ok in matrix)
    if key == "lag":
        j = [round(F * 0.4 * sin(tau * i / 260)) for i in range(512)]
        k = [round(F * 0.4 * sin(tau * (i % 256) / 256)) for i in range(512)]
        k[-1] += F // 8
        return m.period(j)[0::2] == (260, False) and m.period(k) == (256, F // 8, True)
    if key == "velocity":
        return close((m.curve(32), m.curve(64)), (-1 / sqrt(7), -0.5))
    if key == "drive":

        def fake(n, e, b, scale, stop):
            for t in range(stop + 1):
                c = tuple(x * F // (1 << 160) for x in m.xb.root(-32 - e * t))
                k = tau * (32 + e * (t - 1)) / 256
                yield t, round(-F * sin(k) / sqrt(4 - cos(k) ** 2)), 0, (), c

        m.trajectory = fake
        with redirect_stdout(StringIO()):
            return m.electric(1)
    raise ValueError(key)


def observe(body, key, oracle):
    trial = ModuleType("experiments.gd_trial")
    trial.__package__ = "experiments"
    trial.__file__ = str(SOURCE)
    exec(compile(body, str(SOURCE), "exec"), trial.__dict__)
    trial.freeze()
    return probe(trial, key, oracle)


def main():
    oracle = runpy.run_path(str(ROOT / "tests/test_walk_crossed8b.py"))["launch_oracle"]
    source = SOURCE.read_text(encoding="utf-8")
    kills = 0
    for name, key, old, new in EDITS:
        if source.count(old) != 1 or not observe(source, key, oracle):
            raise RuntimeError(f"ambiguous edit or invalid baseline for {name}")
        mutant = source.replace(old, new)
        survives = observe(mutant, key, oracle)
        kills += int(not survives)
        print("SURVIVE" if survives else "KILL", name, key, sha256(mutant.encode()).hexdigest())
    print(f"XB-8b mutants killed={kills}/{len(EDITS)}")
    return int(kills != len(EDITS) or kills < 12)


if __name__ == "__main__":
    raise SystemExit(main())
