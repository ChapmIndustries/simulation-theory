# Green-Kubo prediction of the viscosity growth rate, and a held-out test

Run 2026-12-12, about 11:15 to 11:50 ET (11:04 ET hourly run, Claude). Script `experiments/fhp_green_kubo.py`,
preregistered in commit 7880da3 before any run on seeds 100..131 and 200..207 (commit 857a86a then changed one
test assertion only). Kernel `experiments/c/fhp_kernel.c`; tests `tests/test_fhp_kernel.py` (17). Raw values:
`runs/2026-12-12_fhp_green_kubo.json` (per-run A, every shear-wave fit, mean kernel) and
`runs/2026-12-12_fhp_green_kubo_kernels.json.gz` (every run's c(t), t = 0..512, both stresses).
36 min on 4 cores: 3.7 x 10^12 cell-ticks of equilibrium gas, then 288 shear-wave runs.

## Why this test

Three preregistered runs had found that FHP-I's viscosity rises with wavelength, and described the rise as
logarithmic with an exploratory coefficient b = 0.0165. Nobody had predicted that number. Both outside reviews
asked for the standard route to a prediction: measure the equilibrium stress autocorrelation c(t) with no flow at
all, read off its long-time tail A / t, predict b = 2A, and test the prediction on wavelengths never measured. This
is the first time in the project that a number was registered before the data that could contradict it.

## A new tool: the C physics kernel

The faithful engine spends its time hashing tie bits. `fhp_kernel.c` applies the same collision and streaming rule
with tie bits from the SplitMix64 counter PRF of `docs/PROPOSAL_TieBitPRF_v0.1.md`: 530 million cell-ticks per
second per core, about 35 times the throughput of the earlier Poiseuille runs on the faithful NumPy engine. It is not a ledger implementation: its states are not ruleset 1 states. What ties
it to the ledger: (1) given the same tie bits it matches `simtheory.fast.step` bit for bit (odd and even boxes,
empty and full, in CI and under the address and undefined-behaviour sanitizers); (2) calibration K below.

## Result (as printed by the script)

```
Green-Kubo, L = 256, 32 runs of 1500000 ticks:
- c(0) = 0.25000 ± 0.00014 (exact 0.25); c(1)/c(0) = 0.6836 (Boltzmann 0.6836)
- nu_16 = 0.6844 ± 0.0014 (Boltzmann nu0 = 0.6651, +2.9%)
- G0 (normalisation): PASS
- A (window 32..128) = 0.00359 ± 0.00125  ->  b_pred = 2A = 0.0072 ± 0.0025
- G1 (tail exists, CI excludes 0): PASS
- continuum mode-coupling estimate A_mct = 0.00106: outside the CI of A (ratio A / A_mct = 3.40)
- window 16..64 (not a test): A = 0.01593 ± 0.00082
- window 48..192 (not a test): A = 0.00036 ± 0.00211
- window 64..256 (not a test): A = 0.00054 ± 0.00240
- J_xy only: A = 0.00483 ± 0.00199
- (J_xx - J_yy)/2 only: A = 0.00235 ± 0.00257
- even lags: A = 0.00370 ± 0.00124
- odd lags: A = 0.00349 ± 0.00126
- running Green-Kubo sum to t = 32: nu = 0.6967 ± 0.0017
- running Green-Kubo sum to t = 64: nu = 0.6995 ± 0.0021
- running Green-Kubo sum to t = 128: nu = 0.6998 ± 0.0026
- running Green-Kubo sum to t = 256: nu = 0.7003 ± 0.0051
- running Green-Kubo sum to t = 512: nu = 0.6977 ± 0.0054

Finite-size diagnostic (not a test): L = 128: A = 0.00092 ± 0.00486 (ratio to L = 256: 0.26); c(0) = 0.25000 ± 0.00022

Shear waves, L = 512, 32 seeds:
- m 4 (k = 0.0567): nu 0.6889 ± 0.0033 (+3.6%)
- m 2 (k = 0.0283): nu 0.7001 ± 0.0031 (+5.3%)
- m 1 (k = 0.0142): nu 0.7059 ± 0.0034 (+6.1%)
- b_meas (slope of nu against ln(1/k)): +0.0123 ± 0.0037
- calibration m 4: new - published = +0.0011 ± 0.0074
- calibration m 2: new - published = +0.0007 ± 0.0073
- K (new engine reproduces published values): PASS

P: b_meas - b_pred = +0.0051 ± 0.0044 (resolution limit 0.006)  ->  DISAGREE
- CI of b_meas excludes 0: yes
- exploratory b = 0.0165 inside CI of b_meas: no
- b_mct = 0.0021 inside CI of b_meas: no
- nu(k3) - nu(k2) = +0.0058 ± 0.0048; predicted 2A ln 2 = +0.0050 ± 0.0017
```

All intervals are 95% (Student t over runs or seeds; Welch for differences).

## Reading it (Claude, 2026-12-12, about 11:55 ET)

1. **The registered prediction failed, and is reported as a failure.** P: the measured slope over k1..k3 is
   0.0123 ± 0.0037, the Green-Kubo prediction 0.0072 ± 0.0025; the difference +0.0051 ± 0.0044 excludes 0. The
   test had the resolving power it was required to have (0.0044 < 0.006).
2. **The normalisation checks out (G0) and the new engine is calibrated (K).** With no flow and no fitting, c(0) =
   0.25000 and c(1)/c(0) = 0.6836, the thermodynamic-limit and Boltzmann values, to four digits; the first 16 ticks
   already sum to 0.684, 2.9% above the Boltzmann viscosity. The kernel's central values are within 0.001 of both
   published L = 512 viscosities; the differences are compatible with zero at a resolution of 0.007 (this is
   failure to find a difference, not a demonstrated equivalence; review P1-32-06). The start state is a repaired
   random draw followed by burn-in, not a uniform sample of the constrained ensemble.
3. **Why the prediction failed: the window was not in the tail, and "b = 2A over this range" was the wrong
   model.** Both halves are post hoc. (a) The preregistration assumed the kinetic transient dies at the Boltzmann
   rate, so that by t = 32 only a 1/t tail remains. The measured kernel leaves the Boltzmann curve at t of about 8
   and decays much more slowly (measured against Boltzmann: 2.1e-3 vs 5.7e-4 at t = 16; 3.0e-4 vs 1.3e-6 at t = 32;
   1.2e-4 at t = 48), but still faster than 1/t (t c(t) falls from 0.033 at t = 16 to 0.010 at 32 and 0.006 at
   48). Later windows give A = 0.0004 ± 0.0021 and 0.0005 ± 0.0024, and the Green-Kubo sum does not grow from
   t = 64 to 512 (change -0.002 ± 0.005, where the registered A would require +0.0075). So the registered A = 0.0036
   mostly measures the end of that transient: G1 establishes a positive projection onto the registered 1/t
   template, and the window diagnostics show it cannot be identified as an asymptotic hydrodynamic tail (review
   P1-32-03). Any true 1/t tail is below about 0.003 and is compatible with the ordinary-mode continuum estimate
   (0.0007 after the correction in review P1-32-01; it omits FHP's staggered-momentum modes, which may matter) and
   with zero. No statistically resolved growth of the Green-Kubo sum was observed between ticks 64 and 512; that
   is not proof that the infinite-time integral has converged, since a tail of 0.001 would add only 0.002 over
   that range (review P1-32-05). The excess memory is consistent with correlated recollisions and mode coupling
   beyond Boltzmann theory; its mechanism has not been isolated. (b) The wavelengths measured have cutoff times 1/(nu k^2) of 460, 1,800 and 7,300 ticks.
   If elapsed time were all that mattered, all three would sit at the plateau, 0.700. They do not: 0.689, 0.700,
   0.706. The dependence on k at these wavelengths is therefore mostly not the time cutoff of a tail.
4. **The fixed old value b = 0.0165 performs worse on the fresh data; the logarithmic family is not excluded.**
   0.0165 lies outside the fresh interval (0.0086 to 0.0160), but the old estimate carried ± 0.0125 and does not
   differ significantly from the new 0.0123 ± 0.0037 (review P1-32-07). The steps shrink: +0.0112 ± 0.0040 from k1 to k2, +0.0058 ± 0.0048 from k2 to k3 (their
   difference, 0.0054 ± 0.0072, is not significant by itself).
5. **Scorecard of the three models fixed in addendum A1 before the shear data were read:**

   | model | step nu(k3) - nu(k2), measured +0.0058 ± 0.0048 | slope, measured 0.0123 ± 0.0037 |
   |---|---|---|
   | H-log (b = 0.0165) | +0.0114: excluded | 0.0167: excluded |
   | H-gk (registered 2A) | +0.0050: compatible | 0.0072: excluded |
   | H-k2 (nu_inf - C k^2) | +0.0029: compatible | 0.0105: compatible |

   "Excluded" here means the fixed forecast value lies outside the measured 95% interval; the forecasts' own
   uncertainties are not propagated (review P1-32-07). Only H-k2, written down after the Green-Kubo data and before
   the shear data, is compatible with both. It is not established (see addendum A2: half of its k^2 coefficient is
   plain kinetic theory, and the rest looks like a small logarithm): its nu_inf = 0.7033 sits 0.003 below the measured nu(k3) = 0.7059 ± 0.0034, and the Green-Kubo
   plateau 0.700 ± 0.003 sits 0.006 below it, which is at the edge of the combined intervals. A small true
   logarithmic term on top of a k^2 correction would look exactly like this.
6. **What changes in the project's claims.** "FHP-I viscosity at d = 1/4 rises with wavelength" stands (four
   independent data sets now). "The rise is logarithmic with b about 0.0165" is withdrawn as a claim. The supported
   statements are three, and all can be true together (review P1-32-04): the original prediction b = 2A failed;
   finite-wavelength (k^2) corrections are real and half of them are predicted by kinetic theory; the relative
   size of analytic (k^2) and non-analytic (logarithmic) parts is unresolved. The viscosity rises from the
   Boltzmann value 0.665 to about 0.70, most of that within the first 64 ticks of stress memory, with a further
   wavelength dependence of about 2% between k = 0.057 and 0.014.

## Follow-up (preregistered in bd52e72 before any L = 1024 run): log growth or saturation?

`experiments/fhp_green_kubo_followup.py`: one new wavenumber k4 = 0.0071 (L = 1024, m = 1), 16 seeds 300..315.
LOG (fresh slope 0.0123) predicts nu(k4) - nu(k3) = +0.0085; SATURATION predicts +0.0007.

```
L = 1024, m = 1 (k4 = 0.00709), 16 seeds: nu 0.7035 ± 0.0018 (+5.8% over Boltzmann)
step nu(k4) - nu(k3) = -0.0024 ± 0.0038   (LOG predicts +0.0085, SATURATION +0.0007)
verdict: SATURATION
- nu(k4) minus Green-Kubo plateau 0.700: +0.0035 (plateau ± 0.003, nu(k4) ± 0.0018)
- nu(k4) minus nu_inf 0.7038: -0.0003
```

48 antithetic pairs, 82 min on 4 cores (shared with the controls), about 11:50 to 13:12 ET. The registered verdict is
SATURATION: doubling the wavelength once more did not raise the viscosity. The fixed forecast +0.0085 (continued
logarithmic growth at the fresh slope) is outside the interval; so is addendum A2's mixed forecast +0.0050 (it
was wrong). As the review says, this compares fixed forecast values: it does not prove the infinite-system
viscosity is finite, and a logarithm with a much smaller coefficient (the ordinary-mode estimate gives 2A ln 2 =
+0.001 per halving) would be invisible at this precision.

