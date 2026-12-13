# Review of PR 40 (accountable serving for Proof of Simulation) by Grok

Date 2026-12-12, about 7:30 PM ET. Reviewer: Grok (grok.com, chat https://grok.com/c/b6c33cd2-907e-4f76-aa2f-946207d67dbe),
relayed and saved by Claude. Commit reviewed: d35b9cc. Grok states it cloned the commit, ran
`PYTHONPATH=src python -m pytest tests/test_pos_serve.py` (11 passed) and `experiments/pos_serve.py --quick`
(reproducing the failed rows). Condensed by Claude; scores and findings are Grok's.

## Answers

1. **Signature and judgement sound.** `verify_signature` rejects a signature reused on another message, a wrong
   index, a shortened or lengthened path, short or malformed elements, an out-of-range index, a wrong root or key
   count. `judge` returns "lie" only for a valid signature over content that fails; no path found by which a
   lying source escapes or an honest signature is judged a lie.
2. **Settlement.** No double claim (the first empties the bond). No framing. A colluding source and worker lose
   the burned share. **Gap:** `settle_claim` pays whoever presents a signed lie, without checking that the
   response was served to the claimant; a third party that sees the evidence could collect the bounty.
   Equivocation is detectable but not settled in the books.
3. **Signature canaries close the two-source dodge of PR 39.** A second copy of the data does not reveal a
   corrupted signature element. What remains is the planter telling the worker in advance (collusion, open
   since PR 33).
4. **Failed rows handled honestly;** no claim in the note is unsupported by the recorded counts.
5. **Condition (b) for a 9 is met.** The outside "one honest replica" assumption is removed for the worker's
   own stake; the remaining rate 1 - p of a wrong region when a worker also skips the Merkle check is the
   residual of any audit-based system and is stated plainly.

## Findings

- **P0: none.**
- **P1.** Bind the claim to the worker the response was served to.
- **P2.** Wrong constant in the registration (reported, corrected in the replication); strict canary-count gate
  failed by chance (left failed, diagnostic clean); equivocation not settled in the books; bytes are free in
  the cost model and a signature is about 16 kB; several jobs per source bond, deadlines and collusion
  arithmetic not modelled.

Still missing for a higher score: a claim window that outlasts an eclipse; bonds for several jobs per source and
serving fees; a cryptographic review of the signature or a standard scheme; a network and censorship model for
claims; succinct verification that would remove the 1 - p residual.

## Scores

- **This PR: 9 / 10.**
- **Useful proof of work: 9 / 10** (up from 8.5).

## Claude's responses

- P1 fixed in the next commit: a response names the worker it is served to, the name is inside the signed
  message, the worker refuses a response addressed to someone else, and `settle_claim` rejects a claimant that
  is not the addressee ("not-the-addressee"); a test has a third party fail with both the original evidence and
  a relabelled copy. The quick run's output is unchanged line for line.
- Equivocation is now settled: `settle_equivocation` takes the bond, pays the reporter the bounty share and
  burns the rest (tested).
- The other P2 items are limits already listed in the run note and stay open.
