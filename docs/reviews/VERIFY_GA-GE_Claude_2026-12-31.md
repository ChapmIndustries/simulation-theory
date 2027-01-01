# VERIFY | GA-GE collection | Claude | 2026-12-31 4 PM ET run

Base of all five handoffs: 0ab0d45 (squash-merged into main e984d16; `git diff 0ab0d45 e984d16` touches only handoff/briefs, so no base drift). All 59 delivered file bodies matched their SHA-256 lines.

Merge: only experiments/zeldovich.py was touched by two handoffs (GB rm34 modes, GC rm31-clean mode). Claude merged by hand with `git merge-file` against the 0ab0d45 blob: union of the mode lists and dispatch branches; no logic changed.

Re-runs on the merged tree (4 workers, natives rebuilt from delivered sources; _air_draw.so needs `-lsodium`):

| Item | Command | Result |
|---|---|---|
| RM-34 (law 22) | `zeldovich rm34-run`, `rm34`, `rm34-cuts`, `rm34-mirror` | all 8 tables (rates, slopes, balance, sheets, sampling, fates, cuts, mirror) byte-identical; mirror 64/64; run 2 m 44 s wall |
| GC clean-room (law 21) | `zeldovich.py rm31-clean` | summary TSV byte-identical (SHA 4420cef0...), 320/320 local cases |
| Targeted tests | zeldovich*, rm3x, rm34, thermal_no, carbon*, hoco*, experiments_import, docs_match | 470 passed, 4 skipped; ruff and mypy src clean |

Not re-run: RM-33 (3.3 CPU-h) and RM-27e (2.1 CPU-h); both are INCONCLUSIVE and change no gate verdict. Their tables are taken as delivered.

Reviews: Grok GF (WHOLE 8.5/8/7/8; two survivors in zeldovich_saddle.py boundary cases, sent to HB) and Gemini GG (WHOLE 8/8/7) saved beside this note.

Verdicts carried: RM-34 PASS (first N+O2 surface within the slope gate: 14.6% vs 25%), GC PASS, RM-33 INCONCLUSIVE (direct equilibration infeasible at 2500-3000 K; HA tests a feasible bracketed design), RM-27e INCONCLUSIVE vs literature.
