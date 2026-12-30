"""RM-20. Run with PYTHONPATH=src:. python3 tests/ho2oh_mutants.py."""

from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import test_ho2oh as t

from simtheory.contracts.reactive_md import ho2oh

# Change one expression in the residual module, leaving TRANSFER and all
# test fixtures untouched. Only AssertionError counts as a behavioural kill.
CASES = (
    ("repulsive RC", "-146478677160299907", "146478677160299907", t.test_anchors),
    ("absolute TS instead of residual", "92401049373543087", "-36247852104839269", t.test_anchors),
    ("ablation leaks TS", "0 if well_only else", "0 if False else", t.test_anchors),
    ("collinear angle reversed", "U + nearest(b.dot(u, v1)", "U - nearest(b.dot(u, v1)", t.test_anchors),
    ("wrong HOO axis", "b.dot(u, z)", "b.dot(v1, z)", t.test_anchors),
    ("wrong spectator axis", "b.dot(v1, w)", "b.dot(u, w)", t.test_anchors),
    ("forget terminal impulse", "kick[j][axis] += diff", "kick[j][axis] += 0", t.test_derivative),
    ("drop spectator force", "enumerate(role):", "enumerate(role[:-1]):", t.test_derivative),
    ("two-unit forward step", "co._change(original, axis, 1)", "co._change(original, axis, 2)", t.test_derivative),
    ("double count", "total += _term(arms, well_only)", "total += 2 * _term(arms, well_only)", t.test_anchors),
    ("short search", "<= HALO[1]", "<= (200*Q + 100)**2", t.test_halo),
    ("no coordinate halo", "off * Q + 100", "off * Q", t.test_halo),
    ("ID-dependent ordering", "sp[o] == O and o != a", "sp[o] == O and o != a and d < o", t.test_symmetries),
)


def main() -> None:
    raw = Path(ho2oh.__file__).read_text()
    for check in dict.fromkeys(case[-1] for case in CASES):
        check()
    killed = 0
    for name, before, after, test in CASES:
        assert raw.count(before) == 1
        mod = ModuleType("mutant")
        exec(compile(raw.replace(before, after), "mutant", "exec"), mod.__dict__)
        with patch.object(t, "h", mod), patch.multiple(
            type(t.LAW), forces=staticmethod(mod.forces), graph=staticmethod(mod.graph), potential=staticmethod(mod.potential)
        ):
            try:
                test()
            except AssertionError:
                print("KILL", name, test.__name__)
                killed += 1
            else:
                print("SURVIVE", name, test.__name__)
    print("HO2OH", killed, "of", len(CASES), "killed")
    if killed != len(CASES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
