# Brief BQ (ChatGPT): Q2 follow-up, variance reduction for the residual-stress memory

Goal: the Scientific value score dropped from 9.0 to 8.5 because the registered Q2 pilot
was INCONCLUSIVE: the only residual term near detection, RQ (residual first, slow motion
later), differed between box widths 128 and 64 by +2.21 standard errors against a 3 SE
rule (runs/2026-12-20_fhp_residual_stress.md and its _pilot.json). RR is hopeless at this
size (its SE is about 5x the QQ box difference). Plain extra ticks would need about 11x the
pilot's compute for +/-0.10 on the tail-amplitude scale. Design and implement a cheaper
estimator, then a registration for a decisive follow-up, so that Claude can run it
(4 cores, about 1 hour budget, same machine class as the pilot: 256 seeds/width x 250,000
ticks took 56 minutes).

Inputs (raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/...):
- experiments/fhp_residual_stress.py, tests for it (grep tests/ for fhp_residual_stress)
- runs/2026-12-20_fhp_residual_stress_REGISTRATION.md, runs/2026-12-20_fhp_residual_stress.md,
  runs/2026-12-20_fhp_residual_stress_pilot.json
- experiments/fhp_tail_fourpoint.py, experiments/c/fhp_modes.c (C kernel for low-k mode sums)
- runs/2026-12-13_fhp_tail_fourpoint.md (E1, E2, E3 results; why R matters)
- Gemini's literature note (summarised here): it points out that the sound crossing time is
  about 90 ticks at width 64 and 181 at width 128, inside the 64..256 lag window, so the
  width-64 residual may be distorted by sound wrap-around.

Deliverables (each as `FILE: path` + one fenced block + SHA-256; UTF-8, LF, one trailing newline):
1. experiments/fhp_residual_vr.py: a variance-reduction PILOT on FRESH UNREGISTERED seeds
   (seed offset distinct from every seed used before; state the range), with --smoke
   (seconds) and --pilot (at most 15 minutes on 4 cores). Compare at least three estimators
   of the 128-minus-64 RQ window mean against the plain one used in Q2, for example:
   (a) covariance-weighted (GLS) average over lags using the jackknife lag covariance;
   (b) control variates using QQ, whose box difference is measured at 30 SE, or using the
       exactly known lag-zero static vertices;
   (c) compute allocation between widths (more seeds at the noisier width);
   (d) cutoff 0.2 instead of 0.3.
   Output: the SE of each estimator per unit CPU time, and the projected CPU time for
   RQ to reach SE <= 1/3 of its pilot centre. Report no physics conclusion from this pilot.
2. tests/test_fhp_residual_vr.py: unit tests (closure QQ+QR+RQ+RR = JJ kept, estimator
   unbiasedness on synthetic data with known answer, seed ranges disjoint from Q2's, a
   mutant that drops the control-variate correction is caught).
3. runs/2026-12-20_q2_followup_REGISTRATION_DRAFT.md: a draft registration for the decisive
   run, with the estimator left as "the one with the smallest SE per CPU in the VR pilot,
   chosen before any new main-run data", a fixed seed range, a fixed compute budget, the
   exact decision rule (what counts as a box difference, what as none), and what each
   outcome would and would not mean physically. Mark it DRAFT; Claude freezes it only
   after both reviewers read it.

Acceptance: ruff clean; tests pass; --smoke runs; no change to existing files; Claude
checks the seed ranges and the closure check, and runs --pilot itself.
Do not: reuse Q2 seeds; claim a result; save to Drive or a zip.
