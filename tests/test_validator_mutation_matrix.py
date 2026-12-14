"""Every consensus rule in the mutation matrix is caught by the file of tampered chains.

experiments/validator_mutation_matrix.py breaks one rule at a time in a copy of the C verify tool and
runs the file against it. This test fails if a broken tool passes the whole file (a rule no case
covers), unless that rule is listed as a known survivor with its reason, and fails if the committed
table in runs/ no longer matches what the script measures.
"""

import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("mutation_matrix", ROOT / "experiments" / "validator_mutation_matrix.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


@pytest.fixture(scope="module")
def result():
    if not (shutil.which("cc") or shutil.which("gcc")):
        pytest.skip("no C compiler")
    return M.run()


def test_every_mutation_site_is_unique():
    src = M.SRC.read_text()
    for mid, _, _, _, old, new in M.MUTANTS:
        assert src.count(old) == 1 and old != new, mid
    assert len({m[0] for m in M.MUTANTS}) == len(M.MUTANTS) >= 81


def test_every_rule_is_caught_or_a_listed_survivor(result):
    survivors = {r["id"] for r in result["mutants"] if r["killed_by"] == 0 and r["killed_by_commands"] == 0}
    assert survivors == set(M.KNOWN_SURVIVORS)
    # P5 and P20 are unreachable by any input; F11 and F12 are equivalent programs. Reasons in KNOWN_SURVIVORS.
    assert survivors == {"P5", "P20", "F11", "F12"}
    # Since file version 0.2 the threshold-equality rule is caught by a chain made for it.
    rows = {r["id"]: r for r in result["mutants"]}
    assert rows["F2"]["killed_by"] >= 2 and len(rows["F3"]["chains"]) >= 2


def test_rules_about_refusal_are_caught_by_tampered_cases(result):
    rows = {r["id"]: r for r in result["mutants"]}
    for mid in ("H2", "H3", "H4", "H5", "H6", "X1", "X2", "X3", "X4", "U1"):
        assert rows[mid]["killed_by_tampered"] >= 1, mid


def test_committed_table_is_what_the_script_measures(result):
    assert json.loads(M.NOTE_JSON.read_text()) == result
    note = (ROOT / "runs" / "2026-12-14_validator_mutation_matrix.md").read_text()
    assert M.table(result) in note
