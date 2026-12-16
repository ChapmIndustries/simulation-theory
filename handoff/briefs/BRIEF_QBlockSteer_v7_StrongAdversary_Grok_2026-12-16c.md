# Brief for Grok: steering experiment v7 with a determined adversary

Repo: https://github.com/ChapmIndustries/simulation-theory at commit 8eb93f4abc0af35e049b00bfa21d96cc57fc1406 (public; clone it and check out that commit).

Your `experiments/qblock_steer_v6.py` ran here (500 trials per attack, 0 paired disagreements, `runs/2026-12-16_qblock_steer_v6.json`). ChatGPT's criticism (finding P1-C5R-11 in `handoff/raw/RAW_QBlockChain5_Rewrite_AdversarialReview_ChatGPT_2026-12-16b.md`) still partly holds: every REVEAL the v6 attackers build already carries the forced successor, abort-and-retry never tries to re-close a settled height, grind_previous never reaches height 2, and the registered-grinding experiment `experiments/qblock_genesis_grind_v5.py` never uses `open_registered_chain` or the RegistrationBook for the branch it measures.

## Deliverables (complete files)
1. `experiments/qblock_steer_v7.py` and `tests/test_qblock_steer_v7.py`. For each attack the adversary has a TARGET basis and tries everything the byte interface allows to make the chain's basis at heights 1, 2 and 3 equal the target more often than the honest chain does: REVEALs carrying the target as successor (not the forced one), FAILs carrying the target, records for a height already settled, records on a stale parent, records naming another pulse index with that pulse's true value, the best of N histograms chosen after seeing the pulse, the best of N job labels, switching between REVEAL and FAIL after seeing the pulse, and replaying an old receipt. Every candidate goes through `Chain5.append` (unregistered) AND through `open_registered_chain(...).append` (registered).
2. Per attack and per height report: candidates built, admitted, reject identifiers with counts, target share honest, target share attacked, paired disagreements (trial by trial, same pulses), and a one-sided 95 percent upper bound on the gain (Clopper-Pearson, computed, not typed in). 2,000 trials per attack.
3. `experiments/qblock_genesis_grind_v6.py` and its test: the registered branch must go through the RegistrationBook and `open_registered_chain`; the adversary picks the argmax schedule over 16 candidates; report the share with a truthful `published_before_pulse` and with a lying one (this second number is expected to be high: it measures what the missing publication proof costs).
4. `runs/2026-12-17_qblock_steer_v7.md`: a run note in plain words with the tables and an honest list of what the adversary could not try.
5. Any admitted candidate that changes the state relative to the honest chain is a finding: give a 20-line reproducer.

## Acceptance test Claude will run
`PYTHONPATH=src python experiments/qblock_steer_v7.py` (under 10 minutes), the two tests, `ruff check`, and a grep for typed-in results (`= 0.0`, "synthetic gain", `assert True`).

Format: precede every delivered file with a line `FILE: path` and put the whole file in ONE fenced code block (complete files, never fragments or diffs). Paste the commands you ran and their real output. If the reply does not fit, end with the word MORE and continue when told. Do not invent results: a command you did not run must be marked NOT RUN.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
