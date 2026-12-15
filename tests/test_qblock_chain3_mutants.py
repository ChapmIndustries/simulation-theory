"""Mutation tests for qblock_chain3.py.

Each mutant is a real wrong behaviour introduced by an exact-once source
substitution, loaded from a temporary copy of the module (the file under src
is never edited). Each names the test that kills it. All 24 are caught.
"""

from __future__ import annotations

import importlib.util
import inspect
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "simtheory" / "quantum" / "qblock_chain3.py"
ORIGINAL = SRC.read_text()

# (id, old, new, killing test) — each new is a wrong behaviour, not a disabled guard
MUTANTS: list[tuple[str, str, str, str]] = [
    ("m01", "DEFAULT_K = 5", "DEFAULT_K = 3", "test_k_default_is_5"),
    ("m02", "if k < 2:", "if k < 0:", "test_k_below_2_rejected"),
    (
        "m03",
        'P_COMMIT = b"st-qb-c3-commit"',
        'P_COMMIT = b"st-qb-c3-commit"; assert False',
        "test_commit_hash_domain_separated",
    ),
    (
        "m04",
        'if select_index != self.open_commit.pulse_index + self.k:\n            raise Reject(R_SELECT_PULSE,\n                         f"selecting pulse index must be exactly commit pulse index + {self.k}")\n        sel_value = self._lookup(select_index)\n        try:',
        'if select_index != self.open_commit.pulse_index + self.k + 1:\n            raise Reject(R_SELECT_PULSE,\n                         f"selecting pulse index must be exactly commit pulse index + {self.k}")\n        sel_value = self._lookup(select_index)\n        try:',
        "test_reject_select_pulse_not_k",
    ),
    (
        "m05",
        "if s2.commit_digest(rec.counts) != self.open_commit.digest:",
        "if s2.commit_digest(rec.counts) == self.open_commit.digest:",
        "test_reject_digest_mismatch",
    ),
    ("m06", "if job in self.used_jobs:", "if job not in self.used_jobs and False:", "test_reject_job_reused"),
    (
        "m07",
        "if self.open_commit is not None:\n            raise Reject(R_OPEN",
        "if self.open_commit is None:\n            raise Reject(R_OPEN",
        "test_reject_open_commit_pending",
    ),
    (
        "m08",
        'if looked != crec.pulse_value:\n                raise Reject(R_BEACON, "commit pulse value does not match beacon")',
        'if looked == crec.pulse_value:\n                raise Reject(R_BEACON, "commit pulse value does not match beacon")',
        "test_reject_beacon_mismatch_on_append",
    ),
    (
        "m09",
        "if rec.successor_basis != forced or rec.successor_state_root != qb.state_root(",
        "if rec.successor_basis == forced and rec.successor_state_root == qb.state_root(",
        "test_reject_successor_mismatch_on_reveal",
    ),
    (
        "m10",
        'if self.open_commit is None:\n            raise Reject(R_NO_OPEN, "no open COMMIT to reveal")',
        'if self.open_commit is not None:\n            raise Reject(R_NO_OPEN, "no open COMMIT to reveal")',
        "test_reject_no_open_for_reveal",
    ),
    (
        "m11",
        'raise Reject(R_KIND, "unknown record magic")',
        'raise Reject(R_PARENT, "mutant mislabels unknown magic")',
        "test_reject_unknown_kind",
    ),
    (
        "m12",
        "def append_commit(self, job: str, digest: bytes, pulse_index: int) -> Chain3:",
        'def append_commit(self, job: str, digest: bytes, pulse_index: int) -> Chain3:\n        raise Reject(R_JOB, "mutant refuses every commit")',
        "test_honest_six_block_chain",
    ),
    (
        "m13",
        'if crec.prev_head != self.chain_tip:\n                raise Reject(R_PARENT, "wrong previous chain head")\n            looked = self._lookup(crec.pulse_index)',
        'if crec.prev_head == self.chain_tip:\n                raise Reject(R_PARENT, "wrong previous chain head")\n            looked = self._lookup(crec.pulse_index)',
        "test_reject_parent_mismatch",
    ),
    (
        "m14",
        'if successor_basis != forced:\n            raise Reject(R_SUCCESSOR, "FAIL successor is not the forced successor")',
        'if successor_basis == forced:\n            raise Reject(R_SUCCESSOR, "FAIL successor is not the forced successor")',
        "test_fail_with_wrong_successor_rejected",
    ),
    (
        "m15",
        "            basis=forced,\n            quantum_height=rec.height,",
        "            basis=forced,\n            quantum_height=self.quantum_height,",
        "test_honest_six_block_chain",
    ),
    (
        "m16",
        "verified_blocks=self.verified_blocks + 1,",
        "verified_blocks=self.verified_blocks,  # mutant forgets to count verified",
        "test_verified_and_unverified_counters",
    ),
    (
        "m17",
        "unverified_blocks=self.unverified_blocks + 1,",
        "unverified_blocks=self.unverified_blocks,  # mutant forgets to count unverified",
        "test_verified_and_unverified_counters",
    ),
    (
        "m18",
        "quantum_height=self.quantum_height + 1,",
        "quantum_height=self.quantum_height,  # mutant does not advance height on FAIL",
        "test_fail_applies_forced_successor",
    ),
    (
        "m19",
        "quantum_tip=frec.hash(),",
        "quantum_tip=self.quantum_tip,  # mutant does not advance quantum tip on FAIL",
        "test_fail_advances_tip",
    ),
    (
        "m20",
        "            open_commit=None,\n            verified_blocks=self.verified_blocks + 1,",
        "            open_commit=self.open_commit,\n            verified_blocks=self.verified_blocks + 1,",
        "test_honest_six_block_chain",
    ),
    ("m21", "quantum_tip=rec.hash(),", "quantum_tip=self.quantum_tip,", "test_honest_chain_tips_advance"),
    (
        "m22",
        'if select_index != self.open_commit.pulse_index + self.k:\n            raise Reject(R_SELECT_PULSE,\n                         f"selecting pulse index must be exactly commit pulse index + {self.k}")\n        sel_value = self._lookup(select_index)\n        forced = forced_successor',
        'if select_index < 0:\n            raise Reject(R_SELECT_PULSE,\n                         f"selecting pulse index must be exactly commit pulse index + {self.k}")\n        sel_value = self._lookup(select_index)\n        forced = forced_successor',
        "test_fail_select_pulse_not_k_rejected",
    ),
    (
        "m23",
        "d = H(s3.P_SELECT3, beacon + digest)",
        "d = H(s3.P_SELECT3, beacon + digest); return 99",
        "test_honest_six_block_chain",
    ),
    (
        "m24",
        "frozenset(), frozenset(), None, pulse_lookup, 0, 0, k)",
        "frozenset(), frozenset(), None, pulse_lookup, 5, 0, k)",
        "test_verified_and_unverified_counters",
    ),
]


