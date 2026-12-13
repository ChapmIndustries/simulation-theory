# REVIEW: PR #46, JavaScript ledger on the published forced chains; explorer lesson 7 (Grok, 2026-12-13)

Saved by Claude from the Grok chat https://grok.com/c/c57c93f4-d7dc-4666-bd30-3dcb1a3f7dad (relayed 2:16 PM ET,
reviewed at commit bf08f11). Grok's text is condensed; scores and findings are as given.

## Scores

| What | Score | For 9.5 |
|---|---|---|
| This pull request | 9.0 | Run `validateForced` over at least one full published chain, or a sample of its blocks, in the same CI job; and/or compare a few intermediate headers with Python or C |
| Engineering quality (project) | 8.5 | Broader differential testing (more directions, thresholds, box sizes, intermediate hashes); a long-chain validator pass in CI for every language |
| Educational value (project) | 8.5 | An optional "why the parabola" note or a larger-box reference profile; one click to load a longer pre-computed run so the profile is less noisy |

## Findings

- P0: none. P1: none.
- **P2. Profile bars clip at zero** (`viewer/explorer.html`, `profile()`): a row flowing backwards would be invisible.
  *Spot-check:* right (`Math.max(0, u)`). **Fixed:** negative rows are drawn in red to the left of a zero line.
- **P2. A hung child process leaves the parent waiting for ever** (`viewer/check_forced_chains.js`).
  *Spot-check:* right. **Fixed:** children are killed after 45 minutes and counted as failures.
- Condition for 9.5 on the pull request: **met by sampling.** Every 16th block and the last of each chain (321 per
  chain) go through `validateForced`, honest (must be accepted) and with one firing added (must be rejected). The four
  chains were rebuilt with this in place: same tips.

## What Grok said it verified

Cloned at the commit; ran `--quick` (about 18 s on its Node 20); gave the script a broken manifest and saw it refused
before any build; read the child-process handling and found no way for the check to pass when it should fail. It
judged the lesson 7 wording, the profile formula (p1 + p2 / 2 per particle, mass-weighted) and the one-number
parabola accurate, and the run note's limits honest.

## Claude's notes on the review

- Grok's statements about what it ran cannot be checked from here. Two details in its summary are loose: it says the
  script holds an "expected block-300 tip hash" (it does not; the Python test recomputes that hash) and that firings
  and impulses are pinned in the script (only the four tip hashes are; the rest is compared with the manifest).
  Neither changes a finding.
- Its first line said it could write to Google Drive; it wrote nothing there, as in earlier reviews.
- Its project scores (engineering 8.5, education 8.5) are below the scorecard's rows (9.3 and 9.0, set by earlier
  reviews of more of the repository). They are recorded here and passed to the next scorecard; this pull request does
  not claim a higher score for either row.
