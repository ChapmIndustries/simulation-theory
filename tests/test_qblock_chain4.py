"""Tests for chain 4 (witness receipts pin commit time). 50+ tests."""

from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import sys
from pathlib import Path
from typing import Any

import pytest

from simtheory.ledger import H
from simtheory.quantum import ed25519 as ed
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_chain4 as c4
from simtheory.quantum import qblock_select2 as s2

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
sys.modules["demo"] = demo
_spec.loader.exec_module(demo)

SK = bytes(range(32))
PK = ed.public_from_secret(SK)
SK2 = bytes(range(32, 64))
PK2 = ed.public_from_secret(SK2)
SK3 = bytes([7] * 32)
PK3 = ed.public_from_secret(SK3)


def fake_pulse(index: int) -> bytes:
    return hashlib.blake2b(index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist").digest()


def missing_pulse(index: int) -> bytes:
    if index >= 100:
        raise KeyError(f"pulse {index} missing")
    return fake_pulse(index)


@pytest.fixture
def start() -> c4.Chain4:
    g, m = demo.setup()
    return c4.Chain4.start(g, m, fake_pulse, (PK,))


def _oc(chain: c4.Chain4) -> c4.CommitRec:
    assert chain.open_commit is not None
    return chain.open_commit


def make_record(chain: c4.Chain4, counts: tuple[int, ...], job: str, succ: int) -> qb.Record:
    st = qb.statistics(counts, qb.reference_weights(chain.basis))
    side = demo.side(chain.basis)
    return qb.Record(
        chain.quantum_tip,
        chain.quantum_height + 1,
        chain.genesis.region_id,
        qb.state_root(chain.genesis.region_id, chain.basis),
        chain.genesis.model_digest,
        chain.genesis.manifest_digest,
        H(qb.P_LOGICAL, side.logical),
        H(qb.P_EXECUTED, side.executed),
        H(qb.P_CALIB, side.calibration),
        "synthetic",
        job,
        chain.basis,
        st.shots,
        tuple(counts),
        st.neutral,
        st.particles,
        st.energy,
        st.tv,
        qb.DENOMINATOR,
        succ,
        qb.state_root(chain.genesis.region_id, succ),
        1 if st.passed else 0,
        chain.basis,
    )


def commit_with(
    chain: c4.Chain4, job: str, digest: bytes, pulse: int, seen: int, sk: bytes = SK, pk: bytes = PK
) -> c4.Chain4:
    crec = c4.CommitRec(job, digest, pulse, fake_pulse(pulse), chain.chain_tip)
    r = c4.make_receipt(sk, pk, crec.hash(), seen)
    return chain.append_receipt(r).append_commit(job, digest, pulse)


def reveal_with(chain: c4.Chain4, rec: qb.Record, sel: int, arrival: int, sk: bytes = SK, pk: bytes = PK) -> c4.Chain4:
    assert chain.open_commit is not None
    rrec = c4.RevealRec(_oc(chain).hash(), rec.to_bytes(), sel, fake_pulse(sel), arrival, chain.chain_tip)
    r = c4.make_receipt(sk, pk, rrec.hash(), arrival)
    return chain.append_receipt(r).append_reveal(rec.to_bytes(), sel, arrival, demo.side(chain.basis))


def honest_pair(chain: c4.Chain4, n: int, pulse: int) -> c4.Chain4:
    counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([n]), demo.NOISE)
    digest = s2.commit_digest(counts)
    chain = commit_with(chain, f"job-{n}", digest, pulse, pulse)
    sel = pulse + chain.k
    forced = c4.forced_successor(fake_pulse(sel), digest, chain.basis)
    rec = make_record(chain, counts, f"job-{n}", forced)
    return reveal_with(chain, rec, sel, sel)


# ----- honest chain -----


def test_honest_six_block(start: c4.Chain4) -> None:
    chain = start
    p = 1000
    for n in range(6):
        chain = honest_pair(chain, n, p)
        p += 20
    assert chain.quantum_height == 6 and chain.verified_blocks == 6
    assert chain.unverified_blocks == 0 and chain.open_commit is None


