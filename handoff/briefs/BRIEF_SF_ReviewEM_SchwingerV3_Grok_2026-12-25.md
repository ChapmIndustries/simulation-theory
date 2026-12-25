# SF (Grok): break the new EM contract, and outside read 1 of the Schwinger v3 registration draft
Repo https://github.com/ChapmIndustries/simulation-theory commit 5eb2f00191454c29583a7e6c5cc93e04e7107a13 (PR 107). Clone and run everything yourself; paste real output. You cannot write to Drive or GitHub; give everything in the chat.
Part 1, lattice EM (src/simtheory/contracts/lattice_em.py, docs/contracts/CONTRACT_LatticeEM_v0.1.md, tests/test_lattice_em.py, experiments/lattice_em_run.py, runs/2026-12-25_lattice_em_first.md):
- Try to break the exact audits (Gauss residual, token totals) with adversarial integer states (huge values, many tokens, 3x3 lattices, ties). Paste any counterexample state.
- Apply at least five REAL mutants to lattice_em.py (e.g. round half up, swap step order, drop one current sign, tie order change, wrong periodic index in step_arrays) and paste which tests fail; any mutant that survives is a finding.
- Re-run experiments/lattice_em_run.py and confirm or refute the run note numbers.
- Scores 1-10: contract, code, tests, and the physics claims; what a 9 needs.
Part 2, schwinger-n4-v3 registration DRAFT (src/simtheory/quantum/schwinger_v3.py, experiments/schwinger_run.py, tests/test_schwinger_v3.py, runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md): an outside pre-freeze read. Is every check, margin and decision rule fixed before data; can the in-job two-qubit error probes ever change a verdict; can a partial job be replaced after seeing results; is anything loosened relative to v1/v2? Recommend FREEZE or REVISE with exact required edits.
