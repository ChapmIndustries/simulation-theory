# Review, round 2: PR 40 (hardened) and PR 41 (three processes), by ChatGPT

- Reviewer: ChatGPT (GPT-6.2, "Medium"), in a fresh chat, 2026-12-13 about 2:05 PM ET. Relayed and saved by Claude.
- Chat: https://chatgpt.com/c/6b1eebf1-630c-83ea-bb36-5e831244217d
- Scope: PR 40 at `46efb2e`, PR 41 at `67631c9`. Static reading of the pinned files through its GitHub connector,
  comparison with its round 1 (`REVIEW_PRs39-40_TailResult_ChatGPT_2026-12-12.md`), the commit history of the
  registrations, and its own arithmetic. It did not run the tests or the experiments.
- This file is a faithful condensation of the reply: every finding, every score and every number is kept; the prose
  around them is shortened. Claude's spot-check of the findings is at the end.

## Scores

| Item | Round 1 | Round 2 |
|---|---|---|
| PR 40 | 8.3 | **8.8** |
| PR 41 | (new) | **8.7** (Grok: 9.3) |
| Scorecard row "Useful proof of work" | 8.8 | **8.9** |
| Experimental integrity | | 9.2 |
| Distributed execution milestone | | 9.0 |
| Completeness of the economic model | | 7.8 |

"Merge as an experimental protocol milestone, not as a security-complete settlement implementation. Keep the scorecard
at 8.9 pending a focused hardening PR. ... I would not round 8.9 up to 9.0. ... The project is now within one
well-executed hardening milestone of a defensible 9.0 for useful proof of work."

It disagrees with Grok that the remaining gaps are mainly deployment realism: "authenticating a source's signed
response does not authenticate the surrounding settlement protocol", which matters now that the parties talk over
sockets.

## PR 40: are the round 1 findings closed at 46efb2e?

| Round 1 finding | Status | Its assessment |
|---|---|---|
| P0-SERVE-01 claimant-controlled reimbursement | Closed | Assignment-bound claimant, recorded losses, capped reimbursement; `Court.claim()` no longer takes an amount from the claimant; regression test named. Closed under the trusted-adjudicator assumption. |
| P1-SERVE-01 unbacked signatures | Closed in model | `Court.assign`, `Court.backed`, `SignedWorker.fetch` reserve collateral. Qualification: default minimum reserve is one credit; a deployment must set real coverage. |
| P1-SERVE-02 replay and registration lifecycle | Closed in model | Permanent registration, closed assignments, consumed key indices. Not across an adjudicator restart that loses memory (PR 41 journals worker receipts, not the court). |
| P1-SERVE-03 one-time key reuse | Partial | Reuse is detected and punished, but (1) used indices live in memory, so a source restarted from the same seed re-creates used keys; (2) reserve released after an equivocation is not confiscated, so "costs the source its entire bond" is too strong. |
| P1-SERVE-04 canary evidence and collusion | Partial | Evidence is now checked instead of a flag, but an invalid signature is not authenticated evidence of what the source sent: a worker can damage a valid signature itself. Planter-worker collusion remains. |
| P1-SERVE-05 deterrence versus correctness | Closed as a claim | The note says plainly that 1,111 of 1,600 wrong regions became final. |
| P1-SERVE-06 incomplete economics | Open | Source arithmetic added; PR 40 does not measure complete system costs (PR 41 advances it, see P1-WIRE-05). |

## PR 41: new findings

P0: none "within the explicitly trusted, controlled experimental environment" (it would not say the same of a public
deployment accepting arbitrary connections).

- **P1-WIRE-01, settlement communications are unauthenticated.** `pos_wire.py`: `serve_worker`, `serve_source`,
  `RemoteWorker._call`, `Order.decode`. The signed response authenticates source data only, not the order, the
  registry information, the commitment, the audit answers or the settlement message. `serve_worker` builds its registry
  from the key root in the order it received. An active network adversary can therefore substitute messages, change
  what the worker believes it was assigned, or have an honest worker penalised; it is not limited to delaying or cutting
  connections, as the run note and Grok's review say. Fix: authenticate sessions; bind orders, commitments and
  settlement messages to participant identity, job identity and accepted ledger state; add active substitution tests.
