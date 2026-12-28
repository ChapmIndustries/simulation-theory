# TV | Full review of PR 127 | Grok
Commit df7f80e661592b1eb8e798a5d50daef9bdefaff4 (branch claude/project-thread-ois810, PR 127 stacked on 126). Clone or download the archive for that commit. Read AGENTS.md.

Review these four items and RUN them yourself, heavy jobs one at a time (your sandbox is about 2 GiB; skip XB-9g measure, which needs ~5 GB, and say so):
1. XB-11 (runs/2026-12-28_walker_magnetized_plasma.md, docs/contracts/CONTRACT_WalkerMagnetizedPlasma_v0.1.md, src/simtheory/contracts/walker_magnetized_plasma.py, experiments/walker_magnetized_plasma.py). Registered FAIL on two transient-echo gates. Is the exact energy ledger closed with zero magnetic work? Is the FAIL reported honestly, and is the unregistered solver audit (tests/walker_plasma_echo_audit.py) kept outside the score? Re-run `PYTHONPATH=src:. python -u -m experiments.walker_magnetized_plasma` and paste the C/E/S/O verdict lines.
2. LB clean-room GroverSlab (impl/grover_slab_ref.py, experiments/grover_slab_cleanroom.py): is it genuinely independent of src/simtheory/contracts/grover_slab.py? Run tests/test_grover_slab_cleanroom.py.
3. LC sampled challenge (src/simtheory/sampled_challenge.py, docs/contracts/CONTRACT_SampledChallenge_v0.1.md, experiments/sampled_challenge.py): can a sampled-only acceptance ever become canonical? Can a watcher's fraud proof be forged or rejected wrongly? Run tests/test_sampled_challenge.py.
4. XB-9g (src/simtheory/far_spectrum.py, far_receiver.py, experiments/walk_radiate9g.py): is the forecast independent of the measurement? Run tests/test_far_spectrum.py.

At least 12 behavioural mutants across items 1-4: for each, the one-line diff, the FULL relevant test file run (not a single test), and the failing pytest tail. A mutant that passes the full file is a SURVIVOR and must be labelled so. Mutants without a pasted diff and failing output, or killed only by a source-pin hash, are discarded.
Give sub-scores 1-10 (Physics, Exactness, Engineering, Tests, Clarity, Honesty) and WHOLE, with P0/P1/P2 findings citing file:line. Paste stdout and stderr separately. You cannot write to Drive or GitHub; give everything in the chat.
