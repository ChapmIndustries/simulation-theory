"""Two findings against chain 4, pinned as tests (Claude, 2026-12-15).

1. Pre-signed competing commits: an honest witness that signs everything it is
   shown lets the producer steer a VERIFIED block; a witness that signs one
   commit per parent does not. See experiments/qblock_presign_v4.py.
2. Replay from bytes ignores the link fields stored in a record (prev_head,
   commit_hash): two different byte strings replay to the same chain.

Both are holes in chain 4 as collected. The tests assert the hole is there, so
the fix (chain 5) has to change them on purpose.
"""

from __future__ import annotations

import dataclasses

import pytest
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_chain4 as c4
from simtheory.quantum import qblock_select2 as s2

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "experiments" / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


exp = _load("qblock_presign_v4")
TRIALS = 40
TARGET = 6


def _share(fn: object, tries: int, one_per_parent: bool) -> float:
    assert callable(fn)
    return sum(fn(t, tries, TARGET, one_per_parent) == TARGET for t in range(TRIALS)) / TRIALS


def test_target_share_without_any_choice_is_about_a_fifth() -> None:
    weights = qb.reference_weights(qb.VACUUM)
    assert 0.20 < weights[TARGET] / qb.DENOMINATOR < 0.25
    assert _share(exp.presign, 1, False) < 0.45


def test_presigned_commits_steer_a_verified_block_when_the_witness_signs_everything() -> None:
    assert _share(exp.presign, 16, False) >= 0.9


def test_withheld_commits_steer_a_verified_block_when_the_witness_signs_everything() -> None:
    assert _share(exp.withhold, 16, False) >= 0.9


def test_one_commit_per_parent_witness_removes_the_gain() -> None:
    one = _share(exp.presign, 1, True)
    assert _share(exp.presign, 16, True) == one
    assert _share(exp.withhold, 16, True) == one


def _open_chain() -> tuple[c4.Chain4, c4.Chain4, c4.CommitRec, c4.Receipt]:
    genesis, manifest = exp.demo.setup()
    start = c4.Chain4.start(genesis, manifest, lambda i: exp.pulse_for(0, i), (exp.PK,))
    counts = qb.synthetic_counts(start.basis, exp.demo.SEED + b"link", exp.demo.NOISE)
    crec = c4.CommitRec("job-link", s2.commit_digest(counts), 1000, exp.pulse_for(0, 1000), start.chain_tip)
    receipt = c4.make_receipt(exp.SK, exp.PK, crec.hash(), 1000)
    return start, start.append(receipt.to_bytes()).append(crec.to_bytes()), crec, receipt


def test_closed_hole_commit_bytes_with_a_wrong_prev_head_are_rejected() -> None:
    """Until 2026-12-16 this replayed to the honest tip: the stored field was never compared (closed in PR 73)."""
    start, honest, crec, receipt = _open_chain()
    altered = dataclasses.replace(crec, prev_head=b"\xee" * 32)
    assert altered.to_bytes() != crec.to_bytes()
    with pytest.raises(c4.Reject) as ei:
        start.append(receipt.to_bytes()).append(altered.to_bytes())
    assert ei.value.code == c4.R_CANONICAL
    assert start.append(receipt.to_bytes()).append(crec.to_bytes()).chain_tip == honest.chain_tip


def test_closed_hole_fail_bytes_with_a_wrong_commit_hash_are_rejected() -> None:
    _, opened, crec, _ = _open_chain()
    sel = crec.pulse_index + opened.k
    forced = c4.forced_successor(exp.pulse_for(0, sel), crec.digest, opened.basis)
    frec = c4.FailRec(crec.hash(), 2, sel, exp.pulse_for(0, sel), forced, sel, opened.chain_tip)
    receipt = c4.make_receipt(exp.SK, exp.PK, frec.hash(), sel)
    honest = opened.append(receipt.to_bytes()).append(frec.to_bytes())
    assert honest.basis == forced
    altered = dataclasses.replace(frec, commit_hash=b"\xaa" * 32)
    with pytest.raises(c4.Reject) as ei:
        opened.append(receipt.to_bytes()).append(altered.to_bytes())
    assert ei.value.code == c4.R_CANONICAL
