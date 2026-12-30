# VERIFY | XA-XD + WB collection | Claude | 2026-12-30 4 AM ET run

All handoff files SHA-256 checked against the agents' published hashes: XA 22/22, XB 20/20, XC 6/6, XD 6/6, XE 2/2, WB 24/24.
Base drift: briefs based on 0cdfbb2; only experiments/rm15_angles.py had changed since (bbf1be8 helper move): 3-way merged,
now imports `Energy` from simtheory.rm11_paths_core. XA and XB both edited experiments/rm15_score.py: 3-way merged
(XA's --rm17 mode + XB's kinetics_reference RANGES and --reference-audit both kept).

WB's four raw per-step tables (27 MB) are not in the repo: gzipped in the project data folder as
rm16_{8,9}_{fine,site_detail}_2026-12-29.tsv.gz; SHA-256 of the uncompressed tables in runs/2026-12-29_rm16_large_tables.sha256.

## Re-runs here
- RM-17 (XA), H + HO2 at 1500 K, both laws, 6,600 integrations (sub-plan of the registered plan, 4 workers): hits ch4 = 71 (TRANSFER) / 62
  (TRANSFER_SADDLE), ch5 = 71 / 71: identical to runs/2026-12-30_rm17.md. The full 88,460-row plan was started but needs ~3 h here; stopped.
- RM-15 scoring after the merged scorer: `python -m experiments.rm15_score runs/2026-12-29_rm15_primary_raw.tsv runs/2026-12-29_rm15_precision_raw.tsv`
  sorted_rows_sha256 39b7a189... (same as the 12 AM run) and all 26 report lines identical to the scorer at 5cc0595.
- Gauge-walk hw3 (XC) offline rehearsal on the pinned Python 3.12 stack: every bit string and score identical to
  runs/quantum/2026-12-30_gauge_walk_hw3.json; the only differing field is software.python (3.12.3 here vs 3.12.16), which makes the
  strict self-check print "seeded replay differs". ideal PASS, fake_fez PASS. 95 tests pass (q12 venv). Hardware NOT submitted.
- Focused tests (CI venv, Python 3.13): 105 passed (kinetics_reference, rm18, rm15, reactive_md_transfer, qct_ref, encounter_*, rm14);
  ruff clean; mypy src clean.
- Added tests/test_gauge_walk_hw3_ci.py (7 tests, qiskit core only) so CI coverage does not drop: gauge_walk_hw3 coverage without Aer 54% -> 75%.

## Not re-run
RM-18 cells (~1 h), XD clean-room (needs RM-15 per-launch start digests; that is YC's job), RM-16 replay.

## Outside reviews this run
Grok UP (WA/WC): WHOLE 8, 4 scoring survivors (sent to YD). Gemini UQ: WHOLE 7.5; RM-15 is a diagnostic gate not a like-for-like
k(T) comparison; H+HO2 miss is energy flow, not the crest (sent to YA); recommends QPU time for the gauge walk, not HeH.
No score change.

## Codex review fixes (PR 139)
- P1 shared helpers: `Movie`/`lift` moved into src/simtheory/rm14_core.py, `PairTracker` + RM-11/RM-13 registration checks into new
  src/simtheory/rm11_core.py (both verbatim; experiments re-export). rm16_replay no longer imports experiment scripts: its RM-14 prefix
  replay runs `python -m experiments.reactive_md_rm14 ... --target 8192` as a subprocess (new opt-in flag; default run unchanged).
  Re-ran cell 256-291401: t=8192 audit row equals runs/2026-12-29_rm14_results.json (396 s).
- P2 hw3 replay: the self-check now ignores only software.python (the CPython patch release); rehearsal on 3.12.3 exits 0.
