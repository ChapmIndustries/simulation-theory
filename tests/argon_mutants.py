"""RM-20 case 5. Execute from repository root with PYTHONPATH=src:."""

import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import test_rm20 as t

from experiments import rm20
from simtheory.contracts.reactive_md import argon

Mutation = tuple[str, ModuleType, str, str, Callable[[], None]]
CASES: tuple[Mutation, ...] = (
    ("Ar uses O mass", argon, "40907", "16383", t.test_impulse),
    ("wrong repulsion height", argon, "16*u*u", "8*u*u", t.test_elastic_pair),
    ("lost halo", argon, "b.Q // 2 + 1", "b.Q // 2", t.test_elastic_pair),
    ("no recoil", argon, "kick[a][k] -= j", "kick[a][k] -= 0", t.test_impulse),
    ("neglect Ar-Ar", argon, "for i in range(a):", "for i in range(3):", t.test_impulse),
    ("no minimum image", argon, "(u-v+box//2) % box-box//2", "u-v", t.test_impulse),
    ("wrong drift", argon, "128*m", "64*m", t.test_impulse),
    ("include translation", argon, " - Fraction(b.dot(total, total)", " - Fraction(0*b.dot(total, total)", t.test_energy),
    ("allow unfinished", rm20, "complete and duration", "duration", t.test_decision),
    ("one phase early", rm20, ">= rm.WAIT", ">= rm.WAIT-1", t.test_decision),
    ("no collider", rm20, "collision >= 0", "True", t.test_decision),
    ("in contact", rm20, "and clear and", "and True and", t.test_decision),
    ("lose binding margin", rm20, "internal < THRESHOLD", "internal < -5.117", t.test_decision),
    ("include equality", rm20, "internal < THRESHOLD", "internal <= THRESHOLD", t.test_decision),
)


def main() -> None:
    for check in dict.fromkeys(row[-1] for row in CASES):
        check()
    killed = 0
    for label, original, before, after, test in CASES:
        text = Path(str(original.__file__)).read_text()
        if text.count(before) != 1:
            raise RuntimeError(label)
        mutant = ModuleType("argon_trial")
        with patch.dict(sys.modules, {mutant.__name__: mutant}):
            exec(compile(text.replace(before, after), label, "exec"), mutant.__dict__)
            with patch.object(t, "ar" if original is argon else "rm20", mutant):
                try:
                    test()
                except AssertionError:
                    print("KILL", label, test.__name__)
                    killed += 1
                else:
                    print("SURVIVE", label, test.__name__)
    print("argon", killed, "of", len(CASES), "killed")
    if killed != len(CASES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
