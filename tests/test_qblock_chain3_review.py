"""Regression tests for review findings on chain 3 (pull request 70)."""

from __future__ import annotations

import hashlib

import pytest

from simtheory.quantum import qblock_chain3 as c3
from simtheory.quantum import qblock_select2 as s2
from tests.test_qblock_chain3 import demo


def _pulse(index: int) -> bytes:
    return hashlib.blake2b(index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist").digest()


def _open() -> tuple[c3.Chain3, c3.FailRec]:
    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, _pulse)
    digest = s2.commit_digest((1,) * 16)
    opened = chain.append_commit("job", digest, 7)
    assert opened.open_commit is not None
    sel = 7 + opened.k
    forced = c3.forced_successor(_pulse(sel), digest, opened.basis)
    frec = c3.FailRec(opened.open_commit.hash(), 1, sel, _pulse(sel), forced, opened.chain_tip)
    return opened, frec


def test_fail_record_bytes_are_what_the_tip_hashes() -> None:
    opened, frec = _open()
    closed = opened.append(frec.to_bytes())
    assert closed.chain_tip == frec.hash()


def test_fail_record_with_wrong_pulse_value_is_rejected() -> None:
    opened, frec = _open()
    bad = c3.FailRec(
        frec.commit_hash, frec.reason_code, frec.select_index, bytes(64), frec.successor_basis, frec.prev_head
    )
    with pytest.raises(c3.Reject) as e:
        opened.append(bad.to_bytes())
    assert e.value.code == c3.R_BEACON
