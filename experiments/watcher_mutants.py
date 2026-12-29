"""One NC semantic change per Python process. Expected result is a failed assertion."""

from __future__ import annotations

import argparse
import difflib
import importlib
from hashlib import sha256
from pathlib import Path

import pytest

from simtheory.replica_core import require

W = "simtheory.contracts.watcher_incentives"
C = "simtheory.watcher_court"
D = "simtheory.data_availability"

# Replace exactly once in memory. Keep the original source on disk.
EDITS = [
    (W, "comb(n-m, K)", "comb(n-min(m, 1), K)", "sample_law"),
    (W, "return prior*u / admitted", "return prior", "prior_selection"),
    (W, " / (others+1)", " / 1", "prior_selection"),
    (W, "gross(others) - COST", "gross(others) - 0", "prior_selection"),
    (W, "value(prior, u, 0) <= 0", "value(prior, u, 0) < 0", "entry_boundary"),
    (W, "2**(ATTEMPTS*h)", "2**(WINDOW*h)", "window"),
    (W, "range(ATTEMPTS)", "range(ATTEMPTS-1)", "race"),
    (W, "(order, 1-order)", "(0, 1)", "race"),
    (W, "return seat", "return 1-seat", "race"),
    (C, "self._slot <= PREP", "self._slot < PREP", "no_early_proof"),
    (C, "da.Window(checkpoint, WINDOW,", "da.Window(checkpoint, WINDOW-1,", "last_slot"),
    (C, "da.Window(checkpoint, WINDOW,", "da.Window(checkpoint, WINDOW+1,", "after_window"),
    (C, "if not self._window.post(proof):", "if False:", "clean_under_attack"),
    (C, "self._funds = book.false(seat)", "self._funds = book", "false_then_valid"),
    (C, "book.proved(seat)", "book.proved(1-seat)", "no_double_pay"),
    (C, "or book.seats[seat] == 0", "or 0 in book.seats", "false_then_valid"),
    (W, "if result == \"finalized\":", "if True:", "after_window"),
    (W, "if result == \"finalized\":", "if False:", "clean_under_attack"),
    (D, "_packed_rows(child, world) * 2", "_packed_rows(child, world)[::-1] * 2", "direct"),
    (D, "f\"<{s}q\"", "f\">{s}q\"", "direct"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edit", type=int, choices=range(1, len(EDITS)+1))
    number = parser.parse_args().edit
    name, original, change, test = EDITS[number-1]
    mod = importlib.import_module(name)
    path = Path(mod.__file__)
    source = path.read_text(encoding="utf-8")
    require(source.count(original) == 1, "ambiguous or missing edit")
    changed = source.replace(original, change)
    code = compile(changed, f"<mutant-{number}>", "exec", dont_inherit=True)
    print(number, name, test, sha256(changed.encode()).hexdigest())
    print("".join(difflib.unified_diff(source.splitlines(True), changed.splitlines(True),
                                       fromfile=name, tofile=f"edit-{number}", n=1)), end="", flush=True)
    exec(code, vars(mod))
    node = "tests/test_watcher_incentives.py::test_" + test
    raise SystemExit(pytest.main(["-q", "--tb=short", "--color=no", "-p", "no:cacheprovider", node]))


if __name__ == "__main__":
    main()
