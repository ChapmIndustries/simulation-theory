# VERIFY | EA-EE collection | Claude | 2026-12-31 (8 AM ET run)

Base of the handoffs: 3a3a03f. Collected onto claude/project-thread-b33flv (PR 145 branch 7nlpu5 at c5280d9 plus these handoffs).

## Transfer
All six ChatGPT handoff files (EA, EB, EC, EE, ED-roadmap, ED-whitepaper) extracted with per-file SHA-256 checks: 58 FILE blocks, 0 mismatches, 1 DELETE (impl/zeldovich_ref_v2.py, EC). Each handoff was committed as its own branch from 3a3a03f and merged, so git did the three-way merges.

## Merges
- EB and EC both appended tests at the same place in tests/test_thermal_no.py: kept both.
- EA edited law 19 inside carbon.py, but c5280d9 had moved law 19 to hoco_saddle.py (Codex P1, one contract per module). Resolution: carbon.py keeps c5280d9's version; law 20 (HOCO_PATH, 0x434D0013) goes into its own module src/simtheory/contracts/reactive_md/hoco_path.py; hoco_saddle._corrected takes an optional `motif` callable that law 20 passes (law 19 calls it with none, so law 19 is unchanged). EA's experiments and tests were re-pointed to `hs.` / `hp.`.
- ED's documents and EC's link edits merged without conflict; no stale reference to zeldovich_ref_v2 remains.

## Re-runs
| Item | What was re-run | Result |
| --- | --- | --- |
| EA RM-27c | full `carbon ea-run` (52 batches, 52,000 launches, 3 workers, ~4 min) + `ea-score` on the merged code | all 52 batch SHA-256 equal to EA's; raw rm27c.tsv 44c952fb... equal; gate and outcomes TSVs byte-identical. Verdict FAIL (slope) reproduced. |
| EE RM-30 | `zeldovich rm30-run` (4 workers, 157 s) + `rm30` | rates, thermo, controls, fates TSVs byte-identical. FAIL 2/4 reproduced. |
| EB RM-26c | `dd_tape` (8 tapes) + `thermal_no --rm26c --jobs 4` (~3.5 min total) | all 8 RM-26c TSVs (audit, branches, breaks, entries, flux, losses, rates, series) byte-identical. PASS reproduced. |
| EC | covered by tests below | |

Checks: ruff clean on src/tests/experiments/impl; mypy src clean (215 files); 149 targeted tests pass, 3 skipped (carbon, carbon_energy, carbon_score, carbon_observer, hoco_saddle, rm30, zeldovich_ref, docs_match, experiments_import). Full suite left to CI.

## Reviews
Grok EF (docs/reviews/REVIEW_EF_Grok_2026-12-31.md): WHOLE 9/8/8/8, no P0, five survivors run without natives (to FC). Gemini EG (docs/reviews/REVIEW_EG_Gemini_2026-12-31.md): WHOLE 8/7/7/7; its HOCO table and RM-26b causes fed briefs FA and FE. Its JANAF K values are recalled, not verified (FG asks it to verify).

No score change.