def test_k_default(start: c4.Chain4) -> None:
    assert start.k == 5 and start.w == 10 and start.threshold == 1


def test_threshold_and_k_params() -> None:
    g, m = demo.setup()
    c = c4.Chain4.start(g, m, fake_pulse, (PK, PK2, PK3), threshold=2, k=7, w=3)
    assert c.threshold == 2 and c.k == 7 and c.w == 3


def test_threshold_out_of_range() -> None:
    g, m = demo.setup()
    with pytest.raises(c4.Reject) as ei:
        c4.Chain4.start(g, m, fake_pulse, (PK,), threshold=2)
    assert ei.value.code == c4.R_THRESHOLD


def test_k_below_2() -> None:
    g, m = demo.setup()
    with pytest.raises(c4.Reject) as ei:
        c4.Chain4.start(g, m, fake_pulse, (PK,), k=1)
    assert ei.value.code == c4.R_SELECT_PULSE


# ----- reject codes -----


def test_reject_no_receipts(start: c4.Chain4) -> None:
    with pytest.raises(c4.Reject) as ei:
        start.append_commit("j", s2.commit_digest((1,) * 16), 10)
    assert ei.value.code == c4.R_THRESHOLD


def test_reject_unregistered_key(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    crec = c4.CommitRec("j", digest, 10, fake_pulse(10), start.chain_tip)
    bad = c4.make_receipt(SK2, PK2, crec.hash(), 10)
    with pytest.raises(c4.Reject) as ei:
        start.append_receipt(bad).append_commit("j", digest, 10)
    assert ei.value.code == c4.R_UNREGISTERED


def test_reject_wrong_subject(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    r = c4.make_receipt(SK, PK, bytes(32), 10)
    with pytest.raises(c4.Reject) as ei:
        start.append_receipt(r).append_commit("j", digest, 10)
    assert ei.value.code == c4.R_RECEIPT


def test_reject_bad_signature(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    crec = c4.CommitRec("j", digest, 10, fake_pulse(10), start.chain_tip)
    r = c4.make_receipt(SK, PK, crec.hash(), 10)
    bad = c4.Receipt(r.subject, r.seen_pulse, r.key_id, b"\x00" * 64)
    with pytest.raises(c4.Reject) as ei:
        start.append_receipt(bad).append_commit("j", digest, 10)
    assert ei.value.code == c4.R_RECEIPT


def test_reject_job_reused(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "same", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, start.basis)
    frec = c4.FailRec(_oc(chain).hash(), 0, sel, fake_pulse(sel), forced, sel, chain.chain_tip)
    chain = chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), sel)).append_fail(0, sel, forced, sel)
    with pytest.raises(c4.Reject) as ei:
        commit_with(chain, "same", s2.commit_digest((2,) * 16), 30, 30)
    assert ei.value.code == c4.R_JOB


def test_reject_open_commit(start: c4.Chain4) -> None:
    chain = commit_with(start, "j1", s2.commit_digest((1,) * 16), 10, 10)
    with pytest.raises(c4.Reject) as ei:
        commit_with(chain, "j2", s2.commit_digest((2,) * 16), 20, 20)
    assert ei.value.code == c4.R_OPEN


def test_reject_beacon_mismatch(start: c4.Chain4) -> None:
    crec = c4.CommitRec("j", bytes(32), 5, bytes(64), start.chain_tip)
    with pytest.raises(c4.Reject) as ei:
        start.append(crec.to_bytes())
    assert ei.value.code == c4.R_BEACON


