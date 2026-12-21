# CC-v1 excess viscosity: registered result | 2026-12-21

**Verdict: CONFIRM.** The degree-two (pair-correlation) closure of the FHP-I collision vertex
predicts both the 16-tick and the 64-tick excess of equilibrium shear memory over the
Boltzmann curve within the registered margins. No parameter was fitted to the target data.

Registration: [runs/2026-12-20_excess_viscosity_REGISTRATION.md](2026-12-20_excess_viscosity_REGISTRATION.md),
frozen and pushed at 3445dbe before the run. Code and tests: experiments/fhp_excess_viscosity.py,
tests/test_fhp_excess_viscosity.py, tests/test_fhp_excess_viscosity_grok.py (10 pass).
Output: [runs/2026-12-21_excess_viscosity_registered.json](2026-12-21_excess_viscosity_registered.json)
(stdout of the single registered run, all 512 per-seed records).

## Execution

Run once, 2026-12-21 about 2:06 to 2:25 AM ET, at source revision
3445dbe1679af80586122239cdc6ffc236222f19, Linux container, 4 cores, the registered command
(`OPENBLAS_NUM_THREADS=1 ... timeout -k 10s 6400s python experiments/fhp_excess_viscosity.py --registered`).
Exit status 0. Wall 19 min 3 s; user 75 min 8 s, sys 1 s (bash `time`), 4,509 CPU s, well
under the 25,640 CPU s cap. Smoke (seeds 9000, 9001) was run before. No other registered
attempt was made. All 512 runs conserved mass and both momentum components exactly.

## Result

| Checkpoint | Pair prediction E_K | Measured E_K | Mean error m | Half-width h (joint 95%) | Margin | |m| + h |
|---:|---:|---:|---:|---:|---:|---:|
| K = 16 | +0.020102 | +0.020512 | +0.000409 | 0.000233 | 0.002 | 0.000642 |
| K = 64 | +0.032738 | +0.033809 | +0.001071 | 0.000516 | 0.003 | 0.001587 |

Lag gate (t = 0, 1, 2 within 0.001 of Boltzmann, each stress): PASS, largest deviation
2.3e-5 (xy) and 5.1e-5 (normal difference).

Running viscosity through 64 ticks: measured 0.698851, pair 0.697861, Boltzmann 0.665123.
Through 16 ticks: measured 0.684325, pair 0.683997, Boltzmann 0.663895.

## Reading (within the registered rule, then beyond it)

- Registered: CONFIRM. The closure recovers both cumulative effects at this resolution.
  Other mechanisms may agree; the registration made no claim about uniqueness.
- Not part of the decision, reported for honesty: both mean errors are positive and resolved
  from zero (about 4.0 and 4.7 standard errors). The closure accounts for about 98% of the
  measured 16-tick excess and about 97% of the 64-tick excess in this ensemble; a small,
  real shortfall of about 0.001 at 64 ticks remains. Ticks 3 to 5 sit slightly below the pair
  curve (about -2e-5 each) and later ticks above it.
- This ensemble starts in the stationary product measure with random mass, momentum and
  staggered sectors, unlike the older zero-momentum runs (0.6995 at 64 ticks). The two
  numbers are not the same measurement and should not be compared to the fourth digit.
- Not tested: the long-wave value near 0.704, late tails past 64 ticks, box scaling. The
  next step (brief DB) extends the closure to long lags and drafts a test that could refute it.
