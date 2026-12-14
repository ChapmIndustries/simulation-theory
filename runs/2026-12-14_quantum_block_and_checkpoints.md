# Quantum block in software, and the checkpoint fault matrix (2026-12-14, 11 AM run)

## 1. A measurement that advances ledger state

**Question (ChatGPT's quantum rubric, integration criterion 6.2 of 10):** the hardware runs so far sit beside the
simulator. What is the smallest honest design in which a quantum measurement is an input to a state transition?

**Contract.** `docs/contracts/CONTRACT_QuantumBlock_v0.1.md` (ChatGPT, this morning). A four-site Schwinger region
is classical at block boundaries: one of six charge-neutral states. A block carries the measured histogram (4096
shots) of the two-tick circuit started from the parent state. A validator recomputes, with integers only: the exact
reference distribution quantised to a denominator of 1,000,000; the acceptance rule (at least 80% of shots neutral,
total variation distance at most 0.10, mean particle number within 0.20); and the successor state, which is the
neutral state found at a hash-derived position in the cumulative histogram. Charges and electric links follow from
the state by Gauss's law. A 543-byte record binds all of it.

**Built this run.** `src/simtheory/quantum/qblock.py` (record, genesis, manifest, acceptance, selection, chain,
replay), `tests/test_qblock.py` (12 tests: conformance rows Q01 to Q17 and Q19 of the contract),
`experiments/quantum_block_demo.py` and the golden file `tests/golden/quantum_block_v0_1.json` (six blocks, ten
forged records that must be refused) for a second implementation.

    PYTHONPATH=src python experiments/quantum_block_demo.py --check
    python -m pytest -q tests/test_qblock.py

**Every histogram here is synthetic**: hash-derived draws from the reference distribution with 6% of shots replaced
by uniform four-bit words, a stand-in for a device. This is NOT a hardware result.

| Block | Input state | Neutral shots of 4096 | TV distance | Successor | Charges after | Links after |
|---:|---:|---:|---:|---:|---|---|
| 1 | 5 | 3941 | 0.0114 | 6 | [1, -1, 0, 0] | [1, 0, 0] |
| 2 | 6 | 3971 | 0.0136 | 9 | [0, 0, 1, -1] | [0, 0, 1] |
| 3 | 9 | 3946 | 0.0158 | 6 | [1, -1, 0, 0] | [1, 0, 0] |
| 4 | 6 | 3950 | 0.0081 | 5 | [0, 0, 0, 0] | [0, 0, 0] |
| 5 | 5 | 3923 | 0.0142 | 5 | [0, 0, 0, 0] | [0, 0, 0] |
| 6 | 5 | 3963 | 0.0070 | 3 | [0, -1, 1, 0] | [0, -1, 0] |

Q16: 40 admitted histograms for the same parent select successors [3, 5, 6, 9, 10, 12]
Q17: with no record the region stays at state 5, height 0; there is no other way to advance it
tip 38aa5181c200af1d7140c4f192fbddb6e4a3ee7604f0aa668441015643ca399f  final state 3  refused forgeries 10

**What it shows.** (1) Q16: for the same parent, different admitted histograms select different successors, so the
measurement decides the state. (2) Q17: with no admitted record the region cannot move; the only way to a later
state is through the validator. (3) Every byte of the record outside the two provider labels is bound: one bit
flipped anywhere else is refused. (4) A histogram with 40% noise fails the rule, is kept as a FAIL record and cannot
advance the chain or be relabelled PASS. (5) Total charge is exactly zero in every state reached.

**What it does not show.** That a quantum processor made any histogram (contract section 11: a classical program
can produce one at four sites, and the producer can know the selection digest in advance). Nothing was run on
hardware; the registration (contract section 14, one job of at most 80 QPU seconds on IBM Fez) is a draft. Q18
(verifier in a second language) and Q20 (hardware receipts) are open.

**Correction C1.** The contract's worked example printed V = 86400000 and a particle gate of 12800000. Exact
arithmetic gives 72800000 and 27200000 (both gates still pass). Found by the test of the worked example and,
independently, by ChatGPT in a note after its contract; the saved contract carries the corrected numbers.

**Score.** Quantum stays at 8.0 until both reviewers have read this and, for 9.0, a hardware receipt advances the
state under a frozen registration and a second implementation reproduces the block hashes.

## 2. Checkpoint validation: nine checks removed one at a time

**Question (ChatGPT P2-ENG64-07, Grok):** the verify command replays from genesis, so the file of tampered chains
never exercises `validate_checkpoint`. Does a forged checkpoint exist for each of its checks?

**Method.** `experiments/checkpoint_mutation_matrix.py` removes one check at a time from a copy of
`src/simtheory/forced_ledger.py` and offers the broken copy nine forged checkpoints. The unbroken function accepts
the honest checkpoint and refuses all nine. Seven faults were written by Grok; its harness did not test the
unbroken function and was rewritten here, with two more faults (CP8, CP9).

    PYTHONPATH=src python experiments/checkpoint_mutation_matrix.py
    python -m pytest -q tests/test_checkpoint_mutation_matrix.py

| Fault | Check removed | Forged checkpoints the broken copy accepts |
|---|---|---|
| CP1 | the history ends at the trusted parent hash | wrong-anchor |
| CP2 | every header of the history is ruleset 3 | history-ruleset |
| CP3 | every header keeps the genesis force direction | history-direction |
| CP4 | every header keeps the genesis force threshold | history-threshold |
| CP5 | the offered state has the parent's state root | swapped-state |
| CP6 | the offered state has the parent's mass | none (survives) |
| CP7 | the offered state has the parent's momentum | none (survives) |
| CP8 | the header history is hash-linked with consecutive heights | history-unlinked |
| CP9 | the first header commits the seed and parameters | genesis-commitment |

**Result: 7 of 9 caught.** CP6 and CP7 (totals of the offered state against the parent header) survive because
they are redundant: the state root commits every cell, so a state with the parent's root has the parent's totals,
and a parent header that lies about its own totals is refused by the transition check that follows. They are kept
as a second line of defence and listed in KNOWN_SURVIVORS. Grok reached the same two survivors.

## 3. Single-field faults in the verify tool

See `runs/2026-12-14_validator_mutation_matrix.md`, third run: 81 broken tools, 77 caught, four listed with reasons.