def test_reject_quantum_parent(start: c4.Chain4) -> None:
    counts = qb.synthetic_counts(5, b"q", 0)
    digest = s2.commit_digest(counts)
    chain = commit_with(start, "j", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    rec = make_record(start, counts, "j", forced)
    from dataclasses import replace as dc

    bad = dc(rec, parent_hash=bytes(32))
    with pytest.raises(c4.Reject) as ei:
        reveal_with(chain, bad, sel, sel)
    assert ei.value.code == c4.R_QUANTUM


def test_reject_successor_mismatch(start: c4.Chain4) -> None:
    counts = qb.synthetic_counts(5, demo.SEED + b"\x00", demo.NOISE)
    digest = s2.commit_digest(counts)
    chain = commit_with(start, "j", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    wrong = next(b for b in qb.NEUTRAL if b != forced)
    rec = make_record(start, counts, "j", wrong)
    with pytest.raises(c4.Reject) as ei:
        reveal_with(chain, rec, sel, sel)
    assert ei.value.code == c4.R_SUCCESSOR


def test_reject_no_open_reveal(start: c4.Chain4) -> None:
    counts = qb.synthetic_counts(5, b"n", 0)
    rec = make_record(start, counts, "j", 5)
    with pytest.raises(c4.Reject) as ei:
        start.append_reveal(rec.to_bytes(), 12, 12, demo.side(5))
    assert ei.value.code == c4.R_NO_OPEN


def test_reject_no_open_fail(start: c4.Chain4) -> None:
    with pytest.raises(c4.Reject) as ei:
        start.append_fail(0, 12, 5, 12)
    assert ei.value.code == c4.R_NO_OPEN


def test_reject_unknown_kind(start: c4.Chain4) -> None:
    with pytest.raises(c4.Reject) as ei:
        start.append(b"XXXX" + bytes(20))
    assert ei.value.code == c4.R_KIND


def test_reject_canonical(start: c4.Chain4) -> None:
    crec = c4.CommitRec("j", bytes(32), 1, fake_pulse(1), start.chain_tip)
    data = bytearray(crec.to_bytes())
    data[9] = 0x00
    data[10] = 0x41
    with pytest.raises(c4.Reject) as ei:
        start.append(bytes(data))
    assert ei.value.code == c4.R_CANONICAL


def test_reject_verdict(start: c4.Chain4) -> None:
    counts = (0,) * 16
    digest = s2.commit_digest(counts)
    chain = commit_with(start, "j", digest, 10, 10)
    rec = make_record(start, counts, "j", start.basis)
    with pytest.raises(c4.Reject) as ei:
        reveal_with(chain, rec, 15, 15)
    assert ei.value.code in (c4.R_VERDICT, c4.R_ACCEPTANCE, c4.R_QUANTUM)


def test_reject_pulse_missing() -> None:
    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, missing_pulse, (PK,))
    with pytest.raises(c4.Reject) as ei:
        commit_with(chain, "j", s2.commit_digest((1,) * 16), 200, 200)
    assert ei.value.code == c4.R_PULSE_MISSING


def test_reject_select_pulse(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "j", digest, 10, 10)
    with pytest.raises(c4.Reject) as ei:
        chain.append_fail(0, 20, 5, 20)
    assert ei.value.code == c4.R_SELECT_PULSE


def test_reject_digest_mismatch(start: c4.Chain4) -> None:
    good = qb.synthetic_counts(5, b"g", 0)
    chain = commit_with(start, "j", s2.commit_digest(good), 10, 10)
    bad = qb.synthetic_counts(5, b"b", 0)
    rec = make_record(start, bad, "j", 5)
    with pytest.raises(c4.Reject) as ei:
        reveal_with(chain, rec, 15, 15)
    assert ei.value.code == c4.R_DIGEST


def test_reject_arrival_before_select(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "j", digest, 10, 10)
    with pytest.raises(c4.Reject) as ei:
        chain.append_fail(0, 15, 5, 14)
    assert ei.value.code == c4.R_ARRIVAL


def test_reject_window(start: c4.Chain4) -> None:
    counts = qb.synthetic_counts(5, demo.SEED + b"\x00", demo.NOISE)
    digest = s2.commit_digest(counts)
    chain = commit_with(start, "j", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    rec = make_record(start, counts, "j", forced)
    with pytest.raises(c4.Reject) as ei:
        reveal_with(chain, rec, sel, sel + start.w + 1)
    assert ei.value.code == c4.R_WINDOW


def test_reject_late_fail_too_early(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "j", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    with pytest.raises(c4.Reject) as ei:
        frec = c4.FailRec(
            _oc(chain).hash(), c4.REASON_LATE, sel, fake_pulse(sel), forced, sel + start.w, chain.chain_tip
        )
        chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), sel + start.w))
        chain.append_fail(c4.REASON_LATE, sel, forced, sel + start.w)
    assert ei.value.code == c4.R_WINDOW


