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
    ("m01", "if start_pulse < 0:", "if start_pulse < -5:", "test_start_pulse_negative_rejected"),
    ("m02", "if stride < 1:", "if stride < 0:", "test_stride_zero_rejected"),
    ("m03", "if rrec.height != height:", "if rrec.height == height:", "test_reveal_height_byte_rejected"),
    (
        "m04",
        "if rrec.select_index != self.sel(height):",
        "if rrec.select_index == self.sel(height):",
        "test_reveal_select_index_byte_rejected",
    ),
    (
        "m05",
        "if looked != rrec.select_value:",
        "if looked == rrec.select_value:",
        "test_reveal_select_value_byte_rejected",
    ),
    (
        "m06",
        "if rrec.prev_head != self.chain_tip:",
        "if rrec.prev_head == self.chain_tip:",
        "test_reveal_prev_head_byte_rejected",
    ),
    ("m07", "if frec.height != height:", "if frec.height == height:", "test_fail_height_byte_rejected"),
    (
        "m08",
        "if frec.select_index != self.sel(height):",
        "if frec.select_index == self.sel(height):",
        "test_fail_select_index_byte_rejected",
    ),
    (
        "m09",
        "if looked != frec.select_value:",
        "if looked == frec.select_value:",
        "test_fail_select_value_byte_rejected",
    ),
    (
        "m10",
        "if frec.prev_head != self.chain_tip:",
        "if frec.prev_head == self.chain_tip:",
        "test_fail_prev_head_byte_rejected",
    ),
    (
        "m11",
        "if reason_code != REASON_ORDINARY:",
        "if False:",
        "test_reject_reason_nonzero",
    ),
    (
        "m12",
        "if frec.successor_basis != forced:",
        "if frec.successor_basis == forced:",
        "test_fail_successor_byte_rejected",
    ),
    (
        "m13",
        "if rec.successor_basis != forced:",
        "if rec.successor_basis == forced:",
        "test_reveal_and_fail_same_basis",
    ),
    (
        "m14",
        "if rec.verdict != 1:",
        'raise RuntimeError("m14")\n        if rec.verdict != 1:',
        "test_honest_six_block",
    ),
    (
        "m15",
        "if not qb.statistics(rec.counts, weights).passed:",
        'raise RuntimeError("m15")\n        if not qb.statistics(rec.counts, weights).passed:',
        "test_honest_six_block",
    ),
    (
        "m16",
        "if (rec.backend_name, rec.job_id, rec.circuit_index) in self.used:",
        'raise RuntimeError("m16")\n        if (rec.backend_name, rec.job_id, rec.circuit_index) in self.used:',
        "test_honest_six_block",
    ),
    ("m17", "verified_blocks=self.verified_blocks + 1,", "verified_blocks=self.verified_blocks,", "test_counters"),
    (
        "m18",
        "unverified_blocks=self.unverified_blocks + 1,",
        "unverified_blocks=self.unverified_blocks,",
        "test_counters",
    ),
    (
        "m19",
        "basis=forced,\n            quantum_height=height,\n            quantum_tip=rec.hash(),",
        "basis=self.basis,\n            quantum_height=height,\n            quantum_tip=rec.hash(),",
        "test_reveal_and_fail_same_basis",
    ),
    (
        "m20",
        "basis=forced,\n            quantum_height=height,\n            quantum_tip=frec.hash(),",
        "basis=self.basis,\n            quantum_height=height,\n            quantum_tip=frec.hash(),",
        "test_fail_advances_height",
    ),
    ("m21", "history=self.history + ((height, forced, True),),", "history=self.history,", "test_trajectory"),
    ("m22", "history=self.history + ((height, forced, False),),", "history=self.history,", "test_trajectory"),
    (
        "m23",
        'd = H(P_SELECT5, pulse_value + height.to_bytes(8, "little") + basis.to_bytes(4, "little"))',
        'd = H(P_SELECT5, pulse_value + height.to_bytes(8, "little") + basis.to_bytes(4, "little")); return 99',
        "test_honest_six_block",
    ),
    ("m24", "return start_pulse + height * stride", "return start_pulse", "test_sel_formula"),
    (
        "m25",
        'genesis.hash() + start_pulse.to_bytes(8, "little") + stride.to_bytes(8, "little")',
        'genesis.hash() + start_pulse.to_bytes(8, "little")',
        "test_stride_bound_into_tip",
    ),
    ("m26", "if len(value) != PULSE_LEN:", "if len(value) != 32:", "test_reject_short_pulse"),
    ("m27", "if reason_code != REASON_ORDINARY:", "if reason_code != 1:", "test_reject_reason_nonzero"),
    (
        "m28",
        "if manifest.digest() != genesis.manifest_digest:",
        "if manifest.digest() == genesis.manifest_digest:",
        "test_reject_manifest_mismatch",
    ),
    (
        "m29",
        "if genesis.model_digest != qb.model_digest():",
        "if genesis.model_digest == qb.model_digest():",
        "test_reject_model_mismatch",
    ),
    (
        "m30",
        'raise Reject(R_KIND, "unknown record magic")',
        'raise Reject(R_PARENT, "mutant")',
        "test_reject_unknown_kind",
    ),
    ("m31", "if side is None:", "if side is not None:", "test_reject_no_sidecars"),
    ("m32", "quantum_tip=rec.hash(),", "quantum_tip=self.quantum_tip,", "test_quantum_tip_advances"),
    (
        "m33",
        "if rec.successor_state_root != qb.state_root(self.genesis.region_id, forced):",
        "if rec.successor_state_root == b\"\":",
        "test_reject_wrong_successor_state_root",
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


def _load_tests() -> Any:
    name = "c5tests_loaded"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_file_location(name, ROOT / "tests" / "test_qblock_chain5.py")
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
    fn: Callable[..., None] = getattr(tmod, killer.split("[")[0])
    params = inspect.signature(fn).parameters
    tmod.c5 = module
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


_REAL = importlib.import_module("simtheory.quantum.qblock_chain5")


@pytest.mark.parametrize("mid,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutant_killed(mid: str, old: str, new: str, killer: str) -> None:
    # Exact-once check is outside any try: a pattern that is not unique fails the test.
    count = ORIGINAL.count(old)
    assert count == 1, f"{mid} pattern occurs {count} times, not exactly once: {old!r}"
    tmod = _load_tests()
    # Control: the named test must pass on the unchanged module, or its failure proves nothing.
    assert _killer_passes(tmod, _REAL, killer), f"{mid}: {killer} does not pass on the unchanged module"
    # A mutant that cannot even be imported is not a tested fault.
    mut = _load_mutant(old, new)
    assert not _killer_passes(tmod, mut, killer), f"{mid} survived {killer}"


def test_thirty_listed() -> None:
    assert len(MUTANTS) >= 30
    assert len({m[0] for m in MUTANTS}) == len(MUTANTS)
