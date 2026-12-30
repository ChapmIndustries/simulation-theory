# VERIFY | ZA, ZB, ZD, ZE, ZF collection | Claude | 2026-12-30 12 PM ET run

All handoff files SHA-256 checked on extraction: ZA 27/27, ZB 17/17, ZD 6/6, ZE 12/12, ZF 2/2 (0 mismatches). Base 57b2411; main 1cf8797 differs from base only in experiments/reactive_md_rm15.py (e001045) among delivered paths, so every modified file was 3-way merged (main, base, agent).

Hand merge: ZA (HO2OH_SADDLE laws 12/13) and ZB (SPIN_WEIGHTED law 14) both edited experiments/rm15.cpp, experiments/reactive_md_rm15.py and src/simtheory/qct.py. Conflicts resolved by keeping both: law whitelists now 6, 8-14; ZB's int-range `param` parsing and paired/control modes kept; `saddle20` path passes ZB's spin argument (always 0 for laws 12/13). ZE edits were conflict-free.

Re-runs on the merged branch (4 CPU container):
- RM-21 (`--rm21`, 3,812 launches, ~9 min wall): raw rows SHA 16eb5bce... equals the run note; all six scored TSVs (controls, fates, gate, pairs, rates, times) byte-identical. Registered FAIL reproduced, with ZA's saddle law compiled into the same kernel.
- gauge_walk_hw4 `--rehearse` (Python 3.12.3, pinned qiskit 2.6.3 / Aer 0.18.4): evidence JSON identical to runs/quantum/2026-12-30_gauge_walk_hw4.json except software.python (3.12.3 vs 3.12.16). Offline PASS reproduced. No IBM contact.
- RM-22 bath legacy check: old-code (57b2411) and new-code bath tapes byte-identical (RM-16 323 draws SHA 45cdd914..., RM-18 166 draws SHA f8f1bbbe...); preparation root 6ca3f0f6... Full RM-22 campaign (3.9 CPU-h) not re-run.
- RM-15 regression on the merged kernel (46,470 rows, ~12 min wall): sorted SHA 39b7a18923ba26c7fde8fa7fbffefd1048cd94246f08e9149fabfcdb96c22c10, identical to the published value.
- Tests: 358 passed, 1 skipped on the targeted chemistry/quantum set; docs/entrypoint/import tests 18 passed; ruff and mypy clean.

Grok UT survivors M8, M9, M11 re-run here with the native kernel: all three survive (138 passed). Sent to ChatGPT (AC).
Not collected: ZC (ChatGPT still running at 12:30 PM ET: RM-13/RM-14 replays match, coverage 90.59%). Gemini UU produced no review (could not open its input Doc).
