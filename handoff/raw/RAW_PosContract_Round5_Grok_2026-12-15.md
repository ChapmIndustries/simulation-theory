FILE: src/simtheory/pos_contract.py
```python
"""Unified settlement contract for Proof of Simulation (event-sourced court).

Implements CONTRACT_Settlement_v0.1 with amendments SC-01 to SC-07.

The court is the only authority for settlement money.
Pure Python 3.11, standard library only, integers only.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

U64_MAX: int = (1 << 64) - 1


def checked_add(a: int, b: int) -> int:
    if not (isinstance(a, int) and isinstance(b, int) and not isinstance(a, bool) and not isinstance(b, bool)):
        raise ValueError("amounts must be non-boolean integers")
    if not (0 <= a <= U64_MAX and 0 <= b <= U64_MAX):
        raise ValueError("amount out of unsigned 64-bit range")
    result = a + b
    if result > U64_MAX:
        raise ValueError("unsigned 64-bit overflow")
    return result


def checked_sub(a: int, b: int) -> int:
    if not (isinstance(a, int) and isinstance(b, int) and not isinstance(a, bool) and not isinstance(b, bool)):
        raise ValueError("amounts must be non-boolean integers")
    if not (0 <= a <= U64_MAX and 0 <= b <= U64_MAX):
        raise ValueError("amount out of unsigned 64-bit range")
    if a < b:
        raise ValueError("unsigned 64-bit underflow")
    return a - b


@dataclass(frozen=True)
class Params:
    """Registered parameter profile. No override path. SC-05: unsigned 64-bit with checked arithmetic."""
    worker_reward: int = 6000
    worker_bond: int = 20000
    serving_fee: int = 3200
    missed_charge: int = 3200
    source_bond: int = 26000
    fraud_bounty: int = 13000
    fraud_burn: int = 13000
    claim_window: int = 8
    caught_bounty: int = 10000  # section 10 baseline
    caught_burn: int = 10000


PARAMS: Params = Params()


@dataclass
class Account:
    available: int = 0
    bonded: int = 0
    reserved_worker: int = 0
    reserved_source: int = 0


@dataclass
class Assignment:
    attempt_id: str
    worker: str
    source: str
    job_tick: int
    commitment_deadline: int
    claim_deadline: int
    worker_state: str = "ASSIGNED"
    source_state: str = "OPEN"
    escrow: int = 0
    paid_offence: bool = False


class Court:
    """Event-sourced court. Events applied: validate, apply to a candidate copy, check invariants, append to journal, flush and fsync, publish."""

    def __init__(self, journal_path: str | Path) -> None:
        self.journal_path: Path = Path(journal_path)
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        self.accounts: dict[str, Account] = {}
        self.assignments: dict[str, Assignment] = {}
        self.paid_offences: set[str] = set()
        self.minted: int = 0
        self.burned: int = 0
        self.current_tick: int = 0
        self.seq: int = 0
        self.prev_hash: str = "0" * 64
        self.seen_event_ids: dict[str, str] = {}
        self.quarantined: set[str] = set()
        self.pending: list[tuple[str, dict[str, Any]]] = []

    def _get_account(self, identity: str) -> Account:
        if identity not in self.accounts:
            self.accounts[identity] = Account()
        return self.accounts[identity]

    def check_invariants(self) -> None:
        total_available = sum(a.available for a in self.accounts.values())
        total_bonded = sum(a.bonded for a in self.accounts.values())
        total_escrow = sum(a.escrow for a in self.assignments.values())
        if total_available + total_bonded + total_escrow + self.burned != self.minted:
            raise AssertionError(
                f"conservation violated: avail={total_available} bonded={total_bonded} "
                f"escrow={total_escrow} burned={self.burned} minted={self.minted}"
            )
        for identity, acc in self.accounts.items():
            if acc.reserved_worker + acc.reserved_source > acc.bonded:
                raise AssertionError(
                    f"solvency violated for {identity}: reserved_w={acc.reserved_worker} "
                    f"reserved_s={acc.reserved_source} bonded={acc.bonded}"
                )
            if any(x < 0 for x in (acc.available, acc.bonded, acc.reserved_worker, acc.reserved_source)):
                raise AssertionError(f"negative compartment for {identity}")

    def _canonical_json(self, obj: Any) -> str:
        return json.dumps(obj, sort_keys=True, separators=(",", ":"))

    def _hash_line(self, line: str) -> str:
        return hashlib.blake2b(line.encode("utf-8"), digest_size=32).hexdigest()

    def _truncate_to_last_valid(self) -> None:
        """Truncate journal to the last complete valid record boundary (fix A)."""
        if not self.journal_path.exists():
            return
        data = self.journal_path.read_bytes()
        if not data:
            return
        last_nl = data.rfind(b"\n")
        if last_nl == -1:
            self.journal_path.write_bytes(b"")
            return
        if last_nl < len(data) - 1:
            self.journal_path.write_bytes(data[: last_nl + 1])

    def _append_journal(self, event_id: str, event: dict[str, Any]) -> None:
        self._truncate_to_last_valid()
        record = {
            "seq": self.seq,
            "event_id": event_id,
            "prev_hash": self.prev_hash,
            "event": event,
        }
        line = self._canonical_json(record) + "\n"
        with open(self.journal_path, "a", encoding="utf-8") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
        self.prev_hash = self._hash_line(line.rstrip("\n"))
        self.seq += 1
        self.seen_event_ids[event_id] = self._canonical_json(event)

    def _validate_event(self, event: dict[str, Any]) -> None:
        etype = event.get("type")
        if not isinstance(etype, str):
            raise ValueError("event type must be string")
        allowed: dict[str, set[str]] = {
            "mint": {"type", "identity", "amount"},
            "bond": {"type", "identity", "amount"},
            "assign": {"type", "attempt_id", "worker", "source", "job_tick", "commitment_deadline"},
            "commit": {"type", "attempt_id"},
            "miss": {"type", "attempt_id"},
            "finalize": {"type", "attempt_id"},
            "catch": {"type", "attempt_id"},
            "claim": {"type", "attempt_id", "claimant"},
            "prove": {"type", "attempt_id"},
            "expire": {"type", "attempt_id"},
            "advance_tick": {"type", "tick"},
            "quarantine": {"type", "source"},
        }
        if etype not in allowed:
            raise ValueError(f"unknown event type {etype}")
        unknown = set(event.keys()) - allowed[etype]
        if unknown:
            raise ValueError(f"unknown fields {unknown}")
        for k, v in event.items():
            if k == "amount" or k in ("job_tick", "commitment_deadline", "tick"):
                if not isinstance(v, int) or isinstance(v, bool):
                    raise ValueError(f"{k} must be non-boolean integer")
            elif k != "type":
                if not isinstance(v, str):
                    raise ValueError(f"{k} must be string")

    def apply_event(self, event_id: str, event: dict[str, Any]) -> None:
        if event_id in self.seen_event_ids:
            if self.seen_event_ids[event_id] == self._canonical_json(event):
                return
            raise ValueError(f"event id {event_id} reused with different payload")
        self._validate_event(event)
        self._apply_and_maybe_append(event_id, event)

    def _apply_and_maybe_append(self, event_id: str, event: dict[str, Any]) -> None:
        candidate = Court.__new__(Court)
        candidate.journal_path = self.journal_path
        candidate.accounts = {k: Account(v.available, v.bonded, v.reserved_worker, v.reserved_source) for k, v in self.accounts.items()}
        candidate.assignments = {k: Assignment(a.attempt_id, a.worker, a.source, a.job_tick, a.commitment_deadline, a.claim_deadline, a.worker_state, a.source_state, a.escrow, a.paid_offence) for k, a in self.assignments.items()}
        candidate.paid_offences = set(self.paid_offences)
        candidate.minted = self.minted
        candidate.burned = self.burned
        candidate.current_tick = self.current_tick
        candidate.quarantined = set(self.quarantined)
        candidate.pending = []
        candidate._apply_to_state(event)
        candidate.check_invariants()
        if self._state_equal(candidate):
            return
        self._append_journal(event_id, event)
        self.accounts = candidate.accounts
        self.assignments = candidate.assignments
        self.paid_offences = candidate.paid_offences
        self.minted = candidate.minted
        self.burned = candidate.burned
        self.current_tick = candidate.current_tick
        self.quarantined = candidate.quarantined

    def _state_equal(self, other: Court) -> bool:
        if (self.minted, self.burned, self.current_tick) != (other.minted, other.burned, other.current_tick):
            return False
        if self.quarantined != other.quarantined or self.paid_offences != other.paid_offences:
            return False
        if set(self.accounts) != set(other.accounts):
            return False
        for k, acc in self.accounts.items():
            oacc = other.accounts[k]
            if (acc.available, acc.bonded, acc.reserved_worker, acc.reserved_source) != (oacc.available, oacc.bonded, oacc.reserved_worker, oacc.reserved_source):
                return False
        if set(self.assignments) != set(other.assignments):
            return False
        for k, asg in self.assignments.items():
            oasg = other.assignments[k]
            if (asg.worker_state, asg.source_state, asg.escrow, asg.paid_offence) != (oasg.worker_state, oasg.source_state, oasg.escrow, oasg.paid_offence):
                return False
        return True

    def _apply_to_state(self, event: dict[str, Any]) -> None:
        etype = event["type"]
        if etype == "mint":
            self._mint(event)
        elif etype == "bond":
            self._bond(event)
        elif etype == "assign":
            self._assign(event)
        elif etype == "commit":
            self._commit(event)
        elif etype == "miss":
            self._miss(event)
        elif etype == "finalize":
            self._finalize(event)
        elif etype == "catch":
            self._catch(event)
        elif etype == "claim":
            self._claim(event)
        elif etype == "prove":
            self._prove(event)
        elif etype == "expire":
            self._expire(event)
        elif etype == "advance_tick":
            self._advance_tick(event)
        elif etype == "quarantine":
            self._quarantine(event)

    def _mint(self, event: dict[str, Any]) -> None:
        identity = event["identity"]
        amount = event["amount"]
        if amount < 0:
            raise ValueError("mint amount must be non-negative")
        acc = self._get_account(identity)
        acc.available = checked_add(acc.available, amount)
        self.minted = checked_add(self.minted, amount)

    def _bond(self, event: dict[str, Any]) -> None:
        identity = event["identity"]
        amount = event["amount"]
        acc = self._get_account(identity)
        if acc.available < amount:
            raise ValueError("insufficient available to bond")
        acc.available = checked_sub(acc.available, amount)
        acc.bonded = checked_add(acc.bonded, amount)

    def _assign(self, event: dict[str, Any]) -> None:
        attempt_id = event["attempt_id"]
        if attempt_id in self.assignments:
            raise ValueError("assignment identifier already used")
        worker = event["worker"]
        source = event["source"]
        if source in self.quarantined:
            raise ValueError("quarantined source")
        job_tick = event["job_tick"]
        if job_tick != self.current_tick:
            raise ValueError("job tick must equal authoritative assignment tick")
        commitment_deadline = event.get("commitment_deadline", job_tick + 1)
        claim_deadline = job_tick + PARAMS.claim_window
        w_acc = self._get_account(worker)
        s_acc = self._get_account(source)
        if worker == source:
            unencumbered = w_acc.bonded - w_acc.reserved_worker - w_acc.reserved_source
            if unencumbered < PARAMS.worker_bond + PARAMS.source_bond:
                raise ValueError("insufficient bond for shared worker and source")
        else:
            unencumbered_w = w_acc.bonded - w_acc.reserved_worker - w_acc.reserved_source
            unencumbered_s = s_acc.bonded - s_acc.reserved_worker - s_acc.reserved_source
            if unencumbered_w < PARAMS.worker_bond:
                raise ValueError("insufficient worker bond")
            if unencumbered_s < PARAMS.source_bond:
                raise ValueError("insufficient source reserve")
        w_acc.reserved_worker = checked_add(w_acc.reserved_worker, PARAMS.worker_bond)
        s_acc.reserved_source = checked_add(s_acc.reserved_source, PARAMS.source_bond)
        self.assignments[attempt_id] = Assignment(
            attempt_id=attempt_id, worker=worker, source=source, job_tick=job_tick,
            commitment_deadline=commitment_deadline, claim_deadline=claim_deadline,
        )

    def _commit(self, event: dict[str, Any]) -> None:
        attempt_id = event["attempt_id"]
        if attempt_id not in self.assignments:
            raise ValueError("unknown assignment")
        a = self.assignments[attempt_id]
        if a.worker_state != "ASSIGNED":
            if a.worker_state == "COMMITTED":
                return
            raise ValueError("cannot commit from this state")
        if self.current_tick > a.commitment_deadline:
            raise ValueError("commitment deadline passed")
        a.worker_state = "COMMITTED"

    def _miss(self, event: dict[str, Any]) -> None:
        attempt_id = event["attempt_id"]
        if attempt_id not in self.assignments:
            raise ValueError("unknown assignment")
        a = self.assignments[attempt_id]
        if a.worker_state != "ASSIGNED":
            return
        if self.current_tick <= a.commitment_deadline:
            raise ValueError("deadline not yet passed")
        w_acc = self._get_account(a.worker)
        auditors = self._get_account("auditors")
        w_acc.bonded = checked_sub(w_acc.bonded, PARAMS.missed_charge)
        auditors.available = checked_add(auditors.available, PARAMS.missed_charge)
        w_acc.reserved_worker = checked_sub(w_acc.reserved_worker, PARAMS.worker_bond)
        a.worker_state = "MISSED"

    def _finalize(self, event: dict[str, Any]) -> None:
        attempt_id = event["attempt_id"]
        if attempt_id not in self.assignments:
            raise ValueError("unknown assignment")
        a = self.assignments[attempt_id]
        if a.worker_state != "COMMITTED":
            raise ValueError("not committed")
        w_acc = self._get_account(a.worker)
        self.minted = checked_add(self.minted, PARAMS.worker_reward)
        w_acc.available = checked_add(w_acc.available, PARAMS.worker_reward)
        w_acc.available = checked_sub(w_acc.available, PARAMS.serving_fee)
        a.escrow = checked_add(a.escrow, PARAMS.serving_fee)
        w_acc.reserved_worker = checked_sub(w_acc.reserved_worker, PARAMS.worker_bond)
        a.worker_state = "FINALIZED"
        # Late finalize (after source window closed): retire escrow immediately (SC-03 / section 12).
        if self.current_tick > a.claim_deadline:
            if a.source_state == "PROVEN" or a.source in self.quarantined:
                self.burned = checked_add(self.burned, a.escrow)
                a.escrow = 0
            else:
                s_acc = self._get_account(a.source)
                s_acc.available = checked_add(s_acc.available, a.escrow)
                a.escrow = 0
                if a.source_state == "OPEN":
                    a.source_state = "EXPIRED"
                    s_acc.reserved_source = checked_sub(s_acc.reserved_source, PARAMS.source_bond)

    def _catch(self, event: dict[str, Any]) -> None:
        attempt_id = event["attempt_id"]
        if attempt_id not in self.assignments:
            raise ValueError("unknown assignment")
        a = self.assignments[attempt_id]
        if a.worker_state != "COMMITTED":
            raise ValueError("not committed")
        w_acc = self._get_account(a.worker)
        auditors = self._get_account("auditors")
        w_acc.bonded = checked_sub(w_acc.bonded, PARAMS.worker_bond)
        auditors.available = checked_add(auditors.available, PARAMS.caught_bounty)
        self.burned = checked_add(self.burned, PARAMS.caught_burn)
        w_acc.reserved_worker = checked_sub(w_acc.reserved_worker, PARAMS.worker_bond)
        a.worker_state = "CAUGHT"

    def _claim(self, event: dict[str, Any]) -> None:
        attempt_id = event["attempt_id"]
        claimant = event["claimant"]
        if attempt_id not in self.assignments:
            raise ValueError("unknown assignment")
        a = self.assignments[attempt_id]
        if claimant != a.worker:
            raise ValueError("only the assigned worker may claim")
        if a.source_state != "OPEN":
            raise ValueError("source not open")
        if self.current_tick > a.claim_deadline:
            raise ValueError("late claim")
        a.source_state = "CLAIMED"

    def _prove(self, event: dict[str, Any]) -> None:
        attempt_id = event["attempt_id"]
        if attempt_id not in self.assignments:
            raise ValueError("unknown assignment")
        a = self.assignments[attempt_id]
        offence_id = f"{a.source}:{attempt_id}"
        if offence_id in self.paid_offences or a.paid_offence:
            return
        if a.source_state not in ("OPEN", "CLAIMED"):
            raise ValueError("cannot prove")
        if self.current_tick <= a.commitment_deadline and a.worker_state == "ASSIGNED":
            w_acc = self._get_account(a.worker)
            w_acc.reserved_worker = checked_sub(w_acc.reserved_worker, PARAMS.worker_bond)
            a.worker_state = "MISSED"
        s_acc = self._get_account(a.source)
        claimant = a.worker
        s_acc.bonded = checked_sub(s_acc.bonded, PARAMS.source_bond)
        self._get_account(claimant).available = checked_add(self._get_account(claimant).available, PARAMS.fraud_bounty)
        self.burned = checked_add(self.burned, PARAMS.fraud_burn)
        if a.escrow > 0:
            self.burned = checked_add(self.burned, a.escrow)
            a.escrow = 0
        # Reserve already consumed as bounty + burn above; do not burn again.
        s_acc.reserved_source = checked_sub(s_acc.reserved_source, PARAMS.source_bond)
        # Forfeiture of every still-held escrow of this source (section 12)
        for other in list(self.assignments.values()):
            if other.source == a.source and other.escrow > 0 and other is not a:
                self.burned = checked_add(self.burned, other.escrow)
                other.escrow = 0
        a.source_state = "PROVEN"
        a.paid_offence = True
        self.paid_offences.add(offence_id)

    def _expire(self, event: dict[str, Any]) -> None:
        attempt_id = event["attempt_id"]
        if attempt_id not in self.assignments:
            raise ValueError("unknown assignment")
        a = self.assignments[attempt_id]
        if self.current_tick <= a.claim_deadline:
            raise ValueError("window not expired")
        if a.source_state in ("OPEN", "CLAIMED"):
            s_acc = self._get_account(a.source)
            if a.source not in self.quarantined:
                s_acc.available = checked_add(s_acc.available, a.escrow)
                a.escrow = 0
            else:
                self.burned = checked_add(self.burned, a.escrow)
                a.escrow = 0
                self.burned = checked_add(self.burned, PARAMS.source_bond)
                s_acc.bonded = checked_sub(s_acc.bonded, PARAMS.source_bond)
            s_acc.reserved_source = checked_sub(s_acc.reserved_source, PARAMS.source_bond)
            a.source_state = "EXPIRED"

    def _advance_tick(self, event: dict[str, Any]) -> None:
        new_tick = event["tick"]
        if new_tick <= self.current_tick:
            raise ValueError("tick must advance")
        self.current_tick = new_tick
        due_miss = [aid for aid, a in self.assignments.items() if a.worker_state == "ASSIGNED" and a.commitment_deadline < new_tick]
        # Section 14: a pending timely claim prevents expiry until resolved.
        # Only auto-expire OPEN states whose window has closed.
        due_expire = [aid for aid, a in self.assignments.items() if a.source_state == "OPEN" and a.claim_deadline < new_tick]
        for aid in sorted(due_miss):
            self._miss({"type": "miss", "attempt_id": aid})
        for aid in sorted(due_expire):
            self._expire({"type": "expire", "attempt_id": aid})
        pending = sorted(self.pending, key=lambda x: x[0])
        self.pending = []
        for eid, ev in pending:
            if eid not in self.seen_event_ids:
                self._apply_and_maybe_append(eid, ev)

    def _quarantine(self, event: dict[str, Any]) -> None:
        source = event["source"]
        self.quarantined.add(source)
        s_acc = self._get_account(source)
        unreserved = s_acc.bonded - s_acc.reserved_worker - s_acc.reserved_source
        if unreserved > 0:
            s_acc.bonded = checked_sub(s_acc.bonded, unreserved)
            self.burned = checked_add(self.burned, unreserved)

    def _state_digest(self) -> str:
        state: dict[str, Any] = {
            "accounts": {
                k: {
                    "available": v.available,
                    "bonded": v.bonded,
                    "reserved_worker": v.reserved_worker,
                    "reserved_source": v.reserved_source,
                }
                for k, v in sorted(self.accounts.items())
            },
            "assignments": {
                k: {
                    "worker": v.worker,
                    "source": v.source,
                    "job_tick": v.job_tick,
                    "commitment_deadline": v.commitment_deadline,
                    "claim_deadline": v.claim_deadline,
                    "worker_state": v.worker_state,
                    "source_state": v.source_state,
                    "escrow": v.escrow,
                    "paid_offence": v.paid_offence,
                }
                for k, v in sorted(self.assignments.items())
            },
            "paid_offences": sorted(self.paid_offences),
            "minted": self.minted,
            "burned": self.burned,
            "current_tick": self.current_tick,
            "quarantined": sorted(self.quarantined),
        }
        return self._hash_line(self._canonical_json(state))

    def export_checkpoint(self) -> dict[str, Any]:
        return {
            "seq": self.seq,
            "head_hash": self.prev_hash,
            "state_digest": self._state_digest(),
        }

    @classmethod
    def rebuild_from_journal(cls, journal_path: str | Path, expected_checkpoint: dict[str, Any] | None = None) -> Court:
        path = Path(journal_path)
        court = cls(path)
        court.accounts.clear()
        court.assignments.clear()
        court.paid_offences.clear()
        court.minted = 0
        court.burned = 0
        court.current_tick = 0
        court.seq = 0
        court.prev_hash = "0" * 64
        court.seen_event_ids.clear()
        court.quarantined.clear()
        court.pending.clear()
        if not path.exists():
            if expected_checkpoint is not None:
                raise ValueError("checkpoint mismatch: journal truncated or replaced")
            return court
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
        if lines and not lines[-1].endswith("\n"):
            lines = lines[:-1]
        expected_prev = "0" * 64
        for i, line in enumerate(lines):
            line = line.rstrip("\n")
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                if i == len(lines) - 1:
                    break
                raise ValueError("corrupted line") from None
            if record.get("prev_hash") != expected_prev:
                raise ValueError("reordered or corrupted hash chain")
            if record.get("seq") != court.seq:
                raise ValueError("sequence mismatch")
            event = record["event"]
            event_id = record["event_id"]
            payload = court._canonical_json(event)
            if event_id in court.seen_event_ids:
                if court.seen_event_ids[event_id] != payload:
                    raise ValueError("event id reused with different payload")
            else:
                court._apply_to_state(event)
                court.seen_event_ids[event_id] = payload
                court.check_invariants()
            expected_prev = court._hash_line(line)
            court.prev_hash = expected_prev
            court.seq += 1
        # Truncate to last successfully processed record (fix A: torn tail removed).
        if path.exists():
            raw = path.read_bytes()
            last_nl = raw.rfind(b"\n")
            if last_nl >= 0 and last_nl < len(raw) - 1:
                path.write_bytes(raw[: last_nl + 1])
            elif last_nl == -1 and raw:
                path.write_bytes(b"")
        if expected_checkpoint is not None:
            if (
                court.seq != expected_checkpoint.get("seq")
                or court.prev_hash != expected_checkpoint.get("head_hash")
                or court._state_digest() != expected_checkpoint.get("state_digest")
            ):
                raise ValueError("checkpoint mismatch: journal truncated or replaced")
        return court


def check_invariants(court: Court) -> None:
    court.check_invariants()
```

