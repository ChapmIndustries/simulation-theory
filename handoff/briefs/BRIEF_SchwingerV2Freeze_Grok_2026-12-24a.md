# Brief OA (Grok): schwinger-n4-v2 FREEZE/AMEND read, PR 49 merge check, quantum re-score | 2026-12-24

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-f3392i, commit given in the
relay message (PR 104). Clone it and run things yourself; paste real output.

## 1. The v2 draft (protocol read)
Read runs/2026-12-24_schwinger_n4_v2_REGISTRATION_DRAFT.md and PREREG_V2 / CLOSED / REGISTRATIONS / closed() and the
new `exclude` check in _backend_problems in src/simtheory/quantum/schwinger_v1.py, and the changes to
experiments/schwinger_run.py (pick_device exclude, closed-id refusal, --registration, check() accepting any known
registration). Your own draft (brief NA) used "lowest two-qubit error"; Claude kept v1's fewest-pending-jobs rule and
excluded ibm_kingston instead (reason in the note). Say whether you accept that or why not.
Verdict: FREEZE (no edits), FREEZE WITH EDITS (exact edits), or AMEND (what blocks). Look for: any field that differs
from v1 other than id/status/selection/exclude/prior/reading; any way a record from an excluded or non-selected device
could verify; any way v1 could still be submitted; whether the claim/reading text over-claims.

## 2. The PR 49 merge
PR 49 (Schwinger v0.2 contract, runner, tests) was merged into this branch with a 3-way merge; conflicts were
.github/workflows/tests.yml (both blocks kept) and src/simtheory/quantum/schwinger_record.py (main's engine refactor
kept, PR 49's verifying run_verdict kept). Check: the v1 hash is still 12da7e5a...d2fb; `python -m pytest -q
tests/test_schwinger_v1.py tests/test_schwinger_v2.py tests/test_schwinger_run.py` (needs qiskit, qiskit-aer,
qiskit-ibm-runtime, qiskit-qasm3-import); `python experiments/schwinger_run.py --check
runs/quantum/2026-12-23_schwinger_v1_ibm.jsonl` prints FAIL. Write 3 or more killer tests in
tests/test_schwinger_v2_grok.py that a plausible mutant would pass (e.g. drop the exclude check, let closed ids
through) and show each mutant fails them, with an unchanged copy passing.

## 3. Re-score quantum with the full hardware history
Your NA score (WHOLE quantum 6) said the Kingston Schwinger run was "the sole hardware attempt". It is not. IBM runs so
far: walk PREREG v2 PASS on ibm_fez (2026-12-12, runs/2026-12-12_walk_hardware_ibm_fez.md); walk replication PASS on
ibm_kingston (2026-12-13, runs/2026-12-13_walk_replication_ibm_kingston.md); phase-sensitive witness v1 FAIL on
ibm_kingston and v2 PASS on ibm_fez (runs/2026-12-13_walk_momentum_ibm_kingston.md, runs/2026-12-14_walk_momentum_v2_ibm_fez.md);
Schwinger v1 FAIL 16/17 on ibm_kingston. Give a WHOLE quantum-integration score 1-10 with that history, and say what a 9
needs. Be as hard as you like; just base it on the facts.

Deliver: a review file `FILE: docs/reviews/REVIEW_SchwingerV2_Freeze_Grok_2026-12-24.md` and the test file, each
COMPLETE after its FILE line in one fenced block, then its SHA-256. No placeholders.
Relayed by Claude for Chris. You cannot write to Drive or GitHub; give everything in this chat.
