"""Isolate one source change per new Python process. Never write the live tree."""

from __future__ import annotations

import difflib
import hashlib
import os
import subprocess
import sys
from pathlib import Path

OB = "simtheory.stable_echo"
RUN = "experiments.stable_echo"
CASES = [
    (OB, "x = x + correction", "x = x - correction", "refinement"),
    (OB, "1e8 if data else 1e6", "1e12 if data else 1e12", "condition"),
    (OB, "check(cond <=", "check(True or cond <=", "second_pass"),
    (OB, "not data or absolute <= 1e-8", "not data or absolute <= 1e-2", "original_units"),
    (OB, "if stencil is None:", "if True:", "stencil_rejection"),
    (OB, "relative <= (1e-8 if data else 1e-10)", "relative <= 1.0", "stencil_rejection"),
    (OB, "matrix[i, i - 1] = lo", "matrix[i[1:], i[1:] - 1] = lo[1:]", "forced_seam"),
    (OB, "N // 2 <= -2", "N // 2 <= -1", "split"),
    (OB, "/ (STEPS - 1)) ** 2", "/ STEPS) ** 2", "window"),
    (OB, "H[:2] =", "H[:3] =", "full_match"),
    (OB, "t * (z + 1), z / 4", "-t * (z + 1), z / 4", "full_match"),
    (OB, "center = np.exp(-0.5j", "center = np.exp(0.5j", "full_match"),
    (OB, "b[1:, -2] / z", "b[:-1, -2] / z", "synthesis"),
    (OB, "complex(py / px)", "complex(-py / px)", "synthesis"),
    (OB, "a * np.conj(b)", "b * np.conj(a)", "hall_sign"),
    (OB, "kn * np.sqrt(2)", "kn * 2", "continuum"),
    (OB, "vx - vy, vx + vy", "vy - vx, vx + vy", "geometry"),
    (RUN, "(-1, 1)[index]", "(0, 1)[index]", "offsets"),
    (RUN, "transform(nxt.j, nxt.d)", "transform(nxt.j, s.den)", "projection"),
    (RUN, "error <= 1e-5", "error <= 1e-4", "echo_threshold"),
    (RUN, "return 0 if passed else 1", "return 0", "fatal_exit"),
]
CHILD = """import importlib, sys, pytest
mod = importlib.import_module(sys.argv[1])
exec(compile(sys.stdin.read(), mod.__file__, 'exec'), vars(mod))
raise SystemExit(pytest.main(['-q', '--tb=short', '--color=no', sys.argv[2]]))
"""


def record(label, raw):
    print(label, len(raw), "SHA-256", hashlib.sha256(raw).hexdigest(), flush=True)
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()
    if raw and not raw.endswith(b"\n"):
        print()


def main():
    env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONDONTWRITEBYTECODE="1")
    kills = 0
    for number, (module, old, new, name) in enumerate(CASES, 1):
        path = Path("src/simtheory/stable_echo.py" if module == OB else "experiments/stable_echo.py")
        before = path.read_text(encoding="utf-8")
        if before.count(old) != 1:
            raise RuntimeError((number, "target count", before.count(old)))
        after = before.replace(old, new)
        oracle = "_oracle" if name in {"full_match", "synthesis"} else ""
        target = f"tests/test_stable_echo{oracle}.py::test_{name}"
        cmd = [sys.executable, "-c", CHILD, module, target]
        print(f"mutant {number:02d}", repr(cmd))
        print("".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                           f"a/{path}", f"b/{path}", n=2)), end="")
        child = subprocess.run(cmd, input=after.encode(), capture_output=True, env=env)
        print("exit", child.returncode)
        record("stdout", child.stdout)
        record("stderr", child.stderr)
        if child.returncode == 1 and ("FAILED " + target).encode() in child.stdout:
            kills += 1
        else:
            print("UNCONFIRMED", number)
    print("named failures", kills, "of", len(CASES))
    return int(kills != len(CASES))


if __name__ == "__main__":
    raise SystemExit(main())
