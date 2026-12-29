# VERIFY | TA-TE collection | Claude | 2026-12-29 (4 PM ET run)

Branch claude/project-thread-t345s8 from main 914ea88. All ChatGPT handoff bodies SHA-256 checked (TB 24, TC 6, TD 44 + 14 deletions with matching base hashes, TE 3; TA 9 collected but not landed).

## Integration
- TD (fold) applied first. Main had changed four TD paths after base ada99f7 (rm10_minima moved to src/, optional native import in experiments/rm9.py, sc_clean_room run note): re-applied on top of TD (src/simtheory/rm10_minima.py now imports PEROXIDE from the package; tests/test_reactive_md_peroxide.py imports it from src).
- TB was written against heat_bath2/rm9_bath, which TD deletes: ported to heat_bath.ScheduledLaw and heat_bath.RM9 (block, law, _RM9_IDS, initial, mask). No logic change.
- TC and TD both edited scripts/mutate_h2_curve.py: 3-way merged cleanly. WHITEPAPER: TD + TE 3-way merged cleanly; TE's new rows linking deleted v06/v07 tests and experiments/rm10_minima.py repointed to the consolidated paths. ROADMAP from TE. SC run note: TE's longer version plus Claude's earlier re-run line.
- TA (ReactiveMD v0.8, RM-11 FAIL) patches the deleted reactive_md_v07.py; not landed. Brief VA ports it into the package and must reproduce TA's RM-11 digests.

## Re-runs on the integrated tree (CPython 3.13 venv from ci.lock; qiskit run in a 3.12 venv)
- RM-12 barrier scan (`experiments/rm12_barrier.py`, fresh tree): JSON SHA-256 3a9f0472...ccfc, byte-identical to TB.
- RM-12 hot ladder, keys 291207/291208/291209 both sides, on the PORTED code: all 6 `blocks` and `graphs` files byte-identical to the published receipts (blocks_sha256/graphs_sha256). This also checks TD's fold of the scheduled bath. Old-law control arms re-run separately.
- QuantumH2 v0.2 `python -m simtheory.quantum.h2_draft --tc`: stdout 2395 bytes SHA-256 ee5d955a...a2ac, identical to TC command 009; forecast PASS 512/512, Wilson lower 0.99255. Hardware NOT run.
- Tests: 395 passed / 4 skipped on the touched files without native; with native _rm9 built, test_rm12, test_rm9, test_bond_events, test_reactive_md_peroxide 98 passed. ruff clean; mypy src clean (154 files).

## Reviews
- Grok UJ (SA-SD): A 6, B 6, C 9, D 8. A/B lowered for registered FAILs, which is not a code defect. Survivors (constants, tolerances) sent to VD.
- Gemini UK: WHOLE 5 (rigor 9, realism 4). P0s = secondary O-O minima (TA removed them on the scanned paths) and frozen H2 (TB: H2+OH transfer ~1.07 eV vs ~0.24 eV published). Next step = fit barriers (VA).
No score change.
