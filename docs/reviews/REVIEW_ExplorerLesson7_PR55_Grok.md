# Review of pull request 55 (explorer lesson 7: why a parabola, no-fit prediction, 20,000-block reference run), by Grok

Saved by Claude from the grok.com chat https://grok.com/c/0a0f91ed-9953-4857-bac2-3196112cee9a, 2026-12-13 about
5:35 PM ET. Reviewed commit 9b53a82. Grok cloned the repository and ran the code. Its reply, condensed only in layout:

**What it ran.** `node viewer/make_channel_reference.js --quick`: matches the stored quick record (block 200 hash,
tip, firings, row sums). `python experiments/explorer_channel_reference.py ... --quick`: equal. Recomputed from the
JSON: ratio 1.192 ± 0.021, viscosity from curvature 0.710 ± 0.015, slip 0.886 ± 0.042 rows; "matches the published
means exactly".

**1. The plain-words parabola argument.** "Correct continuum physics and well pitched for a newcomer." The formula is
the standard Poiseuille result; the page correctly uses the row-spacing factor 0.75 and places the no-slip planes half
a row beyond the fluid rows. "No oversimplification that would mislead."

**2. The no-fit prediction and the 19% miss.** "Set up correctly." F and density come from the chain header alone,
the viscosity is the external registered value. The live short-run F uses total firings over height (slightly
affected by the build-up); the reference panel and the published numbers correctly use firings after the warm-up.
"The diagnosis is sound and carefully limited": curvature implies a viscosity a few percent higher, which would slow
the flow; the free quadratic reaches zero about 0.89 rows behind each wall row, so the effective width is larger; the
two together account for the 1.19. The text and run note say it was not registered, uses four seeds and near-wall
rows, and is an illustration. "No overclaim."

**3. Code.** No bug found: running sums start after block 300 and the profile switches once 300 blocks are
accumulated; Stop acts on the press because redraws can swallow a click; a restart mid-run is guarded; the block 200
check and its three messages are correct; dropping old worlds is compatible with the running sums.

**4. Findings.** P0 none. P1 none. P2 "none material" (the live short-run F is a minor approximation, and the lesson
sends the reader to the long run for the comparison).

**5. Scores ("strict; not rounded up").**

- This pull request: **9.1**. Not higher because the channel is fixed (no live width or force control) and the
  four-seed numbers are an illustration, not a registered measurement.
- Project educational value: **9.0** (was 8.5). Accuracy 9.5, honesty 9.5, newcomer clarity 9.0 ("the 0.866 spacing
  and the free-fit versus one-number parabola distinction are still a little dense"), interactivity 8.5 ("still no
  live parameter variation").
- Missing for 9.0: "nothing decisive; the present lesson already reaches it."
- Missing for 9.5: a simple control, or a second pre-computed channel, that lets the reader change the width or the
  force and see the width-squared dependence; optionally a one-line "compute the centre speed yourself" prompt using
  only numbers already on the page.

**Note added 5:50 PM ET.** After this review, the automated reviewer on the pull request (Codex, P2) found that the
density used the header's total mass, which also counts particles inside the wall rows (2.8% too high). Corrected
numbers: ratio 1.16 ± 0.02, viscosity from curvature 0.730 ± 0.015, slip unchanged. Grok's text above refers to the
uncorrected 1.19 and 0.710; it was told of the correction in the same chat (see the end of this file).

Spot-check by Claude (of the uncorrected numbers): the three recomputed means equal the JSON's `spread` values; the description of the code
matches the diff.