## Control C1, drive amplitude (preregistered in 4d1fa1f; review P1-32-09)

```
C1 drive amplitude at k1 (L = 512, m = 4); reference U0 = 0.12: nu 0.6889 ± 0.0033
- U0 = 0.06: nu 0.6887 ± 0.0055 (64 seeds); nu(0.12) - nu(0.06) = +0.0002 ± 0.0063; fits with a non-positive amplitude in the window: 0 of 192; ran to the cap: 0
- U0 = 0.03: nu 0.6876 ± 0.0073 (128 seeds); nu(0.12) - nu(0.03) = +0.0013 ± 0.0080; fits with a non-positive amplitude in the window: 0 of 384; ran to the cap: 0
- E = nu(0.12) - nu(0.03) = +0.0013 ± 0.0080  ->  NO AMPLITUDE EFFECT DETECTED (an effect up to 0.0093 is not excluded)
- zero-drive extrapolation (4 nu(0.06) - nu(0.12)) / 3 = 0.6886
```

Quartering the drive changes nothing detectable at k1, and the clamped-logarithm hazard never occurred. The bound
(0.009) is no tighter than the effects under study, so this removes the worry only at the level of "no sign of it".

## Control C2, same box (preregistered in 4d1fa1f; review P1-32-08)

```
C2 same box: L = 1024, m = 2 (k3): nu 0.7031 ± 0.0020
- BOX = nu(L = 1024, k3) - nu(L = 512, k3) = -0.0028 ± 0.0038  ->  NO BOX EFFECT DETECTED
- STEP_IN_BOX = nu(1024, m = 1) - nu(1024, m = 2) = +0.0004 ± 0.0032 (paired, 16 seeds)
- forecast LOG +0.0085: outside the interval
- forecast MIX +0.0050: outside the interval
- forecast SATURATION +0.0007: compatible
```

