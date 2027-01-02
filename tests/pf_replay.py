"""Behavioral PF reconstructions. Run one name per interpreter, PYTHONPATH=src:.

Only descriptions survive. Each partial-switch variant keeps the endpoints
and differentiates the modified energy. Run both possible wrapper drops.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import pytest

from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import co_entry as ce

BLOCK = "blocked = _switch(sum((s[e] for e in outside), _ZERO))"
EDITS = {
    "C3": ("exposed = _ONE - _switch(other)", "exposed = _ONE - _switch(other) * _switch(other)"),
    "C3-rest": ("(_ONE - _switch(rest))", "(_ONE - _switch(rest) * _switch(rest))"),
    "C5": ("seed=seed, temperature=temperature).potential", "seed=seed).potential"),
    "C5-frame": ("seed=self.seed, temperature=self.temperature", "seed=self.seed"),
    "C10": (BLOCK, BLOCK + "\n        blocked = blocked * blocked"),
    "C10-oh": ("if blocked == _ONE:", "oh = oh * oh\n        if blocked == _ONE:"),
}


class Results:
    def __init__(self) -> None:
        self.passed: list[str] = []
        self.failed: list[str] = []

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if report.when == "call" and report.passed:
            self.passed.append(report.nodeid)
        if report.failed:
            self.failed.append(report.nodeid)


def run(name: str) -> None:
    before, after = EDITS[name]
    source = Path(ce.__file__).read_text(encoding="utf-8")
    if source.count(before) != 1:
        raise ValueError("ambiguous mutant")
    # A new module in this process only. Do not edit the law on disk.
    mutant = ModuleType(ce.__name__)
    result = Results()
    with patch.dict(sys.modules, {ce.__name__: mutant}):
        exec(compile(source.replace(before, after), f"<PF {name}>", "exec"), vars(mutant))
        with patch.object(md, "co_entry", mutant), patch.object(md, "CO_ENTRY", mutant.CO_ENTRY):
            rc = pytest.main(
                [
                    "-q",
                    "--tb=no",
                    "-p",
                    "no:cacheprovider",
                    "tests/test_co_entry.py",
                    "tests/test_co_entry_witnesses.py",
                ],
                plugins=[result],
            )
    target = "tests/test_co_entry_witnesses.py::test_" + name.split("-")[0].lower() + "_"
    old = sum(node.startswith("tests/test_co_entry.py::") for node in result.passed)
    print(name, "legacy passes", old, "failures", result.failed)
    if (
        rc != pytest.ExitCode.TESTS_FAILED
        or not old
        or not any(node.startswith(target) for node in result.failed)
        or any(not node.startswith("tests/test_co_entry_witnesses.py::") for node in result.failed)
    ):
        raise RuntimeError("expected the designated witness to fail and legacy tests to pass")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=EDITS)
    run(parser.parse_args().name)
