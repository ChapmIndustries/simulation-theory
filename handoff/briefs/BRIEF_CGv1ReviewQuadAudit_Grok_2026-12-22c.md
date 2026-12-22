# Brief JA (Grok): CG-v1 v2 review, degree-four code audit, killer tests | 2026-12-22

Repository https://github.com/ChapmIndustries/simulation-theory, commit a57f0b6f7b53d703838a467d2a49feaa48dae1a9 (branch claude/project-thread-6f89u9, PR 99).
Clone it; raw files at https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/a57f0b6f7b53d703838a467d2a49feaa48dae1a9/<path>.

## Background
The FHP-I lattice gas closure hierarchy: pair (degree two), triplet (degree three, registered tests CE-v1 at d=1/4 and
CF-v1 at d=1/8 both CONFIRMED) and now degree four (ChatGPT, src/simtheory/fhp_closure.py quad_prediction, native
experiments/fhp_quad.cpp). Claude reproduced the 64x64 K=16 values to 1e-14. Read runs/2026-12-22_degree_four.md first.

## Part 1 (most important): registration review of CG-v1 draft v2
File runs/2026-12-22_degree_four_REGISTRATION_DRAFT.md, runner experiments/fhp_degree_four.py, test tests/test_fhp_degree_four.py.
Answer FREEZE, FREEZE WITH EDITS (exact replacement text) or AMEND (P0/P1 list). Check, and show your work for:
1. Target: rerun `PYTHONPATH=src python experiments/fhp_degree_four.py --theory` if your sandbox has ~9 GiB RAM, else
   recompute degree four on L=6 or 8 at d=1/8 and compare with experiments/fhp_four.py-style independent code you write.
2. Margin 0.000220 < half the gap 0.000445253; power claim (~94% with h ~0.000119 from CF-v1 SD 0.003383 at K=16).
3. Seed domain fresh and disjoint (run the test; `git grep -n "CG-v1/"`).
4. Does the runner implement exactly the written rule (gates, 2.25, single endpoint K=16, excess index)? Any way noise passes a gate?
5. Is the "not a blind first test" disclosure honest and sufficient? Anything that claims too much?
Do NOT run --registered.

## Part 2: line-level audit of quad_prediction and experiments/fhp_quad.cpp
P0 to P3 findings with file:line. Focus: symmetry weights (insert(): count/k), reflection sign (h&1), the reverse-label
time-reversal inner product in run(), the scratch spill in run() (can a gather read unspilled data?), memory guard in
quad_prediction, the compiler fallback path, and the contact_only path (is it reachable by default when L>=18 and lag>16?
should it be?). Run `IA_FULL=1 python -m pytest -q tests/test_fhp_closure_quad.py -k reference` if you can.

## Part 3: killer tests
FILE: tests/test_fhp_quad_grok.py with at least 5 tests that pass on the unchanged code and each kill a named mutant
(e.g. reflection sign dropped, weight count/k changed, reverse label wrong, degree cap 4 -> 3, odd/even lag swap). Run them on
an UNCHANGED copy (must pass) and on each mutant (must fail); paste real output. Keep each test under ~60 s (use L=4..8, small lag).

## Deliverable format
Every file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256. Scores 1-10: CG-v1 registration,
degree-four code, and the WHOLE scientific-value dimension of the project. You cannot write to Drive or GitHub: put everything in the chat.
