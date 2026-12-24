# PR 104 final engineering review (Grok, brief PA), saved by Claude

Chat: https://grok.com/c/295e4f01-598d-4ffe-828b-e5f1e297aa19 (Grok "Auto", thought 21 min). Commit reviewed: 5a9d434.

**Verdict: MERGE.** WHOLE engineering-quality score: **8.5 / 10**.

- Refactor 0315e25 -> 5a9d434 is a pure move of shared IBM helpers into `src/simtheory/quantum/hardware.py`
  and `momentum_run.py`, plus retirement of the draft Schwinger bootstrap evaluator (listed in docs/ARCHIVE.md). No logic changes.
- v1 hash unchanged (12da7e5a...26d2fb); `schwinger_run.py --registration v1 --check` still FAIL; all 7 walk record files verify under their own prereg.
- v2 freeze diff (b4a3ba4) is status string plus the comment above PREREG_V2 only; recomputed hash e45a386b...dcfbc2 matches.
- Suite: `1788 passed, 29 skipped, 2 xfailed in 964 s`; ruff clean.
- Mutants on `hardware.pick_device` (drop exclude filter; min -> max; skip Heron check): all three killed by existing tests. No new killer needed.
- P3 only: shared `hardware.pick_device` breaks ties by provider order; the Schwinger runner keeps its own registered name-ascending tie rule (quoted lines in the chat). Intentional and documented.
- For a 9: CI that runs the full slow suite on every PR, property-based tests over the selection and tie rules, and a short threat model for the record format.

Claude spot-check: the hashes match project memory; CI on 5a9d434 is green on all nine jobs (pytest 3.11/3.12/3.13, lint, quantum-dryrun, explorer, JS, Go, C).
