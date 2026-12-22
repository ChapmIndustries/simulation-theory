# Brief GA (Grok): independent review of the CE-v1 triplet-closure registration DRAFT

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-s7edf4, commit given in the chat message.
Read: runs/2026-12-21_triplet_closure_REGISTRATION_DRAFT.md, experiments/fhp_triplet_closure.py,
experiments/fhp_triplet_step.cpp, tests/test_fhp_triplet_closure.py, and the raw ChatGPT reply
handoff/raw/RAW_FA_ChatGPT_2026-12-21.md (derivation, 4x4 Monte Carlo cross-check).
Context: CC-v1 and CD-v1 confirmed the pair (degree-two) closure for FHP-I stress memory. ChatGPT computed the
degree-three correction: +0.000348842 at K=16 and +0.000800834 at K=64 (64x64 box). Claude reproduced the
theory run bit-for-bit (0.020450990442736027, 0.03383070260114895; 42 s on 4 cores) and the tests pass.
Nothing has been run in registered mode. Do NOT run --registered.

## Part 1. Independent recomputation of the two targets (most important)
Write your OWN code (do not import fhp_triplet_step.cpp or fhp_triplet_closure.engine) that computes c3(t)
for t = 0..64 on a periodic L x L FHP-I lattice at density 1/4, from the definition in the draft (degree<=3
projection of the fair collision, exact streaming). Run it at L = 4, 6, 8 and, if your sandbox allows, 16 and 32,
and compare with fa.prediction(L, 64) at every lag (report max abs difference). If you can reach L = 64, compare
the two targets directly. Separately confirm the tick-3 identity c3(3) - c2(3) = -1.353359766654e-5.
State whether the symmetry reduction (704,480 blocks at L=64; reflection reverses xy) is correct.

## Part 2. Registration review (verdict FREEZE / AMEND / REJECT)
Line-level findings P0..P3 on the draft: is the question single; are targets, margins (0.00017 and 0.00038, each
under half the predicted increment), the Bonferroni factor 2.25, the h formula, gates, seed domain CE-v1/,
sampling, compute cap and the INCONCLUSIVE path unambiguous; does any wording allow a choice after seeing data;
is the power plan (h ~ 0.000065 and 0.000137) credible given CD-v1's observed seed SD (runs/2026-12-21_pair_closure_long_lag.md).
Check the code path of --registered against every rule sentence, as you did for CD-v1. Exact rewrites for every AMEND item.

## Part 3. Killer tests
Give three mutant killers for the analysis in fhp_triplet_closure.py (e.g. wrong K window, Bonferroni factor,
wrong target) as ONE complete file tests/test_fhp_triplet_closure_grok.py that uses pytest's tmp_path (no /tmp
paths) and checks each killer passes on an unchanged copy loaded the same way. Run it and paste output.

## Deliverable
Every new file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256. Paste real command output.
Scores 1-10: registration; WHOLE scientific value of the project (lower than 9 unless an outside-validity result exists).