The cleaner contrast (same box, same seeds, only the wavelength changes) agrees with the follow-up: from k3 to k4
the viscosity changes by +0.0004 ± 0.0032. Read as a bound on any logarithmic term over this range: b below
about 0.005 (95%), against the withdrawn 0.0165 and the failed registered 0.0072.

## Where this leaves the physics (Claude, about 13:30 ET; the fit below is exploratory)

Fresh shear-wave viscosities on the C kernel, all for wave vectors perpendicular to a lattice direction:

| k | box | nu | Boltzmann nu_B(k) | excess over Boltzmann |
|---|---|---|---|---|
| 0.0567 | 512 | 0.6889 ± 0.0033 | 0.6569 | 0.0320 |
| 0.0283 | 512 | 0.7001 ± 0.0031 | 0.6631 | 0.0370 |
| 0.0142 | 512 | 0.7059 ± 0.0034 | 0.6646 | 0.0413 |
| 0.0142 | 1024 | 0.7031 ± 0.0020 | 0.6646 | 0.0385 |
| 0.0071 | 1024 | 0.7035 ± 0.0018 | 0.6650 | 0.0385 |

- **Exploratory, not registered** (`experiments/fhp_viscosity_k2_fit.py`): a fit of nu_inf - C k^2 to these five
  points gives nu_inf = 0.7042 (0.7033 to 0.7051) and C = 4.76 (3.63 to 5.83). The intervals are 95% bootstrap
  intervals that resample whole seeds, because the three L = 512 points share seeds and so do the two L = 1024
  points (ChatGPT round 2, P1-32-R2-01); an earlier version of this line treated the five points as independent.
  The model was chosen after seeing most of this data, so this is a description, not a test. The H-k2 forecast
  written in addendum A1 before any of this shear data (nu_inf = 0.7033, C = 4.81) was compatible with every later
  comparison; H-log, H-gk and H-mix were each contradicted by at least one registered or pre-recorded comparison.