def test_reject_pulse_order(start: c4.Chain4) -> None:
    chain = commit_with(start, "a", s2.commit_digest((1,) * 16), 20, 20)
    sel = 25
    forced = c4.forced_successor(fake_pulse(sel), s2.commit_digest((1,) * 16), 5)
    frec = c4.FailRec(_oc(chain).hash(), 0, sel, fake_pulse(sel), forced, sel, chain.chain_tip)
    chain = chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), sel)).append_fail(0, sel, forced, sel)
    with pytest.raises(c4.Reject) as ei:
        commit_with(chain, "b", s2.commit_digest((2,) * 16), 20, 20)
    assert ei.value.code == c4.R_PULSE_ORDER


def test_reject_commit_before_arrival(start: c4.Chain4) -> None:
    chain = commit_with(start, "a", s2.commit_digest((1,) * 16), 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), s2.commit_digest((1,) * 16), 5)
    frec = c4.FailRec(_oc(chain).hash(), 0, sel, fake_pulse(sel), forced, 30, chain.chain_tip)
    chain = chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), 30)).append_fail(0, sel, forced, 30)
    with pytest.raises(c4.Reject) as ei:
        commit_with(chain, "b", s2.commit_digest((2,) * 16), 25, 25)
    assert ei.value.code == c4.R_PULSE_ORDER


# ----- seen pulse boundaries -----


@pytest.mark.parametrize("offset,ok", [(-1, False), (0, True), (4, True), (5, False)])
def test_seen_pulse_boundaries(start: c4.Chain4, offset: int, ok: bool) -> None:
    digest = s2.commit_digest((1,) * 16)
    p = 10
    seen = p + offset
    if seen < 0:
        seen = 0
    try:
        commit_with(start, "j", digest, p, seen)
        assert ok, f"seen={seen} should have been rejected"
    except c4.Reject as e:
        assert not ok
        assert e.code == c4.R_SEEN_PULSE


def test_reveal_at_w_accepted(start: c4.Chain4) -> None:
    counts = qb.synthetic_counts(5, demo.SEED + b"\x00", demo.NOISE)
    digest = s2.commit_digest(counts)
    chain = commit_with(start, "j", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    rec = make_record(start, counts, "j", forced)
    done = reveal_with(chain, rec, sel, sel + start.w)
    assert done.verified_blocks == 1


def test_reveal_at_w_plus_1_rejected(start: c4.Chain4) -> None:
    counts = qb.synthetic_counts(5, demo.SEED + b"\x00", demo.NOISE)
    digest = s2.commit_digest(counts)
    chain = commit_with(start, "j", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    rec = make_record(start, counts, "j", forced)
    with pytest.raises(c4.Reject) as ei:
        reveal_with(chain, rec, sel, sel + start.w + 1)
    assert ei.value.code == c4.R_WINDOW


def test_late_fail_at_w_rejected(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "j", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    arrival = sel + start.w
    frec = c4.FailRec(_oc(chain).hash(), c4.REASON_LATE, sel, fake_pulse(sel), forced, arrival, chain.chain_tip)
    with pytest.raises(c4.Reject) as ei:
        chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), arrival)).append_fail(
            c4.REASON_LATE, sel, forced, arrival
        )
    assert ei.value.code == c4.R_WINDOW


