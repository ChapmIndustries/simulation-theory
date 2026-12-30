# VERIFY | YA, YC, YD collection | Claude | 2026-12-30 8 AM ET run

- Handoffs: YA (23 files), YC (17), YD (2 + roadmap + white paper) from Drive 04_Research_Notes `*-handoff_ChatGPT_2026-12-30b.txt`; every FILE block SHA-256 checked, 0 mismatches. Each committed on its base 4fb8841 and merged with git.
- Hand merges: YA and YC both edited `experiments/reactive_md_rm15.py` (RM-19 `paired19`/`_controls` vs YC `--start-digest`/`--starts-only`, `plan_jobs`) and `experiments/rm15_score.py` (RM-19 shared-path check vs YC digest check). Kept both; `PAIRED` gains `911: (9, 11)`; for law 11 the start digest is compared with the law-9 control, not law 10.
- `python -m experiments.reactive_md_rm15 runs/2026-12-29_rm15_plan.tsv --starts-only` on the merged code: full TSV SHA d60f7af7436e4cc7..., keyed digests ffe8209d90b66b79... = YC's published values (46,470 launches byte-identical).
- `python -m experiments.yc_replay` on those starts (4 workers, ~14 min): `yc_detail.tsv` and `yc_summary.tsv` byte-identical to the committed files (matched-start status + product mask 456/456 reproduced). The `--native-check` stage did not run to completion here (the native module was removed mid-run by an unrelated checkout); not re-run.
- Targeted suite with native kernel loaded: tests/test_rm15.py, test_reactive_md_transfer.py, test_yc_walk.py, test_yc_digest.py, test_yc_replay.py: 110 passed. `ruff check` clean; `mypy src` clean (171 files).
- Not re-run: RM-19 campaigns (4.6 CPU h), hw3 clean-room JSON (needs qiskit-aer venv).
- Not landed: YB (law id / ruleset clash with YA, ported by ZA) and WD (19 conflicts, re-applied by ZC).