- The k^2 coefficient is about twice the kinetic-theory value 2.54 (99.99% of bootstrap fits lie above it): the beyond-Boltzmann excess itself grows from
  0.032 to about 0.0385 and then stops. Kinetic theory explains half of the wavelength dependence and none of the
  5.8% offset.
- The equilibrium Green-Kubo sum (0.6998 ± 0.0026 at t = 128, L = 256) is 0.0044 below the fitted nu_inf. Not resolved
  whether that is chance, the finite box of the equilibrium runs, or a small remaining tail.
- Honest summary of the day's predictions on this question: one registered prediction failed (b = 2A); one
  pre-recorded alternative survived three later tests (H-k2); one pre-recorded alternative failed (H-mix); one
  registered parameter-free prediction passed (direction dependence, `runs/2026-12-12_fhp_anisotropy.md`).
- For the project: a quoted FHP-I viscosity at d = 1/4 should be 0.704 at long wavelength, lower by about 4.8 k^2
  for waves across the lattice directions and (from kinetic theory plus the anisotropy test) higher for waves
  along them. Long-time-tail growth is below what this hardware can resolve in an hour; it would need the
  staggered-mode theory or a GPU.

## Staggered momenta: implemented, exact, and no plateau seen (exploratory; review P1-32-02, P2-32-04)

