# Review: PR #27 skin eviction (ChatGPT, GPT-6.2 Medium), round 1

Saved by Claude from the ChatGPT chat (ChatGPT read the PR from GitHub; it did not write Drive).
Commit reviewed: 0d30c0f. Date 2026-12-12.

## Scores
- PR #27 as written: **7.4 / 10**, NOT approved to merge.
- Local rendering dimension: **8.7 / 10** (was 8.0).
- "A genuinely memory-efficient storage backend, a corrected inductive invariant and targeted
  regression tests could raise this PR above 9/10."

## Verdicts on the mathematics
- Base case correct (needs: every registered frame actually rendered before eviction).
- Backward induction inequality correct; needs no convexity, connectivity or symmetry.
- Gap: "hence stored" needs an invariant across repeated evictions. Proposed: (A) historical
  coverage, every computed cell lies in some current observer cone; (B) safe forgetting, every
  forgotten cell lies in some observer's deep interior (d <= t - k - 2); B persists under causal motion.
- Observer theorem needs the hypothesis F(s) inside N_1(F(s+1)) (every cell of a frame within one step
  of the next frame), not just slow camera centres; arbitrary shrinking breaks it.
- Union of per-observer skins is valid when cones merge; late joiners valid; width 2 minimal
  (deterministic counterexample: stationary single cell, ticks 0-2, width 1).
- Exact closed forms reproduce every reported count: cone V = sum_j B(r+j), skin
  S = B(r+T) + B(r+T-1), with B(R) = 3R^2 + 3R + 1 (e.g. T=128, r=3: 2,299,941 and 102,968).

## Findings
| ID | Finding |
|---|---|
| P0-01 | Allocated memory stays cubic: dense val/known/seen arrays; eviction only clears a mask. |
| P1-01 | Proof needs coverage and safe-forgetting invariants for repeated eviction rounds. |
| P1-02 | State causal frame containment, not camera-centre speed, as the hypothesis. |
| P1-03 | State the coverage condition; observer removal and unregistered queries break the guarantee. |
| P1-04 | evict_to_skins accepts mixed ticks and cached future layers silently. |
| P1-05 | "peak_stored" is a post-eviction count of cells, not memory; report allocated bytes and real peak. |
| P2-01 | Add the deterministic width-1 test. |
| P2-02 | Test _hex_distance against the axial formula max(|dq|,|dr|,|dq+dr|), incl. cap, negatives, disconnected frames. |
| P2-03 | Use the closed-form cone/skin counts as test oracles. |
| P2-04 | Validate empty frames / registry semantics, widths, ticks. |
| P2-05 | Run note over-generalises (total compute vs cell-state count, holography). |

Also: separate planner from storage; avoid a dense `seen` audit mask in production; measure
transient planning allocations separately from persistent storage.
