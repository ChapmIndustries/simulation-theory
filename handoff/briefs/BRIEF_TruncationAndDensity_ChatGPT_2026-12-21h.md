# Brief GB (ChatGPT): truncation bound and a second density for the closure hierarchy

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-s7edf4, commit given in the chat message.
Your FA files landed unchanged there (SHAs matched; Claude reproduced the 64x64 theory bit-for-bit in 42 s on 4 cores).
Two reviewers (Gemini, ChatGPT itself excluded) say the science track needs (a) a bound on what degree three
leaves out and (b) evidence beyond one density in one box. Do both. Do not run CE-v1 --registered.

## Task 1. Degree-four on small boxes and a convergence table
Extend the hierarchy to degree four (and, where it fits in memory, full degree six = exact) on L = 4 and L = 6
(and 8 if feasible). Tabulate c2, c3, c4, exact (or direct simulation with SE, reusing your 131,072-history method)
for t = 0..32. Report how the residual shrinks per degree, and propose a defensible estimate (with stated
assumptions) of the degree-four correction at L = 64 for K = 16 and K = 64. Say plainly if no bound is defensible.

## Task 2. Second density
Generalise fhp_triplet_closure.py (keep d = 1/4 default and bit-identical output) to channel density d in {1/8, 3/8}
(FHP-I, no rest particle). Give the Boltzmann baseline, the pair and triplet predictions of E_16 and E_64 at L = 64
for each d, and their run times. Add regression tests for the new densities that run in under 60 s.

## Task 3. Registration DRAFT CF-v1
Draft runs/2026-12-22_closure_second_density_REGISTRATION_DRAFT.md in CE-v1's format: one question, the d = 1/8
(or 3/8; pick the one with the larger pair-vs-triplet separation relative to expected noise) targets and margins,
fresh seed domain CF-v1/ (grep to show it is unused), sampling plan with power estimate, single decision rule, cap.
Add a --density option or a separate entry point so CE-v1's frozen code path is not changed.

## Task 4. Answer Grok's CE-v1 review in advance
List the three places in your FA derivation most likely to hide an error, and a test that would catch each.

## Deliverable
Every new or changed file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256. Run the tests and
paste real output. Scores 1-10 for the drafts. Do not ask to use Google Drive; give everything in this chat.
