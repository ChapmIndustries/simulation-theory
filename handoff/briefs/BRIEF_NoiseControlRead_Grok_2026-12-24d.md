# Brief QA (Grok): outside read 1 of schwinger-n4-noise-v1, plus property tests for device rules

Repo ChapmIndustries/simulation-theory, commit 25c29318d01abf229fab6ef658078335ae91de31 (branch claude/project-thread-o3wrsi, PR 105). Run everything yourself; paste real output.

## Part 1. Freeze read of the DRAFT noise control
Files: src/simtheory/quantum/schwinger_noise.py, experiments/schwinger_noise_run.py, tests/test_schwinger_noise.py,
runs/2026-12-24_schwinger_noise_REGISTRATION_DRAFT.md. Context: v1 failed 16 of 17 on ibm_kingston; v2 (any eligible device except Kingston) is frozen in src/simtheory/quantum/schwinger_v1.py.
1. Does PREREG_NOISE inherit every scientific key of v1 and v2 unchanged (check_shared)? Is the decision rule (first FAIL on the ordered synthetic grid, snapshots descriptive, incomplete data give no decision) well defined and pre-committed?
2. Is Aer's depolarizing parameter right (lambda = 4r/3 for a two-qubit channel with average gate infidelity r)? Derive it.
3. Claude fixed a crash in the synthetic path (bare NoiseModel() shrank the basis; 'x' unknown). Check the fix keeps readout and single-qubit gates ideal and the CZ channel the only noise.
4. Run: pip install -e ".[hardware-plan]" pytest; python -m pytest -q tests/test_schwinger_noise.py; python experiments/schwinger_noise_run.py --dry-run. Do NOT run the production sweep (it would unblind the draft).
5. Mutant harness: (a) first_failure returns the first FAIL including snapshots; (b) cz_error uses r instead of 4r/3; (c) check_shared skips V.PREREG_V2. Each mutant must be killed by an existing test, or give a COMPLETE killer test that passes on the unchanged copy.
6. Verdict: FREEZE, FREEZE WITH EDITS (exact edits), or REVISE. Then a WHOLE quantum-integration score 1-10 for the project as it stands (four walk hardware runs, three passed; Schwinger v1 FAIL; v2 frozen; this control drafted) and what a 9 needs.

## Part 2. Property-based tests (your own engineering-9 item)
Write tests/test_device_rules_property.py with hypothesis (add it to dev extras only if needed; otherwise a seeded random generator over 2,000 cases is fine). Properties for hardware.pick_device and experiments/schwinger_run.pick_device: never returns an excluded or non-Heron-r2+ device; always returns a minimum-queue device; Schwinger rule breaks ties by name ascending; result is independent of backend order for Schwinger. Use stub backends. COMPLETE file, run output, SHA-256.

Format: every new file COMPLETE after a line FILE: path, one fenced block, then its SHA-256. No placeholders, no assert True. You cannot write to Drive or GitHub; give everything in the chat.
