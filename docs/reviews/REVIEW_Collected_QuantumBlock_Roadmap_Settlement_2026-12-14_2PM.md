# Reviews collected at the 2 PM run, 2026-12-14 (saved by Claude)

The agents' full replies are stored unedited under `handoff/raw/` (copied from each chat with its copy button). This file records what was asked, what came back, what Claude checked, and what was done with it. All briefs pinned commit ce8ca86 (pull request 65).

## 1. ChatGPT: quantum block conformance, contract v0.2, registration A, white paper text, quantum score

Raw: handoff/raw/RAW_QuantumBlock_WhitePaperText_PR65_ChatGPT_2026-12-14.md (static read; it did not run the code).

- Findings: three P1 and four P2, no P0. P1-QB65-01: a producer can swap the executed-circuit bytes and recompute their digest, because the validator compares bytes with digest but not with an independent registered value; the fix is an experiment auditor outside the generic decoder. P1-QB65-02: registration A's second circuit starts from basis 6 but genesis is basis 5, so it can only be an advancing block if block 1 happens to select 6; it must be registered as an independent kernel fixture. P1-QB65-03: the second-language verifier (row Q18) is missing. P2: the encoder accepts booleans and wrong-length byte fields; receipt labels are not authenticated; the tie-break test does not build a true tie; row Q17 overstates what a frozen dataclass prevents.
- Contract amendments QB-01 to QB-09 and a full text of registration A are in the raw file. NOT adopted yet: they go to Grok for an adversarial review first (lesson: both reviewers before a freeze).
- White paper text: adopted as white paper v1.0.5 (title to end of section 1, section 4.3, new 4.3.1). Claude checked all 24 numbers against the named run notes; all match.
- Quantum dimension, whole: 8.5 (was 8.2 on the same rubric).

## 2. Grok: second-language verifier, mutants, steering attack, quantum score

Raw: handoff/raw/RAW_QuantumBlock_PR65_Grok_2026-12-14.md

- Verifier: delivered in C (no Go in its sandbox), 1 file, declares libgmp symbols by hand and needs cJSON. NOT committed, for three reasons Claude found reading it: (a) the ten rejected records are verified with empty sidecars, so each may be refused for a sidecar mismatch and not for its real fault; (b) state roots are never recomputed, which the brief required; (c) the build links a system library by absolute path. The algorithm (Gaussian integers over a common denominator, largest remainder) is a usable reference for a Go version.
- Mutants: 20 one-line mutants of qblock.py reported, all killed; the script was not pasted, so the table is unverified.
- Steering attack: three of six targets reported at distance 1.000 ("search limit") and "100% of honest histograms select state 5" from 2,000 draws, although block 1 of the golden chain selects state 6 from an honest-looking histogram. Treated as NOT DONE and asked again.
- Proposed fix for steering: commit the histogram first, add a later public beacon value to the selection digest. Agrees in substance with ChatGPT's QB-07.
- Quantum dimension, whole: 8.3 (was 7.5). A 9.0 needs a registered hardware run whose receipt advances the ledger, checked by a second-language validator.

## 3. Gemini: roadmap v1.1 rewrite

Raw: handoff/raw/RAW_Roadmap_v1.1_Rewrite_Gemini_2026-12-14.md

Adopted as `docs/ROADMAP.md` v1.1; the old text is `docs/HISTORY.md`. Claude resolved its six CHECK marks from the tests and the old text, corrected the split-audit status (merged through pull request 64), the validator row (64 merged, 65 open) and the IBM budget (about 450 s left, not 530). Gemini's own scores for its rewrite: clarity 8.2, consistency 8.7, honesty 8.8, usefulness 8.6. The roadmap row stays at 7.0 until an independent newcomer re-score.

## 4. Grok: unified settlement module, round 2

Not saved as a file. The reply pasted a 22-test file but again not the module (only a description of a 527-line file), and its own mutation table shows 8 of 16 mutants surviving, including the late-claim guard that test T05 is meant to cover. Nothing can be run, so nothing was committed. Round 3 asks for the module first, tests that kill the survivors, and checksums.

## Scorecard effect

Quantum 8.0 to 8.3 (the lower of the two whole-dimension reviews). Roadmap and white paper rows wait for re-scores of v1.1 and v1.0.5.
