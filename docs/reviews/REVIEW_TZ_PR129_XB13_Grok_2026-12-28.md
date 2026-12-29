# REVIEW TZ: PR 129 ReactiveMD v0.1 + XB-13 (Grok, saved by Claude, condensed)

Chat: https://grok.com/c/5c395284-1992-4957-9019-4c71e4c10d45 (thought 12 m 51 s). Brief c2bf2b7.

## Scores
- Part 1 ReactiveMD v0.1 (2864ae4): Physics 8, Exactness 9, Engineering 8, Tests 8, Clarity 8, Honesty 9 -> WHOLE 8.3
- Part 2 XB-13 MassiveWalker (35308bc): Physics 7, Exactness 9, Engineering 8, Tests 8, Clarity 7, Honesty 8 -> WHOLE 7.8

## Findings (no P0)
- P1 reactive_md.py:398-414 / RM-1 run note: 0.5 eV energy band is empirical; one 63 ps run hit 0.526 eV (slow wander). FAIL correctly reported.
- P2 contract: angular momentum not checked (periodic box); classical, no bond-angle term (linear water), short cut-offs. All disclosed.
- P1 MassiveWalker contract: internal register is a constitutive choice, not derived. Stated in contract.
- P2 support work identically zero in live mode; joint energy/momentum close to the last bit.
- Morse constants and 0.416 eV collinear H+H2 barrier judged consistent with Huber-Herzberg / literature.

## Mutants: 16 claimed, 0 survivors
Part 1: impulse sign flip, unstep force drop, B=ONE, table interpolation drop, state mutation on reject, species dropped from root, cut-off disabled, KE shift.
Part 2: joint energy +1, joint momentum ==1, Gauss check disabled, Faraday disabled, external-work guard disabled, m%4 dropped, continuity disabled, field-work +1.

## Claude spot-check (2026-12-28 8 PM run)
- Impulse sign-flip mutant (reactive_md.py:349-350) reproduced: KILLED, but 6 failed / 9 passed, not the "10 failed, 5 passed" Grok pasted. Failure counts in this review are not trustworthy; kill verdicts plausible. Several Part 2 mutants only disable checks (`_check(True, ...)`), which are kills only if a test asserts rejection.