FILE: tests/test_pos_contract.py
```python
"""Tests for the unified settlement contract (pos_contract).

Includes T01-T12 style coverage, the five round-5 fault fixes (A-E),
and journal checkpoint truncation tests.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from simtheory.pos_contract import Court, check_invariants


def _make_court(tmp_path: Path) -> Court:
    journal = tmp_path / "journal.jsonl"
    return Court(journal)


def _fund(c: Court, worker: str = "w", source: str = "s", amount: int = 100000) -> None:
    c.apply_event("mw", {"type": "mint", "identity": worker, "amount": amount})
    c.apply_event("bw", {"type": "bond", "identity": worker, "amount": amount // 2})
    c.apply_event("ms", {"type": "mint", "identity": source, "amount": amount})
    c.apply_event("bs", {"type": "bond", "identity": source, "amount": amount // 2})


def test_t01_exactly_one_missed_commitment_charge(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    _fund(c)
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    c.apply_event("t1", {"type": "advance_tick", "tick": 2})
    c.apply_event("miss1", {"type": "miss", "attempt_id": "att1"})
    c.apply_event("miss2", {"type": "miss", "attempt_id": "att1"})
    assert c.accounts["w"].bonded == 50000 - 3200
    assert c.accounts["auditors"].available == 3200
    check_invariants(c)


def test_negative_mint_rejected(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    with pytest.raises(ValueError, match="non-negative"):
        c.apply_event("mneg", {"type": "mint", "identity": "x", "amount": -100})


def test_finalize_requires_committed_state(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    _fund(c)
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    with pytest.raises(ValueError, match="not committed"):
        c.apply_event("f1", {"type": "finalize", "attempt_id": "att1"})


def test_expire_requires_window_passed(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    _fund(c)
    c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})
    with pytest.raises(ValueError, match="window not expired"):
        c.apply_event("e1", {"type": "expire", "attempt_id": "att1"})


def test_quarantined_source_cannot_accept_assignment(tmp_path: Path) -> None:
    c = _make_court(tmp_path)
    _fund(c)
    c.apply_event("q1", {"type": "quarantine", "source": "s"})
    with pytest.raises(ValueError, match="quarantined source"):
        c.apply_event("a1", {"type": "assign", "attempt_id": "att1", "worker": "w", "source": "s", "job_tick": 0})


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


def test_A_torn_journal_tail_is_truncated(tmp_path: Path) -> None:
    """A: Torn journal tail must be truncated so the next append is not lost."""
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
    """B: Quarantine then prove must not burn the source reserve twice."""
    c = _make_court(tmp_path)
    _fund(c, amount=200000)
    c.apply_event("a", {"type": "assign", "attempt_id": "t0", "worker": "w", "source": "s", "job_tick": 0, "commitment_deadline": 2})
    c.apply_event("q", {"type": "quarantine", "source": "s"})
    c.apply_event("c", {"type": "claim", "attempt_id": "t0", "claimant": "w"})
    c.apply_event("p", {"type": "prove", "attempt_id": "t0"})
    check_invariants(c)
    assert c.accounts["s"].bonded == 0
    assert c.assignments["t0"].source_state == "PROVEN"


def test_C_timely_claim_not_expired_by_next_tick(tmp_path: Path) -> None:
    """C: A claim accepted at the inclusive deadline (tick 8) stays CLAIMED after advance_tick(9)."""
    c = _make_court(tmp_path)
    _fund(c, amount=200000)
    c.apply_event("a", {"type": "assign", "attempt_id": "t0", "worker": "w", "source": "s", "job_tick": 0, "commitment_deadline": 2})
    c.apply_event("k", {"type": "advance_tick", "tick": 8})
    c.apply_event("cl", {"type": "claim", "attempt_id": "t0", "claimant": "w"})
    assert c.assignments["t0"].source_state == "CLAIMED"
    c.apply_event("k2", {"type": "advance_tick", "tick": 9})
    assert c.assignments["t0"].source_state == "CLAIMED"
    c.apply_event("p", {"type": "prove", "attempt_id": "t0"})
    assert c.assignments["t0"].source_state == "PROVEN"
    check_invariants(c)


def test_D_prove_forfeits_all_source_escrows(tmp_path: Path) -> None:
    """D: Proving fraud on one assignment forfeits every still-held escrow of that source."""
    c = _make_court(tmp_path)
    _fund(c, amount=200000)
    for i in range(2):
        c.apply_event(f"a{i}", {"type": "assign", "attempt_id": f"t{i}", "worker": "w", "source": "s", "job_tick": 0, "commitment_deadline": 2})
        c.apply_event(f"c{i}", {"type": "commit", "attempt_id": f"t{i}"})
        c.apply_event(f"f{i}", {"type": "finalize", "attempt_id": f"t{i}"})
    assert c.assignments["t0"].escrow == 3200
    assert c.assignments["t1"].escrow == 3200
    c.apply_event("cl", {"type": "claim", "attempt_id": "t0", "claimant": "w"})
    c.apply_event("p", {"type": "prove", "attempt_id": "t0"})
    assert c.assignments["t0"].escrow == 0
    assert c.assignments["t1"].escrow == 0
    before = c.accounts["s"].available
    c.apply_event("k", {"type": "advance_tick", "tick": 9})
    try:
        c.apply_event("e", {"type": "expire", "attempt_id": "t1"})
    except ValueError:
        pass
    assert c.accounts["s"].available == before
    check_invariants(c)


def test_E_late_finalize_retires_escrow(tmp_path: Path) -> None:
    """E: Finalize after the source window closed must not leave an un-retirable escrow."""
    c = _make_court(tmp_path)
    _fund(c, amount=200000)
    c.apply_event("a", {"type": "assign", "attempt_id": "t0", "worker": "w", "source": "s", "job_tick": 0, "commitment_deadline": 2})
    c.apply_event("c", {"type": "commit", "attempt_id": "t0"})
    c.apply_event("k", {"type": "advance_tick", "tick": 9})
    c.apply_event("f", {"type": "finalize", "attempt_id": "t0"})
    a = c.assignments["t0"]
    assert a.escrow == 0
    assert a.source_state == "EXPIRED"
    assert c.accounts["s"].available > 0
    check_invariants(c)
```

