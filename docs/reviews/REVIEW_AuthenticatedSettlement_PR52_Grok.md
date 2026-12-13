# Review of PR 52 (authenticated settlement), by Grok

- Reviewer: Grok (grok.com), 2026-12-13 about 2:45 PM ET, commit `9815102`. Relayed and saved by Claude.
- Chat: https://grok.com/c/b486bdbf-9a36-442c-89c4-d58feeefb3b0
- First line of its reply: "Cannot write to Google Drive from this environment."

## What it ran

- `python -m pytest -q tests/test_pos_settle.py`: 51 passed in 5.75 s.
- `PYTHONPATH=src python experiments/pos_settle.py --quick`: exit 0, rows S1 to S7 produced. (Claude's note: Grok
  then quotes the full-run figures, 600 ticks and so on, as "consistent"; the quick mode runs 30. Read its sentence
  as "the quick run completed and the note matches the JSON", which it checked separately.)
- The prediction docstring at the registration commit `0332463` is identical to the one at `9815102` (empty diff).
- The numbers in the run note match the JSON exactly (S1 profits and keys, S2 counters, S4, the six S5 rows, S7).

## What it tried to break (none succeeded under the stated model)

- **An honest worker loses its bond.** A missing commitment costs only the no-show fee; death during the audit after
  a commitment costs the bond (disclosed, row S6e); substituted frames, orders or key roots are refused by the tags
  and by the worker's own registry, with reconnection and retry. "No way found to force a bond loss on an honest
  worker that completes the commitment."
- **The source signs twice with one key or without a ticket.** The ticket is bound to job, worker, source and
  reserve; requests without it are refused before `KeyState.take`; the index is on disk before the key is used; a
  repeated request gets the stored answer. Concurrent `KeyState.take` calls race (no lock), not reachable because
  the source serves one connection at a time.
- **A claim paid twice or after its window.** `ClockCourt.claim` always expires first; late claims get
  "no-open-assignment"; duplicates are refused; backdated assignments and release by hand are refused.
- **A changed frame accepted.** Flip, replay, reorder, relabel, another session's tag and reflection all raise
  `AuthError`. "No path found that accepts a mutated frame."

## Findings

- **P2**, `pos_settle.py`, `KeyState.take` / `_write_durably`: no lock; the class is not thread-safe.
  (Fixed in `cf7cec7`: a lock, and a test with 8 threads taking 400 indices.)
- No P0 or P1.

## Scores ("strict, no rounding up")

- This pull request: **8.6**. Deducted for the partial economic condition, the trusted in-memory adjudicator, one
  machine over loopback, assumed prices and the unlocked key state.
- Scorecard row "Useful proof of work": **8.9**. "Condition 4 is only partly met, so the bar for 9.0 is not cleared."

## ChatGPT's six conditions, as Grok sees them

1. Authenticate the wire and test substitution: met.
2. Deadlines and reservations unavoidable: met.
3. Recover 100 or more pending claims: met (150).
4. Close the economic account with a funded range: **partly met** (costs fully counted, gap of 1,017 credits and the
   16.6 ratio quantified, but no funded regime shown).
5. Claim delivery in the deterrence formula, accidental penalties in the honest worker's profit: met.
6. Key exhaustion and restart reuse: met.

## Follow-up

Row S8 (registered in `cf7cec7` before its run) answers condition 4: with an audit payment of 1,500 per audited
commitment all three roles are paid, at 9,045 credits minted per region instead of 7,500. Grok has not yet seen it.
