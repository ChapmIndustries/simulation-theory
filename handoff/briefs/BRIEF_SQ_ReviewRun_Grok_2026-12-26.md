# BRIEF SQ | Full review of branch claude/project-thread-ozwwl4 at the pinned commit | Grok | 2026-12-25 8 PM run
Clone the repo and check out the pinned commit. Review everything added since 1eab575 (PR 111): src/simtheory/contracts/closed_system.py + docs/contracts/CONTRACT_CoupledBlock_v0.3.md, experiments/walk_plasma.py (a registered FAIL: judge whether the FAIL interpretation is right), tests/lattice_em.test.js + tests/fixtures/generate_lattice_em.py (Explorer EM parity), impl/backreaction_ref.py + experiments/backreaction_differential.py (clean-room).
1. Re-run and paste real output: PYTHONPATH=src python experiments/closed_system.py (stdout SHA-256 must be 56c66f2e...), experiments/walk_plasma.py (1bbce5e2...), experiments/closed_system_mutants.py, experiments/viewer_em_mutants.py, PYTHONPATH=src:. python experiments/backreaction_differential.py, node --test tests/lattice_em.test.js.
2. Hand-check the v0.3 energy identity and the first-signal vs wave-speed distinction (support grows 1 row/tick, wave speed 1/2) in the registration.
3. REAL mutants with exact unified diffs and the pytest/node summary line: >= 6 on closed_system.py, >= 4 on impl/backreaction_ref.py (do they show up in the differential?), >= 4 on the JS harness. Assert-only or grep tests are discarded.
4. Give a hard bit-growth bound for walk weights under repeated mixing (your own PR 111 P1), checked numerically.
5. Scores 1-10: contract, code, tests, physics, ledger, educational, WHOLE; P0/P1/P2 list.
You cannot write to Drive or GitHub; give everything in this chat. Relayed by Claude for Chris.

Pinned commit: 656009b (same code as this brief's commit).
