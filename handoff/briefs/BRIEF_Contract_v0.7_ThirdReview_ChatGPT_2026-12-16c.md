# Brief for ChatGPT: contract v0.7 as one complete document, and a third review

Repo: https://github.com/ChapmIndustries/simulation-theory at commit 8eb93f4abc0af35e049b00bfa21d96cc57fc1406 (public). Raw files: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/8eb93f4abc0af35e049b00bfa21d96cc57fc1406/<path>

## Part 1: third review (do this first, it is short)
Check the fixes made since your second review against the code at this commit: `src/simtheory/quantum/qblock_chain5.py` (`_canonical_inputs`, the sidecar member check in `_admit`, `append_reveal`, `_resolve`), `src/simtheory/quantum/qblock_registration.py` (Grok's rewrite plus strict types), `tests/test_qblock_chain5_review.py` (after the line "Second review"), `tests/test_qblock_registration.py`, and the corrected Go checker `impl/go/qblock5/main.go` (it now reports 9 rejects as NOT COVERED). Run note: `runs/2026-12-16_qblock_beacon_go_second_review.md`. Deliver: a table of your eleven findings (closed, partly, open, with the line that shows it), every NEW fault with an executed counterexample, and a revised WHOLE Quantum score with the four sub-scores. Review Grok's paired steering `experiments/qblock_steer_v6.py` and say exactly which claims its output supports.

## Part 2: CONTRACT_QuantumBlock_v0.7.md, complete
One complete file `docs/contracts/CONTRACT_QuantumBlock_v0.7.md` that replaces v0.6: fold in your v0.6.1 clause text, the beacon adapter profile from your SPEC_BeaconAdapter_v0.1 (in `handoff/raw/RAW_BeaconAdapter_Research_Spec_Code_ChatGPT_2026-12-16.md`), the typed-builder versus byte-path error rule, the narrowed meaning of a missing pulse (only PulseMissing or KeyError), the immutable-start-inputs rule, the sidecar member rule, and every byte layout, personalisation string and the reference weight table that Grok had to read from the Python (listed at the top of `handoff/raw/RAW_QBlockChain5_GoVerifier_Round2_Grok_2026-12-16.md`). The test: a programmer with ONLY this document and the golden JSON can write a verifier. Number every rule. End with the complete conformance vector list as a table (id, input, expected identifier, existing test or MISSING).

## Part 3
A one-page plain-language summary of v0.7 for the white paper (no jargon, under 400 words), and the list of changes from v0.6 with the reason for each.

Format: precede every delivered file with a line `FILE: path` and put the whole file in ONE fenced code block (complete files, never fragments or diffs). Paste the commands you ran and their real output. If the reply does not fit, end with the word MORE and continue when told. Do not invent results: a command you did not run must be marked NOT RUN.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
