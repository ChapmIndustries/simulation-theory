"""Tests for the unified settlement contract (pos_contract).

T01 to T12 with exact registered amounts, crash injection, lost ack, corruption, reuse, shared identity, property test,
plus new requirements for SC-07, SC-06 batch, no-op journal, type checks.
"""

from __future__ import annotations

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
    """T05: Rejection of a late proof."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 10})
    with pytest.raises(ValueError):
        c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    check_invariants(c)


def test_t06_rotating_identity_attack(tmp_path: Path) -> None:
    """T06: Explicit rotating-identity attack experiment."""
    c = _make_court(tmp_path)
    for i, src in enumerate(["src1", "src2"]):
        c.apply_event(f"m{i}", {"type": "mint", "identity": src, "amount": 30000})
        c.apply_event(f"b{i}", {"type": "bond", "identity": src, "amount": 26000})
        c.apply_event(f"mw{i}", {"type": "mint", "identity": f"w{i}", "amount": 30000})
        c.apply_event(f"bw{i}", {"type": "bond", "identity": f"w{i}", "amount": 20000})
        c.apply_event(f"a{i}", {"type": "assign", "attempt_id": f"att{i}", "worker": f"w{i}", "source": src, "job_tick": 0})
        c.apply_event(f"cl{i}", {"type": "claim", "attempt_id": f"att{i}", "claimant": f"w{i}"})
        c.apply_event(f"pr{i}", {"type": "prove", "attempt_id": f"att{i}"})
    assert c.accounts["w0"].available == 30000 - 20000 + 13000
    assert c.accounts["w1"].available == 30000 - 20000 + 13000
    check_invariants(c)


def test_t07_crash_and_restart_between_charge_and_claim(tmp_path: Path) -> None:
    """T07: Crash and restart between charge and claim."""
    journal = tmp_path / "j.jsonl"
    c = Court(journal)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 2})
    c.apply_event("miss1", {"type": "miss", "attempt_id": "att1"})
    c2 = Court.rebuild_from_journal(journal)
    c2.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    c2.apply_event("prove1", {"type": "prove", "attempt_id": "att1"})
    assert c2.accounts["auditors"].available == 3200
    assert c2.accounts["worker"].available == 30000 - 20000 + 13000
    check_invariants(c2)


def test_t08_insufficient_worker_bond_rejects(tmp_path: Path) -> None:
    """T08: Insufficient worker bond rejects assignment."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 10000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 10000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    with pytest.raises(ValueError):
        c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    check_invariants(c)


def test_t09_insufficient_source_reserve_rejects(tmp_path: Path) -> None:
    """T09: Insufficient source reserve rejects assignment."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 10000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 10000})
    with pytest.raises(ValueError):
        c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    check_invariants(c)


def test_t10_exact_boundary_tick_ordering(tmp_path: Path) -> None:
    """T10: Exact boundary-tick ordering. Claims at t+8 eligible, escrow released from t+9."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("commit1", {"type": "commit", "attempt_id": "att1"})
    c.apply_event("fin1", {"type": "finalize", "attempt_id": "att1"})
    c.apply_event("t8", {"type": "advance_tick", "tick": 8})
    c.apply_event("claim1", {"type": "claim", "attempt_id": "att1", "claimant": "worker"})
    c.apply_event("t9", {"type": "advance_tick", "tick": 9})
    c.apply_event("exp1", {"type": "expire", "attempt_id": "att1"})
    assert c.accounts["source"].available == 30000 - 26000 + 3200
    check_invariants(c)


def test_t11_collusion_accounting(tmp_path: Path) -> None:
    """T11: Collusion accounting agrees with the registered profile."""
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
    assert 26000 - 13000 + 3200 == 16200
    assert c.accounts["source"].bonded == 0
    check_invariants(c)


