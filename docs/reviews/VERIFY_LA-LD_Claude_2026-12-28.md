# VERIFY | Claude re-runs of LA-LD | 2026-12-28 8 AM ET run

Base: branch claude/project-thread-ois810 (PR 127) at 142ec5e, Python 3.13 container, CI lock venv.
All 37 delivered files matched their SHA-256 lines. One delivered path had changed since the handoff
base d80a725 (experiments/replica_runner.py, after the replica_core helper move); LC's two additions
(--sampled-challenge flag and dispatch) were 3-way merged with no conflict. mypy fix in far_spectrum.py:227.

| Item | Command | Result here |
|---|---|---|
| LA XB-11 | `python -u -m experiments.walker_magnetized_plasma` | exit 1 (registered FAIL); all 84 stdout lines identical to handoff record 009 |
| LB clean-room | `python -u -m experiments.grover_slab_cleanroom` | PASS, 7 jobs, 3,591 snapshots, 362,026,665 state integers, 0 differences; all 7 final state digests equal the run note table; guard-column acceptance disagreement reproduced |
| LC detection | `python3 -m experiments.replica_runner --sampled-challenge detection` | PASS; every outcome field (hists, digests, roots, canonical_bad=0, controls) identical to STDOUT 042; only timing fields differ. Cost sweep not re-run (CPU timing is host-specific) |
| LD XB-9g | far_source, forecast, measure P and W (OMP 3), score | PASS misses 0; walker.bin f665da6c, green.npz b3982197, point.npz cd7384c4, walk.npz 7777e3d9 all equal the run note; 324/72/36 checks |
| New tests | pytest on the four new test files | 112 passed |

Note on the first LB attempt: it reported cold3/cold5 "ValueError kick". Cause was on Claude's side: while
checking Grok's M03 mutant, grover_slab.py was mutated and restored within the same second with the same
size, so Python reused the stale mutant bytecode. After deleting __pycache__ the run passed as above.
Lesson: after a mutant test, delete __pycache__ before any further run.

Reviews collected: Grok TT on PR 126 WHOLE 9 (M03 survivor is killed by the full grover_slab suite,
test_east_plasma_boundary); Gemini TU WHOLE 9. Project ratings unchanged (Science 9.0, Engineering 8.5).
