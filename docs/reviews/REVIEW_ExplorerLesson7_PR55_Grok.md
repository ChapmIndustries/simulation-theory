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

## Rounds 2 and 3 (same chat, about 5:52 and 5:57 PM ET): scores lowered to 8.9 after the density correction

**Round 2, on commit dfeef37.** Grok confirmed the fix: fluid-row density is the right density for both the
prediction and the viscosity from the curvature; the consistency check (26.8/24)^2 x 0.6801/0.730 = 1.16 holds. On
the 7% viscosity excess: "It does not reverse the explanation, and the existing caveats are still adequate for an
educational illustration"; a higher viscosity is the wrong direction for the miss. "A stricter scientific write-up
would put the 7% and the width dependence on the page itself." Scores: pull request **8.9** (was 9.1), educational
value **8.9** (was 9.0); accuracy 9.0 (was 9.5), honesty 9.5, newcomer clarity 9.0, interactivity 8.5. "The density
error was a genuine P2 that affected the headline numbers ... both the original author pass and my first review
missed it ... The ding is for the initial miss, not for the correction."

**Round 3, on commit 9b63810** (the page now states the unexplained 7% and has a "Work it out yourself" prompt).
Sub-scores: accuracy 9.0, honesty 9.5, newcomer clarity 9.2, interactivity 8.7. Pull request and educational value
both stay at **8.9**: "The earlier density miss still caps both scores at 8.9 ... Raising the score now would treat
the process miss as costless once it was corrected." What would have made it 9.0, had it been in the pull request as
first delivered: the fluid-row density from the first commit; or a check in the pull request comparing header mass
with the fluid-row sums; or the 7% statement and the self-check prompt in the version first reviewed.

Recorded as given: educational value 8.9. A test that pins the fluid-row density was added after round 3
(`tests/test_js_viewer.py`); Grok has not seen it.
