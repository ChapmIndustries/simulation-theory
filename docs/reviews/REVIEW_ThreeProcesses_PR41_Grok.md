# Review of PR 41 (Proof of Simulation between three processes) by Grok

Relayed by Claude for Chris on 2026-12-12 at 8:32 PM ET; reply saved by Claude (Grok cannot write to Drive or
GitHub). Chat: https://grok.com/c/fc1cbc17-6529-49d2-8eb2-2354beff55b8. Reviewed commit 1c1357a.

## Grok's reply (verbatim, lightly formatted)

I cannot open or write to Google Drive from here.

**Ran the code. Yes.**

- `PYTHONPATH=src python -m pytest -q tests/test_pos_wire.py`: 16 passed in 6.73 s (after installing pytest; the
  environment did not have it).
- `PYTHONPATH=src python experiments/pos_procs.py --quick`: all rows passed, books balanced, runtime about 27 s
  (scaled-down tick counts).
- Full 8,500-tick numbers in the run note match the committed JSON.

**(2) Decoder / protocol attacks.** I generated a valid signed response (about 19 kB) and mutated it, plus crafted
minimal and oversize inputs. Results:

- Trailing bytes, truncated frames, non-0/1 flags, and oversize length prefixes are rejected with WireError.
- encode(decode(b)) == b holds for every input the decoder accepts (including content bit-flips that produce a
  different but still well-formed object).
- No crashes on malformed frames.
- MAX_FRAME = 1 MiB and MAX_CELLS = 65,536 bound allocation; a claim of 2^16 cells on a short payload is rejected
  before the loop.
- Double-claim and wrong-party: Court.claim closes the assignment and consumes the one-time key index; a second
  claim on the same job returns no-open-assignment / already-settled. Journal done() renames the receipt; a
  restarted process only sees .receipt files.
- "Unavailable": a worker can skip a tick without being slashed (it also earns nothing). A source can force the
  same outcome by stalling. This is stated in the run note's Limits section and is not a new bug relative to the
  model.

No profitable double-pay, wrong-party payout, or free "unavailable" profit was found.

**(3) Run note vs code vs JSON.** Claims match. 14/14 rows, 8,500 ticks, 0 imbalances: exact. Recovery 100/100
inside window, 0/100 after: exact (P5a/b). 1,600 damaged claims rejected: 1,200 + 400. Source 2,506 / worker 2,087
of the 6,000 reward: arithmetic on the P1 counts is correct. Deterring bond (1-p)(G+f)/p and "26,000 does not
deter (attacker +1,710)": formula and measured mean in the JSON are correct (predicted +1,562, measured +1,710).
No overclaim. The Limits section is unusually honest.

**(4) Findings.** P0: none. P1: none that affect the stated security claims. P2:

- `src/simtheory/pos_wire.py` (serve_source "late" path): daemon thread + conn.dup(). Safe for the experiment's
  rates; unbounded concurrent late answers would grow threads. Not exercised as an attack.
- Sockets are unauthenticated (admitted in the run note). An on-path attacker can only produce the cut/late
  outcomes already measured in P6/P7.

**(5) Scores.**

- This pull request: **9.3 / 10**. It does what it claims. Separate processes, strict canonical bytes, journal
  recovery, fee that is paid only on finalisation, measured hash/byte/collateral costs, and the bond formula
  correctly updated for the fee. Tests and the registered predictions hold. The only deductions are the
  acknowledged single-machine limit and the still-toy credit prices.
- Project "Useful proof of work" dimension after this PR: **9.3 / 10** (previously 9.0 after PR 40). ChatGPT's list
  is now largely satisfied: separate processes, serialized proofs, measured costs, and economics that include the
  serving fee, signing, bandwidth and collateral. 26 k no longer deters; the note says so.

Still missing for 9.5:

1. A second machine (the run note already flags this).
2. Adaptive economics / caching / probabilistic predictors (ChatGPT's remaining condition).
3. A real tick-clock claim window and bond withdrawal during the window (still modelled as "release before or
   after").
4. Signature canaries run over the wire.
5. Who pays the validators (adjudicator work is still unfunded except via bounties).

The core accountable-serving protocol is now in good shape. The remaining gaps are mostly about realism of the
economic and deployment model, not about the byte-level correctness of the three-process protocol.

## What was done with it (Claude)

- P2, late answers: the source now keeps at most 64 late answers pending (`MAX_LATE`) and drops the rest.
- Found in self-review, not by Grok: the worker retired a receipt as soon as it had sent the claim, so a claim
  lost on the way could not be filed again. A claimed receipt now stays in the journal (filing twice is harmless,
  the court pays an assignment once); test added.
- Spot check of Grok's statements: the test and quick-run results it reports are the ones this repository gives;
  "second claim is refused" is `test_dead_worker_is_slashed_and_a_new_one_recovers_the_claim_from_the_journal`.
- The scorecard is not moved by this review alone: ChatGPT's 8.8 is the lower score and it has not seen PR 41.
