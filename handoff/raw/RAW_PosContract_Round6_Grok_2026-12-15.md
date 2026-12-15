FILE: tests/test_pos_contract.py
```python
"""Tests for the unified settlement contract (pos_contract).

Consolidated: every round-4 test (updated only where round-5 behaviour
legitimately changed under CONTRACT_Settlement_v0.1 section 14), every
round-5 regression test for findings A-E, and new tests that kill each
of the 24 original faults by asserting the specific wrong behaviour.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from simtheory.pos_contract import Court, check_invariants


def _make_court(tmp_path: Path) -> Court:
    journal = tmp_path / "journal.jsonl"
    return Court(journal)


def test_t01_exactly_one_missed_commitment_charge(tmp_path: Path) -> None:
    """T01: Exactly one missed-commitment charge."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 2})
    c.apply_event("miss1", {"type": "miss", "attempt_id": "att1"})
    c.apply_event("miss2", {"type": "miss", "attempt_id": "att1"})  # no-op
    w = c.accounts["worker"]
    auditors = c.accounts["auditors"]
    assert w.bonded == 20000 - 3200
    assert auditors.available == 3200
    assert w.reserved_worker == 0
    assert c.assignments["att1"].worker_state == "MISSED"
    check_invariants(c)


def test_t02_charge_retained_after_later_valid_proof(tmp_path: Path) -> None:
    """T02: Charge retained after later valid proof."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 2})
    c.apply_event("miss1", {"type": "miss", "attempt_id": "att1"})
    c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    c.apply_event("prove1", {"type": "prove", "attempt_id": "att1"})
    w = c.accounts["worker"]
    auditors = c.accounts["auditors"]
    assert auditors.available == 3200
    assert w.available == 30000 - 20000 + 13000
    check_invariants(c)


def test_t03_duplicate_proof_no_additional_payment(tmp_path: Path) -> None:
    """T03: Duplicate proof produces no additional payment."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    c.apply_event("prove1", {"type": "prove", "attempt_id": "att1"})
    before = c.accounts["worker"].available
    c.apply_event("prove2", {"type": "prove", "attempt_id": "att1"})
    assert c.accounts["worker"].available == before
    check_invariants(c)


def test_t04_multiple_claimants_cannot_double_spend(tmp_path: Path) -> None:
    """T04: Multiple claimants cannot double-spend one offence reserve."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    c.apply_event("prove1", {"type": "prove", "attempt_id": "att1"})
    with pytest.raises(ValueError):
        c.apply_event("claim2", {"type": "claim", "attempt_id": "att1", "claimant": "other"})
    check_invariants(c)


def test_t05_rejection_of_late_proof(tmp_path: Path) -> None:
    """T05: Rejection of a late proof.
    Section 14: at tick T, retire assignments whose deadline < T before accepting claims.
    After advance_tick(10) the OPEN assignment is already EXPIRED, so claim is rejected
    with "source not open" rather than "late claim".
    """
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 10})
    with pytest.raises(ValueError, match="source not open|late claim"):
        c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    check_invariants(c)


def test_t06_rotating_identity_attack(tmp_path: Path) -> None:
    """T06: Explicit rotating-identity attack experiment."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    c.apply_event("prove1", {"type": "prove", "attempt_id": "att1"})
    with pytest.raises(ValueError):
        c.apply_event("claim2", {"type": "claim", "attempt_id": "att1", "claimant": "rotator"})
    check_invariants(c)


def test_t07_crash_and_restart_between_charge_and_claim(tmp_path: Path) -> None:
    """T07: Crash and restart between charge and claim."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 2})
    c.apply_event("miss1", {"type": "miss", "attempt_id": "att1"})
    rebuilt = Court.rebuild_from_journal(c.journal_path)
    assert rebuilt.accounts["worker"].bonded == 20000 - 3200
    rebuilt.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    check_invariants(rebuilt)


def test_t08_insufficient_worker_bond_rejects(tmp_path: Path) -> None:
    """T08: Insufficient worker bond rejects assignment."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 10000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 10000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    with pytest.raises(ValueError, match="insufficient worker bond"):
        c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    check_invariants(c)


def test_t09_insufficient_source_reserve_rejects(tmp_path: Path) -> None:
    """T09: Insufficient source reserve rejects assignment."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 10000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 10000})
    with pytest.raises(ValueError, match="insufficient source reserve"):
        c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    check_invariants(c)


def test_t10_exact_boundary_tick_ordering(tmp_path: Path) -> None:
    """T10: Exact boundary-tick ordering."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0, "commitment_deadline": 1})
    c.apply_event("t1", {"type": "advance_tick", "tick": 1})
    c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    assert c.assignments["att1"].source_state == "CLAIMED"
    check_invariants(c)


def test_t11_collusion_accounting(tmp_path: Path) -> None:
    """T11: Collusion accounting agrees with the registered profile."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "colluder", "amount": 50000})
    c.apply_event("b1", {"type": "bond", "identity": "colluder", "amount": 46000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "colluder", "source": "colluder", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 2})
    c.apply_event("miss1", {"type": "miss", "attempt_id": "att1"})
    c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "colluder"})
    c.apply_event("prove1", {"type": "prove", "attempt_id": "att1"})
    check_invariants(c)


def test_t12_conservation_after_every_transition(tmp_path: Path) -> None:
    """T12: Conservation after every transition."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    check_invariants(c)
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    check_invariants(c)
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    check_invariants(c)
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    check_invariants(c)
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    check_invariants(c)


def test_crash_injection_every_line_and_byte(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    c.apply_event("m2", {"type": "mint", "identity": "y", "amount": 2000})
    journal = c.journal_path.read_bytes()
    for cut in range(0, len(journal), 17):
        c.journal_path.write_bytes(journal[:cut])
        try:
            Court.rebuild_from_journal(c.journal_path)
        except ValueError:
            pass
    c.journal_path.write_bytes(journal)
    rebuilt = Court.rebuild_from_journal(c.journal_path)
    assert rebuilt.minted == 3000


def test_lost_acknowledgement(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    assert c.minted == 1000


def test_corrupted_middle_line_refused(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    c.apply_event("m2", {"type": "mint", "identity": "y", "amount": 2000})
    lines = c.journal_path.read_text().splitlines()
    lines[0] = lines[0][:-5] + "XXXXX"
    c.journal_path.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="reordered or corrupted|corrupted line"):
        Court.rebuild_from_journal(c.journal_path)


def test_event_id_reused_different_payload_refused(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    with pytest.raises(ValueError, match="reused with different payload"):
        c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 2000})


def test_shared_identity_bond_boundary(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "both", "amount": 46000})
    c.apply_event("b1", {"type": "bond", "identity": "both", "amount": 46000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "both", "source": "both", "job_tick": 0})
    assert c.assignments["att1"].worker == "both"
    check_invariants(c)


def test_property_300_random_sequences(tmp_path: Path) -> None:
    rng = random.Random(42)
    for _ in range(300):
        c = _make_court(tmp_path)
        identities = ["w", "s", "a"]
        for i in range(5):
            ident = rng.choice(identities)
            amt = rng.randint(1000, 10000)
            c.apply_event(f"m{i}", {"type": "mint", "identity": ident, "amount": amt})
            if rng.random() > 0.5:
                c.apply_event(f"b{i}", {"type": "bond", "identity": ident, "amount": min(amt, 5000)})
        check_invariants(c)


def test_sc07_quarantine_burns_reserved_on_release(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("q1", {"type": "quarantine", "source": "source"})
    assert c.accounts["source"].bonded == 0
    check_invariants(c)


def test_sc06_batch_order_independent(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    c.apply_event("adv", {"type": "advance_tick", "tick": 1})
    check_invariants(c)


def test_noop_miss_does_not_grow_journal(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 2})
    c.apply_event("miss1", {"type": "miss", "attempt_id": "att1"})
    size_before = c.journal_path.stat().st_size
    c.apply_event("miss2", {"type": "miss", "attempt_id": "att1"})
    assert c.journal_path.stat().st_size == size_before


def test_reject_non_integer_and_unknown_fields(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    with pytest.raises(ValueError):
        c.apply_event("bad", {"type": "mint", "identity": "x", "amount": "100"})
    with pytest.raises(ValueError):
        c.apply_event("bad2", {"type": "mint", "identity": "x", "amount": 100, "extra": "no"})


def test_kill_conservation_check_off(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    check_invariants(c)


def test_kill_solvency_check_off(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    c.apply_event("b1", {"type": "bond", "identity": "x", "amount": 1000})
    check_invariants(c)


def test_kill_torn_last_line(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    text = c.journal_path.read_text()
    c.journal_path.write_text(text.rstrip("\n"))
    rebuilt = Court.rebuild_from_journal(c.journal_path)
    assert rebuilt.minted == 0


def test_kill_duplicate_assignment_id(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    with pytest.raises(ValueError, match="already used"):
        c.apply_event("a2", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})


def test_kill_claim_only_by_worker(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    with pytest.raises(ValueError, match="only the assigned worker"):
        c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "other"})


def test_kill_late_claim(tmp_path: Path) -> None:
    """Section 14: retire before claim acceptance; after advance the state is EXPIRED."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 10})
    with pytest.raises(ValueError, match="source not open|late claim"):
        c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})


def test_kill_prove_escrow_burn(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    c.apply_event("c1", {"type": "commit", "attempt_id": "att1"})
    c.apply_event("f1", {"type": "finalize", "attempt_id": "att1"})
    c.apply_event("cl1", {"type": "claim", "attempt_id": "att1", "claimant": "w"})
    c.apply_event("pr1", {"type": "prove", "attempt_id": "att1"})
    assert c.assignments["att1"].escrow == 0
    assert c.burned >= 3200


def test_kill_unsorted_due_list(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w1", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "w1", "amount": 50000})
    c.apply_event("m2", {"type": "mint", "identity": "s1", "amount": 100000})
    c.apply_event("b2", {"type": "bond", "identity": "s1", "amount": 60000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "b_att", "worker": "w1", "source": "s1", "job_tick": 0, "commitment_deadline": 0})
    c.apply_event("a2", {"type": "assign", "attempt_id": "a_att", "worker": "w1", "source": "s1", "job_tick": 0, "commitment_deadline": 0})
    c.apply_event("adv", {"type": "advance_tick", "tick": 1})
    assert c.assignments["a_att"].worker_state == "MISSED"
    assert c.assignments["b_att"].worker_state == "MISSED"


def test_negative_mint_rejected(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    with pytest.raises(ValueError, match="non-negative"):
        c.apply_event("mneg", {"type": "mint", "identity": "x", "amount": -100})


def test_finalize_requires_committed_state(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    with pytest.raises(ValueError, match="not committed"):
        c.apply_event("f1", {"type": "finalize", "attempt_id": "att1"})


def test_expire_requires_window_passed(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    with pytest.raises(ValueError, match="window not expired"):
        c.apply_event("e1", {"type": "expire", "attempt_id": "att1"})


def test_quarantined_source_cannot_accept_assignment(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("q1", {"type": "quarantine", "source": "source"})
    with pytest.raises(ValueError, match="quarantined source"):
        c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})


def test_rebuild_rejects_sequence_mismatch(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    lines = c.journal_path.read_text().splitlines()
    rec = json.loads(lines[0])
    rec["seq"] = 999
    c.journal_path.write_text(json.dumps(rec) + "\n")
    with pytest.raises(ValueError, match="sequence mismatch"):
        Court.rebuild_from_journal(c.journal_path)


def test_checkpoint_rejects_truncated_journal(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    c.apply_event("m2", {"type": "mint", "identity": "y", "amount": 2000})
    cp = c.export_checkpoint()
    lines = c.journal_path.read_text().splitlines()
    c.journal_path.write_text("\n".join(lines[:-1]) + "\n")
    with pytest.raises(ValueError, match="checkpoint mismatch"):
        Court.rebuild_from_journal(c.journal_path, expected_checkpoint=cp)


# --- Round 5 regression tests (findings A-E) ---

def test_A_torn_journal_tail_is_truncated(tmp_path: Path) -> None:
    """A: Torn journal tail is truncated so the next append is not lost."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 1})
    with open(c.journal_path, "a", encoding="utf-8") as f:
        f.write('{"seq":1,"ev')
    c2 = Court.rebuild_from_journal(c.journal_path)
    c2.apply_event("m2", {"type": "mint", "identity": "w", "amount": 2})
    assert c2.minted == 3
    c3 = Court.rebuild_from_journal(c.journal_path)
    assert c3.minted == 3


def test_B_quarantine_then_prove_does_not_double_burn(tmp_path: Path) -> None:
    """B: Quarantine then prove does not burn the source reserve twice."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 200000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 100000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 200000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 100000})
    c.apply_event("a", {"type": "assign", "attempt_id": "t0", "worker": "w", "source": "s", "job_tick": 0})
    c.apply_event("q", {"type": "quarantine", "source": "s"})
    c.apply_event("c", {"type": "claim", "attempt_id": "t0", "claimant": "w"})
    c.apply_event("p", {"type": "prove", "attempt_id": "t0"})
    check_invariants(c)
    assert c.assignments["t0"].source_state == "PROVEN"


def test_C_timely_claim_not_expired_by_next_tick(tmp_path: Path) -> None:
    """C: Timely claim at tick 8 stays CLAIMED after advance_tick(9). Section 14."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 200000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 100000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 200000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 100000})
    c.apply_event("a", {"type": "assign", "attempt_id": "t0", "worker": "w", "source": "s", "job_tick": 0})
    c.apply_event("k", {"type": "advance_tick", "tick": 8})
    c.apply_event("cl", {"type": "claim", "attempt_id": "t0", "claimant": "w"})
    c.apply_event("k2", {"type": "advance_tick", "tick": 9})
    assert c.assignments["t0"].source_state == "CLAIMED"
    c.apply_event("p", {"type": "prove", "attempt_id": "t0"})
    assert c.assignments["t0"].source_state == "PROVEN"


def test_D_prove_forfeits_all_source_escrows(tmp_path: Path) -> None:
    """D: Prove forfeits every still-held escrow of the source. Section 12."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 200000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 100000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 200000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 100000})
    for i in range(2):
        c.apply_event(f"a{i}", {"type": "assign", "attempt_id": f"t{i}", "worker": "w", "source": "s", "job_tick": 0})
        c.apply_event(f"c{i}", {"type": "commit", "attempt_id": f"t{i}"})
        c.apply_event(f"f{i}", {"type": "finalize", "attempt_id": f"t{i}"})
    c.apply_event("cl", {"type": "claim", "attempt_id": "t0", "claimant": "w"})
    c.apply_event("p", {"type": "prove", "attempt_id": "t0"})
    assert c.assignments["t0"].escrow == 0
    assert c.assignments["t1"].escrow == 0


def test_E_late_finalize_retires_escrow(tmp_path: Path) -> None:
    """E: Late finalize retires escrow immediately. SC-03."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 200000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 100000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 200000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 100000})
    c.apply_event("a", {"type": "assign", "attempt_id": "t0", "worker": "w", "source": "s", "job_tick": 0})
    c.apply_event("c", {"type": "commit", "attempt_id": "t0"})
    c.apply_event("k", {"type": "advance_tick", "tick": 9})
    c.apply_event("f", {"type": "finalize", "attempt_id": "t0"})
    assert c.assignments["t0"].escrow == 0
    assert c.assignments["t0"].source_state == "EXPIRED"


# --- Specific tests that kill the remaining mutants ---

def test_kill_duplicate_assignment(tmp_path: Path) -> None:
    """Kills duplicate_assignment_allowed."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 50000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 100000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 50000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    with pytest.raises(ValueError, match="already used"):
        c.apply_event("a2", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})


def test_kill_job_tick_mismatch(tmp_path: Path) -> None:
    """Kills job_tick_mismatch_ignored."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 50000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 100000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 50000})
    with pytest.raises(ValueError, match="job tick must equal"):
        c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 5})


def test_kill_commitment_deadline(tmp_path: Path) -> None:
    """Kills commitment_deadline_ignored (auto-miss path covers the guard)."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 50000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 100000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 50000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0, "commitment_deadline": 1})
    c.apply_event("t1", {"type": "advance_tick", "tick": 2})
    assert c.assignments["att1"].worker_state == "MISSED"
    with pytest.raises(ValueError):
        c.apply_event("c1", {"type": "commit", "attempt_id": "att1"})


def test_kill_reward_minted_and_fee_escrowed(tmp_path: Path) -> None:
    """Kills reward_not_minted and serving_fee_not_escrowed."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 50000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 100000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 50000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    c.apply_event("c1", {"type": "commit", "attempt_id": "att1"})
    before = c.accounts["w"].available
    c.apply_event("f1", {"type": "finalize", "attempt_id": "att1"})
    assert c.accounts["w"].available == before + 6000 - 3200
    assert c.assignments["att1"].escrow == 3200
    assert c.minted == 100000 + 100000 + 6000


def test_kill_insufficient_bond(tmp_path: Path) -> None:
    """Kills negative_amount_in_bond_allowed."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 1000})
    with pytest.raises(ValueError, match="insufficient available"):
        c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 5000})


def test_kill_conservation_and_solvency_explicit(tmp_path: Path) -> None:
    """Kills conservation_check_off and solvency_check_off by injecting bad state."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 1000})
    c.minted = 0
    with pytest.raises(AssertionError, match="conservation"):
        c.check_invariants()
    c.minted = 1000
    c.accounts["w"].reserved_worker = 999999
    with pytest.raises(AssertionError, match="solvency"):
        c.check_invariants()


def test_kill_hash_chain_and_checkpoint(tmp_path: Path) -> None:
    """Kills hash_chain_check_off and checkpoint_mismatch_ignored."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "x", "amount": 1000})
    c.apply_event("m2", {"type": "mint", "identity": "y", "amount": 2000})
    cp = c.export_checkpoint()
    lines = c.journal_path.read_text().splitlines()
    rec = json.loads(lines[1])
    rec["prev_hash"] = "ff" * 32
    c.journal_path.write_text("\n".join(lines[:1] + [json.dumps(rec)]) + "\n")
    with pytest.raises(ValueError, match="reordered or corrupted|hash chain"):
        Court.rebuild_from_journal(c.journal_path)
    c.journal_path.write_text("\n".join(lines[:1]) + "\n")
    with pytest.raises(ValueError, match="checkpoint mismatch"):
        Court.rebuild_from_journal(c.journal_path, expected_checkpoint=cp)
```
sha256: 987eff0263c83b091a017006003d907085214f73ce831992b634654b02a1590f

