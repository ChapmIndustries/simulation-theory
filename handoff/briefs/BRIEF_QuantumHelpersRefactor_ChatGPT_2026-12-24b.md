# Brief OD (ChatGPT, Extra High): two refactors the Codex review of PR 104 asked for | 2026-12-24

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-f3392i, commit in the relay
message. Read AGENTS.md first (shared helpers live in src/simtheory/; a replacement module retires the old one in the
same change; historical replay goes through git and docs/ARCHIVE.md). Fetch files from raw.githubusercontent.com at
that commit if you cannot clone.

## Refactor 1: shared hardware helpers out of the walk experiment
experiments/schwinger_run.py (and experiments/walk_momentum_run.py, if it does the same) imports
experiments/walk_hardware_run.py as `whr` for heron_r2_plus, calibration_blob, software_info, get_backend (snapshot
backends) and any sampling helper. Move every such shared helper into a new module src/simtheory/quantum/hardware.py
(no behaviour change), make walk_hardware_run.py and every other runner import it, and remove the sys.path
manipulation that existed only for this. Tests that monkeypatch `run.whr.<name>` must be updated to the new module.

## Refactor 2: retire the superseded Schwinger draft evaluator
src/simtheory/quantum/schwinger_record.py holds the draft (bootstrap) rule PREREG_DRAFT plus exact helpers that v1 still
uses: params_of, targets, basis_counts. Move those three into src/simtheory/quantum/schwinger_v1.py (or a small
schwinger_targets.py), update every importer (schwinger_v1.py, experiments/schwinger_run.py,
experiments/schwinger_wrong_models.py, experiments/schwinger_plan.py, tests), then delete the draft evaluator. Every
test, record file or experiment that exists only for the draft rule (e.g. tests/test_schwinger_record.py, the
schwinger_record rows in tests/test_record_characterization.py, the 2026-12-12 Schwinger draft dry-run records) is
removed or moved, and docs/ARCHIVE.md gets an entry naming the last commit that replays them
(0315e2546d1b20243378f26db353bfbd2b9b391d). README and docs links to removed files must be updated
(tests/test_docs_match.py checks every experiments/*.py is named somewhere).

## Must hold afterwards (state how you checked each)
- The frozen v1 registration hash is unchanged: 12da7e5a4300ee449580a434eff7ab2e6d9671f7ee4a8fd9978ba0b11626d2fb.
- The stored hardware run runs/quantum/2026-12-23_schwinger_v1_ibm.jsonl still gives accept() == ("FAIL", []) with its
  calibration file, and INVALID with a changed calibration.
- targets() returns identical Fractions for every tick 2..7 under PREREG (print a digest before and after).
- Walk records (runs/quantum/2026-12-12_ibm_fez.jsonl etc.) still verify exactly as before.
- No change to any PREREG dict, any threshold, or any stored record.

## Deliver
Every changed or new file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256; a list of deleted
files; and a short note of what you checked and how. No abbreviated pastes, no placeholders. If it is too long for one
message, split across messages by file and say so.
Relayed by Claude for Chris. Deny any Google Drive write prompt; give everything in this chat.
