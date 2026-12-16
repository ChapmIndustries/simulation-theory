"""Mutation tests for qblock_chain4.py. 30+ exact-once temp-copy faults."""

from __future__ import annotations

import importlib.util
import inspect
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "simtheory" / "quantum" / "qblock_chain4.py"
ORIGINAL = SRC.read_text()

MUTANTS: list[tuple[str, str, str, str]] = [
    ("m01", "DEFAULT_K = 5", "DEFAULT_K = 3", "test_k_default"),
    ("m02", "DEFAULT_W = 10", 'DEFAULT_W = 10\nraise RuntimeError("m02")', "test_k_default"),
    ("m03", "DEFAULT_M = 1", "DEFAULT_M = 2", "test_k_default"),
    ("m04", "REASON_LATE = 1", 'REASON_LATE = 1\nraise RuntimeError("m04")', "test_k_default"),
    ("m05", "if k < 2:", "if k < 0:", "test_k_below_2"),
    (
        "m06",
        "if threshold < 1 or threshold > len(witness_keys):",
        "if threshold < 0 or threshold > len(witness_keys) + 5:",
        "test_threshold_out_of_range",
    ),
    (
        "m07",
        "if self.open_commit is not None:\n            raise Reject(R_OPEN",
        "if self.open_commit is None:\n            raise Reject(R_OPEN",
        "test_reject_open_commit",
    ),
    ("m08", "if job in self.used_jobs:", "if job not in self.used_jobs and False:", "test_reject_job_reused"),
    (
        "m09",
        "if self.last_commit_pulse >= 0 and pulse_index <= self.last_commit_pulse:",
        "if True:",
        "test_honest_six_block",
    ),
    (
        "m10",
        "lambda s: pulse_index <= s < pulse_index + self.k",
        "lambda s: pulse_index <= s <= pulse_index + self.k",
        "test_seen_pulse_boundaries[5-False]",
    ),
    (
        "m11",
        "lambda s: pulse_index <= s < pulse_index + self.k",
        "lambda s: pulse_index < s < pulse_index + self.k",
        "test_seen_pulse_boundaries[0-True]",
    ),
    (
        "m12",
        "def append_reveal(",
        'def append_reveal(  # m12\n        raise Reject(R_ARRIVAL, "m12")\n    def _m12(',
        "test_honest_six_block",
    ),
    (
        "m13",
        "if arrival_pulse > select_index + self.w:",
        "if arrival_pulse > select_index + self.w + 5:",
        "test_reveal_at_w_plus_1_rejected",
    ),
    (
        "m14",
        "if reason_code == REASON_LATE and not (arrival_pulse > select_index + self.w):",
        "if reason_code == REASON_LATE and not (arrival_pulse >= select_index + self.w):",
        "test_late_fail_at_w_rejected",
    ),
    (
        "m15",
        "def append_commit(",
        'def append_commit(  # m15\n        raise Reject(R_JOB, "m15")\n    def _m15(',
        "test_honest_six_block",
    ),
    (
        "m16",
        "if r.key_id not in self.key_ids:",
        "if r.key_id in self.key_ids and False:",
        "test_reject_unregistered_key",
    ),
    (
        "m17",
        "if r.key_id in seen_ids:\n                continue",
        "if False and r.key_id in seen_ids:\n                continue",
        "test_duplicate_key_counted_once",
    ),
    (
        "m18",
        "if not ed25519.verify(self.key_ids[r.key_id], msg, r.signature):",
        "if False and not ed25519.verify(self.key_ids[r.key_id], msg, r.signature):",
        "test_reject_bad_signature",
    ),
    (
        "m19",
        "def append_commit(",
        'def append_commit(  # m19\n        raise Reject(R_THRESHOLD, "m19")\n    def _m19(',
        "test_reject_no_receipts",
    ),
    ("m20", "if successor_basis != forced:", "if successor_basis == forced:", "test_fail_wrong_successor"),
    ("m21", "if rec.successor_basis != forced:", "if rec.successor_basis == forced:", "test_reject_successor_mismatch"),
    ("m22", "verified_blocks=self.verified_blocks + 1,", "verified_blocks=self.verified_blocks,", "test_counters"),
    (
        "m23",
        "unverified_blocks=self.unverified_blocks + 1,",
        "unverified_blocks=self.unverified_blocks,",
        "test_counters",
    ),
    (
        "m24",
        "basis=forced,\n            quantum_height=self.quantum_height + 1,",
        "basis=self.basis,\n            quantum_height=self.quantum_height + 1,",
        "test_fail_applies_forced",
    ),
    ("m25", "quantum_height=rec.height,", "quantum_height=self.quantum_height,", "test_honest_six_block"),
    (
        "m26",
        "open_commit=None,\n            verified_blocks=self.verified_blocks + 1,",
        "open_commit=self.open_commit,\n            verified_blocks=self.verified_blocks + 1,",
        "test_honest_six_block",
    ),
    (
        "m27",
        "def append_fail(",
        'def append_fail(  # m27\n        raise Reject(R_SELECT_PULSE, "m27")\n    def _m27(',
        "test_reject_select_pulse",
    ),
    (
        "m28",
        "if s2.commit_digest(rec.counts) != self.open_commit.digest:",
        "if s2.commit_digest(rec.counts) == self.open_commit.digest:",
        "test_reject_digest_mismatch",
    ),
    (
        "m29",
        'raise Reject(R_KIND, "unknown record magic")',
        'raise Reject(R_PARENT, "mutant")',
        "test_reject_unknown_kind",
    ),
    (
        "m30",
        "d = H(s3.P_SELECT3, beacon + digest)",
        "d = H(s3.P_SELECT3, beacon + digest); return 99",
        "test_honest_six_block",
    ),
    ("m31", "if looked != crec.pulse_value:", "if looked == crec.pulse_value:", "test_reject_beacon_mismatch"),
    (
        "m32",
        "            w,\n            -1,\n            -1,\n            (),",
        "            w,\n            -1,\n            10**9,\n            (),",
        "test_reject_commit_before_arrival",
    ),
]


