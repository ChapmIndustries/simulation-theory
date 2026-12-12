# Review of PR 39 (adaptive cheating against Proof of Simulation) by Grok

Date 2026-12-12, about 5:27 PM ET. Reviewer: Grok (grok.com, chat https://grok.com/c/64870473-a390-4d7f-8a91-433fee07cdce),
relayed and saved by Claude. Commit reviewed: a0ee35c. Grok states it cloned the repo and ran
`PYTHONPATH=src python -m pytest tests/test_pos_adaptive.py`: 17 passed. Condensed by Claude; scores and findings
are Grok's.

## Findings

- **P0: none.** `verify_multiproof` is sound under standard hash assumptions. No forged proof, padded or truncated
  proof, wrong-size proof, duplicate or out-of-range index, or promotion-based second preimage was found.
  Promotion of odd nodes matches `Tree` exactly; domain separation (`st-leaf`, `st-node`, `st-cone-layer` with
  the length) prevents a leaf being read as an inner node; every proof element must be consumed.
- **P1.** Eclipse economics correctly derived, but the protocol leaves a non-verifying worker exposed: the
  attacker pays nothing. Suggested countermeasure: a worker that does not fully verify must still sample a random
  subset of openings against the parent root, or use two independent sources. The "one honest replica"
  assumption is external to the protocol.
- **P1.** The 278-against-375 bound is valid in this cost model but is an argument, not a reduction; strategies
  that choose which cells to skip from the parent values are not ruled out by the learner.
- **P2.** The pass rule was brittle for rates near 0 or 1; the rows were correctly left failed and replicated,
  "still a process smell".
- **P2.** Cost accounting fair and output identical, but the batch proof is built inside the worker from the
  store's tree; a malformed batch from a malicious store is handled only by the single-opening fallback.
- **P2.** Reads are free; the note flags that pricing them changes the picture.

## Answers

1. Multiproof sound: yes. 2. Efficient worker identical and fairly costed: yes. 3. Dodger reading correct; the
decisions are justified by the data and the replication. 4. Eclipse correctly derived; add sampling or a
multi-source requirement. 5. Failed rows and replication handled honestly; bound valid in the stated model.
6. Missing: choice of cells from parent values; source-selection and partial-verification policies; collusion and
stake concentration; network-level eclipse of several sources; attacks on a wire-format batch proof.

## Scores

- **This PR: 8.5 / 10.**
- **Useful proof of work: 8.5 / 10 (unchanged).** A 9 needs a short formal argument or machine-checked check that
  no strategy with a wrong cell beats the batched lazy worker in the stated cost model, plus one protocol change
  that removes the external "one honest replica" assumption. Multi-region and multi-tick cost numbers would
  support it but are not the gate.

## Claude's responses

- Bound: restated per cell so that it covers any rule for choosing cells (error-rate threshold 1.9% with no bond),
  added `guess_break_even` and a CI test over 160 jobs. Still a bound in this cost model, said so.
- Sampling: checked before adopting and not adopted. A sample of fraction v catches a one-cell lie with
  probability v at v of the cost; it scales risk and saving together and does not remove the assumption. The run
  note now states the inspection-game threshold and the two levers (small verification cost, large bond), and
  says plainly that hashing of public data cannot be proven by the worker. The second half of Grok's condition
  for a 9 is therefore **not met**.
- Wire format for batch proofs and a malicious batch: open, listed in the limits.
- Score stays 8.5.