def test_late_fail_at_w_plus_1_accepted(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "j", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    arrival = sel + start.w + 1
    frec = c4.FailRec(_oc(chain).hash(), c4.REASON_LATE, sel, fake_pulse(sel), forced, arrival, chain.chain_tip)
    done = chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), arrival)).append_fail(
        c4.REASON_LATE, sel, forced, arrival
    )
    assert done.unverified_blocks == 1 and done.basis == forced


def test_other_fail_at_select_accepted(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "j", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    frec = c4.FailRec(_oc(chain).hash(), 0, sel, fake_pulse(sel), forced, sel, chain.chain_tip)
    done = chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), sel)).append_fail(0, sel, forced, sel)
    assert done.unverified_blocks == 1


# ----- 2-of-3 -----


def test_two_of_three_accepts() -> None:
    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, fake_pulse, (PK, PK2, PK3), threshold=2)
    digest = s2.commit_digest((1,) * 16)
    crec = c4.CommitRec("j", digest, 10, fake_pulse(10), chain.chain_tip)
    r1 = c4.make_receipt(SK, PK, crec.hash(), 10)
    r2 = c4.make_receipt(SK2, PK2, crec.hash(), 11)
    chain = chain.append_receipt(r1).append_receipt(r2).append_commit("j", digest, 10)
    assert chain.open_commit is not None


def test_two_of_three_one_receipt_rejected() -> None:
    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, fake_pulse, (PK, PK2, PK3), threshold=2)
    digest = s2.commit_digest((1,) * 16)
    crec = c4.CommitRec("j", digest, 10, fake_pulse(10), chain.chain_tip)
    r1 = c4.make_receipt(SK, PK, crec.hash(), 10)
    with pytest.raises(c4.Reject) as ei:
        chain.append_receipt(r1).append_commit("j", digest, 10)
    assert ei.value.code == c4.R_THRESHOLD


def test_duplicate_key_counted_once() -> None:
    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, fake_pulse, (PK, PK2, PK3), threshold=2)
    digest = s2.commit_digest((1,) * 16)
    crec = c4.CommitRec("j", digest, 10, fake_pulse(10), chain.chain_tip)
    r1 = c4.make_receipt(SK, PK, crec.hash(), 10)
    r1b = c4.make_receipt(SK, PK, crec.hash(), 11)
    with pytest.raises(c4.Reject) as ei:
        chain.append_receipt(r1).append_receipt(r1b).append_commit("j", digest, 10)
    assert ei.value.code == c4.R_THRESHOLD


# ----- fail applies successor -----


def test_fail_applies_forced(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "f", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    frec = c4.FailRec(_oc(chain).hash(), 7, sel, fake_pulse(sel), forced, sel, chain.chain_tip)
    done = chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), sel)).append_fail(7, sel, forced, sel)
    assert done.basis == forced and done.quantum_height == 1


def test_fail_wrong_successor(start: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "f", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    wrong = next(b for b in qb.NEUTRAL if b != forced)
    with pytest.raises(c4.Reject) as ei:
        frec = c4.FailRec(_oc(chain).hash(), 0, sel, fake_pulse(sel), wrong, sel, chain.chain_tip)
        chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), sel)).append_fail(0, sel, wrong, sel)
    assert ei.value.code == c4.R_SUCCESSOR


# ----- replay -----


def test_replay_matches(start: c4.Chain4) -> None:
    records: list[tuple[bytes, Any]] = []
    chain = start
    p = 5000
    for n in range(3):
        counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([n]), demo.NOISE)
        digest = s2.commit_digest(counts)
        crec = c4.CommitRec(f"job-{n}", digest, p, fake_pulse(p), chain.chain_tip)
        rc = c4.make_receipt(SK, PK, crec.hash(), p)
        records.append((rc.to_bytes(), None))
        records.append((crec.to_bytes(), None))
        chain = chain.append_receipt(rc).append_commit(f"job-{n}", digest, p)
        sel = p + chain.k
        forced = c4.forced_successor(fake_pulse(sel), digest, chain.basis)
        rec = make_record(chain, counts, f"job-{n}", forced)
        assert chain.open_commit is not None
        rrec = c4.RevealRec(_oc(chain).hash(), rec.to_bytes(), sel, fake_pulse(sel), sel, chain.chain_tip)
        rr = c4.make_receipt(SK, PK, rrec.hash(), sel)
        records.append((rr.to_bytes(), None))
        records.append((rrec.to_bytes(), demo.side(chain.basis)))
        chain = chain.append_receipt(rr).append_reveal(rec.to_bytes(), sel, sel, demo.side(chain.basis))
        p += 30
    replayed = c4.replay(start.genesis, start.manifest, records, fake_pulse, (PK,))
    assert replayed.chain_tip == chain.chain_tip
    assert replayed.basis == chain.basis
    assert replayed.verified_blocks == 3