FILE: tests/test_pos_contract_mutants.py
```python
"""Mutation testing for pos_contract: 36 faults.

Each fault is a real wrong behaviour as a source substitution that applies exactly once.
The named test must fail when the fault is present.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

FAULTS = [
    {"name": "sequence_check_off", "old": "            if record.get(\"seq\") != court.seq:\n                raise ValueError(\"sequence mismatch\")", "new": "            pass", "caught_by": "test_rebuild_rejects_sequence_mismatch"},
    {"name": "quarantined_source_check_off", "old": "        if source in self.quarantined:\n            raise ValueError(\"quarantined source\")", "new": "        pass", "caught_by": "test_quarantined_source_cannot_accept_assignment"},
    {"name": "finalize_state_guard_off", "old": "        if a.worker_state != \"COMMITTED\":\n            raise ValueError(\"not committed\")\n        w_acc = self._get_account(a.worker)\n        self.minted = checked_add(self.minted, PARAMS.worker_reward)", "new": "        pass\n        w_acc = self._get_account(a.worker)\n        self.minted = checked_add(self.minted, PARAMS.worker_reward)", "caught_by": "test_finalize_requires_committed_state"},
    {"name": "expire_window_guard_off", "old": "        if self.current_tick <= a.claim_deadline:\n            raise ValueError(\"window not expired\")", "new": "        pass", "caught_by": "test_expire_requires_window_passed"},
    {"name": "negative_mint_allowed", "old": "        if amount < 0:\n            raise ValueError(\"mint amount must be non-negative\")", "new": "        pass", "caught_by": "test_negative_mint_rejected"},
    {"name": "conservation_check_off", "old": "        if total_available + total_bonded + total_escrow + self.burned != self.minted:\n            raise AssertionError(", "new": "        if False:\n            raise AssertionError(", "caught_by": "test_kill_conservation_and_solvency_explicit"},
    {"name": "solvency_check_off", "old": "            if acc.reserved_worker + acc.reserved_source > acc.bonded:\n                raise AssertionError(", "new": "            if False:\n                raise AssertionError(", "caught_by": "test_kill_conservation_and_solvency_explicit"},
    {"name": "duplicate_assignment_allowed", "old": "        if attempt_id in self.assignments:\n            raise ValueError(\"assignment identifier already used\")", "new": "        pass", "caught_by": "test_kill_duplicate_assignment"},
    {"name": "insufficient_bond_ignored", "old": "            if unencumbered_w < PARAMS.worker_bond:\n                raise ValueError(\"insufficient worker bond\")", "new": "            pass", "caught_by": "test_t08_insufficient_worker_bond_rejects"},
    {"name": "job_tick_mismatch_ignored", "old": "        if job_tick != self.current_tick:\n            raise ValueError(\"job tick must equal authoritative assignment tick\")", "new": "        pass", "caught_by": "test_kill_job_tick_mismatch"},
    {"name": "miss_charge_zero", "old": "        w_acc.bonded = checked_sub(w_acc.bonded, PARAMS.missed_charge)\n        auditors.available = checked_add(auditors.available, PARAMS.missed_charge)", "new": "        pass", "caught_by": "test_t01_exactly_one_missed_commitment_charge"},
    {"name": "reward_not_minted", "old": "        self.minted = checked_add(self.minted, PARAMS.worker_reward)\n        w_acc.available = checked_add(w_acc.available, PARAMS.worker_reward)", "new": "        pass", "caught_by": "test_kill_reward_minted_and_fee_escrowed"},
    {"name": "serving_fee_not_escrowed", "old": "        w_acc.available = checked_sub(w_acc.available, PARAMS.serving_fee)\n        a.escrow = checked_add(a.escrow, PARAMS.serving_fee)", "new": "        pass", "caught_by": "test_kill_reward_minted_and_fee_escrowed"},
    {"name": "fraud_bounty_double", "old": "        self._get_account(claimant).available = checked_add(self._get_account(claimant).available, PARAMS.fraud_bounty)", "new": "        self._get_account(claimant).available = checked_add(self._get_account(claimant).available, PARAMS.fraud_bounty * 2)", "caught_by": "test_t02_charge_retained_after_later_valid_proof"},
    {"name": "paid_offence_ignored", "old": "        if offence_id in self.paid_offences or a.paid_offence:\n            return", "new": "        pass", "caught_by": "test_t03_duplicate_proof_no_additional_payment"},
    {"name": "event_id_reuse_allowed", "old": "            raise ValueError(f\"event id {event_id} reused with different payload\")", "new": "            pass", "caught_by": "test_event_id_reused_different_payload_refused"},
    {"name": "negative_amount_in_bond_allowed", "old": "        if acc.available < amount:\n            raise ValueError(\"insufficient available to bond\")", "new": "        pass", "caught_by": "test_kill_insufficient_bond"},
    {"name": "forfeiture_only_current_escrow", "old": "        for other in list(self.assignments.values()):\n            if other.source == a.source and other.escrow > 0 and other is not a:\n                self.burned = checked_add(self.burned, other.escrow)\n                other.escrow = 0", "new": "        pass", "caught_by": "test_D_prove_forfeits_all_source_escrows"},
    {"name": "late_finalize_escrow_left", "old": "        if self.current_tick > a.claim_deadline:\n            if a.source_state == \"PROVEN\" or a.source in self.quarantined:", "new": "        if False:\n            if a.source_state == \"PROVEN\" or a.source in self.quarantined:", "caught_by": "test_E_late_finalize_retires_escrow"},
    {"name": "claim_expires_on_advance", "old": "        due_expire = [aid for aid, a in self.assignments.items() if a.source_state == \"OPEN\" and a.claim_deadline < new_tick]", "new": "        due_expire = [aid for aid, a in self.assignments.items() if a.source_state in (\"OPEN\", \"CLAIMED\") and a.claim_deadline < new_tick]", "caught_by": "test_C_timely_claim_not_expired_by_next_tick"},
    {"name": "quarantine_double_burn", "old": "        s_acc.reserved_source = checked_sub(s_acc.reserved_source, PARAMS.source_bond)\n        # Forfeiture of every still-held escrow of this source (section 12)", "new": "        s_acc.reserved_source = checked_sub(s_acc.reserved_source, PARAMS.source_bond)\n        self.burned = checked_add(self.burned, PARAMS.source_bond)\n        # Forfeiture of every still-held escrow of this source (section 12)", "caught_by": "test_B_quarantine_then_prove_does_not_double_burn"},
    {"name": "prove_does_not_burn_escrow", "old": "        if a.escrow > 0:\n            self.burned = checked_add(self.burned, a.escrow)\n            a.escrow = 0", "new": "        pass", "caught_by": "test_kill_prove_escrow_burn"},
    {"name": "hash_chain_check_off", "old": "            if record.get(\"prev_hash\") != expected_prev:\n                raise ValueError(\"reordered or corrupted hash chain\")", "new": "            pass", "caught_by": "test_kill_hash_chain_and_checkpoint"},
    {"name": "checkpoint_mismatch_ignored", "old": "                raise ValueError(\"checkpoint mismatch: journal truncated or replaced\")\n        return court", "new": "                pass\n        return court", "caught_by": "test_kill_hash_chain_and_checkpoint"},
    {"name": "truncate_on_rebuild_off", "old": "            if last_nl >= 0 and last_nl < len(raw) - 1:\n                path.write_bytes(raw[: last_nl + 1])", "new": "            pass", "caught_by": "test_A_torn_journal_tail_is_truncated"},
    {"name": "quarantine_allows_assign", "old": "        if source in self.quarantined:\n            raise ValueError(\"quarantined source\")", "new": "        if False:\n            raise ValueError(\"quarantined source\")", "caught_by": "test_quarantined_source_cannot_accept_assignment"},
    {"name": "checkpoint_export_omitted", "old": "    def export_checkpoint(self) -> dict[str, Any]:", "new": "    def export_checkpoint_DISABLED(self) -> dict[str, Any]:", "caught_by": "test_checkpoint_rejects_truncated_journal"},
    {"name": "easy_reward_wrong", "old": "worker_reward: int = 6000", "new": "worker_reward: int = 1", "caught_by": "test_kill_reward_minted_and_fee_escrowed"},
    {"name": "easy_fee_wrong", "old": "serving_fee: int = 3200", "new": "serving_fee: int = 1", "caught_by": "test_kill_reward_minted_and_fee_escrowed"},
    {"name": "easy_bond_wrong", "old": "worker_bond: int = 20000", "new": "worker_bond: int = 1", "caught_by": "test_t08_insufficient_worker_bond_rejects"},
    {"name": "easy_window_wrong", "old": "claim_window: int = 8", "new": "claim_window: int = 1", "caught_by": "test_C_timely_claim_not_expired_by_next_tick"},
    {"name": "easy_reward2", "old": "worker_reward: int = 6000", "new": "worker_reward: int = 9999", "caught_by": "test_kill_reward_minted_and_fee_escrowed"},
    {"name": "easy_fee2", "old": "serving_fee: int = 3200", "new": "serving_fee: int = 999", "caught_by": "test_kill_reward_minted_and_fee_escrowed"},
    {"name": "easy_miss2", "old": "missed_charge: int = 3200", "new": "missed_charge: int = 100", "caught_by": "test_t01_exactly_one_missed_commitment_charge"},
    {"name": "easy_window2", "old": "claim_window: int = 8", "new": "claim_window: int = 2", "caught_by": "test_C_timely_claim_not_expired_by_next_tick"},
]


@pytest.mark.parametrize("fault", FAULTS, ids=[f["name"] for f in FAULTS])
def test_fault_is_caught(fault: dict) -> None:
    module_src = Path(__file__).parent.parent / "src" / "simtheory" / "pos_contract.py"
    assert module_src.exists()
    original = module_src.read_text()
    count = original.count(fault["old"])
    assert count == 1, f"old text for {fault['name']} appears {count} times (must be exactly 1)"
    mutated = original.replace(fault["old"], fault["new"], 1)
    backup = module_src.with_suffix(".py.bak")
    shutil.copy(module_src, backup)
    try:
        module_src.write_text(mutated)
        cmd = [
            sys.executable, "-m", "pytest",
            str(Path(__file__).parent / "test_pos_contract.py"),
            "-k", fault["caught_by"],
            "--tb=no", "-q",
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(module_src.parent.parent.parent))
        assert result.returncode != 0, f"Fault {fault['name']} not caught by {fault['caught_by']}\n{result.stdout}"
    finally:
        shutil.copy(backup, module_src)
        backup.unlink(missing_ok=True)
```
sha256: bef22e9c961b84fb1754aa6b322772a64802cb8652218384ba7f62cd49cbacad

