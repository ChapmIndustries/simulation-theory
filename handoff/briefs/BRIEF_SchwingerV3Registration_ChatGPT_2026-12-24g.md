# Brief SA (ChatGPT): draft the third Schwinger hardware registration, with the two-qubit error measured in the same job

Repo ChapmIndustries/simulation-theory, branch claude/project-thread-8ucgwj (PR 106), commit 6626aea (pin raw URLs to it).
Read first: runs/2026-12-24_schwinger_noise_v1_RESULT.md (calibration models pass 17/17 though Kingston v1 and Fez v2
both failed 16/17; depolarizing CZ error 0.004 passes, 0.008 fails; exploratory effective error ~0.005),
runs/2026-12-24_schwinger_noise_v1_REPLAY.md, experiments/schwinger_run.py, src/simtheory/quantum/schwinger_v1.py,
src/simtheory/quantum/schwinger_hw.py, docs/THREAT_MODEL_QuantumRecords.md.

## Goal
A registration DRAFT `schwinger-n4-v3` whose design answers the noise result: the same job that runs the 18 Schwinger
circuits also measures the two-qubit error on exactly the physical qubits and couplers chosen, and a rule fixed in
advance says what that measurement means for the verdict.

## Deliverable (complete files)
1. `src/simtheory/quantum/schwinger_v3.py` (or an extension of v1): PREREG_V3 dict with status "DRAFT", the in-job
   error estimator (e.g. mirror / echo circuits of k CZ layers on the chosen pairs, k fixed, with its formula and
   its known bias), and the decision rule. Suggested shape (change it if you can justify better): primary test is
   the unchanged 17-check v1 rule; a secondary, registered reading compares the measured per-pair error with the
   0.004 / 0.008 noise-control thresholds, so a FAIL with measured error above 0.008 reads "noise-limited, as the
   control predicts" and a FAIL below 0.004 reads "model incomplete". No admission gate that lets us drop a run
   after seeing it. Fewer ticks only if you argue it in the note.
2. Runner support in experiments/schwinger_run.py (registration selectable, records the error circuits in the same
   JSONL chain), with a fake-provider path only.
3. Tests: estimator recovers a known depolarizing rate within a stated tolerance on Aer (pinned qiskit 2.6.3,
   aer 0.18.4); runner refuses a non-FROZEN v3 for hardware; records for the error circuits are hash-chained.
4. `runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md`: plain-language note (question, design, rule, cost in QPU
   seconds against the 10-minute monthly open-plan budget, what each outcome would mean, threats).

## Format and acceptance
Every changed or new file COMPLETE after a line FILE: path, one fenced block, then its SHA-256 (UTF-8, LF, final
newline). Put them all in one attachment SA-handoff.txt AND save it byte-for-byte as plain text to Google Drive
folder 1Asj5WLJhbKTPoz7B-srPEV0zMjjSAln- named SA-handoff_ChatGPT_2026-12-24.txt; give its Drive file id.
Paste real pytest output. Do NOT submit any IBM job, do not change any FROZEN registration or anything under
runs/quantum/. Status stays DRAFT: two outside reviewers read it before it freezes.
