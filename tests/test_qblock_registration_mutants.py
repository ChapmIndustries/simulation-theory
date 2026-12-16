"""Mutation tests for qblock_registration.py.

Uses the same runner style as chain 5: control run on the unchanged module,
real pytest arguments, an unimportable mutant is a failure not a kill.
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
SRC = ROOT / "src" / "simtheory" / "quantum" / "qblock_registration.py"
ORIGINAL = SRC.read_text()

MUTANTS: list[tuple[str, str, str, str]] = [
    ("m01", 'if f[0] != b"QRG5":', 'if f[0] != b"XXXX":', "test_wrong_magic_rejected"),
    ("m02", "if f[1] != 1:", "if f[1] != 2:", "test_wrong_version_rejected"),
    ("m03", "if len(data) != _REG.size:", "if len(data) < _REG.size:", "test_trailing_bytes_rejected"),
    ("m04", "if reg.anchor_pulse_index > published_before_pulse:", "if False:", "test_anchor_index_newer_than_published"),
    ("m05", "if published_before_pulse >= first:", "if False:", "test_published_exactly_first_selecting_rejected"),
    ("m06", "if len(looked) != 64 or looked != reg.anchor_pulse_value:", "if False:", "test_anchor_value_mismatch"),
    ("m07", "if genesis.hash() != reg.genesis_hash:", "if False:", "test_open_wrong_genesis_hash"),
    ("m08", "if self.chain.quantum_height >= self.registration.horizon:  # fail", "if False:  # fail", "test_horizon_exactly_reached_blocks_next"),
    ("m09", "if existing.to_bytes() != reg.to_bytes():", "if False:", "test_book_conflict_raises"),
    ("m10", 'raise Reject(R_CONFLICT, "conflicting registration for experiment_id")', "return", "test_book_conflict_raises"),
    ("m11", "if not (0 <= published_before_pulse <= U64_MAX):", "if False:", "test_published_out_of_range"),
    ("m12", "if reg.horizon > (U64_MAX - reg.start_pulse) // reg.stride:", "if False:", "test_first_selecting_overflow"),
    ("m13", "return H(P_REG5, self.to_bytes())", "return H(b\"wrong\", self.to_bytes())", "test_hash_personalisation"),
    ("m14", "if reg.anchor_pulse_index > published_before_pulse:", "if reg.anchor_pulse_index >= published_before_pulse:", "test_anchor_equals_published_ok"),
    ("m15", "if published_before_pulse >= first:", "if published_before_pulse > first:", "test_published_exactly_first_selecting_rejected"),
    ("m16", "if self.chain.quantum_height >= self.registration.horizon:  # fail", "if self.chain.quantum_height > self.registration.horizon:  # fail", "test_horizon_exactly_reached_blocks_next"),
    ("m17", "if existing is None:", "if existing is not None:", "test_book_add_and_get"),
    ("m18", 'raise Reject(R_ANCHOR, "anchor pulse value does not match lookup")', "return", "test_anchor_value_mismatch"),
    ("m19", 'raise Reject(R_PUBLISHED, "published_before_pulse is not before first selecting pulse")', "return", "test_published_after_first_selecting_rejected"),
    ("m20", "if genesis.hash() != reg.genesis_hash:", "if genesis.hash() == reg.genesis_hash:", "test_open_ok"),
    ("m21", "if len(data) != _REG.size:", "if len(data) > _REG.size:", "test_truncated_rejected"),
    ("m22", "if reg.horizon > (U64_MAX - reg.start_pulse) // reg.stride:", "if reg.horizon > (U64_MAX - reg.start_pulse) // reg.stride + 9:", "test_horizon_must_fit_entirely"),
]


def _load_mutant(old: str, new: str) -> Any:
    mutated = ORIGINAL.replace(old, new, 1)
    name = f"regmut_{abs(hash(old)) & 0xFFFF:04x}"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_loader(name, loader=None)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    exec(compile(mutated, "<mutant>", "exec"), mod.__dict__)  # noqa: S102
    return mod


def _load_tests() -> Any:
    name = "regtests_loaded"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_file_location(name, ROOT / "tests" / "test_qblock_registration.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _param_sets(fn: Callable[..., None]) -> list[dict[str, Any]]:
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
    fn: Callable[..., None] = getattr(tmod, killer.split("[")[0])
    tmod.regmod = module
    try:
        for row in _param_sets(fn):
            kwargs = dict(row)
            inspect.signature(fn).bind(**kwargs)
            try:
                fn(**kwargs)
            except (Exception, pytest.fail.Exception):
                return False
        return True
    finally:
        tmod.regmod = _REAL


_REAL = importlib.import_module("simtheory.quantum.qblock_registration")


@pytest.mark.parametrize("mid,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutant_killed(mid: str, old: str, new: str, killer: str) -> None:
    count = ORIGINAL.count(old)
    assert count == 1, f"{mid} pattern occurs {count} times, not exactly once: {old!r}"
    tmod = _load_tests()
    assert _killer_passes(tmod, _REAL, killer), f"{mid}: {killer} does not pass on the unchanged module"
    mut = _load_mutant(old, new)
    assert not _killer_passes(tmod, mut, killer), f"{mid} survived {killer}"


def test_twenty_listed() -> None:
    assert len(MUTANTS) >= 20
    assert len({m[0] for m in MUTANTS}) == len(MUTANTS)
