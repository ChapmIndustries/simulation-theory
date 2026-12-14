# REVIEW: Explorer lesson 7 "Driven flow" (pull request 55, commit 850c08b), by ChatGPT

Saved by Claude from the chat (ChatGPT delivered in chat, not to Drive). Reviewer: ChatGPT (GPT-6.2, "Medium"), 2026-12-13, 6:12 PM ET, new chat https://chatgpt.com/c/6b1f25b0-3134-83e9-9c14-df042381ce27. It read `viewer/explorer.html`, the run note `runs/2026-12-13_explorer_channel_reference.md` and its JSON at the pinned commit. It did not run the browser page, refit the raw profiles or rerun the 20,000-block ledgers. This is Claude's condensed record: findings and scores are complete, the worked algebra is summarised. Line numbers are ChatGPT's.

**Disposition: merge after targeted corrections. 0 P0, 2 P1, 7 P2, 5 P3. Lesson 8.925 / 10. Project educational value 9.1 / 10.**

## Physics and numbers

- **Parabola explanation and formulas: pass.** u(y) = F y (W − y) / (2 ν ρ) and u_max = F W² / (8 ν ρ) are correct for steady, fully developed flow with uniform average forcing and no slip. Qualification: the parabola follows from the continuum assumptions, not exactly from the ledger rules; the lesson should say so.
- **Hexagonal geometry: pass.** Row spacing √3/2, 24 fluid rows give W = 20.785; the factor 0.75 and the momentum conversion p_x = p_1 + p_2/2 are right. No missing factor.
- **Corrected density: confirmed.** Seed 1: F = 2 × 13,512 / (1,152 × 19,500) = 0.0012030; ρ = 1.44263 (header mass would give 1.48264, 2.77% high); prediction 0.066211, agrees with the stored value. The dated correction is appropriate.
- **Four seeds: consistent with the JSON.** Ratios 1.1591, 1.1616, 1.1845, 1.1342 (mean 1.1599, sd 0.0206); curvature viscosity 0.7319, 0.7219, 0.7156, 0.7501 (mean 0.7299, sd 0.0151). The ± values are sample standard deviations, not confidence intervals.
- **Wall slip: qualified pass.** Effective width 24 + 2 × 1.386 = 26.772 rows; (26.772/24)² × 0.6801/0.72987 = 1.1595, consistent with 1.16. But width, curvature and peak all come from the same quadratic fit, so this agreement is algebra, not independent confirmation of a cause.

## Findings

| ID | Where | Finding and fix |
|---|---|---|
| P1-EDU-01 | HTML 533–536; run note 53–55 | Wall-slip causation is stated too definitely ("It is the walls"). The reconstruction uses parameters from the same fit. Present it as an effective-boundary reading consistent with the data, not an independent causal demonstration. |
| P1-EDU-02 | HTML 481–484, 512 | At genesis the force and the predicted speed are zero. The "work it out yourself" box rejects zero, and no positive answer can pass. Disable the exercise until enough force has accumulated, or support zero. Add a browser test for a fresh channel, and one that a half-typed answer survives a redraw during a long run. |
| P2-EDU-01 | HTML 374–376 | Uniform forcing is an average, not the same push to every layer every tick. Say so. |
| P2-EDU-02 | HTML 375 | Zero speed at the wall is the no-slip assumption. Introduce it as an assumption before deriving the parabola. |
| P2-EDU-03 | HTML 512 | Live force is averaged over the whole chain while density and velocity use other windows. Use matching intervals. |
| P2-EDU-04 | Run note 49 | Wrong percentage base: the measured peak is 16% above the prediction; the prediction is about 13.8% below the measured peak. The page wording is right. |
| P2-EDU-05 | HTML 532–537 | Say that ± is the sample standard deviation across four seeds. |
| P2-EDU-06 | HTML 527 | A matching block 200 hash shows a shared start; it does not verify the next 19,800 blocks or the stored profile. Separate that from the full Python replay. |
| P2-EDU-07 | HTML 536 | "No slip is the limit of a wide channel" needs the continuum-limit explanation: the wall displacement matters less as the channel widens. |
| P3-EDU-01 | HTML 533 | Show the curvature viscosity to three decimals. |
| P3-EDU-02 | HTML 376–379 | Explain why 8 rather than 2: put y = W/2. |
| P3-EDU-03 | HTML 450–465 | Numbered speed axis, a zero label, a lasting legend. |
| P3-EDU-04 | HTML 395, 442 | Rebuilding the lesson's DOM interrupts typing and buttons during a run; update elements in place. |
| P3-EDU-05 | HTML 516, 532 | Keep three quantities visibly apart: mean of the middle two rows, the fitted peak, the predicted peak. |

Claude's spot-check: P1-EDU-02 is real (`guessVerdict` divides by a prediction that is 0 at height 0, so every positive answer reads "too high"). P1-EDU-01 quotes the page correctly ("It is the walls."). P2-EDU-04: the run note (line 59) says the prediction is "16% too slow"; the measured peak is 16% above it, so the reviewer is right about the base.

## Could a bright newcomer follow it?

Yes: "a bright high-school student or scientifically curious adult could follow the central argument". Likely stumbling points: why forced particles reverse; how viscosity moves momentum between layers; why density is 1.44 per cell and not a fraction; why 24 rows are 20.78 units; how fluid can "extend behind" a wall (label that region as virtual); that a verified chain is not verified physics; why the fitted curve agrees better than the prediction (it was allowed to learn from the data).

## Scores (equal weights, not rounded up)

| | Accuracy | Honesty about limits | Clarity for a newcomer | Interactivity | Overall |
|---|---|---|---|---|---|
| Lesson 7 | 9.0 | 9.1 | 8.7 | 8.9 | **8.925** |
| Project educational value | 9.2 | 9.4 | 8.7 | 9.1 | **9.1** |

"The most significant remaining weakness is that the learner can observe and verify many things but cannot yet design enough controlled experiments of their own."

## What would earn 9.5

A second width is the right next experiment, but "merely displaying another pre-computed parabola would not be enough". Build a **width laboratory** ("Does doubling the width quadruple the speed?"): the reader picks a width, commits to a prediction, then the measured result is revealed and any gap is investigated.

- **Use 12 fluid rows against the existing 24** (48 × 14), four or more seeds. A wider channel at the same force would reach about Mach 0.37 (48 rows: 0.265), outside the slow-flow approximation. The narrow channel makes wall effects larger, which is useful as long as exact quadratic scaling is not promised.
- **Report the realised F/ρ for each channel** (the same force threshold does not give the same measured force). Use the normalised quantity Q = 8 ρ u_max / (F W²), which equals 1/ν under ideal no slip.
- **Three overlays:** A, measured viscosity and no-slip walls; B, measured viscosity plus a wall correction taken from a different run; C, a free fit. Ask the reader which will agree best before revealing.
- Acceptance list: both P1s fixed; percentage and averaging fixed; prediction before reveal; a second independently computed channel; numbered common speed axes; the virtual wall displacement drawn; prediction and fit kept apart; the four-seed spread visible; an independent wall-corrected prediction strongly preferred.
- Conditional projection if done well: accuracy 9.6, honesty 9.6, clarity 9.4, interactivity 9.5 (overall about 9.5). "Not an award for proposed work."
