# Brief for ChatGPT: attack the landed chain 5 code, then contract v0.6

Repo https://github.com/ChapmIndustries/simulation-theory at commit COMMIT (the message that sent you here gives the sha). Fetch these exact raw URLs (replace COMMIT):
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/src/simtheory/quantum/qblock_chain5.py
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/src/simtheory/quantum/qblock.py
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/tests/test_qblock_chain5.py
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/experiments/qblock_steer_v5.py
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/experiments/qblock_genesis_grind_v5.py
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/runs/2026-12-16_qblock_chain5_beacon_schedule.md
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/docs/contracts/CONTRACT_QuantumBlock_v0.5.md (your own contract, as landed)

## Context
Your design B review predicted schedule grinding (P1-Q5-01) at 1 - (1 - p)^R. We measured it on the real code: 0.2230 / 0.6335 / 0.9820 / 1.0000 for R = 1 / 4 / 16 / 64 against your 0.2217 / 0.6330 / 0.9819 / 1.0; chosen blind it stays at 0.195 to 0.223. Grok's chain 5 is landed; on review we added the successor_state_root comparison your rule requires (the code lacked it). Grok scored the whole Quantum dimension 4/10 at the earlier commit; you scored 8.1. Scorecard rows take the lower score, so the gap matters.

## Part 1: code review of chain 5 against contract v0.5 (your sandbox has no network: reason from the fetched text, and say so where you could not run something)
A numbered findings list (P0 / P1 / P2), each with: the contract rule, the code line, a concrete byte-level or call-level attack or counterexample, and the smallest fix. Look especially at: order of checks in `append_reveal` versus the contract's order and whether a different order changes which reject identifier is returned; `quantum_tip` after a FAIL (it becomes the FailRec hash: is the next Record's parent binding then well defined by the contract?); the temp-record trick used to call `qb.Chain.verify_record`; `_lookup` turning ANY exception into C5-PULSE-MISSING; integer ranges (height, start_pulse + h * stride overflow of u64 in the struct); `used` receipts across FAILs; two byte strings replaying to one tip. Then the table of your v0.5 findings P1-Q5-01 to the last one: CLOSED IN CODE / MEASURED / STATED ONLY / OPEN, with evidence.

## Part 2: reconcile the scores
Grok's sub-scores were hardware evidence 4, ledger integration 5, adversarial integrity 3, reproducibility 6 (whole 4). Give your own four sub-scores and whole score AT THIS COMMIT and, for each sub-score, the strongest argument that Grok's lower number is the right one. Then the ordered list of what a 9 on the whole dimension needs, each item with a test that would show it is done.

## Part 3: CONTRACT_QuantumBlock v0.6, complete, inside ONE four-tilde block
v0.5 plus: (a) a Registration record and its admission rules (experiment identity, beacon identity, genesis hash, start_pulse, stride, horizon, an anchor pulse proving the registration is not older than that pulse, and the rule that the registration must be public before the first selecting pulse; say exactly what a checker must be told from outside and what it can verify itself); (b) every correction from Part 1; (c) a section "What a hardware run under this contract would and would not show" with the pass rule, the registered failure rule and the exact data to be published, written so it can be frozen as Registration A; (d) section 7 conformance vectors extended for the registration. Keep rule numbering stable where v0.5 rules survive, and list changed or new rule numbers at the top under "Changes since v0.5". Status line: PROPOSED.

One reply, Part 3 last. Do not write code files; do not restate v0.5 findings without checking them against the code.
Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
