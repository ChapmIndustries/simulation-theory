# Grok UX review: AA/AB/AC/AD/ZC collection at 2d8db97 (saved by Claude)

Chat: https://grok.com/c/30b00505-d99d-4c55-9bd9-44ca7cf9c309 (brief handoff/briefs/BRIEF_UX_Grok_ReviewCollection_2026-12-30e.md).
Baseline targeted set: `73 passed, 22 skipped` (Python 3.11).

| Part | Correctness | Exactness | Engineering | Tests | Clarity | WHOLE |
|---|---|---|---|---|---|---|
| A RM-23 nitrogen (law 15) | 8 | 9 | 9 | 9 | 8 | 8.6 |
| B ZC helper moves, native rule | 9 | 9 | 9 | 8 | 8 | 8.6 |
| C AA/AC clean-rooms | 9 | 9 | 8 | 8 | 8 | 8.4 |

Overall WHOLE about 8.5. P0 none. P1 none (N+O2 33.9x is the registered physics FAIL).
P2: source comment for nitrogen mass 14339; dense numeric blocks; helper constants in rm14_core/rm15_core not all asserted.

Mutants (one-line diffs, targeted set): 15 run, 10 killed.
SURVIVORS (to kill next run):
- M4 ac_paths.py `SEED = 2120261233000000` -> `...001`
- M5 ac_paths.py stratum length check `!= 32` -> `!= 31`
- M8 rm14_core.py `TARGET = 16384` -> `16385`
- M14 rm15_core.py force(): `if law in (12, 13)` -> `(12, 14)`
- M15 rm14_core.py `THRESHOLD = -5.213` -> `-5.214`
Killed: LAW, nitrogen MASS, RULESET, WAIT, LIMIT, F=1<<40, _cubic value/slope, attraction term, half slope.
Note: the survivors are against Grok's targeted set only; some may be killed by the full suite (check before writing tests).
