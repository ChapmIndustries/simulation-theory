# VERIFY JA-JE | Claude | 2027-01-01 4 AM ET run

Collection of the ChatGPT 2027-01-01a handoffs (base 0a7734f) onto PR 152's branch (f75eda9).

- Transfer: JA 26, JB 24, JC 11, JE 21, JD 2 files; every body SHA-256 matched.
- Base drift: only mixed.py, mixed_box.py, test_screened_oxidation.py and reactive_md/__init__.py changed since 0a7734f (PR 152's law-24 move). Three-way merged; law 25 moved by Claude into `activated_oxidation.py`, references rewritten (`so.` / `ao.`).
- Tests: 198 targeted tests pass with natives built (RM-38b, ChemistryEM + differential, RM-39, HOCO_ESCAPE, carbon observer, mixed reference/results, screened oxidation); docs tests pass; ruff + mypy src clean.
- RM-36c re-run after the move (4-core container, ~5 min per box): law 24 draw 0 and law 25 draws 0-3 reproduce audit.tsv, census.tsv, metadata.json, starts.jsonl and links.jsonl byte for byte against runs/2027-01-01_rm36c_receipts.tsv (final roots 1e69b58e..., 8910082b..., ...). `check`, `verify`, `fluxcheck`, `paircheck` exit 0.
- RM-39b full panel (`--rm39b --trace-dir`, 573 CPU s): prints RM-39b PASS; all 10 trace SHA-256 values match runs/2027-01-01_rm39b_traces.tsv; summary TSV byte-identical.
- Not re-run: RM-38b cell arms (multi-hour), RM-27g 960 adducts + 52,000 thermal launches; their targeted tests pass.
- Grok JF survivor (rm39 BAND/2) handed to KC.