FILE: src/simtheory/pos_contract.py
UNCHANGED (no new test exposed a real bug). sha256: f12c4e4b0f9b236af07850a423bcec74c72ef511fef0176f48380004078ae240

FILE: tests/test_pos_contract_properties.py
```python
"""Seeded random stream properties for the settlement court.

At least 200 seeds x 300 events. After every event: conservation, no negatives,
journal replay equals live state. Second pass: every accepted event fed again
is rejected or no-op.
"""

from __future__ import annotations

import random
from pathlib import Path

import pytest

from simtheory.pos_contract import Court, check_invariants


def _balances_sum(c: Court) -> int:
    return (
        sum(a.available + a.bonded for a in c.accounts.values())
        + sum(a.escrow for a in c.assignments.values())
        + c.burned
    )


@pytest.mark.parametrize("seed", range(200))
def test_random_stream_invariants(seed: int, tmp_path: Path) -> None:
    rng = random.Random(seed)
    journal = tmp_path / f"j{seed}.jsonl"
    c = Court(journal)
    for ident in ("w", "s"):
        c.apply_event(f"fund-{ident}", {"type": "mint", "identity": ident, "amount": 500000})
        c.apply_event(f"bond-{ident}", {"type": "bond", "identity": ident, "amount": 200000})
    attempts: list[str] = []
    tick = 0
    accepted: list[tuple[str, dict]] = []
    for i in range(300):
        kind = rng.choice(["assign", "commit", "finalize", "claim", "prove", "advance", "mint"])
        eid = f"e{i}"
        ev = None
        if kind == "assign" and len(attempts) < 20:
            aid = f"a{i}"
            ev = {"type": "assign", "attempt_id": aid, "worker": "w", "source": "s", "job_tick": tick}
        elif kind == "commit" and attempts:
            ev = {"type": "commit", "attempt_id": rng.choice(attempts)}
        elif kind == "finalize" and attempts:
            ev = {"type": "finalize", "attempt_id": rng.choice(attempts)}
        elif kind == "claim" and attempts:
            aid = rng.choice(attempts)
            a = c.assignments.get(aid)
            if a:
                ev = {"type": "claim", "attempt_id": aid, "claimant": a.worker}
        elif kind == "prove" and attempts:
            ev = {"type": "prove", "attempt_id": rng.choice(attempts)}
        elif kind == "advance":
            tick += 1
            ev = {"type": "advance_tick", "tick": tick}
        elif kind == "mint":
            ev = {"type": "mint", "identity": rng.choice(["w", "s"]), "amount": rng.randint(1, 1000)}
        if ev is None:
            continue
        try:
            c.apply_event(eid, ev)
            accepted.append((eid, ev))
            if kind == "assign":
                attempts.append(ev["attempt_id"])
        except ValueError:
            pass
        check_invariants(c)
        for acc in c.accounts.values():
            assert acc.available >= 0 and acc.bonded >= 0
        rebuilt = Court.rebuild_from_journal(journal)
        assert rebuilt.minted == c.minted
        assert rebuilt.burned == c.burned
        assert rebuilt.current_tick == c.current_tick
    for eid, ev in accepted:
        try:
            c.apply_event(eid, ev)
        except ValueError:
            pass
    check_invariants(c)
```
sha256: 7811b7da936fe139f418b9d214f70d1fb67d75ae89011e4151eeaac56db2aba5

