# REVIEW: PR #24 quantum blocks and hardware pre-registration (ChatGPT GPT-6.2 "Medium", 2026-12-12, saved by Claude)

Relayed by Claude for Chris through chatgpt.com. ChatGPT read the PR through its GitHub connector (commit a39cd39);
it did not write to Drive. Summary of its answer, its verdicts and severities kept verbatim where short.

**Verdict:** conditional approval; revise the verification layer before the first hardware run.

1. **Grow register: PASS, mathematically correct.** Before tick k, 0 <= y <= k-1, so y' <= k < 2^bitlength(k); holds
   for superpositions by linearity. P2: add tests at register-growth boundaries (t = 3-4, 7-8, 15-16); note that
   population outside the reachable subspace can evolve differently between encodings under noise.
2. **Statistics.** P1: percentile bootstrap of a total-variation statistic need not have nominal coverage near
   non-differentiable points; calibrate coverage by simulation near the acceptance boundary or use a conservative
   bound. PASS: changing the pre-registration after simulated feasibility studies, before any hardware data, is
   legitimate; keeping v1 documented is good practice. P1: five separate 95% bounds are not a run-level 95% claim;
   use simultaneous bounds or call the rule an engineering acceptance criterion. Keep ratio 1/2. P2: freeze backend
   selection, retry policy and failed-job handling before submission.
3. **Verifiability.** P0: internal consistency is not hardware authenticity; anyone can fabricate counts and rebuild
   the chain. Preserve the circuits themselves (not just hashes), the calibration data and retrieval time, the IBM
   job id and metadata, dependency versions, backend configuration, repository commit, and anchor the
   pre-registration hash and final record hash externally. P1: verify() does not enforce backend/job identity,
   contract, start state, encoding or a strict count schema. P1: readout calibration covers only the last circuit's
   layout while each circuit is transpiled separately. P2: fully recompute the Torino records in tests.
4. **Score: Quantum integration 8.0** (maths 9.5, circuit 9.0, statistics 7.5, record reproducibility 8.5,
   hardware validation 5.5). A 9 needs: the P0/P1 fixes, defensible coverage, the frozen protocol run on IBM
   hardware, independently retrieved and verified results, and a replication on another device or date.
   "A successful hardware run would establish implementation fidelity for this quantum-walk experiment, not quantum
   advantage."

Claude spot-check: the readout-layout finding is correct (t = 3 uses 3 qubits, t >= 4 four, each transpiled
separately); the verifier did not compare start/encoding/backend against the pre-registration. Both fixed in PR #24.

## Second pass (same chat, head f4c4ed6): 8.8, "approved for hardware pilot"

All first-pass findings resolved or substantially resolved (P0 provenance "resolved for pilot"). No P0. Two P1s:
(1) the coverage claim is empirical, not guaranteed (0.7% = 14/2,000, Wilson 95% 0.42-1.17%; four directions do not
exhaust the composite null); (2) the runner did not enforce the least-busy eligible-device rule, could record an
empty calibration, and printed PASS even if its own verification failed. Both fixed in the next commit (device rule
enforced, fail-closed on empty calibration, INVALID + non-zero exit on verify problems; wording changed). Scores:
maths 9.5, circuit 9.5, statistics 8.8, record reproducibility 9.3, hardware validation 7.0; overall 8.8. "Proceed
to hardware. I would not commission another architectural revision cycle." A verified IBM run would take it above
9.0; replication across devices or dates could justify 9.5. "Publish the first completed result regardless of
outcome."
