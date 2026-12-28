"""One in-memory behavioural substitution with a targeted pytest invocation."""

import difflib
import sys
from pathlib import Path

import pytest

from experiments import walk_radiate9g as trial
from simtheory import far_receiver as receiver
from simtheory import far_spectrum as sp

FAULTS = {
    "M01": (sp, "HALF, END, 213, CUTS", "HALF, END, 212, CUTS", "guard"),
    "M02": (sp, "point[0, 4, 4]", "point[1, 4, 4]", "point_location"),
    "M03": (sp, "phase(lag)) / 2) ** 2", "phase(lag)) / 2) ** 3", "taper"),
    "M04": (sp, "max(axis, diagonal)", "min(axis, diagonal)", "retarded"),
    "M05": (sp, "tau + np.arange", "tau + 1 + np.arange", "retarded"),
    "M06": (sp, "lo[1]+hi[2]", "lo[1]+lo[2]", "sides_corners"),
    "M07": (sp, "m * b.conj()", "m * b", "signed_phasor_power"),
    "M08": (sp, "half_a + 1j * radical", "half_a - 1j * radical", "point_green"),
    "M09": (sp, "w * span / (4*PI)", "w * span / (2*PI)", "continuum"),
    "M10": (receiver, "lines[:, 0] + lines[:, 1]", "lines[:, 0] - lines[:, 1]", "linear_fields"),
    "M11": (receiver, "4*(previous[:, 0]", "2*(previous[:, 0]", "linear_fields"),
    "M12": (trial, "h[t-1::-1]", "h[:t]", "lock"),
    "M13": (trial, "limit=1e-3", "limit=1e-2", "gate"),
    "M14": (receiver, "4*b - curl(e)", "4*b + curl(e)", "direct"),
    "M15": (receiver, "(0, (lo, lo-1))", "(0, (lo-1, lo))", "direct"),
    "M16": (sp, "return math.sin(w) / (4*a)", "return w / (4*a)", "point_green"),
}


def main(key):
    module, before, after, test = FAULTS[key]
    path = Path(module.__file__)
    relative = path.relative_to(Path(__file__).resolve().parents[1])
    source = path.read_text()
    if source.count(before) != 1:
        raise RuntimeError("substitution must be unique")
    new = source.replace(before, after)
    print(key, "test_"+test)
    print("".join(difflib.unified_diff(source.splitlines(True), new.splitlines(True),
                                       "a/"+str(relative), "b/"+str(relative), n=1)), end="", flush=True)
    exec(compile(new, str(path), "exec"), module.__dict__)
    return pytest.main(["-q", "--tb=short", f"tests/test_far_spectrum.py::test_{test}"])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
