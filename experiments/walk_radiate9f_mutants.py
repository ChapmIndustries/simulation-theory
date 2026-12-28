"""One in-memory single substitution and one targeted pytest in a fresh process.

Run each ID separately. Expect pytest exit 1 for a detected change.
An import failure or a different error is not a detection.
"""

import argparse
import difflib
from pathlib import Path

import pytest

from experiments import walk_radiate9f as run
from simtheory import far_field as ff

FAULTS = {
    "M01": (ff, "end + 4 < half", "end + 4 <= half", "margin"),
    "M02": (ff, 'half - 3) and half', 'half - 2) and half', "integer_support"),
    "M03": (run, "label * p * row", "label * fs.PEAK * row", "envelope"),
    "M04": (run, "unit * sum(fs.P)", "unit * fs.N * fs.PEAK", "mean"),
    "M05": (ff, "new -= 16 * core(older", "new -= 4 * core(older", "stencil"),
    "M06": (ff, "+= scale * forcing", "-= scale * forcing", "stencil"),
    "M07": (ff, "x - y + 4 * (i - o)", "y - x + 4 * (o - i)", "edges"),
    "M08": (ff, "x + y - 4 * (i + o)", "2 * x - 8 * i", "edges"),
    "M09": (ff, "16 * old + f", "4 * old + f", "direct_reference"),
    "M10": (run, "s*s for s in x", "abs(s) for s in x", "centroid"),
    "M11": (run, "2 * distance", "4 * distance", "speed"),
    "M12": (run, "16 * i == m*m * ref", "4 * i == m * ref", "scaling"),
    "M13": (run, "200 < a", "200 <= a", "energy_limits"),
    "M14": (run, "100 <= a", "100 < a", "energy_limits"),
    "M15": (run, "4 * mean <= signal", "2 * mean <= signal", "contrast"),
    "M16": (run, "range(36, 69)", "range(36, 68)", "spectrum"),
    "M17": (ff, "gradient = -volt(point)", "gradient = volt(point)", "controls"),
    "M18": (ff, "phi = u + 2 * u[:, None]", "phi = u + 0 * u[:, None]", "controls"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fault", choices=FAULTS)
    fault = parser.parse_args().fault
    target, old, new, case = FAULTS[fault]
    path = Path(target.__file__)
    source = path.read_text()
    if source.count(old) != 1:
        raise RuntimeError("not exactly one mutation site")
    changed = source.replace(old, new)
    test = f"tests/test_walk_radiate9f.py::test_{case}"
    print(fault, test)
    print("".join(difflib.unified_diff(source.splitlines(True), changed.splitlines(True), path.name, fault, n=1)))
    exec(compile(changed, f"<{fault}>", "exec"), vars(target))
    raise SystemExit(pytest.main(["-q", "--tb=short", test]))


if __name__ == "__main__":
    main()
