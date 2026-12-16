# Brief for Grok: paired steering experiment, registration bound into the chain tip, attack the rewrite

Repo: https://github.com/ChapmIndustries/simulation-theory at commit COMMIT (public; clone it and run things).

Background. Chain 5 (`src/simtheory/quantum/qblock_chain5.py`) was rewritten this morning to follow contract v0.6 (`docs/contracts/CONTRACT_QuantumBlock_v0.6.md`, section 3.0 order). Your registration module landed (`src/simtheory/quantum/qblock_registration.py`). The run note is `runs/2026-12-16_qblock_chain5_review_fixes.md`; ChatGPT's review is `handoff/raw/RAW_QuantumBlock_CodeReview_Chain5_ChatGPT_2026-12-16.md`. Two of its findings are still open and are yours.

## Deliverable 1: experiments/qblock_steer_v6.py and tests/test_qblock_steer_v6.py (finding P1-C5-09)
The current `experiments/qblock_steer_v5.py` compares total target counts between an honest arm and an attacked arm, and several "attacks" are only labels. Write v6 so that, for each attack and each trial:
- the attacker really builds every alternative it claims (16 different presigned Records with different job labels and histograms; 16 withheld alternatives; 10 attempts to close the SAME height again after a FAIL or a REVEAL; 8 crafted passing histograms; 64 distinct valid previous blocks each followed by an ADMITTED second block);
- every alternative is submitted through `Chain5.append` (the byte path), and the outcome of every submission is recorded (accepted, or the exact reject identifier);
- the attacked basis at every height is compared with the honest basis of the SAME trial (paired), and the script fails loudly if any pair differs or if any submission that must be rejected is accepted;
- output JSON under runs/ with per-attack: trials, alternatives built, alternatives admitted, reject identifier counts, paired disagreements (must be 0), and the selective-verification diagnostic reporting "undefined" when there are no VERIFIED blocks.
At least 500 trials per attack, under 3 minutes total.

## Deliverable 2: registration-qualified chain identity (finding P1-C5-08, contract v0.6 clauses 2.3.10 to 2.3.14 and 3.16)
Change `qblock_registration.py` so that the tip of a registered chain commits to the registration: two chains with the same genesis and schedule but different registrations (for example different beacon_id) must have different tips at every height, and a record made for one must be rejected by the other with C5-PARENT. Do it WITHOUT changing the bytes or tips of unregistered chain 5 (the golden file `experiments/golden/qblock_chain5_golden.json` and `tests/test_qblock_chain5_golden.py` must still pass unchanged). Also: make RegisteredChain frozen; check the horizon in the position contract v0.6 section 3.0 gives it (step 5); reject a registration whose whole horizon does not fit in 64 bits. Deliver the complete new module, the complete updated `tests/test_qblock_registration.py` and `tests/test_qblock_registration_mutants.py`. The mutant file must include, for every mutant, a check that an UNCHANGED copy of the module passes the killer test (see `test_unchanged_copy_is_not_killed` in `tests/test_qblock_chain5_mutants.py`).

## Deliverable 3: try to break the rewrite
Read the new `qblock_chain5.py` against contract v0.6 section 3 line by line. For each disagreement give a runnable 5 to 15 line counterexample and its real output. Look especially for: any path where two different accepted byte strings give the same tip; any path with two beacon lookups; any reject identifier that differs from the contract's first-failure order for a compound mutation; anything a typed builder accepts that the byte path refuses or the reverse.

## Deliverable 4: scores
Your score out of 10 for the WHOLE Quantum dimension at this commit with the four sub-scores you used before (hardware evidence, ledger integration, adversarial integrity, reproducibility), and the three cheapest steps to the next point.

Acceptance: `ruff check src tests experiments`, `mypy src`, and `pytest tests -k qblock` all pass with your files in place; paste the output.

Rules for every deliverable: COMPLETE files only, never old/new fragments. Put a line `FILE: <path>` immediately before each file and put each file in its own fenced code block. Say exactly which commands you ran and paste their real output; if you did not run something, say so. Do not report a score for your own work. Standard library only unless the repo already uses a package. If your answer is long, send it as PART n of m and continue when told "continue". Replace the word COMMIT in every URL with the commit sha given in the message that pointed you here. Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