- **P1-WIRE-02, the claim window can be bypassed through inherited methods.** `WindowedCourt.claim_at`,
  `close_expired`, `file_claim`, `play_wire_tick`. Expiry is checked in `claim_at()` or when the caller advances the
  clock; the inherited `Court.claim()` has no deadline check and `file_claim()` calls it directly. Inherited `assign()`
  does not refuse an already expired tick. Fix: one authoritative clock; enforce expiry in every assignment, claim and
  withdrawal; refuse backdated assignments; test both entry points.
- **P1-WIRE-03, claim recovery fails in aggregate.** `Journal.pending`, `serve_worker` (PENDING), `RemoteWorker.pending`,
  `send_frame`. PENDING puts every outstanding receipt into one frame and `MAX_FRAME` is 1 MiB; at about 36 kB per
  receipt, 29 to 30 receipts exceed it and then none can be recovered through this call. The registered crash
  experiments use journals with very few receipts. Fix: paginated or streamed recovery, authenticated settlement
  acknowledgements, bounded retention, and an integration test recovering at least 100 pending claims with duplicates
  and dropped acknowledgements.
- **P1-WIRE-04, a source can be made to exhaust its signing keys.** `serve_source`, `pos_serve.SourceKey.sign`. The
  source signs any SERVE request without establishing that it belongs to an authorised, reserved assignment; each
  answer consumes a one-time key, including answers lost in transit. Fix: authenticated serving authorisations,
  idempotent retries, rate limits, persistent one-time-key state; "consider moving to a standard signature scheme".
- **P1-WIRE-05, the economics are not complete.** `experiments/pos_procs.py` (P9), `play_wire_tick`. Missing from P9:
  adjudicator and duplicate work, worker collateral carrying cost, worker-adjudicator communication, journal storage
  and sync, failed attempts, recovery traffic and downtime. The adjudicator's reported 2,664 credits per tick exceeds
  the combined source and worker profit of 1,407. Fix: one consolidated resource and funding account that separates
  resource spending from transfers and reports net cost per correctly finalised region.
- **P1-WIRE-06, honest crash losses undermine participation.** `RemoteWorker.compute`, `play_wire_tick`,
  `pos_econ.play_tick`, `Books.slash`. An honest worker that loses its connection or crashes at the wrong moment can
  lose its whole 20,000 bond; its margin on a good job is 713. Fix: separate penalties for a missing commitment,
  withheld evidence and a demonstrably wrong result; register a crash-rate sensitivity experiment.

| P2/P3 | Where | Finding |
|---|---|---|
| P2-WIRE-01 | `RemoteWorker._call` | The whole-frame deadline exists on the worker's source connection but not consistently on the adjudicator's worker connection. |
| P2-WIRE-02 | `serve_source` | Accepts connections one at a time and reads with no absolute deadline; a stalled requester holds up the others. |
| P2-WIRE-03 | `Journal.put` | fsync of the file then rename is right for a process crash, but the directory is not synced: do not claim power-loss durability. |
| P2-WIRE-04 | `WindowedCourt.close_expired` | Scans every historical assignment on each clock advance; use an expiry queue. |
| P2-WIRE-05 | `decode_job`, `serve_source` | Canonical bytes are not semantic validity: check dimensions, parent size, cell uniqueness, bounds and halo membership before processing a request. |
| P3-WIRE-01 | `RemoteWorker.stats`, `serve_worker` | Separate source-only traffic from total worker traffic. |
| P3-WIRE-02 | `serve_worker` | Some control handlers do not check that the whole payload was consumed. |

Credited: three real OS processes; canonical bytes; existing physics and audit code reused, not re-implemented;
journaling before verification; mid-frame failures kept apart from signed fraud; the whole-attempt deadline; the window
experiment uses consecutive layers and a persistent court.

## Registration and integrity

It retrieved the commit history and compared the prediction docstrings at the registration commits with those at
`67631c9`: identical. Registration times (ET, 2026-12-12): PR 40 `428c374` 7:12:27 PM, first results and replication
registration `d0f76ce` 7:17:10 PM, replication results `d35b9cc` 7:35:13 PM; PR 41 process registration `3e2d2de`
8:13:35 PM, results `1c1357a` 8:24:56 PM; window registration `f1fe72c` 8:32:35 PM, results `39c98b5` 8:34:06 PM.
"I find no evidence of retroactive alteration." History cannot show that no unrecorded local runs came first; the
process experiment discloses its honest-path dry runs.

