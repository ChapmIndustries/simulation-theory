"""Isolated behavioural faults. Keep tests and repository files untouched."""

from __future__ import annotations

import difflib
import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = "tests/test_walker_magnetized_plasma.py"
LAW = "simtheory.contracts.walker_magnetized_plasma"
OPT = "simtheory.walker_plasma_optics"
OB = "simtheory.diagonal_echo"
NORTH = "north_turn"
VAC = "full_vacuum_switch"
MATCH = "direct_matching"
SPEC = "float_forecast_and_taper"
FAULTS = [
    (LAW, "charge flow", "s.charge + xb.div(flow)", "s.charge - xb.div(flow)", NORTH),
    (LAW, "Faraday", "s.b - (f // 4)", "s.b + (f // 4)", NORTH),
    (LAW, "dual curl", "s.e + xb.dual(b)", "s.e - xb.dual(b)", NORTH),
    (LAW, "arrival", "w.sum(0), xb.arrived(w)", "w.sum(0), -xb.arrived(w)", NORTH),
    (LAW, "Cayley sign", "+ m * turn(2 * old - e)", "- m * turn(2 * old - e)", NORTH),
    (LAW, "Cayley old time", "turn(2 * old - e)", "turn(old - e)", NORTH),
    (LAW, "double current", "flow = p // g.density", "flow = 2 * p // g.density", NORTH),
    (LAW, "switch price", "- 4 * (den**2 // d) * switch", "- 0 * (den**2 // d) * switch", VAC),
    (LAW, "support debit", "s.support + work", "s.support - work", NORTH),
    (LAW, "field feedback", "g.bias + xb.quantize(a, den)", "g.bias + 0 * xb.quantize(a, den)", VAC),
    (LAW, "kinetic stagger", "-c * xb.dot(p, s.e[g.active])", "c * xb.dot(p, s.e[g.active])", NORTH),
    (LAW, "longitudinal edge", "ion & np.roll(ion, -1, 1)", "ion", "unpaired"),
    (LAW, "flatten slab", "(x + x.T + h)", "(x + 0 * x.T + h)", "modular_slab_and_guard"),
    (
        LAW,
        "global cancellation",
        "products.sum((0, 2))",
        "products.sum(axis=None, keepdims=True)",
        "cancellation_not_enough",
    ),
    (OPT, "untapered", "np.sin(np.pi * np.arange(count) / (count - 1)) ** 3", "np.ones(count)", SPEC),
    (OPT, "drive charge", "currents[n, 1] = 4 *", "currents[n, 1] = 2 *", SPEC),
    (OB, "reverse tangential phase", "np.exp(1j * theta)", "np.exp(-1j * theta)", MATCH),
    (OB, "third conducting layer", "response[:2]", "response[:3]", MATCH),
]

CHILD = """
import importlib, sys, pytest
mod = importlib.import_module(sys.argv[1])
source = sys.stdin.buffer.read()
exec(compile(source, mod.__file__, 'exec'), mod.__dict__)
raise SystemExit(pytest.main(['-q','-p','no:cacheprovider','--tb=short','-x',sys.argv[2]]))
"""


def stream(name, data):
    print(name, "bytes", len(data), "SHA-256", hashlib.sha256(data).hexdigest(), flush=True)
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


def main():
    killed = 0
    for i, (module, name, before, after, test) in enumerate(FAULTS, 1):
        path = "src/" + module.replace(".", "/") + ".py"
        src = (ROOT / path).read_text()
        if src.count(before) != 1:
            raise RuntimeError(name)
        mutant = src.replace(before, after)
        target = TEST + "::test_" + test
        print(f"M{i:02d}", name, target)
        print(
            "".join(difflib.unified_diff(src.splitlines(True), mutant.splitlines(True), "a/" + path, "b/" + path, n=1)),
            end="",
        )
        result = subprocess.run(
            [sys.executable, "-c", CHILD, module, target],
            cwd=ROOT,
            env=dict(os.environ, PYTHONPATH="src:.", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", OPENBLAS_NUM_THREADS="1"),
            input=mutant.encode(),
            capture_output=True,
            check=False,
        )
        print("exit", result.returncode)
        stream("stdout", result.stdout)
        stream("stderr", result.stderr)
        if result.returncode == 1 and ("FAILED " + target).encode() in result.stdout:
            killed += 1
    print("killed", killed, "of", len(FAULTS))
    return int(killed != len(FAULTS))


if __name__ == "__main__":
    raise SystemExit(main())
