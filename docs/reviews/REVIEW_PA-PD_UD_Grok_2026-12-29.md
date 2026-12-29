# REVIEW UD: PA-PD collection (Grok, saved by Claude)

Chat: https://grok.com/c/75aeafac-6296-45b5-8761-78922dea4e4a (base 5c8f0ea, brief 68f2b13).
Saved by Claude 2026-12-29 4 AM ET; condensed from the chat, numbers verbatim.

## Special checks (Grok's own runs)
- reactive_fast bit-identical to slow path: test_reactive_fast.py 15 passed, SHA256(concatenated roots)=cf23807de2bae7fc4a518927714f400422c81622884c4e041e63ea4094096c1a.
- RM-3 hot H0: n=8 span 0.05600852 PASS; n=4 span 0.1847283 FAIL. Matches run note.
- PA guards reject before mutate: yes (test_reactive_md_guards.py 21 passed).

## Scores (Delivery, Physics, Exactness, Engineering, Tests, Clarity, Honesty -> WHOLE)
| Part | WHOLE |
|---|---|
| A PA guards | 8.8 |
| B PB RM-3 | 8.7 |
| C PC fast + RM-H2O | 8.2 |
| D PD free recoil | 8.5 |

No P0. P1 (C): reactive_fast HALO margin and cell-list divisor loose; mutants survive. P2: equality edges in drift and HALO checks untested.

## Mutants (16; Grok's full-file pytest summaries)
Killed: A1-A5 (checked bounds, guard strictness, post-impulse guard, INT64_GUARD, box modulus), B6-B8 (bound8 coefficient, subcycle sign, ruleset id), C11 (angle sign), D14-D16 (RAY, BINS, S).
Survivors as reported: B9 drift `>` -> `>=`; C10 HALO `<=` -> `<`; C12 HALO margin +100 -> +50; C13 cell divisor 2Q+1 -> 2Q+2.
Claude's triage of the survivors is in VERIFY_QA-QD_Claude_2026-12-29.md.
