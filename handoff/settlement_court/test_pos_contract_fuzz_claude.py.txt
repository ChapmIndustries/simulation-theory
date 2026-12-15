"""Random event streams against the settlement court (written by Claude as an
independent check of Grok's module, 2026-12-14).

For every seed: after each accepted event the money invariants hold, a rejected
event changes nothing, and a court rebuilt from the journal equals the live one.
"""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any

import pytest

from simtheory.pos_contract import Court

IDS = ["a", "b", "c", "d"]
KINDS = ["mint", "bond", "assign", "commit", "miss", "finalize", "catch", "claim",
         "prove", "expire", "advance_tick", "quarantine"]


def _snapshot(c: Court) -> tuple[Any, ...]:
    return (
        c.minted, c.burned, c.current_tick, sorted(c.quarantined), sorted(c.paid_offences),
        sorted((k, a.available, a.bonded, a.reserved_worker, a.reserved_source)
               for k, a in c.accounts.items()),
        sorted((k, a.worker, a.source, a.worker_state, a.source_state, a.escrow, a.paid_offence)
               for k, a in c.assignments.items()),
    )


def _event(rng: random.Random, c: Court, n: int) -> dict[str, Any]:
    kind = rng.choice(KINDS)
    att = f"t{rng.randrange(max(1, n // 6 + 1))}"
    if kind == "mint":
        return {"type": kind, "identity": rng.choice(IDS), "amount": rng.choice([0, 1, 30000, 100000])}
    if kind == "bond":
        return {"type": kind, "identity": rng.choice(IDS), "amount": rng.choice([1, 20000, 26000, 46000])}
    if kind == "assign":
        return {"type": kind, "attempt_id": att, "worker": rng.choice(IDS), "source": rng.choice(IDS),
                "job_tick": c.current_tick + rng.choice([0, 0, 0, 1]),
                "commitment_deadline": c.current_tick + rng.randrange(0, 4)}
    if kind == "claim":
        return {"type": kind, "attempt_id": att, "claimant": rng.choice(IDS)}
    if kind == "advance_tick":
        return {"type": kind, "tick": c.current_tick + rng.choice([0, 1, 1, 2, 9])}
    if kind == "quarantine":
        return {"type": kind, "source": rng.choice(IDS)}
    return {"type": kind, "attempt_id": att}


@pytest.mark.parametrize("seed", range(40))
def test_random_streams_conserve_and_replay(tmp_path: Path, seed: int) -> None:
    rng = random.Random(seed)
    journal = tmp_path / "j.jsonl"
    court = Court(journal)
    accepted = rejected = 0
    for n in range(400):
        event = _event(rng, court, n)
        before = _snapshot(court)
        size_before = journal.stat().st_size if journal.exists() else 0
        try:
            court.apply_event(f"e{n}", event)
        except ValueError:
            rejected += 1
            assert _snapshot(court) == before
            assert (journal.stat().st_size if journal.exists() else 0) == size_before
            continue
        court.check_invariants()
        accepted += 1
    assert accepted > 50 and rejected > 50
    rebuilt = Court.rebuild_from_journal(journal)
    assert _snapshot(rebuilt) == _snapshot(court)
    assert (rebuilt.seq, rebuilt.prev_hash) == (court.seq, court.prev_hash)
