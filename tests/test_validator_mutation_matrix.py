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
    assert len({m[0] for m in M.MUTANTS}) == len(M.MUTANTS) >= 44


def test_every_rule_is_caught_or_a_listed_survivor(result):
    survivors = {r["id"] for r in result["mutants"] if r["killed_by"] == 0}
    assert survivors == set(M.KNOWN_SURVIVORS)
    assert len(survivors) <= 1


def test_rules_about_refusal_are_caught_by_tampered_cases(result):
    rows = {r["id"]: r for r in result["mutants"]}
    for mid in ("H2", "H3", "H4", "H5", "H6", "X1", "X2", "X3", "X4", "U1"):
        assert rows[mid]["killed_by_tampered"] >= 1, mid


def test_committed_table_is_what_the_script_measures(result):
    assert json.loads(M.NOTE_JSON.read_text()) == result
    note = (ROOT / "runs" / "2026-12-14_validator_mutation_matrix.md").read_text()
    assert M.table(result) in note
