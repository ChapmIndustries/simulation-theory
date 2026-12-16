"""Mutation tests for qblock_chain5.py: exact-once faults applied to a temp copy.

The mutant list is Grok's; the runner is the one written for chain 4 after the
review of pull request 71 (control run on the unchanged module, real pytest
arguments, an unimportable mutant is a failure and not a kill).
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
SRC = ROOT / "src" / "simtheory" / "quantum" / "qblock_chain5.py"
ORIGINAL = SRC.read_text()

MUTANTS: list[tuple[str, str, str, str]] = [
    (
        "m01",
        "if not _is_uint(start_pulse, U64_MAX):",
        "if False:",
        "test_start_pulse_negative_rejected",
    ),
    (
        "m02",
        "if not _is_uint(stride, U64_MAX) or stride < 1:",
        "if not _is_uint(stride, U64_MAX):",
        "test_stride_zero_rejected",
    ),
    (
        "m03",
        "return type(value) is int and 0 <= value <= top",
        "return isinstance(value, int) and 0 <= value <= top",
        "review::test_schedule_fields_are_real_unsigned_integers",
    ),
    (
        "m04",
        "if outer.height != height:",
        "if outer.height not in (height, height + 1):",
        "review::test_skipped_height_is_height_even_with_a_self_consistent_record",
    ),
    (
        "m05",
        "if outer.prev_head != self.chain_tip:",
        "if False:",
        "test_reveal_prev_head_byte_rejected",
    ),
    (
        "m06",
        "if outer.select_index != select_index:",
        "if False:",
        "test_reveal_select_index_byte_rejected",
    ),
    (
        "m07",
        "if outer.select_value != pulse:",
        "if False:",
        "test_fail_select_value_byte_rejected",
    ),
    (
        "m08",
        "pulse = self._resolve(select_index) if resolved is None else resolved",
        "pulse = self._resolve(select_index)",
        "review::test_typed_builders_look_up_once",
    ),
    (
        "m09",
        "if type(side) is not qb.Sidecars:",
        "if False:",
        "test_reject_no_sidecars",
    ),
    (
        "m10",
        "if side is not None:",
        "if False:",
        "review::test_fail_with_sidecars_is_rejected",
    ),
    (
        "m11",
        "if rec.height != height:",
        "if False:",
        "review::test_wrong_embedded_height_is_height",
    ),
    (
        "m12",
        "if rec.parent_hash != self.quantum_tip:",
        "if False:",
        "test_reject_wrong_parent_record",
    ),
    (
        "m13",
        "if receipt in self.used:",
        "if False:",
        "review::test_reused_receipt_is_job_reused_even_after_a_fail",
    ),
    (
        "m14",
        "if not st.passed:",
        "if False:",
        "review::test_failing_histogram_is_acceptance_before_verdict",
    ),
    (
        "m15",
        "if rec.verdict != 1:",
        "if False:",
        "review::test_passing_histogram_with_stored_verdict_zero_is_verdict",
    ),
    (
        "m16",
        "if rec.successor_basis != forced:",
        "if False:",
        "review::test_wrong_successor_is_successor_before_root",
    ),
    (
        "m17",
        "if rec.successor_state_root != qb.state_root(self.genesis.region_id, forced):",
        "if False:",
        "test_reject_wrong_successor_state_root",
    ),
    (
        "m18",
        "if outer.successor_basis != forced:",
        "if False:",
        "test_fail_successor_byte_rejected",
    ),
    (
        "m19",
        "history=self.history + ((height, forced, True),),",
        "history=self.history,",
        "test_trajectory",
    ),
    (
        "m20",
        "history=self.history + ((height, forced, False),),",
        "history=self.history,",
        "test_trajectory",
    ),
    (
        "m21",
        "verified_blocks=self.verified_blocks + 1,",
        "verified_blocks=self.verified_blocks,",
        "test_counters",
    ),
    (
        "m22",
        "unverified_blocks=self.unverified_blocks + 1,",
        "unverified_blocks=self.unverified_blocks,",
        "test_counters",
    ),
    (
        "m23",
        "return start_pulse + height * stride",
        "return start_pulse",
        "test_sel_formula",
    ),
    (
        "m24",
        "if type(value) is not bytes or len(value) != PULSE_LEN:",
        "if len(value) != PULSE_LEN:",
        "review::test_beacon_value_must_be_64_immutable_bytes",
    ),
    (
        "m25",
        "except (PulseMissing, KeyError) as e:",
        "except Exception as e:",
        "review::test_beacon_outcomes_are_not_collapsed_into_missing",
    ),
    (
        "m26",
        "if height > (U64_MAX - self.start_pulse) // self.stride:",
        "if False:",
        "review::test_schedule_that_runs_out_is_overflow_without_a_lookup",
    ),
    (
        "m27",
        "quantum_tip=rec.hash(),",
        "quantum_tip=self.quantum_tip,",
        "test_quantum_tip_advances",
    ),
    (
        "m28",
        "used=self.used | {receipt},",
        "used=self.used,",
        "review::test_reused_receipt_is_job_reused_even_after_a_fail",
    ),
    (
        "m29",
        "if not _is_uint(reason_code, U32_MAX):",
        "if False:",
        "test_reject_reason_nonzero",
    ),
    (
        "m30",
        "if not _is_uint(self.reason_code, U32_MAX) or not _is_uint(self.successor_basis, U32_MAX):",
        "if False:",
        "review::test_typed_fail_refuses_booleans_and_out_of_range",
    ),
    (
        "m31",
        "if not _is_uint(height, U64_MAX) or height < 1:",
        "if height < 1:",
        "review::test_forced_successor_refuses_bad_inputs",
    ),
    (
        "m32",
        "if type(pulse_value) is not bytes or len(pulse_value) != PULSE_LEN:",
        "if len(pulse_value) < 8:",
        "review::test_forced_successor_refuses_bad_inputs",
    ),
    (
        "m33",
        "if manifest.digest() != genesis.manifest_digest:",
        "if False:",
        "test_reject_manifest_mismatch",
    ),
    (
        "m34",
        "if genesis.model_digest != qb.model_digest():",
        "if False:",
        "test_reject_model_mismatch",
    ),
    (
        "m35",
        "chain_tip=H(P_REVEAL5, data),",
        "chain_tip=self.chain_tip,",
        "review::test_reveal_bytes_one_lookup_and_original_bytes_committed",
    ),
    (
        "m36",
        "tip = H(P_FAIL5, data)",
        "tip = H(P_REVEAL5, data)",
        "review::test_fail_bytes_one_lookup_and_original_bytes_committed",
    ),
]


def _load_mutant(old: str, new: str) -> Any:
    mutated = ORIGINAL.replace(old, new, 1)
    name = f"c5mut_{abs(hash(old)) & 0xFFFF:04x}"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_loader(name, loader=None)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    exec(compile(mutated, "<mutant>", "exec"), mod.__dict__)  # noqa: S102
    return mod


def _load_tests(killer: str) -> Any:
    """The test module a killer lives in: test_qblock_chain5.py, or the review file for "review::name"."""
    review = killer.startswith("review::")
    name = "c5tests_review_loaded" if review else "c5tests_loaded"
    path = ROOT / "tests" / ("test_qblock_chain5_review.py" if review else "test_qblock_chain5.py")
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _param_sets(fn: Callable[..., None]) -> list[dict[str, Any]]:
    """The argument sets pytest would pass to a killer test (one empty set if not parametrized)."""
    sets: list[dict[str, Any]] = [{}]
    for mark in getattr(fn, "pytestmark", []):
        if mark.name != "parametrize":
            continue
        names = [n.strip() for n in mark.args[0].split(",")] if isinstance(mark.args[0], str) else list(mark.args[0])
        new_sets = []
        for values in mark.args[1]:
            row = dict(zip(names, values if len(names) > 1 else (values,), strict=True))
            new_sets.extend({**s, **row} for s in sets)
        sets = new_sets
    return sets


def _killer_passes(tmod: Any, module: Any, killer: str) -> bool:
    """Run the named test against `module` with the arguments pytest would give it.

    Returns True if every case passes. A call that does not fit the test's
    signature is a harness bug, not a kill, so it is checked outside the try.
    """
    fn: Callable[..., None] = getattr(tmod, killer.removeprefix("review::").split("[")[0])
    params = inspect.signature(fn).parameters
    # The review file borrows helpers from test_qblock_chain5: they must build records with the same module.
    helpers = sys.modules.get(getattr(tmod.fail_bytes, "__module__", "")) if hasattr(tmod, "fail_bytes") else None
    tmod.c5 = module
    if helpers is not None:
        helpers.c5 = module  # type: ignore[attr-defined]
    try:
        for row in _param_sets(fn):
            kwargs = dict(row)
            if "start" in params:
                g, m = tmod.demo.setup()
                try:
                    kwargs["start"] = module.Chain5.start(g, m, tmod.fake_pulse, tmod.START, tmod.STRIDE)
                except Exception:
                    return False
            inspect.signature(fn).bind(**kwargs)  # raises TypeError here if the harness is wrong
            try:
                fn(**kwargs)
            except (Exception, pytest.fail.Exception):
                return False
        return True
    finally:
        tmod.c5 = _REAL
        if helpers is not None:
            helpers.c5 = _REAL  # type: ignore[attr-defined]


_REAL = importlib.import_module("simtheory.quantum.qblock_chain5")


@pytest.mark.parametrize("mid,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutant_killed(mid: str, old: str, new: str, killer: str) -> None:
    # Exact-once check is outside any try: a pattern that is not unique fails the test.
    count = ORIGINAL.count(old)
    assert count == 1, f"{mid} pattern occurs {count} times, not exactly once: {old!r}"
    tmod = _load_tests(killer)
    # Control: the named test must pass on the unchanged module, or its failure proves nothing.
    assert _killer_passes(tmod, _REAL, killer), f"{mid}: {killer} does not pass on the unchanged module"
    # A mutant that cannot even be imported is not a tested fault.
    mut = _load_mutant(old, new)
    assert not _killer_passes(tmod, mut, killer), f"{mid} survived {killer}"


@pytest.mark.parametrize("mid,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_unchanged_copy_is_not_killed(mid: str, old: str, new: str, killer: str) -> None:
    """Harness check: a copy of the module with NO fault must pass the killer, or the kill above is an artifact
    (found 2026-12-16: a test that built exception objects from the real module "killed" every copy)."""
    tmod = _load_tests(killer)
    assert _killer_passes(tmod, _load_mutant(old, old), killer), f"{mid}: {killer} fails on an unchanged copy"


def test_thirty_listed() -> None:
    assert len(MUTANTS) >= 30
    assert len({m[0] for m in MUTANTS}) == len(MUTANTS)
