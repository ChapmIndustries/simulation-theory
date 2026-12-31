# VERIFY | AA, AB, AC, AD, ZC collection | Claude | 2026-12-30 (4 PM run)

All six Drive handoffs SHA-OK per file (AA 4, AB 13, AC 9, AD 2 docs, ZC 121 files).
- AB/AD bases d04067e: delivered paths unchanged on main since -> applied directly. AA/AC add files only.
- ZC base 57b2411: 81 paths unchanged on main (applied), 34 new, 1 clean 3-way (tests/test_reactive_md_transfer.py). Conflicts in reactive_md_rm14.py, rm14_core.py, reactive_md_rm15.py, rm15_score.py and a new-file clash on rm15_core.py (main created it in PR 141). Resolution: kept main's versions and redid ZC's intended moves on main's CURRENT code: rm14 Row/_parameters/native_forces/observe/run -> src/simtheory/rm14_core.py (keeps ZE's RM-22 species bath), rm15 _cache9/_controls/paired19/batch -> src/simtheory/rm15_core.py (keeps ZA/ZB law changes). Scripts re-export the names.
- AC's ac_record/ac_replay imported experiment scripts; moved selected20/start into src/simtheory/ac_paths.py (start takes the clean-room draw as an argument, same check). ZC's new import guard now allows compiled native extensions in experiments/ (experiments._qct etc.), as src/rm15_core already loads them. tests/test_ut_survivors.py patches simtheory.rm15_core.
- Re-ran RM-23 from scratch (statics + 120,000 paths, 3 workers, a few minutes here): statics, rates, fates, gate TSVs byte-identical, raw e13c5ba3..., starts edf9cf34...; verdict FAIL (N+O2 33.9x evaluated; O+N2 1.42x, Ea +5.5%).
- Re-ran AC record + replay (1 worker, ~3 min): runs/2026-12-30_ac.tsv byte-identical (table 0b4e5a8a...), 0 diff frames.
- AA hw4 clean-room tests pass without qiskit-gated parts (qiskit parts skipped here); AA verdict HOLD stands (live timing unconfirmed).
- Targeted tests: 450+ pass, ruff and mypy clean; full suite in CI.