Passes that are weaker than they read: P1 is implementation equivalence, not independent physics; P5 is strong for
one worker process dying, weak for general durability or many claims; P6 and P7 are controlled fault injection, not
adversarial network tests; P8 is negative testing, not cryptographic security; **P9 is valid arithmetic under a partial
cost model and "the broader interpretation is overstated"**; Q2 holds for the tested entry point only; the four window
rows are deterministic and are not four independent confirmations; the repeat with the same seeds shows
reproducibility, not replication with fresh randomness.

## Its arithmetic

- Deterring bond: p = 1 − (15/16)(3/4) = 19/64; B* = (1 − p)(G + f)/p = (45/19)(13,200) = 31,263.16; the smallest
  deterring integer reserve is 31,264. At 26,000 the attacker's expected profit is 9,281.25 − 7,718.75 = +1,562.50 per
  tick (P2 measured about 1,710, consistent).
- **Claim reliability belongs in the formula.** If a valid claim is filed inside its window with probability q, the
  attacker's profit is (1 − p)(G + f) − p q B, so **B* = (1 − p)(G + f)/(p q)**: 31,263 at q = 1; 31,579 at 0.99;
  32,909 at 0.95; 34,737 at 0.90; 41,684 at 0.75; 62,526 at 0.50; nothing deters at q = 0. "Claim liveness is an
  economic security parameter." It recommends making this the next registered prediction.
- System cost per honest job at the note's prices: source 2,506 + worker 2,087 + adjudicator and audit work 2,664 =
  7,257, against a primary reward of 6,000: 1,257 (about 21%) above it. Not proof of infeasibility, but P9 does not show
  the system can pay for itself. The serving fee is a transfer and changes nothing in the resource total.
- Honest worker: with a margin of 713 and a loss of 20,000 on an unreimbursed crash, break-even crash rate is
  713/20,713 = 3.44%.
- Correction to the run note: withholding the fee until the window closes removes the fee term from the deterring bond
  only if a dishonest source also cannot collect the fee on a wrong region that was never caught. Escrow alone does
  not do that.

## What it wants for 9.0 (all six)

1. Authenticate the wire settlement protocol and test active message substitution.
2. Make claim deadlines and collateral reservations unavoidable settlement invariants.
3. Recover at least 100 accumulated pending claims, including lost acknowledgements and duplicate filing.
4. Close the economic account: source, worker, duplicate, validator, bandwidth, collateral and claim recovery; show a
   non-empty range of parameters in which honest serving, honest computation and the required adjudication are all
   funded, without quietly raising parameters until it passes.
5. Put claim-delivery probability into the deterrence model and accidental penalties into honest-worker profitability.
6. Close key exhaustion and restart reuse, or adopt a standard signature scheme.

A second physical machine "would strengthen the result but is not my primary blocker for 9.0".

## What it wants for 9.5 (on top)

Two or preferably three physical machines with measured network conditions; strategic workers (caching, partial
computation, probabilistic prediction, selective participation); signature canaries over the real wire, with
fabricated reports and planter collusion addressed; a persistent adjudicator (recovery, replay protection, collateral
invariants across restarts); end-to-end cost per correctly finalised region over several region sizes, audit rates and
network conditions; a registered multi-worker, multi-source adversarial experiment (correlated failures, collusion,
repeated attacks); an independent reproduction of the pinned protocol with fresh randomness. It does not require zero
wrong finalisations, but the residual error rate and the cost of lowering it must be quantified.

Its proposed next PR: "Authenticated settlement, durable claim recovery and full-cost Proof of Simulation", with the
claim-liveness bond threshold registered before the run and both p and q varied.

## Claude's spot-check of the findings (2026-12-13, against 67631c9)

- P1-WIRE-01: true. `serve_worker` does `reg.keys[order.source] = (order.key_root, order.n_keys)` from the order it
  just read off the socket, and no frame carries any authentication.
- P1-WIRE-02: true. `WindowedCourt` overrides neither `claim` nor `assign`; only `claim_at` advances the clock.
- P1-WIRE-03: true. The PENDING branch joins all receipts into one `send_frame`, which raises above `MAX_FRAME`.
- P1-WIRE-04: true. `serve_source` calls `store.serve(job, need, wid)` for any well-formed SERVE.
- P1-WIRE-05: the three cost figures are the run note's own; the sum 7,257 against 6,000 is right.
- P1-WIRE-06 and the 3.44%: arithmetic right (713/20,713).
- The fee-escrow correction is right: the note's sentence was too strong.

No finding was rejected. The follow-up is in `runs/2026-12-13_pos_settle.md`.
