"""EA behavioral mutations. Each altered module gets an existing, independently passing test."""

from __future__ import annotations

import importlib.util
import sys
import traceback
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests/test_walk_instability.py"
SOURCE = ROOT / "experiments/walk_instability.py"
EDITS = (
    ("reflected seed", "c.mx * x + c.my * y", "c.mx * x - c.my * y", "seed"),
    ("unconjugated readout", "np.vdot(d, field)", "np.dot(d, field)", "projection"),
    ("reversed Fourier sign", "-2j * pi / w.mesh.size", "2j * pi / w.mesh.size", "projection"),
    ("wrong carrier", "x, self.B)[0], -1", "x, self.B)[0], 1", "carrier"),
    ("reverse phase kick", "a - g * x, b - g * y", "a + g * x, b + g * y", "disconnections"),
    ("positive current", "x + dx - u, y + dy - v", "x + dx + u, y + dy + v", "disconnections"),
    ("feedback still on", "(0, 0) if c.mode == FEEDBACK_OFF else j[i]", "j[i]", "disconnections"),
    ("disable Gauss", "m.div(e, i) == net", "True", "audits"),
    ("ignore pair norm", "weight * copies == m.w**2 * (B >> (P - 1))", "True", "audits"),
    ("ignore mobile total", "copies * sum(rho) == m.w**2 * s**2 * (B >> 6)", "True", "audits"),
    ("ignore work", "self.copies * delta + self.work == 0", "True", "audits"),
    ("include crossing", "end = t - 1", "end = t", "window_boundaries"),
    ("late stop", "2000 * h >= 7", "2000 * h > 7", "window_boundaries"),
    ("power growth", "Fit(log(abs(p))", "Fit(2 * log(abs(p))", "blind_pencil"),
    ("drop weak growth", "1e-4 * sv[0]", "0.4 * sv[0]", "blind_pencil"),
    ("no support floor", "abs(v) >= 0.02 * sig", "abs(v) >= 0", "blind_pencil"),
    ("admit short fit", "if len(y) < 33", "if len(y) < 32", "bad_trace"),
    ("relax band", "1.1 * self.target", "1.2 * self.target", "gates"),
    ("inclusive C1", "else rate < 0.005", "else rate <= 0.005", "gates"),
    ("ignore field mismatch", "off.fields == phase_off.fields", "True", "control_record"),
    ("ignore crossings", "[r.current for r in rows] == [True, True, False]", "True", "control_record"),
)


def main() -> int:
    spec = importlib.util.spec_from_file_location("ea_checks", TESTS)
    if spec is None or spec.loader is None:
        raise ImportError(TESTS)
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    checks.ea.freeze()
    source = SOURCE.read_text(encoding="utf-8")
    for test in sorted({edit[3] for edit in EDITS}):
        getattr(checks, "test_" + test)()
    print("Unchanged probes passed")
    killed = 0
    for label, before, after, test in EDITS:
        if source.count(before) != 1:
            raise ValueError("expected one edit site for " + label)
        code = compile(source.replace(before, after), str(SOURCE), "exec")
        module = ModuleType("experiments.ea_mutation")
        module.__file__, module.__package__ = str(SOURCE), "experiments"
        with patch.dict(sys.modules, {module.__name__: module}), patch.object(checks, "ea", module):
            exec(code, module.__dict__)
            try:
                getattr(checks, "test_" + test)()
            except (AssertionError, ValueError, pytest.fail.Exception) as exc:
                frame = next(f for f in traceback.extract_tb(exc.__traceback__) if f.filename == str(TESTS))
                print(f"FAIL [{label}] {frame.name}:{frame.lineno} {frame.line} | {type(exc).__name__} {exc}".rstrip())
                killed += 1
            else:
                print("SURVIVED", label)
    print(f"killed={killed}/{len(EDITS)}")
    return int(killed != len(EDITS))


if __name__ == "__main__":
    raise SystemExit(main())
