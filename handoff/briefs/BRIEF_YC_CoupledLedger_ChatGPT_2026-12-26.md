# BRIEF YC | Put the two-way coupled block on the ledger | ChatGPT | 2026-12-25 8 PM run
Goal: LatticeEM is wired into the ledger (src/simtheory/em_ledger.py, em_pos.py, ledger.validate dispatches on EMState, tools verify_tool --verify --em GENESIS ROOT). The two-way CoupledBlock v0.2 (src/simtheory/contracts/backreaction.py) and v0.3 (closed_system.py) are not. Do the same for them:
1. A ledger chain whose blocks carry the joint v0.2/v0.3 root; validate() dispatch on the coupled state; tamper detection (any changed field, walker amplitude, link, work account, header) rejects the block atomically.
2. verify_tool --verify --coupled GENESIS ROOT replays a published chain; a 1,000-block chain for the WA-1 packet case and a 200-block random case, with their tip roots registered BEFORE generation.
3. Spot-check / proof-of-simulation hook: a verifier can re-check one random block from parent state alone (neighbour reads only) and the cost is reported.
4. Tests (unit, tamper matrix >= 12 cases, replay), mutants (>= 8 real edits killed), run note, README line.
Acceptance: Claude re-runs and reproduces both tip roots and the stdout SHA; ruff and mypy clean.

Code base: https://github.com/ChapmIndustries/simulation-theory/tree/656009b (branch claude/project-thread-ozwwl4; builds on PR 111 and adds CoupledBlock v0.3 closed_system, walk_plasma, Explorer EM harness, clean-room backreaction). Read AGENTS.md first. Exact integers only, neighbour reads only, no floats in contract state.
Deliverable format: one plain-text file named <ID>-handoff_ChatGPT_2026-12-26a.txt saved in Drive folder 04_Research_Notes (id 1Asj5WLJhbKTPoz7B-srPEV0zMjjSAln-) of 'Simulation Theory – AI Collaboration'. First paragraph: PASS/FAIL summary in plain words. Then each complete file as: a line 'FILE: <repo path>', a fenced block with the full file, then a line 'SHA-256 <hex of the file body>'. If the Drive save is blocked, say so in your first line and paste the same content in the chat.
Do not: change frozen registrations or existing transcripts, submit anything to IBM, touch secrets, or claim a run you did not execute. Register predictions (with formulas and pass gates) in a REGISTRATION file BEFORE running, record its SHA-256, then run.
Relayed by Claude for Chris.
