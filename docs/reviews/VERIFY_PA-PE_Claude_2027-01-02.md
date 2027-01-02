# VERIFY PA-PE | Claude | 2027-01-02 (4 AM ET run)

- All six ChatGPT handoff files found on Drive (04_Research_Notes); 51 FILE blocks, every SHA-256 matches. Base 5a95801 differs from main 173dcc6 only by handoff briefs; no overlaps between PA, PB and PE.
- PB RM-49b (LatticeEM3D v0.2, 0x454D0009, exact div B): `python experiments/rm49.py --rm49b` re-run here; dispersion signal, 3D and 2D radiation traces, energy and divergence-count SHA-256 (dee87da7, 7e19225c, 67f61990, ade5eadb, 24d96a05) all match the run note. PASS confirmed.
- PA RM-50 (ChemistryEM3D v0.1): `python experiments/rm50.py` re-run; 41 of 42 stdout lines verbatim in the handoff, verdict line `RM-50 FAIL` matches. Registered FAIL on capture confirmed.
- PC RM-51 (for PR 151): applied on b1fdb71 (which already contains law 31 as 8a291ae); `experiments/rm51.py all` re-run (2 min), all 7 TSVs byte-identical; 8 tests pass. Stored as handoff/patches/PC_2027-01-02b/.
- PE RM-52: not re-run (8,900 CPU s); new tests pass (test_rm52, test_of_witnesses).
- ruff and mypy clean; targeted tests for the new modules (152) pass. Full suite left to CI.
