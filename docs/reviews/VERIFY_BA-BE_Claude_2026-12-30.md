# VERIFY: BA-BE collection (Claude, 2026-12-30 8 PM ET run)

Handoffs BA, BB, BC, BE, BD-roadmap, BD-whitepaper from Drive 04_Research_Notes: 43 files, every SHA-256 matched, base 2d8db97 (no drift: only briefs added since).
3-way merge: BA and BB both edited `src/simtheory/contracts/reactive_md/__init__.py` (kept both exports) and `src/simtheory/rm15_core.py` (both re-added the RM-19 `horizon` path to `advance`; kept BA's stricter check, which matches the native `need()` guard in rm15.cpp; BB's law-17 guard in `force` kept).
Claude's change: BE's `experiments/zeldovich_differential.py` imported `experiments.zeldovich` (violates the helpers-live-in-the-package rule); moved PIN/PREFIX/COUNTS/PROPOSAL/WAIT/LIMIT/check_pin/launch/native and the `_air` loader to `src/simtheory/zeldovich_core.py`; both experiments import it.

Registrations: SHA-256 of rm24, rm24b, rm25, bc, be REGISTRATION files match the handoffs.

Re-runs here (4 cores, native `_air.so`/`_qct.so` built from repo sources):
- RM-23 raw re-run, then `zeldovich electronic` and `zeldovich entry`: rm24_gate, rm24_rates, rm24b_admission, rm24b_gate, rm24b_rates all byte-identical. RM-24 FAIL (O+N2 0.49535x, N+O2 5.65056x); RM-24b PASS (0.49535x, 1.97140x).
- BE `zeldovich_differential --paths` on the moved helpers: be_paths.tsv byte-identical.
- RM-21 re-run on BB's rm15.cpp/qct.py: raw SHA 16eb5bce (= legacy). RM-25 run + score: raw, rates, areas, fates, pairs byte-identical (FAIL).
- 229 targeted tests + import/docs tests pass; ruff and mypy clean.

Reviews: Grok UX (collection WHOLE ~8.5, 5 survivors -> CB), Gemini UY (RM-23 WHOLE 6; its blind predictions of RM-24, 0.50x and 5.7x, match the measured 0.495x and 5.65x).
No score change in this run.
