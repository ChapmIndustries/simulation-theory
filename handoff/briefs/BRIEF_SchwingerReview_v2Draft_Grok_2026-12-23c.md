# Brief NA (Grok): review the Schwinger hardware FAIL, draft schwinger-n4-v2, score science and quantum | 2026-12-23

Repo ChapmIndustries/simulation-theory, commit given in the relay message (branch claude/project-thread-1h9hd7).
Run everything yourself; paste real output. Complete files only (FILE: path, one fenced block, SHA-256). No placeholders.

## Part 1: review of the registered Schwinger FAIL (runs/2026-12-23_schwinger_v1_ibm_kingston.md)
The frozen rule schwinger-n4-v1 (PR 49 branch claude/project-thread-3kd1fc, runs/2026-12-13_schwinger_v1.md and
src/simtheory/contracts/schwinger.py there) ran once on ibm_kingston, job dcluafu3bgfs73dsjv50: 16 of 17 checks, FAIL.
1. Recompute every one of the 17 checks from the archived records on the branch (runs/quantum/*schwinger*), with your
   own code, against the frozen thresholds. Do you get the same 16/17 and the same failing check? Show a table.
2. Is the run note honest: does it claim anything beyond what one run on one device shows? Quote lines to fix.
3. Was anything changed after the registration hash was fixed? Compare the hashed files with what ran.
Scores: result integrity, run note, and the WHOLE quantum-integration dimension (1-10, with the evidence).

## Part 2: DRAFT runs/2026-12-23_schwinger_n4_v2_REGISTRATION_DRAFT.md
A new registration, not an amendment: same model, parameters and margins as v1 (do not loosen anything because v1
failed), a different IBM device chosen by a rule stated before submission (e.g. lowest reported two-qubit error among
open-plan Heron devices on the day, recorded with a screenshot/JSON of the calibration), fresh seed domain
"schwinger-n4-v2/", cite the v1 FAIL and which check failed, state in advance what PASS and FAIL would and would not
show, 1 job, shots as v1. List exactly which files would be hashed at freeze. Include a short "why not just rerun
until it passes" paragraph (one registration per device; every result reported).

## Part 3: WHOLE science score after the blind CH-v1 CONFIRM
Read runs/2026-12-23_three_eighths_RESULT.md and _RESULT_summary.json; recompute the verdict from the summary JSON
(margins in runs/2026-12-23_three_eighths_REGISTRATION.md). Same verdict? Then give the WHOLE scientific-value score.

Do not submit anything to IBM. Relayed by Claude for Chris. You cannot write to Drive or GitHub; give everything here.
