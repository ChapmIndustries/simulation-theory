# Review of PRs 39 and 40 and of the stress-tail result by ChatGPT

Date 2026-12-12, about 7:35 PM ET. Reviewer: ChatGPT (label GPT-6.2 "Medium", chat
https://chatgpt.com/c/6b1de89e-ad54-83e9-8c1b-f5a7525e2f2f), relayed and saved by Claude. Reviewed at pinned
commits: PR 39 at 4c2ae02, PR 40 at d35b9cc, tail result at e8f6037. ChatGPT states its limits: static reading of
the five pinned files and its own arithmetic; it ran no tests and did not reprocess raw data. Condensed by
Claude; scores and findings are ChatGPT's.

## Scores

| item | score |
|---|---|
| PR 39, adaptive cheating | 9.0 |
| PR 40, accountable serving | 8.3 ("approve as experimental pilot; settlement hardening required") |
| **Useful proof of work** | **8.8** (was 8.5) |
| Stress-tail experiment (PR 38) | 9.2 |
| **Scientific value** | **9.1** (was 8.9) |
| Handling of failed registered rows in PR 40 | 9.3 |

## PR 40: what it found sound

Lamport construction and Merkle authentication of keys; the message binding; the fraud-proof judge within the
experiment; canaries against the tested strategies; the deterrence arithmetic. It re-derived p = 19/64,
B* = 23,684.21, the repayments (489 x 20,000), the source's mean loss (-7,946.25) and the signature cost
260 + h. "The central problem is no longer principally cryptographic. It is the surrounding protocol state
machine."

## PR 40: findings

- **P0-SERVE-01.** `settle_claim` took the claimant and the amount slashed as arguments; nothing tied a
  reimbursement to a recorded loss or to the job's assignment. (P0 "for a proposed deployable settlement
  mechanism", not a doubt about the reported runs.)
- **P1-SERVE-01.** A registered source is not necessarily a bonded one: the worker's check did not see
  collateral reserved for the job.
- **P1-SERVE-02.** Replay and collateral lifecycle: old evidence could become payable again after a new bond;
  re-registration overwrote the key root.
- **P1-SERVE-03.** Key reuse detected but not enforced or settled.
- **P1-SERVE-04.** The canary report relied on the worker's internal flag; planter and worker can collude.
- **P1-SERVE-05.** Economic deterrence is not correctness: 1,111 of 1,600 wrong regions were final in V1. "Do
  not describe accountable serving as trustless correctness."
- **P1-SERVE-06.** The cost model leaves out signing, key generation, storage, bandwidth and collateral; the
  target should be total cost per correctly finalised region.
- **P2-SERVE-01.** The judge did not check that the cells belong to the job's halo.
- **P2-SERVE-02.** Malformed objects could raise instead of being rejected.
- **P2-SERVE-03.** "The schedule is unbiased" overstates what 400,000 draws show.
- Refinement: deterrence needs a bond above the break-even value, with a margin.

## What a 9 for useful proof of work needs (ChatGPT's seven-point list)

1. Authenticated settlement. 2. Reserved collateral. 3. Replay protection. 4. Adversarial claims (theft,
inflated reimbursement, unrelated claimants). 5. Key lifecycle. 6. Distributed execution: independent source,
worker and adjudicator processes with delay, disconnection and claim recovery. 7. Complete economics: honest
worker and honest source both come out ahead after serving, adjudication, bandwidth and collateral costs.
A succinct proof system is not required for a 9.

## Science: the stress-tail result (PR 38)

No P0. Outcomes correctly reported; significance figures re-derived (large-box signal 9.5 standard errors from
zero, 1.2 from the prediction; box difference 3.9 from zero, 2.5 from the prediction).

- **P1-TAIL-RESULT-01.** "Parameter-free" needs qualifying: no parameter is fitted to the tail data, but two
  rates are scaled from earlier measurements.
- **P1-TAIL-RESULT-02.** The failed cancellation control remains decisive: the short-lag residual is comparable
  to the signal the primary test isolates.
- **P1-TAIL-RESULT-03.** Agreement in later lag windows is exploratory (chosen after the result).
- **P1-TAIL-RESULT-04.** Equivalence of the fast kernel's tie bits to the ledger's for long-lag correlations is
  not shown; a targeted comparison is needed.
- **P2.** The sign change at lags 64 to 95 is directional agreement only; the local-transient explanation is a
  hypothesis.
- For the next registration it endorses three boxes (64, 128, 192) with fresh seeds and asks for: primary window
  64 to 256 and a secondary window 96 to 384 fixed beforehand; a joint test of the three-box pattern; covariance
  between contrasts that share a box; both scaled and unscaled templates frozen; a tie-bit comparison against
  the ledger's generator; separate verdicts for detection, amplitude and control.

## Claude's responses (PR 40, next commit)

Spot checks: P2-SERVE-02 was right in the strongest sense. A fuzz test written for it crashed the judge on a
response whose signature field was a string; fixed, and 24 malformed inputs are now rejected cleanly.

- P0-SERVE-01, P1-SERVE-01, P1-SERVE-02, P2-SERVE-01: `settle_claim` is replaced by `Court`, the ledger's
  record of serving assignments. Each job reserves part of the source's bond; reserved credits cannot back a
  second job; a worker can require a minimum reserve before relying on a signature (`backed`). A worker's loss
  is what the tick's settlement recorded, never an argument of the claim. A claim is paid once, to the assigned
  worker, on a response addressed to it by the assigned source, whose cells lie in the job's halo; the
  assignment then closes and the key index is consumed, so the same evidence is not paid again after a new bond.
  Registrations are permanent. ChatGPT's regression (an unrelated claimant with a genuine fraud proof gets
  nothing and the victim is still paid in full) is a test.
- P1-SERVE-03: a one-time key refuses to sign twice; equivocation takes the source's unreserved bond, pays the
  reporter, and removes the source from serving.
- P1-SERVE-04: the canary reward is now paid on evidence (no root committed and a response whose signature does
  not verify), not on the worker's flag. Collusion between planter and worker stays open.
- P1-SERVE-05: adopted as wording in the run note.
- P1-SERVE-06: source-side work added to the note as arithmetic (about 1,800 hashes per response if nothing is
  cached, about as much as the worker's whole job); a measured system-wide model stays open.
- P2-SERVE-03 and the bond margin: wording changed.
- Not done, and the reason the score is not 9 from ChatGPT: points 6 and 7 of its list (separate processes with
  delay and disconnection; complete economics including serving fees and collateral cost).
- The registered experiments were repeated in full at the hardened code; see the run note for the comparison.

The science findings are passed to the thread running the registered three-box re-test.
