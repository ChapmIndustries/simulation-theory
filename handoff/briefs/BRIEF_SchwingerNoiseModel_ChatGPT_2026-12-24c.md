# Brief PB (ChatGPT, 2026-12-24c, large): registered classical noise-model control for the Schwinger test

Repo: https://github.com/ChapmIndustries/simulation-theory at the commit named in the chat message (branch
`claude/project-thread-f3392i`, PR 104). Fetch files from raw.githubusercontent.com at that commit.

## Why
Two outside reviewers (Grok, Gemini) scored quantum integration 7.5 and 7. Both named the same missing piece for
a 9: show what the registered Schwinger tests do under a CLASSICAL noise model of comparable strength, so a
hardware PASS or FAIL can be read against it. The frozen hardware registration `schwinger-n4-v2`
(`PREREG_V2` in `src/simtheory/quantum/schwinger_v1.py`, hash e45a386b...) must NOT change.

## Deliverable: a new registration and its runner, ready for review (code + tests + note)
1. `src/simtheory/quantum/schwinger_noise.py`: a registration dict `PREREG_NOISE` (id `schwinger-n4-noise-v1`,
   status DRAFT) that fixes BEFORE any result: the same 18-circuit manifest, model, ticks, shots, margins and
   finite-sample tests as v1/v2 (import them, do not copy numbers); the noise models (Aer `from_backend` on the
   IBM snapshots fake_fez, fake_torino, fake_marrakesh, fake_kingston, plus a depolarizing sweep with stated
   2-qubit error rates, e.g. 0.002, 0.004, 0.008); seeds; and the exact question, e.g. "at what 2-qubit error
   rate does the registered rule start failing?" with the decision rule written as code.
2. `experiments/schwinger_noise_run.py`: runs every model, writes chained records with the existing record
   machinery (reuse `simtheory.quantum.hardware.sample`, `schwinger_v1.evaluate/verify`; no copy of their logic),
   and prints a table (model, 2q error, tests passed of 17, verdict).
3. `tests/test_schwinger_noise.py`: registration fields equal v1's where they must; the runner refuses to run
   while DRAFT unless `--dry-run`; a small-shot smoke run of one model; a mutant check that changing one margin
   fails a test.
4. `runs/2026-12-24_schwinger_noise_REGISTRATION_DRAFT.md`: plain-language note (what PASS and FAIL would and
   would not show; that a noise model is not hardware).
5. Run what you can in your Python tool (pip install qiskit qiskit-aer qiskit-ibm-runtime qiskit-qasm3-import):
   pytest for the new tests plus tests/test_schwinger_v1.py, tests/test_schwinger_v2.py, ruff. Paste real output.
   Do NOT run the full sweep as a result; it is a registration draft until two outside reads freeze it.

Format: every new or changed file COMPLETE after a line FILE: path, one fenced block, then its SHA-256 (UTF-8,
LF, one trailing newline). No placeholders. If a long answer suits a downloadable .txt, also paste a summary
table of files and SHA-256 in the chat. No hardware jobs, no Drive writes (deny any Drive prompt), no push.
Relayed by Claude for Chris.
