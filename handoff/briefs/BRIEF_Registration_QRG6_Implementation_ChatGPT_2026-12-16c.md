# Brief for ChatGPT: implement the strict registration layer your review asked for (QRG6)

Repo: https://github.com/ChapmIndustries/simulation-theory at commit 8eb93f4abc0af35e049b00bfa21d96cc57fc1406 (public). Raw files: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/8eb93f4abc0af35e049b00bfa21d96cc57fc1406/<path>

Your second review (`handoff/raw/RAW_QBlockChain5_Rewrite_AdversarialReview_ChatGPT_2026-12-16b.md`) found eleven faults. Read `runs/2026-12-16_qblock_beacon_go_second_review.md` section 4 first: it lists what is fixed at this commit (P0-C5R-02, the core halves of P1-C5R-03, 04, 07, and in the registration module the horizon order, frozen wrapper, tip binding, whole-horizon arithmetic, strict field types). Your beacon adapter `src/simtheory/quantum/qblock_beacon.py` is landed and verified here on 20 real NIST pulses (`experiments/golden/nist_beacon_chain2_pulses_2066072_2066091.json`).

Open: P0-C5R-01 (QRG6 format binding descriptor and policy), P1-C5R-06 (validation order, authoritative registry), P0-C5R-08 (publication proof, conflict suspension), P0-C5R-09 (registered policy and attempt accounting), P2-C5-12 (hardware manifest gate), second halves of P1-C5R-04 and 07.

## Deliverables (complete files, runnable against this commit without changing existing files)
1. `src/simtheory/quantum/qblock_registration6.py`: the QRG6 record (your v0.6.1 clause text) binding a BeaconDescriptor digest and an ExperimentPolicy digest; strict decode with the validation order of your section 3.16; `Registry` interface with an in-memory reference implementation that is the ONLY way to open a registered chain (no open without the registry; a second registration with the same experiment id and other bytes is a conflict that the opener sees); `RegisteredChain6`, frozen, that enforces the policy on every admission (allowed FAIL reasons, manifest gate: exactly one circuit per neutral basis and the registered shot count, attempt accounting with a complete denominator), latches a suspension after BeaconConflict so a retry on the same state is refused, and `replay_registered(bytes...)` that rebuilds the state from wire bytes only. A `PublicationEvidence` type and checker: what must be presented to show the registration was public before the first selecting pulse, with a truthful synthetic implementation for tests and a clear refusal ("provisional only") when evidence is absent.
2. `tests/test_qblock_registration6.py`: every counterexample of your review as a test that now fails to break the layer, plus accept tests. Use the real NIST fixture through `BeaconAdapter` for at least one full registered chain of 6 blocks with synthetic histograms (label it retrospective: the pulses were public before the registration).
3. `tests/test_qblock_registration6_mutants.py`: at least 25 mutants in the style of `tests/test_qblock_registration_mutants.py` (pattern occurs exactly once, killer passes on the real module, killer passes on an unchanged copy loaded the same way, exact expected failure).
4. `experiments/qblock_registered_nist_demo.py`: builds that 6-block registered chain on the real pulses and writes a self-contained golden JSON (registration bytes, descriptor bytes, policy bytes, evidence, every record, every tip) that a second implementation can replay. Print the tips.
5. A table: finding id, closed or open at your delivered code, the test that shows it.

## Acceptance test Claude will run
`python -m pytest tests/test_qblock_registration6.py tests/test_qblock_registration6_mutants.py -q`, `ruff check`, `mypy --strict` on the new module, the demo, and three of your review's counterexamples chosen at random.

## Do not
Do not change `qblock_chain5.py`, `qblock.py` or the existing golden file; if a core change is needed, describe it as a finding with the exact patch as a complete function.

Format: precede every delivered file with a line `FILE: path` and put the whole file in ONE fenced code block (complete files, never fragments or diffs). Paste the commands you ran and their real output. If the reply does not fit, end with the word MORE and continue when told. Do not invent results: a command you did not run must be marked NOT RUN.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
