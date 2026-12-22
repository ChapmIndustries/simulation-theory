# Review: shared verdict engine (a44f766) and CD-v1 code path, Grok, 2026-12-21 (brief FB)

Saved by Claude from grok.com chat https://grok.com/c/1988ff84-7f82-47a4-952d-b58931e54f86 (summary; Grok's own words quoted where marked).

**Part 1, engine refactor.** Characterization suite 47/47 on parent 91302f5 and on a44f766; existing mutation suite 5/5.
Grok's own old-vs-new comparison script ran verify + run_verdict on all 13 archived runs/quantum/*.jsonl files:
"13 files, 0 differences" (about 11.5 min, not rerun by Claude). Three own mutants: hash_invert killed by 42
characterization rows; readout_shots_ignore and parent_reset survived the characterization rows, so Grok wrote killers.
Claude reworked them to the tmp_path harness of tests/test_record_mutations.py (control copy must pass, mutant must fail):
tests/test_record_engine_grok_killers.py. Findings: three P3 notes (_bits_ok rejects explicit zero counts; bad tick
skips measurement errors by design; walk tick coverage compares sorted lists, order still enforced by parent chain).
No P0/P1.

**Part 2, CD-v1 code vs frozen registration.** Every rule sentence checked (seeds, updates, keys, RNG, kernels, equal
within-seed averaging, gates, conservation, h = 1.97 SD/64, target, margin, thresholds, smoke): "No mismatches."
Brief EA killers (wrong window, sign flip, ddof) redelivered; Claude reworked them to tmp_path:
tests/test_fhp_pair_closure_long_lag_grok.py. 5 killer tests pass here.

**Scores.** Engine refactor correctness 9/10. WHOLE Engineering quality 8/10.