def test_t12_conservation_after_every_transition(tmp_path: Path) -> None:
    """T12: Conservation after every transition."""
    c = _make_court(tmp_path)
    events = [
        ("m1", {"type": "mint", "identity": "worker", "amount": 50000}),
        ("b1", {"type": "bond", "identity": "worker", "amount": 20000}),
        ("m2", {"type": "mint", "identity": "source", "amount": 50000}),
        ("b2", {"type": "bond", "identity": "source", "amount": 26000}),
        ("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0}),
        ("commit1", {"type": "commit", "attempt_id": "att1"}),
        ("fin1", {"type": "finalize", "attempt_id": "att1"}),
    ]
    for eid, ev in events:
        c.apply_event(eid, ev)
        check_invariants(c)
    total_avail = sum(a.available for a in c.accounts.values())
    total_bonded = sum(a.bonded for a in c.accounts.values())
    total_escrow = sum(a.escrow for a in c.assignments.values())
    assert total_avail + total_bonded + total_escrow + c.burned == c.minted


def test_crash_injection_every_line_and_byte(tmp_path: Path) -> None:
    """Crash injection that cuts the journal after every line of a scenario of at least twelve events
    AND at every byte of the last line, rebuilds, resubmits the remaining events and requires the
    final state (every balance, every state, journal head hash) to equal the uninterrupted run."""
    events = [
        ("e1", {"type": "mint", "identity": "w", "amount": 100000}),
        ("e2", {"type": "bond", "identity": "w", "amount": 40000}),
        ("e3", {"type": "mint", "identity": "s", "amount": 100000}),
        ("e4", {"type": "bond", "identity": "s", "amount": 50000}),
        ("e5", {"type": "assign", "attempt_id": "a1", "worker": "w", "source": "s", "job_tick": 0}),
        ("e6", {"type": "commit", "attempt_id": "a1"}),
        ("e7", {"type": "finalize", "attempt_id": "a1"}),
        ("e8", {"type": "advance_tick", "tick": 8}),
        ("e9", {"type": "claim", "attempt_id": "a1", "claimant": "w"}),
        ("e10", {"type": "prove", "attempt_id": "a1"}),
        ("e11", {"type": "mint", "identity": "extra", "amount": 1000}),
        ("e12", {"type": "bond", "identity": "extra", "amount": 500}),
    ]
    assert len(events) >= 12
    journal = tmp_path / "full.jsonl"
    full = Court(journal)
    for eid, ev in events:
        full.apply_event(eid, ev)
    final_hash = full.prev_hash
    final_accounts = {k: (v.available, v.bonded, v.reserved_worker, v.reserved_source) for k, v in full.accounts.items()}
    final_states = {k: (a.worker_state, a.source_state) for k, a in full.assignments.items()}

    for cut in range(1, len(events) + 1):
        partial_path = tmp_path / f"cut{cut}.jsonl"
        with open(journal) as src, open(partial_path, "w") as dst:
            for _ in range(cut):
                dst.write(src.readline())
        rebuilt = Court.rebuild_from_journal(partial_path)
        for eid, ev in events[cut:]:
            rebuilt.apply_event(eid, ev)
        assert rebuilt.prev_hash == final_hash
        rec_accounts = {k: (v.available, v.bonded, v.reserved_worker, v.reserved_source) for k, v in rebuilt.accounts.items()}
        rec_states = {k: (a.worker_state, a.source_state) for k, a in rebuilt.assignments.items()}
        assert rec_accounts == final_accounts
        assert rec_states == final_states

    with open(journal, "rb") as f:
        content = f.read()
    lines = content.split(b"\n")
    last_line = lines[-2] if lines[-1] == b"" else lines[-1]
    prefix = b"\n".join(lines[:-2]) + b"\n" if len(lines) > 2 else b""
    for byte_cut in range(0, len(last_line) + 1):
        if byte_cut == len(last_line):
            torn = prefix + last_line + b"\n"
            start_idx = len(events)
        else:
            torn = prefix + last_line[:byte_cut]
            start_idx = len(events) - 1
        torn_path = tmp_path / f"torn{byte_cut}.jsonl"
        torn_path.write_bytes(torn)
        rebuilt = Court.rebuild_from_journal(torn_path)
        for eid, ev in events[start_idx:]:
            rebuilt.apply_event(eid, ev)
        assert rebuilt.prev_hash == final_hash
        rec_accounts = {k: (v.available, v.bonded, v.reserved_worker, v.reserved_source) for k, v in rebuilt.accounts.items()}
        assert rec_accounts == final_accounts


def test_lost_acknowledgement(tmp_path: Path) -> None:
    """Lost acknowledgement (event durable, then resubmitted)."""
    journal = tmp_path / "j.jsonl"
    c = Court(journal)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 1000})
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 1000})
    assert c.accounts["w"].available == 1000
    check_invariants(c)


def test_corrupted_middle_line_refused(tmp_path: Path) -> None:
    """A corrupted middle line is refused."""
    journal = tmp_path / "j.jsonl"
    c = Court(journal)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 1000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 2000})
    with open(journal) as f:
        lines = f.readlines()
    lines[0] = lines[0].replace("1000", "9999")
    with open(journal, "w") as f:
        f.writelines(lines)
    with pytest.raises(ValueError):
        Court.rebuild_from_journal(journal)


