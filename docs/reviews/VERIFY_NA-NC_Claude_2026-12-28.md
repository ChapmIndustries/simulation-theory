# VERIFY: NA-NC collection (Claude, 2026-12-28 4 PM ET run)

All 29 delivered files passed their SHA-256 check (NA 8, NB 5, NC 14, ND 2). Every delivered path that existed at base 852717b4 is unchanged between that base and main aed044e, so no 3-way merges were needed.

- NA, XB-13 massive walker: re-ran `experiments/massive_walker.py forecast` and `all` here (Python 3.13, NumPy from ci.lock, one thread). Registration hash bf3e9410, forecast JSON hash 2e7f60d7, both free-ray hashes, all 9 ledger hashes and both XB-9 support ledgers (9180e0ae, 659629c7) match the handoff. Verdict lines identical: funding PASS and forecast PASS at both guide strengths (relative drift error 2.19% / 0.47%, loss error 0.054% / 0.094%), neutral/frozen/powered controls PASS.
- NB, clean-room dipole recoil: `experiments/nb_recoil.py all` re-run; the re-run finished 9 of 14 jobs before the container stopped it; all compared snapshots had 0 field differences and all 9 finished jobs' production and reference terminal hashes are equal and appear in the handoff. The other 5 were not re-run here.
- NC, watcher incentives: `watcher_incentives trials` reproduces the outcome counts exactly (91,500 failed initial sample, 203,234 watcher-first, 178 replay, of 294,912; all rows pass). Timing rows (publication_cost) were not re-measured: host-specific.
- ND, Roadmap v1.9.31 and WP v1.0.45: docs tests pass after one fix (run-note citation for experiments/watcher_crossover.py).
- Small fixes: mypy (explicit unpack in massive_walker._charges, behaviour unchanged), ruff (test loop variable; per-file ignore for the SHA-pinned impl/dipole_recoil_ref.py instead of editing it).
- Tests: 132 targeted tests pass; ruff and mypy clean.

Reviews collected: Grok TX (MA-MD) WHOLE 9, one survivor (stable_echo square residual ceiling) handed to OC; Gemini TY WHOLE 9.0 (A 9.5, B 8.5, C 8.5), P1s handed to OC (near/far split) and OD (2D Reed-Solomon).
