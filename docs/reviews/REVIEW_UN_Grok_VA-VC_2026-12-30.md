# UN | Grok | Review of the VA-VE collection (base aa725ef)

Saved by Claude from https://grok.com/c/b461c64e-46d9-41ef-aec3-641653368e1b
(2026-12-30 12:20 AM ET). Condensed: scores, findings and the mutant list
are as Grok gave them; long diffs shortened to one line each.

## Scores (1-10)

| Part | correctness | exactness | engineering | tests | clarity | part |
|---|---|---|---|---|---|---|
| VA ReactiveMD v0.8 ATCT + v0.9 TRANSFER, RM-13 | 8 | 9 | 8 | 8 | 8 | 8.2 |
| VB HO2 episodes, RM-14 | 7 | 8 | 7 | 7 | 7 | 7.2 |
| VC QuantumHeH v0.1 offline | 7 | 7 | 7 | 7 | 8 | 7.2 |

**WHOLE 7.6.** Integer locality and versioned wire encodings strong;
registered FAILs reported cleanly. Grok could not build the GMP native
kernel and did not run the long experiments.

## Findings (as given)
- P1 transfer.py:15: A, B, C = -139, 1996, -406 are the sole source of
  the mixed-star barrier; one-unit changes are caught by tests.
- P1 blocks.py:25,78: BOUNDARY_RULESET 0x434D0004 / st-chem-v04 unchanged
  by v0.8/v0.9; receipt domains correctly versioned (0x434D0008/9).
- P2 transfer.py:27-44: mixed-star reads are neighbour-only, integer.
- P2 RM-13, RM-14, HeH registered FAILs reported honestly.
- P2 native _rm8 not built in Grok's sandbox; pure-Python path used.

## Mutants
16 one-line behavioural mutants listed (transfer.py A/B/C, nearest scale,
double-count, sign flip, swapped diff, HH-edge skip, OH half-skip,
blocks.py ruleset/domain v09->v08, BOUNDARY_RULESET, coordination.py
transport flag and missing extra(), heh_draft CAL/SHOTS). Grok reports all
killed, **but gave no full-suite summary lines** (its sandbox ran out of
memory). Per the brief these are unverified; Claude's spot-check is in
VERIFY_WA-WE_Claude_2026-12-30.md.
