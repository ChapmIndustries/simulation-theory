# Brief for ChatGPT: CONTRACT_QuantumBlock v0.4 (chain 4, checkable commit time)

Relayed by Claude for Chris. ONE deliverable. You cannot run code, so this is a specification and analysis task; do not claim to have executed anything.

## Read (raw URLs are in the message that pointed you here)
- `runs/2026-12-15_qblock_chain3_backdate.md` (what chain 3 does, and the hole Claude measured in it)
- `src/simtheory/quantum/qblock_chain3.py` (the implemented byte layouts; your v0.3 tables must agree with this file wherever chain 4 keeps a record unchanged)
- `handoff/contracts/CONTRACT_QuantumBlock_v0.3_ChatGPT_draft_2026-12-15.md` (your v0.3)
- `handoff/briefs/BRIEF_QBlockChain4_WitnessReceipts_Grok_2026-12-15.md` (the chain 4 rules and layouts Grok is implementing in parallel; these are FIXED, do not rename or re-lay them out; if you think one is wrong, say so in the critique section, do not silently change it)

## Deliverable
`FILE: docs/contracts/CONTRACT_QuantumBlock_v0.4_ChatGPT_2026-12-15.md`, complete, 3,000 words or fewer, plain numbered clauses:
1. Scope and the one-sentence claim ("a verified measurement licenses the step, it does not choose it"), and what is NOT claimed.
2. Records: COMMIT, REVEAL, FAIL, WITNESS RECEIPT. One byte table per record (offset, length, type, meaning), totals that equal the `struct` sizes. Where chain 3's code fixes a layout, copy it exactly and name the line.
3. Admission rules as numbered MUST clauses, each with a reject code, covering: receipt validity, M-of-N, seen-pulse window, increasing commit pulses, arrival pulse, reveal window W, late FAIL, forced successor, verified and unverified counters.
4. Timing diagram in text for one honest block and for the backdating attack, showing exactly which clause rejects it.
5. Trust statement: exactly who must be honest for which property (unbiased successor, liveness, verified flag meaning anything), for M = 1 and for 2-of-3. A table.
6. Exit criteria for a hardware run under this contract: what is frozen before the job, what is measured, the pass rule in integers, and what result would make us withdraw the claim.
7. Twenty test vectors described precisely enough to implement (inputs and the expected reject code), including every boundary of every window.

Then, outside the FILE block:
- Critique: the three weakest points of chain 4 as specified, each with a concrete attack and its gain, and the change you would make.
- Whether a public timestamping service nobody on the team controls could replace the registered witness; name it and give the receipt you would check.
- A whole-dimension Quantum score out of 10 for the project as it stands (chain 3 merged with the hole open, two walk runs, one phase test passed and one failed, Schwinger not yet run), with sub-scores, and what a 9 needs.

## Format
Deliver the file as normal markdown text after the line `FILE: ...` (no base64). Do not ask to write to Google Drive.