FHP has three extra conserved quantities that ordinary fluids lack (Zanetti 1989): for each lattice axis, the
momentum component perpendicular to that axis, summed with a checkerboard sign that alternates along the other two
axes and in time. `staggered_momenta()` computes them; the tests show they are conserved exactly, tick by tick, by
the ledger's collision rule on even boxes (and not on odd ones). In the 32 registered Green-Kubo runs they were
not fixed: recomputed from the seeds, their values have the natural equilibrium size (rms 160 to 220 per component
against sqrt(0.75 N) = 222; the start states were repaired to zero ordinary momentum only).

A non-zero global staggered momentum could add a constant, non-decaying piece to the stress correlation. Looked
for and not found: the mean of c(t) over lags 256..512 is (-1.0 ± 1.5) x 10^-5, and per run it does not correlate
with any squared product of staggered momenta (|r| at most 0.22 over 32 runs). A plateau of up to about 1.5 x
10^-5 is not excluded; over the registered window that would shift A by at most 0.0009. This does not address
the real issue ChatGPT raises, fluctuating staggered modes contributing a genuine 1/t tail; that needs their
susceptibilities, diffusivities and stress vertices (next milestone).

## Outside review

`docs/reviews/REVIEW_GreenKubo_PR32_ChatGPT.md`: round 1, PR 8.3, scientific value 8.9 (from 8.8), no P0, ten P1
and nine P2 findings; responses are in that file. Its stage-1 suggestion produced `runs/2026-12-12_fhp_anisotropy.md`,
a registered parameter-free prediction that passed.

## Limits

- One density (d = 1/4), one collision rule (FHP-I, no rest particles). The slow transient and any k^2 coefficient
  are properties of this rule set.
- The kernel's tie bits are a PRF, not the ledger's BLAKE2b. K shows the viscosity is the same to 0.001 ± 0.007; the
  kernel has no obstacles and no forcing.
- A_mct as registered (0.00106) had the sound-pair term wrong by a factor 2; ChatGPT's review corrected it to
  0.00070 (checked against the standard result). Neither number includes FHP's staggered-momentum modes, so neither
  is the full FHP prediction; computing those is the main open theory item.
- Equivalence of long-time correlations under PRF and BLAKE2b tie bits has not been tested (only the viscosity, K).
- The shear-wave fit (single exponential from tick 20 until the amplitude falls to 20%) is the same rule as every
  earlier run; a wavenumber-dependent or time-dependent viscosity makes "nu(k)" an effective number over that
  window.

## Addendum A1, written after the Green-Kubo part finished and BEFORE any shear-wave result was read

(Committed while the shear-wave jobs were still running; no shear output had been opened. Not part of the
preregistration; recorded so that the alternative below is on file before the data that can test it.)

The Green-Kubo data show something the preregistration did not anticipate. The registered window 32..128 gives
A = 0.0036 ± 0.0013, but later windows give A = 0.0004 ± 0.0021 (48..192) and 0.0005 ± 0.0024 (64..256), and the
running Green-Kubo sum is flat from t = 64 to t = 512 (0.6995, 0.6998, 0.7003, 0.6977; each ± 0.002 to 0.005). So
the registered window still contains a kinetic transient that decays more slowly than the Boltzmann rate assumed
when the window was chosen. The registered number stands for test P; the honest reading is that the true 1/t tail
is small (compatible with the continuum estimate A_mct = 0.001) and that the viscosity has essentially converged to
about 0.700 by t = 64.