def test_backdate_rejected(start: c4.Chain4) -> None:
    """A commit whose witness saw the selecting pulse is rejected."""
    digest = s2.commit_digest((1,) * 16)
    with pytest.raises(c4.Reject) as ei:
        commit_with(start, "b", digest, 1, 1 + start.k)
    assert ei.value.code == c4.R_SEEN_PULSE


def test_receipt_length() -> None:
    r = c4.make_receipt(SK, PK, bytes(32), 1)
    assert len(r.to_bytes()) == c4._RECEIPT.size == 140


def test_witness_key_id_stable() -> None:
    assert c4.witness_key_id(PK) == c4.witness_key_id(PK)
    assert c4.witness_key_id(PK) != c4.witness_key_id(PK2)


def test_counters(start: c4.Chain4) -> None:
    chain = honest_pair(start, 0, 1000)
    assert chain.verified_blocks == 1 and chain.unverified_blocks == 0
    digest = s2.commit_digest((2,) * 16)
    chain = commit_with(chain, "u", digest, 2000, 2000)
    sel = 2000 + chain.k
    forced = c4.forced_successor(fake_pulse(sel), digest, chain.basis)
    frec = c4.FailRec(_oc(chain).hash(), 0, sel, fake_pulse(sel), forced, sel, chain.chain_tip)
    chain = chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), sel)).append_fail(0, sel, forced, sel)
    assert chain.verified_blocks == 1 and chain.unverified_blocks == 1


def test_job_label_prevents_double_claim(start: c4.Chain4) -> None:
    """The used-once job rule prevents the same external job being claimed after a FAIL."""
    digest = s2.commit_digest((1,) * 16)
    chain = commit_with(start, "external-job-42", digest, 10, 10)
    sel = 15
    forced = c4.forced_successor(fake_pulse(sel), digest, 5)
    frec = c4.FailRec(_oc(chain).hash(), 0, sel, fake_pulse(sel), forced, sel, chain.chain_tip)
    chain = chain.append_receipt(c4.make_receipt(SK, PK, frec.hash(), sel)).append_fail(0, sel, forced, sel)
    with pytest.raises(c4.Reject) as ei:
        commit_with(chain, "external-job-42", s2.commit_digest((3,) * 16), 40, 40)
    assert ei.value.code == c4.R_JOB


def test_receipt_wrong_length_rejected(start: c4.Chain4) -> None:
    with pytest.raises(c4.Reject) as ei:
        start.append(b"QCW4" + b"\x00" * 10)
    assert ei.value.code == c4.R_CANONICAL


def test_forced_successor_deterministic() -> None:
    d = s2.commit_digest((1,) * 16)
    a = c4.forced_successor(fake_pulse(42), d, 5)
    b = c4.forced_successor(fake_pulse(42), d, 5)
    assert a == b and a in qb.NEUTRAL


def test_reject_wrong_successor_state_root(start: c4.Chain4) -> None:
    """Right forced successor, wrong successor state root: found by the automated review of PR 71."""
    chain = start
    counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([0]), demo.NOISE)
    digest = s2.commit_digest(counts)
    chain = commit_with(chain, "job-root", digest, 1000, 1000)
    sel = 1000 + chain.k
    forced = c4.forced_successor(fake_pulse(sel), digest, chain.basis)
    good = make_record(chain, counts, "job-root", forced)
    reveal_with(chain, good, sel, sel)  # control: the honest record is accepted
    bad = dataclasses.replace(good, successor_state_root=b"\x00" * 32)
    with pytest.raises(c4.Reject) as ei:
        reveal_with(chain, bad, sel, sel)
    assert ei.value.code == c4.R_SUCCESSOR