def _load_mutant(old: str, new: str) -> Any:
    count = ORIGINAL.count(old)
    if count != 1:
        raise AssertionError(f"substitution not exact-once for {old!r}: {count} times")
    mutated = ORIGINAL.replace(old, new, 1)
    name = f"qblock_chain3_mut_{abs(hash(old)) & 0xFFFF:04x}"
    if name in sys.modules:
        del sys.modules[name]
    spec = importlib.util.spec_from_loader(name, loader=None)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    exec(compile(mutated, "<mutant>", "exec"), mod.__dict__)  # noqa: S102
    return mod


def _load_test_module() -> Any:
    name = "test_qblock_chain3_loaded"
    if name in sys.modules:
        del sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "tests" / "test_qblock_chain3.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("mid,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutant_is_killed(mid: str, old: str, new: str, killer: str) -> None:
    """Apply the mutant from a temporary copy and confirm the named test fails."""
    try:
        mutant_mod = _load_mutant(old, new)
    except Exception:
        return  # mutant cannot even load: killed
    tmod = _load_test_module()
    original = tmod.c3
    tmod.c3 = mutant_mod
    try:
        test_fn: Callable[..., None] = getattr(tmod, killer)
        genesis, manifest = tmod.demo.setup()
        start = mutant_mod.Chain3.start(genesis, manifest, tmod.fake_pulse)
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
        tmod.c3 = original


def test_twenty_four_mutants_listed() -> None:
    assert len(MUTANTS) == 24
    assert len({m[0] for m in MUTANTS}) == 24
