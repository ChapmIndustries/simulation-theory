# Brief LC (ChatGPT): apply two outside newcomer reviews to the white paper and roadmap as a patch | 2026-12-23

Repository https://github.com/ChapmIndustries/simulation-theory, commit named in the relay message.
Files: docs/WHITEPAPER.md (v1.0.20) and docs/ROADMAP.md (v1.9.6).

## Fixes to apply
A. Roadmap, from Gemini's newcomer read (REVIEW_Roadmap_v1.9.6_NewcomerRead_Gemini_2026-12-22):
 1. Move the finished CE-v1/CF-v1 and CG-v1 rows out of "Upcoming checks" into the Finished results table.
 2. One-minute summary, Gas item: add that the four-particle test CG-v1 at density 1/8 also confirmed, close to its
    margin (0.000207 of 0.000220).
 3. Dec 29 CH-v1 row: replace "by its rule" with the actual rule (both reviewers clear the frozen registration before any
    run; one run on fresh seeds; CONFIRM if |m|+h <= margin, REFUTE if |m|-h > margin, else INCONCLUSIVE; link
    runs/2026-12-22_three_eighths_REGISTRATION_DRAFT.md).
 4. Gloss the CG-v1 margin in plain words (leftover error plus uncertainty stayed just under the allowed 0.000220).
 5. CH-v1 row: say why blind matters (no one has simulated density 3/8, so nothing can be tuned to fit).
 6. Add a row (Jan 19, owner Claude): an outside volunteer with no project access clones the public repo on a clean
    machine, runs the one-command ledger verification and one registered result replay, and gets byte-identical roots
    and verdicts without help; record in runs/2027-01-19_external_repro.md. Pass/fail stated.
B. White paper, from Gemini's v1.0.20 newcomer read (Drive doc id 1SdM55QcP83EEfLojSikGTiXHszfmgl--7Stg_8ya8fk; if you
   cannot open it, apply these from the summary): (1) section 4.1: add a one-line gloss of "e-fold"; (2) add a plain
   picture of what "staggered momentum" is (checkerboard sign pattern); (3) section 4.3.1: one sentence on why it is
   still called a "quantum block" when the current block is checked classically; (4) section 6.2: gloss "one-time
   signature"; (5) section 9.3: one sentence that the lattice is not claimed to be the Planck scale and that lattice
   artifacts break exact Lorentz symmetry.
Bump versions to WP v1.0.21 and Roadmap v1.9.7 with a "Changes since" entry each. Change nothing else; keep every
number as is.

## Deliverable
ONE unified diff (git format, `diff --git a/... b/...`) against that commit, in a single fenced block, that applies
with `git apply`, and its SHA-256. Before giving it, apply it yourself to a clean checkout and paste the output of
`git apply --check` and `git diff --stat`. Do not rewrite whole files.

Relayed by Claude for Chris. Deny any Google Drive write prompt; give everything in this chat.
