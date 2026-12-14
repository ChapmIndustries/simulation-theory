"""Checkpoint validation: every check removed in turn must let a forged checkpoint through, or be listed
as redundant with its reason (experiments/checkpoint_mutation_matrix.py)."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("checkpoint_matrix", ROOT / "experiments" / "checkpoint_mutation_matrix.py")
assert spec and spec.loader
M = importlib.util.module_from_spec(spec)
sys.modules["checkpoint_matrix"] = M
spec.loader.exec_module(M)


def test_checkpoint_faults_are_caught_or_listed():
    result = M.run()  # asserts that the unbroken function passes the honest checkpoint and refuses all nine forgeries
    survivors = {r["id"] for r in result["rows"] if not r["accepts"]}
    assert survivors == set(M.KNOWN_SURVIVORS) == {"CP6", "CP7"}
    assert len(result["rows"]) == 9 and len(result["forgeries"]) == 9
    note = (ROOT / "runs" / "2026-12-14_quantum_block_and_checkpoints.md").read_text()
    assert M.table(result) in note
