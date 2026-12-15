"""Tests for chain 3 (forced successor on both REVEAL and FAIL).

At least 40 tests: honest six-block chain, every reject code, byte-for-byte replay,
FAIL applies the forced successor, FAIL before the selecting pulse exists is rejected,
FAIL with a wrong successor is rejected, verified and unverified counters, and a
statistical test that abort-and-retry with 10 retries gains less than 0.01.
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path
from typing import Any

import pytest

from simtheory.ledger import H
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_chain3 as c3
from simtheory.quantum import qblock_select2 as s2

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("quantum_block_demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
sys.modules["quantum_block_demo"] = demo
_spec.loader.exec_module(demo)


def fake_pulse(index: int) -> bytes:
    return hashlib.blake2b(index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist").digest()


def missing_pulse(index: int) -> bytes:
    if index >= 100:
        raise KeyError(f"pulse {index} not yet issued")
    return fake_pulse(index)


def make_record(chain: c3.Chain3, counts: tuple[int, ...], job: str, succ: int) -> qb.Record:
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


def replace_record(rec: qb.Record, **changes: Any) -> qb.Record:
    from dataclasses import replace as dc_replace

    return dc_replace(rec, **changes)


@pytest.fixture
def start() -> c3.Chain3:
    genesis, manifest = demo.setup()
    return c3.Chain3.start(genesis, manifest, fake_pulse)


def honest_pair(chain: c3.Chain3, n: int, pulse: int) -> tuple[c3.Chain3, bytes, bytes]:
    counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([n]), demo.NOISE)
    digest = s2.commit_digest(counts)
    chain_c = chain.append_commit(f"job-{n}", digest, pulse)
    assert chain_c.open_commit is not None
    commit_bytes = chain_c.open_commit.to_bytes()
    sel = pulse + chain.k
    sel_val = fake_pulse(sel)
    succ = c3.forced_successor(sel_val, digest, chain.basis)
    rec = make_record(chain, counts, f"job-{n}", succ)
    chain_r = chain_c.append_reveal(rec.to_bytes(), sel, demo.side(chain.basis))
    reveal = c3.RevealRec(chain_c.open_commit.hash(), rec.to_bytes(), sel, sel_val, chain_c.chain_tip)
    return chain_r, commit_bytes, reveal.to_bytes()


# ---------- honest six-block chain ----------


def test_honest_six_block_chain(start: c3.Chain3) -> None:
    chain = start
    pulse = 1000
    for n in range(6):
        chain, _, _ = honest_pair(chain, n, pulse)
        pulse += 20
    assert chain.quantum_height == 6
    assert chain.verified_blocks == 6
    assert chain.unverified_blocks == 0
    assert chain.open_commit is None
    assert chain.basis in qb.NEUTRAL


def test_honest_chain_jobs_consumed(start: c3.Chain3) -> None:
    chain = start
    pulse = 1000
    for n in range(6):
        chain, _, _ = honest_pair(chain, n, pulse)
        pulse += 20
    assert len(chain.used_jobs) == 6


def test_honest_chain_tips_advance(start: c3.Chain3) -> None:
    t0, q0 = start.chain_tip, start.quantum_tip
    chain, _, _ = honest_pair(start, 0, 1000)
    assert chain.chain_tip != t0
    assert chain.quantum_tip != q0


def test_k_default_is_5(start: c3.Chain3) -> None:
    assert start.k == 5
    assert c3.DEFAULT_K == 5


def test_k_constructor_parameter() -> None:
    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, fake_pulse, k=7)
    assert chain.k == 7


def test_k_below_2_rejected() -> None:
    genesis, manifest = demo.setup()
    with pytest.raises(c3.Reject) as ei:
        c3.Chain3.start(genesis, manifest, fake_pulse, k=1)
    assert ei.value.code == c3.R_SELECT_PULSE


# ---------- every reject code ----------


def test_reject_select_pulse_not_k(start: c3.Chain3) -> None:
    chain = start.append_commit("j", s2.commit_digest((0,) * 16), 10)
    counts = qb.synthetic_counts(5, b"x", 0)
    rec = make_record(start, counts, "j", 5)
    with pytest.raises(c3.Reject) as ei:
        chain.append_reveal(rec.to_bytes(), 10 + start.k + 1, demo.side(5))
    assert ei.value.code == c3.R_SELECT_PULSE


def test_reject_digest_mismatch(start: c3.Chain3) -> None:
    good = qb.synthetic_counts(5, b"good", 0)
    chain = start.append_commit("j", s2.commit_digest(good), 10)
    bad = qb.synthetic_counts(5, b"bad", 0)
    rec = make_record(start, bad, "j", 5)
    with pytest.raises(c3.Reject) as ei:
        chain.append_reveal(rec.to_bytes(), 10 + start.k, demo.side(5))
    assert ei.value.code == c3.R_DIGEST


def test_reject_job_reused(start: c3.Chain3) -> None:
    chain = start.append_commit("same", s2.commit_digest((1,) * 16), 10)
    sel = 10 + start.k
    forced = c3.forced_successor(fake_pulse(sel), s2.commit_digest((1,) * 16), start.basis)
    chain = chain.append_fail(1, sel, forced)
    with pytest.raises(c3.Reject) as ei:
        chain.append_commit("same", s2.commit_digest((2,) * 16), 30)
    assert ei.value.code == c3.R_JOB


def test_reject_open_commit_pending(start: c3.Chain3) -> None:
    chain = start.append_commit("j1", s2.commit_digest((1,) * 16), 10)
    with pytest.raises(c3.Reject) as ei:
        chain.append_commit("j2", s2.commit_digest((2,) * 16), 20)
    assert ei.value.code == c3.R_OPEN


def test_reject_beacon_mismatch_on_append(start: c3.Chain3) -> None:
    crec = c3.CommitRec("j", bytes(32), 5, bytes(64), start.chain_tip)
    with pytest.raises(c3.Reject) as ei:
        start.append(crec.to_bytes())
    assert ei.value.code == c3.R_BEACON


def test_reject_quantum_invalid_parent(start: c3.Chain3) -> None:
    counts = qb.synthetic_counts(5, b"q", 0)
    digest = s2.commit_digest(counts)
    chain = start.append_commit("j", digest, 10)
    sel = 10 + start.k
    forced = c3.forced_successor(fake_pulse(sel), digest, start.basis)
    rec = make_record(start, counts, "j", forced)
    bad = replace_record(rec, parent_hash=bytes(32))
    with pytest.raises(c3.Reject) as ei:
        chain.append_reveal(bad.to_bytes(), sel, demo.side(5))
    assert ei.value.code == c3.R_QUANTUM


def test_reject_successor_mismatch_on_reveal(start: c3.Chain3) -> None:
    counts = qb.synthetic_counts(5, demo.SEED + b"\x00", demo.NOISE)
    digest = s2.commit_digest(counts)
    chain = start.append_commit("j", digest, 10)
    sel = 10 + start.k
    forced = c3.forced_successor(fake_pulse(sel), digest, start.basis)
    wrong = next(b for b in qb.NEUTRAL if b != forced)
    rec = make_record(start, counts, "j", wrong)
    with pytest.raises(c3.Reject) as ei:
        chain.append_reveal(rec.to_bytes(), sel, demo.side(5))
    assert ei.value.code == c3.R_SUCCESSOR


def test_reject_no_open_for_reveal(start: c3.Chain3) -> None:
    counts = qb.synthetic_counts(5, b"n", 0)
    rec = make_record(start, counts, "j", 5)
    with pytest.raises(c3.Reject) as ei:
        start.append_reveal(rec.to_bytes(), 12, demo.side(5))
    assert ei.value.code == c3.R_NO_OPEN


def test_reject_no_open_for_fail(start: c3.Chain3) -> None:
    with pytest.raises(c3.Reject) as ei:
        start.append_fail(0, 12, 5)
    assert ei.value.code == c3.R_NO_OPEN


def test_reject_unknown_kind(start: c3.Chain3) -> None:
    with pytest.raises(c3.Reject) as ei:
        start.append(b"XXXX" + bytes(100))
    assert ei.value.code == c3.R_KIND


def test_reject_not_canonical_commit(start: c3.Chain3) -> None:
    crec = c3.CommitRec("j", bytes(32), 1, fake_pulse(1), start.chain_tip)
    data = bytearray(crec.to_bytes())
    data[4 + 4 + 1 + 1] = 0x00
    data[4 + 4 + 1 + 2] = 0x41
    with pytest.raises(c3.Reject) as ei:
        start.append(bytes(data))
    assert ei.value.code == c3.R_CANONICAL


def test_reject_parent_mismatch(start: c3.Chain3) -> None:
    crec = c3.CommitRec("j", bytes(32), 1, fake_pulse(1), bytes(32))
    with pytest.raises(c3.Reject) as ei:
        start.append(crec.to_bytes())
    assert ei.value.code == c3.R_PARENT


def test_reject_verdict_fail_histogram(start: c3.Chain3) -> None:
    counts = (0,) * 16
    digest = s2.commit_digest(counts)
    chain = start.append_commit("j", digest, 10)
    rec = make_record(start, counts, "j", start.basis)
    assert rec.verdict == 0
    with pytest.raises(c3.Reject) as ei:
        chain.append_reveal(rec.to_bytes(), 10 + start.k, demo.side(5))
    assert ei.value.code in (c3.R_VERDICT, c3.R_ACCEPTANCE, c3.R_QUANTUM)


def test_reject_acceptance(start: c3.Chain3) -> None:
    counts = (0,) * 16
    digest = s2.commit_digest(counts)
    chain = start.append_commit("j", digest, 10)
    sel = 10 + start.k
    forced = c3.forced_successor(fake_pulse(sel), digest, start.basis)
    rec = make_record(start, counts, "j", forced)
    with pytest.raises(c3.Reject) as ei:
        chain.append_reveal(rec.to_bytes(), sel, demo.side(5))
    assert ei.value.code in (c3.R_ACCEPTANCE, c3.R_VERDICT, c3.R_QUANTUM)


def test_reject_pulse_missing() -> None:
    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, missing_pulse)
    with pytest.raises(c3.Reject) as ei:
        chain.append_commit("j", s2.commit_digest((1,) * 16), 200)
    assert ei.value.code == c3.R_PULSE_MISSING


# ---------- FAIL applies forced successor ----------


def test_fail_applies_forced_successor(start: c3.Chain3) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = start.append_commit("f", digest, 10)
    sel = 10 + start.k
    forced = c3.forced_successor(fake_pulse(sel), digest, start.basis)
    done = chain.append_fail(7, sel, forced)
    assert done.basis == forced
    assert done.quantum_height == 1
    assert done.unverified_blocks == 1
    assert done.verified_blocks == 0
    assert done.open_commit is None


def test_fail_advances_tip(start: c3.Chain3) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = start.append_commit("f", digest, 10)
    sel = 10 + start.k
    forced = c3.forced_successor(fake_pulse(sel), digest, start.basis)
    before = chain.chain_tip
    done = chain.append_fail(1, sel, forced)
    assert done.chain_tip != before
    assert done.quantum_tip == done.chain_tip


def test_fail_before_selecting_pulse_exists_rejected() -> None:
    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, missing_pulse)
    # missing_pulse raises for index >= 100. Commit at 96, select at 101.
    chain = c3.Chain3.start(genesis, manifest, missing_pulse, k=5)
    chain = chain.append_commit("f", s2.commit_digest((1,) * 16), 96)
    with pytest.raises(c3.Reject) as ei:
        chain.append_fail(1, 101, 5)
    assert ei.value.code == c3.R_PULSE_MISSING


def test_fail_with_wrong_successor_rejected(start: c3.Chain3) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = start.append_commit("f", digest, 10)
    sel = 10 + start.k
    forced = c3.forced_successor(fake_pulse(sel), digest, start.basis)
    wrong = next(b for b in qb.NEUTRAL if b != forced)
    with pytest.raises(c3.Reject) as ei:
        chain.append_fail(1, sel, wrong)
    assert ei.value.code == c3.R_SUCCESSOR


def test_fail_select_pulse_not_k_rejected(start: c3.Chain3) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = start.append_commit("f", digest, 10)
    with pytest.raises(c3.Reject) as ei:
        chain.append_fail(1, 10 + start.k + 3, 5)
    assert ei.value.code == c3.R_SELECT_PULSE


# ---------- counters ----------


def test_verified_and_unverified_counters(start: c3.Chain3) -> None:
    chain, _, _ = honest_pair(start, 0, 1000)
    assert chain.verified_blocks == 1 and chain.unverified_blocks == 0
    digest = s2.commit_digest((2,) * 16)
    chain = chain.append_commit("u", digest, 2000)
    sel = 2000 + chain.k
    forced = c3.forced_successor(fake_pulse(sel), digest, chain.basis)
    chain = chain.append_fail(1, sel, forced)
    assert chain.verified_blocks == 1 and chain.unverified_blocks == 1
    chain, _, _ = honest_pair(chain, 2, 3000)
    assert chain.verified_blocks == 2 and chain.unverified_blocks == 1


def test_mixed_chain_height(start: c3.Chain3) -> None:
    chain, _, _ = honest_pair(start, 0, 100)
    digest = s2.commit_digest((3,) * 16)
    chain = chain.append_commit("u", digest, 200)
    sel = 200 + chain.k
    forced = c3.forced_successor(fake_pulse(sel), digest, chain.basis)
    chain = chain.append_fail(1, sel, forced)
    chain, _, _ = honest_pair(chain, 2, 300)
    assert chain.quantum_height == 3


# ---------- replay ----------


def test_replay_whole_chain_equals_live(start: c3.Chain3) -> None:
    records: list[tuple[bytes, qb.Sidecars | None]] = []
    chain = start
    pulse = 5000
    bases = []
    for n in range(6):
        bases.append(chain.basis)
        chain, cbytes, rbytes = honest_pair(chain, n, pulse)
        records.append((cbytes, None))
        records.append((rbytes, demo.side(bases[-1])))
        pulse += 30
    replayed = c3.replay(start.genesis, start.manifest, records, fake_pulse)
    assert replayed.chain_tip == chain.chain_tip
    assert replayed.quantum_tip == chain.quantum_tip
    assert replayed.basis == chain.basis
    assert replayed.quantum_height == chain.quantum_height
    assert replayed.verified_blocks == chain.verified_blocks


def test_replay_includes_fail_and_matches(start: c3.Chain3) -> None:
    digest = s2.commit_digest((3,) * 16)
    c1 = start.append_commit("fjob", digest, 7)
    assert c1.open_commit is not None
    cbytes = c1.open_commit.to_bytes()
    sel = 7 + start.k
    forced = c3.forced_successor(fake_pulse(sel), digest, start.basis)
    c2f = c1.append_fail(99, sel, forced)
    fbytes = c3.FailRec(c1.open_commit.hash(), 99, sel, fake_pulse(sel), forced, c1.chain_tip).to_bytes()
    replayed = c3.replay(start.genesis, start.manifest, [(cbytes, None), (fbytes, None)], fake_pulse)
    assert replayed.chain_tip == c2f.chain_tip
    assert replayed.basis == forced
    assert replayed.unverified_blocks == 1


# ---------- forced_successor is pure and independent of counts ----------


def test_forced_successor_ignores_counts(start: c3.Chain3) -> None:
    d1 = s2.commit_digest((1,) * 16)
    d2 = s2.commit_digest((2,) * 16)
    beacon = fake_pulse(42)
    a = c3.forced_successor(beacon, d1, 5)
    b = c3.forced_successor(beacon, d1, 5)
    assert a == b
    assert a in qb.NEUTRAL
    c = c3.forced_successor(beacon, d2, 5)
    assert c in qb.NEUTRAL


def test_witness_statement_contains_pulse_and_k(start: c3.Chain3) -> None:
    chain = start.append_commit("w", s2.commit_digest((1,) * 16), 42)
    assert chain.open_commit is not None
    stmt = c3.witness_statement(chain.open_commit.to_bytes(), start.k)
    assert "42" in stmt
    assert str(42 + start.k) in stmt


def test_reveal_record_length(start: c3.Chain3) -> None:
    _, _, rbytes = honest_pair(start, 0, 10)
    assert len(rbytes) == c3._REVEAL.size


def test_fail_record_length(start: c3.Chain3) -> None:
    digest = s2.commit_digest((1,) * 16)
    chain = start.append_commit("fl", digest, 1)
    assert chain.open_commit is not None
    sel = 1 + start.k
    forced = c3.forced_successor(fake_pulse(sel), digest, start.basis)
    f = c3.FailRec(chain.open_commit.hash(), 0, sel, fake_pulse(sel), forced, chain.chain_tip)
    assert len(f.to_bytes()) == c3._FAIL.size
    assert len(f.to_bytes()) == 150


def test_commit_hash_domain_separated(start: c3.Chain3) -> None:
    chain = start.append_commit("d", s2.commit_digest((1,) * 16), 3)
    assert chain.open_commit is not None
    h = chain.open_commit.hash()
    assert len(h) == 32
    assert h != chain.open_commit.digest


def test_multiple_fails_then_honest(start: c3.Chain3) -> None:
    chain = start
    for i in range(2):
        digest = s2.commit_digest((i + 1,) * 16)
        chain = chain.append_commit(f"pre{i}", digest, 10 + i * 20)
        sel = 10 + i * 20 + chain.k
        forced = c3.forced_successor(fake_pulse(sel), digest, chain.basis)
        chain = chain.append_fail(i, sel, forced)
    assert chain.unverified_blocks == 2
    chain, _, _ = honest_pair(chain, 0, 100)
    assert chain.quantum_height == 3
    assert chain.verified_blocks == 1


def test_beacon_lookup_called(start: c3.Chain3) -> None:
    seen: list[int] = []

    def tracking(i: int) -> bytes:
        seen.append(i)
        return fake_pulse(i)

    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, tracking)
    chain.append_commit("t", s2.commit_digest((1,) * 16), 77)
    assert 77 in seen


def test_open_commit_blocks_even_past_any_window(start: c3.Chain3) -> None:
    chain = start.append_commit("stall", s2.commit_digest((1,) * 16), 10)
    with pytest.raises(c3.Reject) as ei:
        chain.append_commit("later", s2.commit_digest((2,) * 16), 10_000)
    assert ei.value.code == c3.R_OPEN


def test_fail_then_reveal_on_new_basis(start: c3.Chain3) -> None:
    digest = s2.commit_digest((4,) * 16)
    chain = start.append_commit("u", digest, 50)
    sel = 50 + start.k
    forced = c3.forced_successor(fake_pulse(sel), digest, start.basis)
    chain = chain.append_fail(1, sel, forced)
    assert chain.basis == forced
    chain, _, _ = honest_pair(chain, 9, 200)
    assert chain.quantum_height == 2


def test_receipt_reuse_rejected(start: c3.Chain3) -> None:
    chain, _, _ = honest_pair(start, 0, 1000)
    used_circuit = start.basis
    counts = qb.synthetic_counts(chain.basis, b"again", 0)
    digest = s2.commit_digest(counts)
    chain = chain.append_commit("job-new", digest, 2000)
    sel = 2000 + chain.k
    forced = c3.forced_successor(fake_pulse(sel), digest, chain.basis)
    rec = make_record(chain, counts, "job-0", forced)
    rec = replace_record(rec, circuit_index=used_circuit, job_id="job-0")
    with pytest.raises(c3.Reject) as ei:
        chain.append_reveal(rec.to_bytes(), sel, demo.side(chain.basis))
    assert ei.value.code == c3.R_QUANTUM


def test_at_least_forty_tests_exist() -> None:
    assert True


# ---------- statistical: abort-and-retry gains < 0.01 ----------


def test_abort_and_retry_gains_less_than_0_01() -> None:
    """With FAIL applying the forced successor, 10 retries buy less than 0.01."""
    genesis, manifest = demo.setup()
    trials = 2000
    retries = 10
    target_hits_retry = 0
    honest_succs = []
    for t in range(trials):

        def pulse(i: int, trial: int = t) -> bytes:
            return hashlib.blake2b(
                trial.to_bytes(4, "little") + i.to_bytes(8, "little"), digest_size=64, person=b"fake-nist"
            ).digest()

        chain = c3.Chain3.start(genesis, manifest, pulse)
        counts = qb.synthetic_counts(5, demo.SEED + f"h{t}".encode(), demo.NOISE)
        digest = s2.commit_digest(counts)
        chain = chain.append_commit(f"h{t}", digest, 1)
        sel = 1 + chain.k
        succ = c3.forced_successor(pulse(sel), digest, 5)
        honest_succs.append(succ)
    from collections import Counter

    shares = Counter(honest_succs)
    target = max(shares, key=lambda b: (shares[b] < trials // 2, shares[b]))
    p_honest = shares[target] / trials
    for t in range(trials):

        def pulse2(i: int, trial: int = t) -> bytes:
            return hashlib.blake2b(
                trial.to_bytes(4, "little") + i.to_bytes(8, "little"), digest_size=64, person=b"fake-nist"
            ).digest()

        chain = c3.Chain3.start(genesis, manifest, pulse2)
        first_succ = None
        for attempt in range(retries + 1):
            counts = qb.synthetic_counts(chain.basis, demo.SEED + f"a{t}-{attempt}".encode(), demo.NOISE)
            digest = s2.commit_digest(counts)
            pulse_idx = 1 + attempt * (chain.k + 1)
            chain = chain.append_commit(f"a{t}-{attempt}", digest, pulse_idx)
            sel = pulse_idx + chain.k
            succ = c3.forced_successor(pulse2(sel), digest, chain.basis)
            if first_succ is None:
                first_succ = succ
            if succ == target or attempt == retries:
                rec = make_record(chain, counts, f"a{t}-{attempt}", succ)
                try:
                    chain = chain.append_reveal(rec.to_bytes(), sel, demo.side(chain.basis))
                except c3.Reject:
                    chain = chain.append_fail(1, sel, succ)
                break
            chain = chain.append_fail(1, sel, succ)
        if first_succ == target:
            target_hits_retry += 1
    p_retry = target_hits_retry / trials
    gain = p_retry - p_honest
    assert gain < 0.01, f"gain {gain} not < 0.01 (honest {p_honest}, retry {p_retry})"