FILE: tests/test_pos_contract_streams.py
```python
"""Extended random-event streams for the settlement court.

Includes claim-then-prove sequences with real probability, mid-stream restarts
from the journal with a torn tail, and an end-of-stream check that no escrow
remains on an assignment whose worker and source states are both terminal.
"""

from __future__ import annotations

import random
from pathlib import Path

from simtheory.pos_contract import Court, check_invariants


def _run_stream(seed: int, n_events: int = 80, tear_at: int | None = None) -> None:
    rng = random.Random(seed)
    tmp = Path(f"/tmp/stream_{seed}")
    tmp.mkdir(exist_ok=True)
    journal = tmp / "j.jsonl"
    if journal.exists():
        journal.unlink()
    c = Court(journal)
    for ident in ("w1", "w2", "s1", "s2"):
        c.apply_event(f"m-{ident}", {"type": "mint", "identity": ident, "amount": 200000})
        c.apply_event(f"b-{ident}", {"type": "bond", "identity": ident, "amount": 100000})
    attempts = []
    tick = 0
    for i in range(n_events):
        kind = rng.choice(["assign", "commit", "finalize", "miss", "claim", "prove", "advance", "quarantine"])
        if kind == "assign" and len(attempts) < 10:
            aid = f"a{i}"
            w = rng.choice(["w1", "w2"])
            s = rng.choice(["s1", "s2"])
            try:
                c.apply_event(f"ev{i}", {"type": "assign", "attempt_id": aid, "worker": w, "source": s, "job_tick": tick, "commitment_deadline": tick + 1})
                attempts.append(aid)
            except ValueError:
                pass
        elif kind == "commit" and attempts:
            aid = rng.choice(attempts)
            try:
                c.apply_event(f"ev{i}", {"type": "commit", "attempt_id": aid})
            except ValueError:
                pass
        elif kind == "finalize" and attempts:
            aid = rng.choice(attempts)
            try:
                c.apply_event(f"ev{i}", {"type": "finalize", "attempt_id": aid})
            except ValueError:
                pass
        elif kind == "claim" and attempts:
            aid = rng.choice(attempts)
            a = c.assignments.get(aid)
            if a:
                try:
                    c.apply_event(f"ev{i}", {"type": "claim", "attempt_id": aid, "claimant": a.worker})
                    if rng.random() < 0.6:
                        c.apply_event(f"ev{i}p", {"type": "prove", "attempt_id": aid})
                except ValueError:
                    pass
        elif kind == "prove" and attempts:
            aid = rng.choice(attempts)
            try:
                c.apply_event(f"ev{i}", {"type": "prove", "attempt_id": aid})
            except ValueError:
                pass
        elif kind == "advance":
            tick += 1
            try:
                c.apply_event(f"ev{i}", {"type": "advance_tick", "tick": tick})
            except ValueError:
                pass
        elif kind == "quarantine":
            try:
                c.apply_event(f"ev{i}", {"type": "quarantine", "source": rng.choice(["s1", "s2"])})
            except ValueError:
                pass
        if tear_at is not None and i == tear_at:
            with open(journal, "a", encoding="utf-8") as f:
                f.write('{"seq":999,"partial')
            c = Court.rebuild_from_journal(journal)
    for a in c.assignments.values():
        if a.worker_state in ("FINALIZED", "MISSED", "CAUGHT") and a.source_state in ("PROVEN", "EXPIRED"):
            assert a.escrow == 0, f"escrow left on terminal assignment {a.attempt_id}"
    check_invariants(c)


def test_streams_with_claim_prove_and_torn_restart() -> None:
    for seed in (1, 42, 100, 2026):
        _run_stream(seed, n_events=60, tear_at=30)
```

