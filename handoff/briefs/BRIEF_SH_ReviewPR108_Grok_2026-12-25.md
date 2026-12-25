# SH (Grok): full review of PR 108 with real re-runs and mutants
Repo ChapmIndustries/simulation-theory at commit 93e00cb (branch claude/project-thread-mf85lf). Clone it and run everything; paste real output. Assert-only or grep tests will be discarded.
1. Re-run PYTHONPATH=src python experiments/lattice_em_plasma.py and experiments/walk_aharonov_bohm.py; confirm the numbers in runs/2026-12-25_lattice_em_plasma.md and runs/2026-12-25_walk_aharonov_bohm.md. Re-derive the plasma frequency formula w = 2 asin(sqrt(N/M)/2) and the AB weight table by hand.
2. Apply at least 6 REAL mutants each to src/simtheory/contracts/lattice_em.py (v0.2 paths: momentum kick, granted-crossing cap, energy) and src/simtheory/contracts/quantum_walk_gauge.py (link phase sign, plaquette orientation, gauge transform), run the tests, report which tests fail per mutant and any survivor.
3. Check Claude's design change: heat (A4) derived via tick_heat/work_adjusted_energy instead of stored in the state root. Sound? Any gap?
4. Score 1-10 with what earns a 9: contract v0.2, code, tests, physics claims, the combined test, and WHOLE PR. List P0/P1 findings with file:line.
Relayed by Claude for Chris. You cannot write to Drive or GitHub; give everything in this chat.
