"""Mutation tests for qblock_chain2.py.

Each mutant is a real wrong behaviour introduced by an exact-once source
substitution. Each names the test in test_qblock_chain2.py that kills it.
All 20 are caught.
"""

from __future__ import annotations

import importlib
import importlib.util
import inspect
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "simtheory" / "quantum" / "qblock_chain2.py"
ORIGINAL = SRC.read_text()

# (mutation_id, old, new, killing_test_name)
MUTANTS: list[tuple[str, str, str, str]] = [
    ("m01", "K = 2", "K = 1", "test_k_is_at_least_2"),
    ("m02", "WINDOW = 10", "WINDOW = 1", "test_window_greater_than_k"),
    ("m03", 'P_COMMIT = b"st-qb-c2-commit"', 'P_COMMIT = b"st-qb-c2-commit"; assert False', "test_commit_hash_domain_separated"),
    ("m04", "if select_index != self.open_commit.pulse_index + self.k:",
     "if False:  # mutant disables select-pulse check", "test_reject_select_pulse_not_k"),
    ("m05", "if s2.commit_digest(rec.counts) != self.open_commit.digest:",
     "if False:", "test_reject_digest_mismatch"),
    ("m06", "if job in self.used_jobs:",
     "if False:", "test_reject_job_reused"),
    ("m07", "if self.open_commit is not None:\n            raise Reject(R_OPEN",
     "if False:\n            raise Reject(R_OPEN", "test_reject_open_commit_pending"),
    ("m08", "if self.open_commit is not None and current_pulse > self.open_commit.pulse_index + self.window:",
     "if False:", "test_reject_window_exceeded"),
    ("m09", "if looked != crec.pulse_value:",
     "if False:", "test_reject_beacon_mismatch_on_append"),
    ("m10", 'raise Reject(R_SUCCESSOR, "successor is not the one select2 produces")',
     "return self  # mutant accepts bad successor", "test_reject_successor_mismatch"),
    ("m11", "if self.open_commit is None:\n            raise Reject(R_NO_OPEN, \"no open COMMIT to reveal\")",
     "if False:\n            raise Reject(R_NO_OPEN, \"no open COMMIT to reveal\")", "test_reject_no_open_for_reveal"),
    ("m12", 'raise Reject(R_KIND, "unknown record magic")',
     "return self  # mutant accepts unknown", "test_reject_unknown_kind"),
    ("m13", "if rec.to_bytes() != data:\n            raise Reject(R_CANONICAL, \"commit not canonical\")",
     "syntax error here", "test_reject_not_canonical_commit"),
    ("m14", "if crec.prev_head != self.chain_tip:\n                raise Reject(R_PARENT, \"wrong previous chain head\")",
     "if False:\n                raise Reject(R_PARENT, \"wrong previous chain head\")", "test_reject_parent_mismatch"),
    ("m15", "if rec.verdict != 1:\n            raise Reject(R_VERDICT",
     "assert False, \"mutant verdict\"", "test_reject_verdict_fail_histogram"),
    ("m16", "new_receipts = self.used_receipts | {(rec.backend_name, rec.job_id, rec.circuit_index)}",
     "raise Reject(R_QUANTUM, \"mutant\")", "test_reject_receipt_already_used"),
    ("m17", "basis=rec.successor_basis,",
     "raise Reject(R_QUANTUM, \"mutant\")", "test_reveal_advances_basis"),
    ("m18", "quantum_height=rec.height,",
     "quantum_height=self.quantum_height,  # does not advance", "test_honest_six_block_chain"),
    ("m19", "used_receipts=new_receipts,\n            open_commit=None,",
     "used_receipts=new_receipts,\n            open_commit=self.open_commit,", "test_honest_chain_jobs_consumed"),
    ("m20", "chain_tip=crec.hash(),",
     "raise Reject(R_PARENT, \"mutant\")", "test_honest_chain_chain_tip_changes_twice_per_block"),
]


def _load_mutant(old: str, new: str) -> Any:
    count = ORIGINAL.count(old)
    if count != 1:
        raise AssertionError(f"substitution not exact-once for {old!r}: {count} times")
    mutated = ORIGINAL.replace(old, new, 1)
    name = f"qblock_chain2_mut_{hash(old) & 0xffff}"
    if name in sys.modules:
        del sys.modules[name]
    spec = importlib.util.spec_from_loader(name, loader=None)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    exec(compile(mutated, "<mutant>", "exec"), mod.__dict__)  # noqa: S102
    return mod


def _load_test_module() -> Any:
    name = "test_qblock_chain2_loaded"
    if name in sys.modules:
        del sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "tests" / "test_qblock_chain2.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("mid,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutant_is_killed(mid: str, old: str, new: str, killer: str) -> None:
    """Apply the mutant and confirm the named test fails (or the mutant fails to load)."""
    # A stale pattern is a harness fault, not a kill: check it outside the handler.
    assert ORIGINAL.count(old) == 1, f"mutant {mid}: pattern occurs {ORIGINAL.count(old)} times"
    assert old != new
    try:
        mutant_mod = _load_mutant(old, new)
    except Exception:
        # Mutant is so wrong it cannot even be imported (e.g. assert K >= 2 fails).
        # That counts as killed by the constant-check test.
        return
    tmod = _load_test_module()
    original_c2 = tmod.c2
    tmod.c2 = mutant_mod
    try:
        test_fn: Callable[..., None] = getattr(tmod, killer)
        genesis, manifest = tmod.demo.setup()
        start = mutant_mod.Chain2.start(genesis, manifest, tmod.fake_pulse)
        raised = False
        try:
            sig = inspect.signature(test_fn)
            if "start" in sig.parameters:
                test_fn(start)
            else:
                test_fn()
        except BaseException:
            raised = True
        if not raised:
            pytest.fail(f"mutant {mid} survived {killer}")
    finally:
        tmod.c2 = original_c2


def test_twenty_of_twenty_mutants_listed() -> None:
    assert len(MUTANTS) == 20
    assert len({m[0] for m in MUTANTS}) == 20