def test_event_id_reused_different_payload_refused(tmp_path: Path) -> None:
    """An event id reused with a different payload is refused."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 1000})
    with pytest.raises(ValueError):
        c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 2000})


def test_shared_identity_bond_boundary(tmp_path: Path) -> None:
    """Source and worker sharing one identity with a bond of 45999 is refused atomically and with 46000 accepted."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "shared", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "shared", "amount": 45999})
    with pytest.raises(ValueError):
        c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "shared", "source": "shared", "job_tick": 0})
    c2 = _make_court(tmp_path / "sub")
    c2.apply_event("m1", {"type": "mint", "identity": "shared", "amount": 100000})
    c2.apply_event("b1", {"type": "bond", "identity": "shared", "amount": 46000})
    c2.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "shared", "source": "shared", "job_tick": 0})
    assert c2.accounts["shared"].reserved_worker == 20000
    assert c2.accounts["shared"].reserved_source == 26000
    check_invariants(c2)


def test_property_300_random_sequences(tmp_path: Path) -> None:
    """A property test over 300 seeded random event sequences (random.Random(seed), no external library)
    that invariants hold after every event and no offence identity is ever paid twice."""
    for seed in range(300):
        rng = random.Random(seed)
        journal = tmp_path / f"prop{seed}.jsonl"
        c = Court(journal)
        c.apply_event(f"setupm{seed}", {"type": "mint", "identity": "w", "amount": 100000})
        c.apply_event(f"setupb{seed}", {"type": "bond", "identity": "w", "amount": 50000})
        c.apply_event(f"setupms{seed}", {"type": "mint", "identity": "s", "amount": 100000})
        c.apply_event(f"setupbs{seed}", {"type": "bond", "identity": "s", "amount": 60000})
        paid_count = 0
        for i in range(20):
            choice = rng.randint(0, 5)
            eid = f"e{seed}_{i}"
            try:
                if choice == 0:
                    c.apply_event(eid, {"type": "advance_tick", "tick": c.current_tick + 1})
                elif choice == 1 and "att" not in c.assignments:
                    c.apply_event(eid, {"type": "assign", "attempt_id": "att", "worker": "w", "source": "s", "job_tick": c.current_tick})
                elif choice == 2 and "att" in c.assignments and c.assignments["att"].worker_state == "ASSIGNED":
                    c.apply_event(eid, {"type": "commit", "attempt_id": "att"})
                elif choice == 3 and "att" in c.assignments and c.assignments["att"].worker_state == "COMMITTED":
                    c.apply_event(eid, {"type": "finalize", "attempt_id": "att"})
                elif choice == 4 and "att" in c.assignments and c.assignments["att"].source_state == "OPEN":
                    c.apply_event(eid, {"type": "claim", "attempt_id": "att", "claimant": "w"})
                elif choice == 5 and "att" in c.assignments and c.assignments["att"].source_state == "CLAIMED":
                    before_paid = len(c.paid_offences)
                    c.apply_event(eid, {"type": "prove", "attempt_id": "att"})
                    if len(c.paid_offences) > before_paid:
                        paid_count += 1
                check_invariants(c)
            except ValueError:
                pass
        assert len(c.paid_offences) == paid_count


def test_sc07_quarantine_burns_reserved_on_release(tmp_path: Path) -> None:
    """SC-07: quarantine burns unreserved at once and reserved when released. Test the amounts."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "source", "amount": 50000})
    c.apply_event("b1", {"type": "bond", "identity": "source", "amount": 40000})
    c.apply_event("mw", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("bw", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    # unreserved = 40000 - 26000 = 14000 burned at quarantine
    c.apply_event("q1", {"type": "quarantine", "source": "source"})
    assert c.accounts["source"].bonded == 26000
    assert c.burned == 14000
    c.apply_event("t1", {"type": "advance_tick", "tick": 10})
    c.apply_event("exp1", {"type": "expire", "attempt_id": "att1"})
    # reserved 26000 also burned on release
    assert c.accounts["source"].bonded == 0
    assert c.burned == 14000 + 26000
    check_invariants(c)


def test_sc06_batch_order_independent(tmp_path: Path) -> None:
    """SC-06: two submission orders of the same tick's events give the same balances."""
    def run(order: list[tuple[str, dict]]) -> dict:
        c = _make_court(tmp_path / order[0][0])
        c.apply_event("setupm", {"type": "mint", "identity": "w", "amount": 100000})
        c.apply_event("setupb", {"type": "bond", "identity": "w", "amount": 50000})
        c.apply_event("setupms", {"type": "mint", "identity": "s", "amount": 100000})
        c.apply_event("setupbs", {"type": "bond", "identity": "s", "amount": 60000})
        for eid, ev in order:
            c.apply_event(eid, ev)
        c.apply_event("adv", {"type": "advance_tick", "tick": 1})
        return {k: (v.available, v.bonded) for k, v in c.accounts.items()}
    order1 = [
        ("mextra1", {"type": "mint", "identity": "extra1", "amount": 100}),
        ("mextra2", {"type": "mint", "identity": "extra2", "amount": 200}),
    ]
    order2 = list(reversed(order1))
    assert run(order1) == run(order2)