def test_golden_file_replays_from_its_own_bytes_without_the_witness_secret() -> None:
    """Every block in the golden file, receipts included, goes through Chain4.append (review of PR 71)."""
    import json

    data = json.loads((ROOT / "experiments" / "golden" / "qblock_chain4_golden.json").read_text())
    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, fake_pulse, (bytes.fromhex(data["witness_public"]),))
    for block in data["blocks"]:
        commit_receipt, close_receipt = (bytes.fromhex(r) for r in block["receipts"])
        chain = chain.append(commit_receipt).append(bytes.fromhex(block["commit"]))
        chain = chain.append(close_receipt)
        if block["kind"] == "REVEAL":
            chain = chain.append(bytes.fromhex(block["reveal"]), demo.side(chain.basis))
        else:
            chain = chain.append(bytes.fromhex(block["fail"]))
    assert chain.basis == data["final_basis"]
    assert chain.quantum_height == data["final_quantum_height"]
    assert (chain.verified_blocks, chain.unverified_blocks) == (data["verified_blocks"], data["unverified_blocks"])


def test_golden_rejects_are_replayable_records() -> None:
    """Every "record" entry in the golden reject list is real bytes that the starting chain rejects with the
    stored rule; entries made by a direct call are stored under "call" and none is a placeholder (review of PR 72)."""
    import json

    data = json.loads((ROOT / "experiments" / "golden" / "qblock_chain4_golden.json").read_text())
    g, m = demo.setup()
    start = c4.Chain4.start(g, m, fake_pulse, (bytes.fromhex(data["witness_public"]),))
    records = [r for r in data["rejected"] if "record" in r]
    assert len(records) >= 8
    assert all(set(r) == {"rule", "call"} for r in data["rejected"] if "record" not in r)
    for r in records:
        with pytest.raises(c4.Reject) as ei:
            start.append(bytes.fromhex(r["record"]))
        assert ei.value.code == r["rule"]


@pytest.mark.parametrize("kind", ["commit", "fail", "reveal"])
def test_tampered_linkage_field_is_rejected_on_replay(kind: str) -> None:
    """Automated review of PR 73: the byte path rebuilt each record and never compared it with the bytes it
    was given, so a record with a changed prev_head (its last 32 bytes) replayed to the same tip."""
    import json

    data = json.loads((ROOT / "experiments" / "golden" / "qblock_chain4_golden.json").read_text())
    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, fake_pulse, (bytes.fromhex(data["witness_public"]),))
    hit = False
    for block in data["blocks"]:
        commit_receipt, close_receipt = (bytes.fromhex(r) for r in block["receipts"])
        commit = bytes.fromhex(block["commit"])
        ready = chain.append(commit_receipt)
        if kind == "commit":
            with pytest.raises(c4.Reject) as ei:
                ready.append(commit[:-1] + bytes([commit[-1] ^ 1]))
            assert ei.value.code == c4.R_CANONICAL
            hit = True
        chain = ready.append(commit).append(close_receipt)
        closing = bytes.fromhex(block["reveal" if block["kind"] == "REVEAL" else "fail"])
        side = demo.side(chain.basis) if block["kind"] == "REVEAL" else None
        if kind == block["kind"].lower():
            for offset in (-1, 9):  # last byte of prev_head; first byte of the stored commit hash
                bad = bytearray(closing)
                bad[offset] ^= 1
                with pytest.raises(c4.Reject) as ei:
                    chain.append(bytes(bad), side)
                assert ei.value.code == c4.R_CANONICAL
            hit = True
        chain = chain.append(closing, side)
    assert hit and chain.basis == data["final_basis"]