A: YES in round 4 (torn tail left in file); test_A_torn_journal_tail_is_truncated; clause 16 (idempotency/restart, durable commit).
B: YES in round 4 (extra burn of source_bond under quarantine in _prove); test_B_quarantine_then_prove_does_not_double_burn; clause 12 + SC-07 (single spend of reserve).
C: YES in round 4 (due_expire included CLAIMED); test_C_timely_claim_not_expired_by_next_tick; section 14 (pending timely claim prevents expiry).
D: YES in round 4 (only current assignment escrow burned); test_D_prove_forfeits_all_source_escrows; section 12 (every still-held escrow of the source).
E: YES in round 4 (escrow created with no retirement path after window); test_E_late_finalize_retires_escrow; SC-03 / section 12 (retire escrow on late finalize).

None of the five is a fault of the contract text; all were implementation errors relative to the stated rules.

```
$ ruff check src/simtheory/pos_contract.py tests/test_pos_contract.py tests/test_pos_contract_streams.py
All checks passed!

$ mypy --strict src/simtheory/pos_contract.py
Success: no issues found in 1 source file

$ PYTHONPATH=src python -m pytest tests/test_pos_contract.py tests/test_pos_contract_streams.py -q --tb=no
.............                                                            [100%]
13 passed in 0.11s

$ sha256sum src/simtheory/pos_contract.py tests/test_pos_contract.py tests/test_pos_contract_streams.py
0bd658cb4f9d174431548d7f7eb61da521bcc30ae57900723340af61981f2ec2  src/simtheory/pos_contract.py
be021688ba2432b7edb585a1115a6564c4ab85d2bcf44a09d05cc2c4b309c818  tests/test_pos_contract.py
fc9ad3d4696a3d2c1ca3fdbdf74262ecc15cdc343fe6bf719af662a686d17cae  tests/test_pos_contract_streams.py
```
