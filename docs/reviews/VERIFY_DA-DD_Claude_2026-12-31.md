# VERIFY | DA-DE collection | Claude | 2026-12-31 4 AM ET run

Base 8ca7460 (all delivered paths unchanged between 8ca7460 and 41eb4a0, so no 3-way merges). Six Drive handoffs, 58 files, every SHA-256 matched. No file was delivered by two handoffs.

## Re-runs (fresh container, 4 cores)
- RM-23 base campaign rebuilt from scratch (`zeldovich run`, 3 workers): raw e13c5ba3..., statics/fates/rates/gate TSVs byte-identical.
- RM-24 electronic and RM-24b entry tables regenerated: byte-identical.
- DA RM-28 (`zeldovich rm28`): rates ea1d4f43, slopes ada2462e, gate fdfb39a6, all byte-identical to the delivered tables. Registration 5d0b5a22 checked before analysis. RM-28 PASS confirmed.
- DB RM-27b, DC RM-29 and DD RM-26b were not re-run this run (RM-26b costs about 53 CPU-minutes on 8 workers); their unit tests pass with native extensions.

## Tests
- 299 passed, 6 skipped: test_rm28, test_rm29, test_cf_survivors, test_carbon_energy, test_carbon_score, test_hoco_saddle, test_thermal_no, test_carbon, test_carbon_observer, test_zeldovich, test_heat_bath, test_experiments_import, test_docs_match (natives _carbon, _qct, _air, _air_box, _air_draw built).
- ruff clean; mypy src clean (213 files).

## Grok DF survivors, re-checked with natives on the DA-DD tree (Grok's targeted set)
- M1 heat_bath `u >= _grid(k)` -> `>`: SURVIVOR (287 passed).
- M2 carbon A0 +1: killed (13 failed) by DB's new tests.
- M4 nitrogen._drift `>` -> `>=`: SURVIVOR.
- M8 heat_bath `u < _probability` -> `<=`: killed (2 failed) with natives.
- M11 carbon.radial `r < 0` -> `r <= 0`: SURVIVOR.
Real survivors M1, M4, M11 go to the next brief.
