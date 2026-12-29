"""Run isolated in-memory single changes against the same fixture-free test functions."""
from __future__ import annotations

import inspect
import runpy
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

from simtheory.contracts import reactive_water5 as w

TESTS = Path(__file__).resolve().parents[1] / "tests/test_reactive_water5.py"
CHANGES = (
    ("depth", "100872 * S", "92420 * S"),
    ("radius", "95785*S, 100000", "96966*S, 100000"),
    ("wrong stretch sign", "_force_constant(-103)", "_force_constant(103)"),
    ("missing cross", "2*K12*x*y", "0*K12*x*y"),
    ("half cross", "2*K12*x*y", "K12*x*y"),
    ("bend stiffness", "_force_constant(703)", "_force_constant(680)"),
    ("bend stretch", "2*KRT*(x + y)*z", "0*KRT*(x + y)*z"),
    ("bad angle sign", "(C - cosine)*S", "(cosine - C)*S"),
    ("missing radial tilt", "- 2*slope*(x + y)*S", "- 0*slope*(x + y)*S"),
    ("bad Hermite chain rule", "40000 * (2*q*m", "200 * (2*q*m"),
    ("unsaturated displacement", "625*dr**2", "0*dr**2"),
    ("double bend", "return new - old", "return new"),
    ("drop right switch", "g * wa * wc * rest", "g * wa * S * rest"),
    ("omit OO blockers", "if w:", "if w and species[i] == H:"),
    ("last blocker only", "rest = rest * (S", "rest = S * (S"),
    ("one orientation", "if species[j] == O:", "if False:"),
    ("frozen oxygen edge", "for axis in range(3):",
     "if species[i] == O: continue\n            for axis in range(3):"),
    ("wrong difference", "samples[0] - samples[1]", "samples[1] - samples[0]"),
    ("missed recoil", "impulses[o][axis] -= jolt", "impulses[o][axis] -= 0"),
    ("diatomic offset", "energy = base.potential", "energy = base.potential + int(len(x) == 2)"),
    ("wrong domain", "st-chem-water5", "st-chem-bend"),
    ("reverse legacy kick", "f = local_evaluation(self.box", "f = b.local_evaluation(self.box"),
    ("kick backwards", "b.plus(self.p, f.kick)", "b.plus(self.p, f.kick, -1)"),
)


def trial(code: str) -> tuple[int, list[str]]:
    """Fail fast on the first assertion. Compilation/import/runtime errors abort."""
    mod = ModuleType("_qc_variant")
    mod.__file__ = w.__file__
    with patch.dict(sys.modules, {mod.__name__: mod}):
        exec(compile(code, w.__file__, "exec"), vars(mod))
        namespace = runpy.run_path(str(TESTS), run_name="_qc_tests")
        tests = [fn for key, fn in sorted(namespace.items()) if key.startswith("test_")]
        failures: list[str] = []
        for fn in tests:
            if not inspect.isfunction(fn) or inspect.signature(fn).parameters:
                raise RuntimeError("expected a zero-argument test")
            with patch.dict(fn.__globals__, {"w": mod}):
                try:
                    fn()
                except AssertionError:
                    failures.append(fn.__name__)
                    break
        return len(tests), failures


def main() -> None:
    source = Path(w.__file__).read_text(encoding="utf-8")
    count, clean = trial(source)
    if count < 10 or clean or not __debug__:
        raise RuntimeError(f"control invalid {count} {clean}")
    print("CONTROL", count, "passed")
    killed = 0
    for idx, (label, old, new) in enumerate(CHANGES, 1):
        if source.count(old) != 1:
            raise RuntimeError(f"ambiguous mutation {label}")
        total, failed = trial(source.replace(old, new))
        if total != count:
            raise RuntimeError("test selection changed")
        killed += bool(failed)
        print(idx, label, "KILL" if failed else "SURVIVE", *failed)
    print("ASSERTION KILLS", killed, "/", len(CHANGES))
    if killed != len(CHANGES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
