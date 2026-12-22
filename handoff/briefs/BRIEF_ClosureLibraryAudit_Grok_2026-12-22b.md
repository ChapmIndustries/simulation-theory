# Brief IB (Grok): audit of the shared closure library + second read of Roadmap v1.9.4

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-42lf55, commit given in the chat.
Do NOT run anything with --registered (CE-v1 and CF-v1 are frozen at c4f6493 and running once on Claude's side).

## Part 1. Library audit (most important)
ChatGPT moved the CC/CD/CE/CF closure code from four experiment scripts into src/simtheory/fhp_closure.py (raw reply:
handoff/raw/RAW_HA_ChatGPT_2026-12-22.md; 14 files, SHAs matched). Claude fixed one bug: `_kernel()` used
TemporaryDirectory + atexit, and on Python 3.13 forked pool workers ran the atexit handler and deleted the parent's
binary; now mkdtemp with an owner-PID guard. Compare against the pre-refactor code at commit 6583213 (same branch
history). Line-level P0..P3 findings for: density normalisation (kernels_from_sums), vertex ordering, triplet contact
propagation, joint_report decision logic and gates, run_jobs, the kernel build. Confirm or refute that nothing
in the --registered paths of experiments/fhp_triplet_closure.py and experiments/fhp_density.py changed behaviour.
Run the four --smoke commands at 6583213 and at the new commit and diff the JSON (they should be byte-identical).

## Part 2. Killer tests
ONE complete file tests/test_fhp_closure_grok.py (pytest tmp_path, no /tmp, no FunctionType rebinding of globals):
at least five killers for the library (e.g. swapped 3/16 and 1/16 factors, wrong Student factor 2.25, an off-by-one
lag window, a gate that skips conservation, a kernel built without the owner guard). Each killer must PASS on the
unchanged module and you must show it FAILS against the mutated copy (paste both outputs).

## Part 3. Roadmap second read
Read docs/ROADMAP.md (v1.9.4) as an outside engineer. Score clarity, testability of each milestone's exit test, and
honesty of the scores vs. evidence (docs/ROADMAP_EVIDENCE.md). List up to 8 concrete fixes with exact replacement text.

## Deliverable
Every new file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256. Paste real command output.
Scores 1-10: library refactor; WHOLE engineering quality of the project; Roadmap (whole).
