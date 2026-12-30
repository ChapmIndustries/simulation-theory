"""Run selected WE-AB-3 tests on single source replacements. No in-place edits or SDK."""
from __future__ import annotations

import runpy
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from simtheory.quantum import gauge_walk_hw3 as original

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(original.__file__)
SUITE = ROOT / "tests/test_gauge_walk_hw3.py"
WILSON = "wilson_outward_to_one_billionth_for_every_count"
BAND = "one_shot_changes_band"
K = "isolated_contrast_misses"
MUTANTS: list[tuple[str, str, str, str, tuple[Any, ...]]] = [
    ("round down discriminant", "s += int(s*s*N < rad)", "s += 0", WILSON, ()),
    ("narrow upper", "a+s+d-1", "a+s", WILSON, ()),
    ("narrow lower", "(a-s)//d", "(a-s+d-1)//d", WILSON, ()),
    ("underweight z", "rad = 49*", "rad = 48*", WILSON, ()),
    ("loosen band", "+ F(1, 10)", "+ F(11, 100)", BAND, ("X0", 2823, 2822, {})),
    ("drop upper", "target - hi[name]", "F(1)", BAND, ("Y3", 249, 250, {})),
    ("omit lower", "lo[name] - target", "F(1)", BAND, ("all0", 2823, 2822, {})),
    ("accept tie", "min(slack.values()) > 0", "min(slack.values()) >= 0", "equal_contrast_is_a_miss", ()),
    ("weaken K10", '("K1", "K0", 5)', '("K1", "K0", 4)', K,
     ((2061, 2388, 1024, 512), (2062, 2388, 1024, 512))),
    ("weaken K23", '("K2", "K3", 5)', '("K2", "K3", 4)', K,
     ((2048, 2560, 1011, 684), (2048, 2560, 1010, 684))),
    ("weaken K02", '("K0", "K2", 20)', '("K0", "K2", 19)', K,
     ((1939, 2560, 1133, 512), (1938, 2560, 1134, 512))),
    ("one-sided repeat", 'max(hi["X0"]', 'min(hi["X0"]', "repeat_uses_both_interval_ends", (2900, 3000)),
    ("count bool", "type(v) is int and v >= 0", "isinstance(v, int) and v >= 0",
     "bad_histogram_is_invalid", ({"0": 3071, "1": True},)),
    ("omit sum", "sum(pair.values()) == N", "sum(pair.values()) <= N", "bad_histogram_is_invalid", ({"0": 3071, "1": 0},)),
    ("permit extra bin", 'set(pair) == {"0", "1"}', 'set(pair) >= {"0", "1"}',
     "bad_histogram_is_invalid", ({"0": 3072, "1": 0, "other": 0},)),
    ("reverse memory", 's.count("0"), "1": s.count("1")', 's.count("1"), "1": s.count("0")',
     "reference_and_shot_reconstruction", ()),
    ("permit overshoot", "t <= 400_000_000", "t <= 400_000_001", "inclusive_cap_and_allocation", ()),
    ("ignore tighter limit", "limit_s=min(limits)", "limit_s=max(limits)", "inclusive_cap_and_allocation", ()),
    ("reverse charge", "GaugeWalk.start(links, {(2, 2): coin})", "GaugeWalk.start(links, {(2, 2): coin}, -1)",
     "static_path_and_charge", ()),
]


def main() -> int:
    suite = runpy.run_path(str(SUITE))
    source = SOURCE.read_text(encoding="utf8")
    survivors: list[str] = []
    equivalent: list[str] = []
    for label, old, new, test, args in MUTANTS:
        check = suite["test_" + test]
        check(*args)  # baseline must pass with these exact arguments
        if source.count(old) != 1:
            raise ValueError(f"ambiguous replacement for {label}")
        module = ModuleType("offline_mutant")
        module.__file__ = str(SOURCE)
        exec(compile(source.replace(old, new), str(SOURCE), "exec"), vars(module))
        check.__globals__["g"] = module
        try:
            check(*args)
        except (AssertionError, pytest.fail.Exception):
            print("KILLED", label, test)
        else:
            if label == "round down discriminant" and all(
                original.wilson(k) == module.wilson(k) for k in range(original.N + 1)
            ):
                print("EQUIVALENT on all 3073 registered inputs", label)
                equivalent.append(label)
            else:
                print("SURVIVED", label, test)
                survivors.append(label)
        finally:
            check.__globals__["g"] = original
    total = len(MUTANTS) - len(equivalent)
    print("killed", total-len(survivors), "of", total, "behavioral mutants, survivors", survivors)
    return int(bool(survivors))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("assertions required")
    sys.exit(main())
