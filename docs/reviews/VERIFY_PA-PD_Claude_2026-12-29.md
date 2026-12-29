# VERIFY | Claude re-runs of the PA-PD collection | 2026-12-29 12 AM ET run

Collection: 5 ChatGPT handoffs (PA-PE, 37 files), every SHA-256 matched; no
base file changed between 3ebfda1 and main 9ed5244, so no 3-way merges.
Container: CPython 3.12, CI lock (NumPy 2.3.5), 4 CPUs.

| Item | What Claude re-ran | Result |
|---|---|---|
| PA ReactiveMD v0.1.1 guards | tests/test_reactive_md_guards.py (21) and the unchanged prior suites test_reactive_md, test_reactive_md_cleanroom, test_reactive_bend, test_reactive_stencil | 21 passed; 53 passed + 1 xfail (pre-existing). In-range roots unchanged. Registered 96-trajectory differential not re-run (cleanroom test suite covers the pinned-width path). |
| PB RM-3 substeps | tests/test_reactive_subcycle.py (20); `reactive_md_rm3.py ladder`, `predict`, `observe` (--workers 2) | 20 passed; gates A1 A2 A3 B1 B2 all PASS; count deviations -0.391%, -0.080%, +0.496%, +0.236% identical to the note: **RM-3 PASS reproduced** |
| PC fast kernel + RM-H2O | tests (15 + 17 mutants + 5); `experiments/rm_h2o.py run` (249 CPU s) | all pass; final root a10ccb96..., SHA of all roots 3043eadf..., movie 614ce143... all match the note; gates P W I E pass, C fails: **RM-H2O FAIL reproduced** |
| PD XB-15 free recoil | forecast (pin f381731c...), `free_recoil.py pulse neutral live frozen` | all 8 row transcripts match the note; physics PASS overall: **XB-15 PASS reproduced** |
| PE docs | tests/test_docs*.py | 6 passed, 2 skipped |

Static: ruff clean, mypy src clean (139 files) on the collection with no edits.

Reviews: Grok UB (docs/reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md): WHOLE A 8.2,
B 8.3, C 8.8, D 8.0; both survivors reproduced and now killed by new tests.
Gemini UC (docs/reviews/REVIEW_ReactiveMD_v0.2_UC_Gemini_2026-12-28.md): WHOLE 7.0;
its P0 (hot-H failure = time-step resolution of one core collision) is the same
diagnosis PB reached independently in RM-3.

No score change: the chemistry dimension's new artifacts still carry registered
FAILs (RM-1, RM-2, RM-H2O) and both outside WHOLEs for ReactiveMD are below 9.
