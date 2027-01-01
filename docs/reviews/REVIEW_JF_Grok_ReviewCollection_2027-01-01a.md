# REVIEW JF | Grok | IA-IE collection (0a7734f vs afa3fd6)

Saved by Claude from https://grok.com/c/91d304d1-fb34-4caf-bffa-d4dcd4dcab1b (condensed; mutant stdout kept as summary lines).
Baseline (Python 3.11.2, targeted set, clean 0a7734f): `92 passed, 49 skipped in 4.51s`.

## (A) Sub-scores

| Part | Correctness | Exactness | Engineering | Tests | Clarity | WHOLE |
|---|---|---|---|---|---|---|
| RM-38 (thermal NO) | 9.1 | 9.3 | 8.7 | 9.0 | 8.8 | 9.0 |
| Law 24 / RM-36b (screened oxidation) | 7.6 | 8.1 | 8.3 | 8.2 | 8.0 | 8.0 |
| ChemistryEM clean-room / RM-39 | 8.2 | 9.6 | 8.9 | 8.4 | 8.6 | 8.7 |
| RM-27f (HOCO* decay) | 6.4 | 7.6 | 7.9 | 7.1 | 7.4 | 7.2 |

## (B) Findings

- P0: none.
- P1: experiments/rm39_capture.py:341 drift accounting: registered drift cap exceeded (+0.208/-0.231 meV vs 0.0875 meV), from chemical integration. (Addressed by JC RM-39b SUBCYCLE32.)
- P2: mixed.py:37 temperature set (2000, 2500, 3000) still not exercised at 3000 K by mixed marks (JA adds a test).
- P2: SURVIVOR rm39_capture.py:341 `BAND -> BAND/2` passes the targeted set: tests do not force the registered cap.
- P2: prefix-rate master equation (runs/2026-12-31_rm38.md) still over-predicts vs cells and JANAF (JB diagnosed: fitted case-6 ratio).

## (C) Mutants (12; 11 killed, 1 survivor)

| # | Target | Change | Result |
|---|---|---|---|
| 1 | law 24 range | `5*Q//2 -> 5*Q//3` | 2 failed |
| 2 | law 24 barrier arg | `r - Q//2 -> r - Q//4` | 1 failed |
| 3 | law 24 accumulation | `+1` | 1 failed |
| 4 | SCREEN_HEIGHT | 2068 -> 2067 | 1 failed |
| 5 | mixed_paths product | drop `d` from set | 1 failed |
| 6-10 | chemistry_em_ref `_switch/_mul/_nearest/_factor/_hermite` | one-token edits | 1-2 failed each (SHA pin + panel) |
| 11 | rm39_capture band | `BAND -> BAND/2` | **SURVIVOR** 92 passed |
| 12 | rm39_capture drift | `+1` | 4 failed |

Note: mutants 1-4 target law 24 in mixed.py at 0a7734f; law 24 now lives in screened_oxidation.py (f75eda9), same code.