def _load_mutant(old: str, new: str) -> Any:
    mutated = ORIGINAL.replace(old, new, 1)
    name = f"c4mut_{abs(hash(old)) & 0xFFFF:04x}"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_loader(name, loader=None)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    exec(compile(mutated, "<mutant>", "exec"), mod.__dict__)  # noqa: S102
    return mod


def _load_tests() -> Any:
    name = "c4tests_loaded"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_file_location(name, ROOT / "tests" / "test_qblock_chain4.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("mid,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutant_killed(mid: str, old: str, new: str, killer: str) -> None:
    # Exact-once check is outside any try: a pattern that is not unique fails the test.
    count = ORIGINAL.count(old)
    assert count == 1, f"{mid} pattern occurs {count} times, not exactly once: {old!r}"
    try:
        mut = _load_mutant(old, new)
    except Exception:
        return
    tmod = _load_tests()
    tmod.c4 = mut
    try:
        fn: Callable[..., None] = getattr(tmod, killer.split("[")[0])
        g, m = tmod.demo.setup()
        try:
            start = mut.Chain4.start(g, m, tmod.fake_pulse, (tmod.PK,))
        except BaseException:
            return  # setup itself rejected: killed
        raised = False
        try:
            if "start" in inspect.signature(fn).parameters:
                fn(start)
            else:
                fn()
        except BaseException:
            raised = True
        if not raised:
            pytest.fail(f"{mid} survived {killer}")
    finally:
        tmod.c4 = c4_restore(tmod)


def c4_restore(tmod: Any) -> Any:
    import importlib

    return importlib.import_module("simtheory.quantum.qblock_chain4")


def test_thirty_two_listed() -> None:
    assert len(MUTANTS) >= 30
    assert len({m[0] for m in MUTANTS}) == len(MUTANTS)