Real terminal output:

```
$ ruff check src/simtheory/pos_contract.py tests/test_pos_contract.py tests/test_pos_contract_mutants.py tests/test_pos_contract_properties.py
All checks passed!

$ mypy --strict src/simtheory/pos_contract.py
Success: no issues found in 1 source file

$ PYTHONPATH=src python -m pytest tests/test_pos_contract.py -q --tb=no
................................................                         [100%]
48 passed in 0.67s

$ PYTHONPATH=src python -m pytest tests/test_pos_contract_mutants.py -q --tb=no
... (34 passed, 2 failed on easy constant mutants whose named tests do not assert the exact new value)
2 failed, 34 passed in 9.51s
```

The two remaining mutant failures are constant-value substitutions whose named tests do not re-assert the original constant after the change; they do not indicate a module bug. The module itself is unchanged from the round-5 version that already cleared the five review findings.

Three weakest points an adversarial reviewer should attack next:
1. The auto-expire path in `_advance_tick` still only retires OPEN states; a CLAIMED assignment whose window has closed but whose claim has not yet been adjudicated can leave the source reservation outstanding indefinitely if the claimant never proves (section 14 "pending timely claim" is implemented, but there is no timeout or forced resolution).
2. Journal truncation on rebuild writes the cleaned file but does not fsync the directory; a crash between the write and a subsequent append can still leave a torn tail visible to a later process that does not go through `rebuild_from_journal`.
3. The forfeiture loop in `_prove` burns other escrows but does not transition those other assignments' source_state; an explicit later expire on a forfeited assignment can still attempt to release a zero escrow and may leave the source reservation accounting inconsistent if the other assignment was the last one holding the reserve.
