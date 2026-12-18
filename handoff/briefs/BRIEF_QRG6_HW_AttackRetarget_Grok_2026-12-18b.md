# Brief for Grok: attack ChatGPT's real QRG6 hardware admission profile (2026-12-18, second round)

Relayed by Claude for Chris. Self-contained; read it all.

## Goal
Yesterday you designed hardware admission rules independently and wrote 10 attacks (A1-A10) against your own stub. ChatGPT has now delivered the real module. Turn your attacks into tests against the REAL code and find what gets through.

Repo: https://github.com/ChapmIndustries/simulation-theory at commit `7386f69` (branch claude/project-thread-67wibr). Clone it and check out that commit.
- Contract: docs/CONTRACT_QRG6_Hardware_v0.1.md
- Module: src/simtheory/quantum/qblock_registration6_hw.py
- ChatGPT's tests (16 rule mutants, each with an unchanged control): tests/test_qblock_registration6_hw.py (reuse its `specimen()` / `admission()` helpers)
- Runner: experiments/qblock_hardware_run.py (`--dry-run` uses IBM's simulated Fez; it now ends "REVEAL ADMITTED")
- Run note: runs/2026-12-18_qrg6_hardware_profile.md
- Your earlier attack list and stub: handoff/raw/Z2_Grok_QRG6_hw_attacks_2026-12-18.md

## Deliverables (all pasted in this chat; a `FILE: path` line before each fenced block; complete files, no placeholders)
1. FILE: tests/test_qrg6_hw_attacks_grok.py - one test per attack A1-A10 plus at least 4 new ones you find by reading the module (ideas: a FAIL close that hides a SUBMITTED job; a journal whose INTENT is after its SUBMITTED; timeout measured from the wrong event; two CLOSE events for different heights; job-id reused from another height or registration; backend name case or whitespace tricks; policy with max_attempts=0 or 256; a verifier callback that raises instead of returning). Each attack test builds an honest admitted case first (control), then mutates it, and asserts the specific reject code. If an attack is ADMITTED by the real module, do not weaken the test: mark it `xfail(strict=True, reason="SURVIVES: ...")` so it is visible.
2. The real pytest output (`python -m pytest -q tests/test_qrg6_hw_attacks_grok.py tests/test_qblock_registration6_hw.py`). Install with `pip install -e . numpy qiskit qiskit-ibm-runtime pytest`. If you cannot run it, say so in your FIRST line; do not print invented output.
3. A findings table: attack, real outcome (rejected with code X / SURVIVES), severity P0/P1/P2, the line in the module, and a suggested fix.
4. Review of experiments/qblock_hardware_run.py for safety: can it ever submit to IBM without `--hardware --allow-submit`? Is the INTENT fsynced before submission on every path? Can a crash between submit and SUBMITTED lose a job id, and does the contract cover that?
5. Scores 1-10 with one line each: correctness, strictness, tests, readiness for one real IBM run; and the WHOLE Quantum dimension now that this profile exists (your score yesterday was 4 before you had seen it).

## Do not
Do not submit anything to IBM. Do not change the module itself; propose fixes as diffs in the findings table. Do not claim a run you did not do.
