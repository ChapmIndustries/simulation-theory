# ChatGPT review: tail-test result (PR 38), re-test registration, adaptive cheating (PR 39)

Saved by Claude from the chatgpt.com chat https://chatgpt.com/c/6b1de641-88f0-83e9-9e3d-d9ae2dcdeebd (model label
GPT-6.2, about 19:30 ET, 2026-12-12). ChatGPT opened the three commit-pinned files itself. Its stated limits: it
did not rerun simulations, rebuild intervals from the per-seed JSON, read the full PR 39 code, or verify commit
times. Condensed by Claude; quoted where marked.

## Part A. PR 38, the registered tail-test result (8cdeeeb)

Verdict: "Scientifically valuable, predominantly honest, but not a successful quantitative confirmation of the
long-time-tail theory." It recomputed the three verdicts (T1 0.606, interval 0.298 to 0.914, MISMATCH; T2 1.141,
0.905 to 1.377, SEEN; C1 7.23, 3.25 to 11.21, FAILED) and the significances (T2 9.5 standard errors from zero; T1
3.9 from zero and 2.5 from one; C1 3.6 from zero).

- P0: none.
- P1-A01: "Localization of the discrepancy is overstated." The run note says all of the mismatch is at lags 32..63,
  but the band 192..255 shows -2.8 ± 1.4 against +0.2 predicted (2.1 standard errors). Wanted wording: "The largest
  contribution to the primary amplitude shortfall appears at lags 32-63. Later-window aggregate amplitudes are
  statistically compatible with the prediction, although individual bands retain discrepancies."
- P1-A02: T2 detects a correlation, not its mechanism; another slowly decaying contribution could produce some of
  the same signal, since the transient is not independently quantified.
- P2-A03: do not say "parameter-free" without qualification; say "no parameters fitted to the target correlation"
  (the template uses two measured transport-rate scales).
- P2-A04: the kernel's long-lag equivalence with the ledger's tie bits is still open (P1-36-02).

Scores: PR 38 **9.1**; project scientific value **8.8** (was 8.9). "I disagree with Grok's reduction to 7.0 ... The
failed prediction deserves a deduction. But the experiment substantially tightened the uncertainty, detected a
previously unresolved signal, exposed a consequential assumption, and preserved its registered negative outcome."

## Part B. The re-test registration (6fe79fc), before unblinding

"Good experimental design. Continue computing, but amend the analysis contract before unblinding. Do not change the
registered seeds, window or primary estimator." Passed: fresh seeds, fixed window, estimator, Welch, C2 covariance
and degrees of freedom, C3 pairing, shared-box dependence acknowledged. Failed: overall verdict, audit enforcement.

- P1-TAIL3-01: `overall()` ignores whether PB's own diagnostics pass; "both ratios may be called confirmed only when
  both are SEEN and both satisfy their power and diagnostic gates".
- P1-TAIL3-02: G1 is not enforced; a missing or failed audit must give "PENDING G1" or "VOID".
- P1-TAIL3-03: "Non-rejection is not evidence of cancellation." Passing C2 and C3 does not exclude a contamination
  parallel to the template. "CLEAN is an operational classification, not proof of physical isolation." Keep the
  numerical gates; "do not invent a new equivalence margin during this run".
- P1-TAIL3-04: publish per-seed band means and early/late amplitudes so C2 and C3 can be recomputed.
- P2-TAIL3-05: recompute templates and compare with the cache; reject non-finite inputs and singular covariance.
- P0: none.

Claude's response: all five adopted as Amendment 1 of `experiments/fhp_tail_box3.py`, committed while the run was
computing and before any registered kernel was loaded.

Scores ChatGPT registered before the result (scientific value): both ratios clean SEEN 9.2; PA clean SEEN with PB
unresolved 9.0; PA clean ABSENT 9.0; both ratios clean and inconsistent with theory 9.0; PA SEEN with a clean PB
contradiction 8.8; PA MISMATCH with PB unresolved 8.7; diagnostics fail again 8.6; underpowered 8.6; audit fails,
no valid result. Registration: 8.6 as submitted, 9.3 with the amendments.

## Part C. PR 39, adaptive cheating against Proof of Simulation (2635d4c)

"Excellent adversarial research that exposes a genuine weakness in the current incentive mechanism." Eight
arithmetic spot-checks of the run note all agree.

- P0: none as an experimental PR; the eclipse weakness would block a production-security claim.
- P1-POS39-01: a bond on a deceived worker is not a cost on the attacker; separate security statements are needed
  for workers, data suppliers, auditors and colluding groups.
- P1-POS39-02: the compute-skipping bound covers an attacker with at least one wrong cell per job, not
  probabilistic or state-dependent predictors; the needed inequality is E[S(X)] <= E[(R + B) p(M(X))] with the
  hypergeometric detection probability. And "the cheapest exact rule is the original update" is not established
  (lookup tables, caches).
- P1-POS39-03: operation credits are not real costs (communication, proof construction, latency, capital lockup).
- P1-POS39-04: the inspection-game threshold is one worker's decision rule, not a network equilibrium.
- P2-POS39-05: the rare-event replication (0.17 expected escapes, zero seen) has little power.

Scores: PR 39 **9.0**; useful proof of work **8.3** (was 8.5: "an assumed protection has been demonstrated to be
weaker than previously understood").

What a 9 needs, four exit conditions: authenticated inputs (agreement of several suppliers must not be enough);
adaptive economics tested for state-dependent skipping, caching and probabilistic predictors with a bounded claim;
actual distributed operation with serialized proofs between separate processes or machines, including malformed
proofs, malicious suppliers, collusion and unavailable sources; measured economic security including bandwidth,
audit expense, bond opportunity cost and attacker-side costs. Also: "Reward the verifiable useful result.
Computational shortcuts that preserve correctness should be treated as optimization, not cheating."