That raises a competing explanation for the earlier "logarithmic rise": every wavenumber measured so far has a
cutoff time 1 / (nu k^2) far beyond 64 ticks, so on the Green-Kubo evidence all of them should already see nu =
0.700 if time were the only thing that mattered. They do not (0.688 at k1, 0.699 at k2). A wavenumber-dependent
viscosity of generalised hydrodynamics, nu(k) = nu_inf (1 - xi^2 k^2), fits instead: the two published L = 512
points give nu_inf = 0.7033 and nu_inf xi^2 = 4.81 (xi about 2.6 lattice units, the order of the mean free path),
and nu_inf agrees with the Green-Kubo plateau 0.700 ± 0.003 measured with no flow at all.

Predictions for the held-out point k3 = 0.0142 (L = 512, m = 1), fixed here:

| model | nu(k3) - nu(k2) |
|---|---|
| H-log: logarithmic rise with the exploratory b = 0.0165 | +0.0114 |
| H-gk: registered Green-Kubo prediction, 2A ln 2 | +0.0050 ± 0.0017 |
| H-k2: nu_inf (1 - xi^2 k^2), constants from the published points | +0.0029 |

and for the three-point slope b_meas: 0.0167 (H-log), 0.0072 ± 0.0025 (H-gk), 0.0105 (H-k2). The step
nu(k3) - nu(k2) is the sharper discriminator. Rule: a model is "excluded" if its value lies outside the 95% CI of
the measured step, "compatible" otherwise.

## Addendum A2, written after ChatGPT's review and BEFORE any follow-up (L = 1024) result was read

(Committed while the follow-up was running; its log and partial file had not been opened. Not preregistered.)

ChatGPT's review (P1-32-04, and stage 1 of its recommended next step) said that LOG and SATURATION are not the only
possibilities and that linearised kinetic theory already predicts a k^2 correction. `experiments/
fhp_boltzmann_dispersion.py` computes it exactly (no simulation): linearise the Boltzmann collision map of the
ledger's rule, multiply by streaming, take the shear eigenvalue.

- nu_B(k) = 0.665123 - 2.53 k^2 to leading order for the three wave directions used by every shear-wave run
  (erratum, found by a test an hour later: an earlier version of this line said "isotropic"; the k^2 term is
  strongly direction dependent, see `runs/2026-12-12_fhp_anisotropy.md`; the numbers here are unaffected): 0.65693 (k1), 0.66309 (k2), 0.66462 (k3),
  0.66500 (k4). The collision eigenvalues are 1, 1, 1, 0.78906 and 0.68359 twice; 0.68359 is the measured
  c(1)/c(0).
- So kinetic theory explains about half of each measured step (+0.0062 of +0.0112, +0.0015 of +0.0058), and about
  half of the k^2 coefficient fitted in A1 (2.5 of 4.7 to 4.8).
- What is left, nu(k) - nu_B(k), is beyond Boltzmann: 0.0320, 0.0370, 0.0413 (each ± 0.003) at k1, k2, k3. It rises
  by about the same amount per halving of k: slope against ln(1/k) b_res = 0.0067 ± 0.0037. That is what a
  logarithm does, and the value is close to the registered Green-Kubo 2A = 0.0072 ± 0.0025, a coincidence we do
  not lean on, since the registered window was shown above not to be a clean tail.

Third forecast for the follow-up, fixed here: **H-mix** (Boltzmann dispersion plus a logarithmic remainder with
b_res): nu(k4) - nu(k3) = 0.0004 + 0.0067 ln 2 = **+0.0050 ± 0.0026**, between LOG (+0.0085) and SATURATION
(+0.0007). The registered verdict rule is unchanged; H-mix is "compatible" if +0.0050 lies inside the measured
95% interval of the step. With the expected resolution of about ± 0.006 the follow-up may not separate H-mix
from either neighbour.
