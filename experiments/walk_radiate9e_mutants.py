"""Run ONE isolated fault in memory. A named failing pytest must exit 1.

Run the clean suite first. Use a fresh process for each ID, never for a
scientific history. The unmodified source on disk remains the control.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path
from types import ModuleType

import pytest

import simtheory

ROOT = Path(__file__).resolve().parents[1]
ORACLE = "tests/test_local_radiation_oracle.py"
TEST = "tests/test_walk_radiate9e.py"
MATRIX = "exact_forced_incidence_and_all_sides"
CASES = {
    "M01": ("new_b = 4 * b - curl(e)", "new_b = 4 * b + curl(e)", MATRIX),
    "M02": ("4 * e + dual(new_b) - j", "4 * e + dual(4 * b) - j", MATRIX),
    "M03": ("dual(new_b) - j", "dual(new_b) + j", MATRIX),
    "M04": ("- 2 * b * curl(e)", "- b * curl(e)", MATRIX),
    "M05": ("-(x[hi, s] @", "(x[hi, s] @", MATRIX),
    "M06": ("b[s, hi - 1] + b[s, hi]", "b[s, hi] + b[s, hi]", MATRIX),
    "M07": ("sign = x - u + y - v", "sign = 1", "ring_and_signed_crossings"),
    "M08": ("return e - factor * p", "return e - p", "local_removal"),
    "M09": ("if t and not fixed:", "if t:", "stationary_charge"),
    "M10": ("extent + 1 + end + 2 < half", "extent + 1 + end + 2 <= half", "collar_and_strict_cone"),
    "M11": ("core(defect, r).any()", "core(defect, r).sum()", "local_defects_cannot_cancel"),
    "M12": ("gap <= Q(1, 40) and gap", "gap <= Q(1, 40) or gap", "separate_limits"),
    "M13": ("agreement(x[:80], y)", "agreement(x[16:], y)", "direction_and_lag"),
    "M14": ("inner(x, c) ** 2 + inner(x, s) ** 2", "inner(x, c) ** 2", "direction_and_lag"),
    "M15": (
        "k - inner + 1 : k + inner, k - inner + 1 : k + inner",
        "k - inner : k + inner + 1, k - inner : k + inner + 1",
        "source_free_includes_cut",
    ),
    "M16": ("a[..., :2, :]", "a[..., :1, :]", "collar_and_strict_cone"),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fault", choices=CASES)
    name = p.parse_args().fault
    old, new, test = CASES[name]
    path = Path("src/simtheory/local_radiation.py")
    clean = (ROOT / path).read_text(encoding="utf8")
    if clean.count(old) != 1:
        raise ValueError("expected one edit site")
    mutant = clean.replace(old, new)
    target = ORACLE if test in (MATRIX, "local_defects_cannot_cancel") else TEST
    node = f"{target}::test_{test}"
    print(name, node)
    print("".join(difflib.unified_diff(clean.splitlines(True), mutant.splitlines(True), f"a/{path}", f"b/{path}", n=2)))
    # Compile only the fixed local source and one internal replacement above.
    module = ModuleType("simtheory.local_radiation")
    module.__file__ = str(ROOT / path)
    sys.modules[module.__name__] = simtheory.local_radiation = module
    exec(compile(mutant, f"<{name}>", "exec"), module.__dict__)
    raise SystemExit(pytest.main(["-q", "--color=no", "--tb=short", node]))


if __name__ == "__main__":
    main()
