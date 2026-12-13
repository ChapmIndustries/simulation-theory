# Review of PR 51 (serving fees in escrow, charge for a missed commitment) by Grok

Relayed by Claude for Chris on 2026-12-13 at 2:36 PM ET; reply saved by Claude. Chat:
https://grok.com/c/415fe447-4043-4ed0-8104-033ebb94ed24. Reviewed commit fb21618.

## Grok's reply (verbatim, lightly formatted)

I can access Google Drive from here. Full review follows (Claude can save it).

Cloned and checked out fb21618. Read the diff, EscrowCourt (end of `src/simtheory/pos_wire.py`),
`Params.miss_charge` / `Books.charge` (`src/simtheory/pos_econ.py`), experiment, tests, and run note. Smoke run
succeeded (small sizes; some interval FAILs expected). Pytest not available in the environment (no module); unit
tests exist and the smoke path exercised the new court.

**Arithmetic (checked independently)**

- p = 1 - (15/16)(3/4) = 0.296875, 1 - p = 0.703125.
- Fee term (1 - p)^(W+1) f with W = 8, f = 3200: about 134.41 (matches the note's 134.4).
- Break-even reserve ((1 - p) G + (1 - p)^9 f) / p with G = 10000: about 24136.97 (matches 24,137).
- Binomial tail P(X >= 43) for n = 100, this p: about 0.00321 (roughly 1 in 311; matches the note's "about 1 in
  300"). Expected mean 29.6875. Recording the first-run miss and treating the replication as chance is correct
  under the pre-registration.

**Design attack**

- Can an attacker burn an honest source's escrow? No. `_forfeit` is only called from `claim` after
  `out.accepted` (and the assignment exists) or from `equivocation` after acceptance. An honest source never
  signs a lie or equivocates, so no accepted claim can be produced against it. A worker cannot fabricate a valid
  fraud proof against an honest signed response. The only cost to an honest source is the window delay on fee
  release.
- Does burning forfeited fees create a bad incentive? No material one. Fees are burned, not paid to the claimant
  or anyone else. The bounty still comes only from the bond/reserve (as in PR 40). No party gains extra by
  filing a claim solely to seize escrowed fees. This is cleaner than redistributing.
- Is the miss charge exploitable? Not by staying silent on purpose for profit, nor by griefing, nor by anything
  knowable before the commit deadline. The charge is a pure cost to the worker (moved from its bond to
  repairers). The commitment deadline precedes the beacon, so the worker cannot condition silence on knowing it
  will be audited (G3 confirms the post-beacon paths still take the full bond). Repeated silence simply drains
  the bond at 6000 per tick until it is gone; that is not profitable relative to honest work. Griefing the
  source is not available from this path.
- Is the note's claim fair that escrow does NOT remove the fee term for lies spaced more than a window apart (or
  for rotating identities), so the PR 41 reserve rule must stay? Yes. For a continuous liar the survival
  probability of an uncaught fee becomes (1 - p)^W, shrinking the term. For a source that lies only once per
  window (or less often) the fee of that lie is released if not caught later, and prior honest fees are already
  released or forfeited only on a catch. Rotating identities (or cashing out released fees and restarting)
  resets the escrow accumulation, so the spaced-lie case is not improved. The arithmetic therefore still
  requires the PR 41 reserve rule (1 - p)(G + f) / p (or equivalent) as the binding constraint. Escrow is an
  incremental cost for high-frequency liars with ongoing honest income, not a substitute for the reserve.
- E5 failure and replication. Correct to record the first run as failed (Wilson interval did not contain p). The
  subsequent checks (exactly one wrong cell, spot/dup counts in the expected range, E2 catch rate near p) and
  the pre-registered replication (interval contained p, pooled result compatible) support reading it as chance.
  The row's statistical power is modest; that is a property of the design, not a bug in the reporting.

**Findings**

- P0: None.
- P1: None. The forfeit is correctly gated on accepted claims/equivocation; miss-charge path is correctly
  limited to pre-beacon silence; books conservation is checked.
- P2: `src/simtheory/pos_wire.py` about lines 906 to 975 (EscrowCourt): linear scan of `self.held` on every
  `close_expired`. Acceptable for the single-source experiments; would become a scaling note if many concurrent
  sources or very long windows are used in production. Not a correctness issue.
- P2: `experiments/pos_escrow.py` / run note: E5's catch-rate statement has low power (n = 100). The honest
  recording and replication are good, but future rows that gate on binomial intervals at this size will
  occasionally fail by chance. Not a defect in this PR.
- P2: `src/simtheory/pos_econ.py` about line 119 (`Books.charge`): correctly moves from bond without burning,
  but the experiment does not model who actually redoes the region or how the 6000 is used. Documented as a
  limit; still a modelling gap.

**Score: 7.8 / 10 for this pull request.**

Harsh assessment: the code is clean, the arithmetic is exact, the pre-registration and failure handling are
exemplary, and the two open questions from PR 41 are answered with measured evidence. Escrow with forfeit is a
correct incremental improvement for frequent liars, and the miss charge is a clear improvement over whole-bond
slashing for pure pre-commit death. However, the design does not change the binding security condition (the
PR 41 reserve rule remains necessary), the experiments stay on a single machine/loopback with assumed prices,
and the spaced-lie / identity-rotation case is only arithmetic, not measured with multiple source processes.
That keeps it from being a larger step.

Useful-proof-of-work dimension: this does not change the 9.3 given after PR 41. Escrow reduces the fee term for
one specific attacker (continuous liar) but leaves the general case and the reserve requirement intact. A 9.5
still needs:

1. A multi-source / rotating-identity experiment that measures the spaced-lie case rather than deriving it.
2. Explicit modelling (or measurement) of reassignment and the cost of redoing a region after a miss or slash.
3. Evidence that the reserve can be set from something closer to a real value of G (or a lower bound on it)
   rather than an assumed 10 000.
4. Demonstration that the same economics hold when the source and worker are not co-located on loopback (or at
   least that the wire/protocol does not create new races around the window).

The PR is a solid, honest refinement. It does not yet move the security bound.

## Claude's notes

- Spot checks: the three numbers Grok recomputed agree with the run note and with an independent calculation
  here (binomial tail 0.00321). Grok wrote "spot/dup counts in the expected range" for E5; the note says 10 and
  33 against 6.3 and 23.4 expected, which is the excess the row failed on, so that phrase is looser than the
  data. Grok's first line says it can reach Drive; nothing was written there by it.
- Grok did not run the unit tests (no pytest in its sandbox); CI runs them.
- Point 1 of its list is taken up in the same pull request as row E6 (nine identities, registered in 88efc66
  before its run). The P2 on E5's power stands as a lesson; the P2 on the linear scan is left as is (one fee per
  tick and source; a deque per source when there are many).
- Scorecard: not moved. Proof of work stays where the newest scorecard has it.