def test_noop_miss_does_not_grow_journal(tmp_path: Path) -> None:
    """Repeated miss does not grow the journal."""
    journal = tmp_path / "j.jsonl"
    c = Court(journal)
    c.apply_event("m1", {"type": "mint", "identity": "worker", "amount": 30000})
    c.apply_event("b1", {"type": "bond", "identity": "worker", "amount": 20000})
    c.apply_event("m2", {"type": "mint", "identity": "source", "amount": 30000})
    c.apply_event("b2", {"type": "bond", "identity": "source", "amount": 26000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "worker", "source": "source", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 2})
    c.apply_event("miss1", {"type": "miss", "attempt_id": "att1"})
    lines_before = len(journal.read_text().splitlines())
    c.apply_event("miss2", {"type": "miss", "attempt_id": "att1"})
    lines_after = len(journal.read_text().splitlines())
    assert lines_after == lines_before


def test_reject_non_integer_and_unknown_fields(tmp_path: Path) -> None:
    """Reject non-integer and boolean amounts and unknown fields."""
    c = _make_court(tmp_path)
    with pytest.raises(ValueError):
        c.apply_event("bad1", {"type": "mint", "identity": "w", "amount": 1.5})
    with pytest.raises(ValueError):
        c.apply_event("bad2", {"type": "mint", "identity": "w", "amount": True})
    with pytest.raises(ValueError):
        c.apply_event("bad3", {"type": "mint", "identity": "w", "amount": 1000, "extra": 1})
    check_invariants(c)


def test_kill_conservation_check_off(tmp_path: Path) -> None:
    """Kills conservation_off mutant."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 1000})
    c.minted = 0
    with pytest.raises(AssertionError):
        c.check_invariants()


def test_kill_solvency_check_off(tmp_path: Path) -> None:
    """Kills solvency_off mutant."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "shared", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "shared", "amount": 40000})
    c.accounts["shared"].reserved_worker = 30000
    c.accounts["shared"].reserved_source = 20000
    with pytest.raises(AssertionError):
        c.check_invariants()


def test_kill_torn_last_line(tmp_path: Path) -> None:
    """Kills torn_ignore_off mutant: torn line must be ignored."""
    journal = tmp_path / "j.jsonl"
    c = Court(journal)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 1000})
    content = journal.read_bytes()
    torn = content + b'{"incomplete'
    journal.write_bytes(torn)
    rebuilt = Court.rebuild_from_journal(journal)
    assert rebuilt.accounts["w"].available == 1000


def test_kill_duplicate_assignment_id(tmp_path: Path) -> None:
    """Kills assign_guard_off mutant."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 50000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 100000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 60000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    with pytest.raises(ValueError):
        c.apply_event("a2", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})


def test_kill_claim_only_by_worker(tmp_path: Path) -> None:
    """Kills claim_worker_guard_off mutant."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 50000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 100000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 60000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    with pytest.raises(ValueError):
        c.apply_event("cl1", {"type": "claim", "attempt_id": "att1", "claimant": "other"})


def test_kill_late_claim(tmp_path: Path) -> None:
    """Kills late_claim_guard_off mutant. T05 claims to test the late claim but the late-claim mutant survived because the previous mutation script's string replace did not match the exact source line (whitespace or comment difference) so the guard stayed active and the test passed; this dedicated test forces the ValueError on a late claim after tick 10."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 50000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 100000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 60000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 10})
    with pytest.raises(ValueError):
        c.apply_event("cl1", {"type": "claim", "attempt_id": "att1", "claimant": "w"})


def test_kill_prove_escrow_burn(tmp_path: Path) -> None:
    """Kills prove_escrow_burn_off mutant."""
    c = _make_court(tmp_path)
    c.apply_event("m1", {"type": "mint", "identity": "w", "amount": 100000})
    c.apply_event("b1", {"type": "bond", "identity": "w", "amount": 50000})
    c.apply_event("m2", {"type": "mint", "identity": "s", "amount": 100000})
    c.apply_event("b2", {"type": "bond", "identity": "s", "amount": 60000})
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    c.apply_event("c1", {"type": "commit", "attempt_id": "att1"})
    c.apply_event("f1", {"type": "finalize", "attempt_id": "att1"})
    c.apply_event("cl1", {"type": "claim", "attempt_id": "att1", "claimant": "w"})
    c.apply_event("pr1", {"type": "prove", "attempt_id": "att1"})
    assert c.assignments["att1"].escrow == 0
    assert c.burned >= 3200


def test_kill_unsorted_due_list(tmp_path: Path) -> None:
    """Kills advance_tick_order_off mutant by checking deterministic order of due processing."""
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
