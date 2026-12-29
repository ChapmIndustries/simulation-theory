# RM-4 | Accepted ReactiveMD blocks | QA | 2026-12-29

Freeze SHA-256 of this LF-terminated file before any v0.4 run, parity
comparison or behavioural test. Base 5c8f0ea85220430b4f74cada02fbdcf71232685d.
The published RM-3 n=8 H traces inform the forecasts. Those three are
deterministic replays in a new admission domain. Water at n=8 extends
the reported water ladder. No independent population inference.

## Fixed experiment

Use chem_resolution.genesis(case, 8) from the base. H0 is RM-2 hot()
(seed 581, 16 H). H5 and H11 are the RM-3 left rotations by 5 and 11
of the synchronized vectors 2P+J before setting R=8v-J. Water has O at
(8Q,8Q,8Q) in the 16Q box and H offsets (2549675538,±3292951572,0),
positive y first. Add (nearest_even(Q/250),nearest_even(Q/500),0)
to the first H only, with zero original half-step momenta.

One run per case, 65536 successive accepted blocks at 8 synchronized
substeps per block (524288 substeps each). Use ruleset 0x434D0004,
unchanged v0.2 potential and discrete edge kicks, unchanged RM-3 drift,
and no adaptation. Fast evaluator for the long runs. Pin genesis cross
energy as reference throughout each chain. Bind the inclusive absolute
band to 1/10 eV for H or 1/100000 eV for water. Check the start and
all endpoints including time 524288 for admission. Record actual roots
at genesis and end in the new domain and projection into RM-3. Require
exact species, box and total R preservation, correct clock, the adjacent
cross-energy identity and RM-3 integer bound on every transition.
Undo the first 256 substeps and the first 256 blocks separately with
the reference inverse, comparing to the starting subcycle exactly.
Require matching synchronized starts across H arrangements.

Use E=(F + sum Rminus dot Rplus/(16 n² M))/U, no synchronized-energy
substitution. Test both schedules, with unchanged inclusive RM-2 G3 cuts.

* Original tick starts t=8j, 0<=j<65536, first and last 8192 samples.
* Every substep start 0<=t<524288, first and last 65536 samples.

On each grid measure max minus min and last mean minus first mean.
H must have span <=0.10 eV and absolute shift <=0.010 eV. Water must
have span <=0.000010 eV and absolute shift <=0.000001 eV. Use integer
cross multiplication. No thinning within either schedule or discarded
burn-in. The final endpoint contributes to admission and roots only.

## Predictions

Predict PASS on both schedules for all four cases and all exact checks.
Expected full substep (span, signed shift) in eV, with tick-start spans
no larger and similar shifts, are H0 (0.05601, -0.00840), H5 (0.02663,
-0.00371), H11 (0.07746, +0.00487), water (1.2e-8, +2e-9). Water
shift sign is uncertain because drift rounding competes with smooth
integration error. These point forecasts are descriptive. Only the
published cuts, admission, identities, reversals and parity decide.

## Implementation control and decision

Compare fast and reference runs from the same inputs on all four
prefixes for 32 blocks each and 32 additional distinct deterministic
mixed H/O starts for 8 blocks each, including large periodic boxes,
seams and active switches. For these synthetic cases also use a 1/10 eV
band. Compare initial evaluations, accepted states, audit traces and
v0.4 roots at every block. Record the counts and a digest of roots.
Measure CPU for both paths as a diagnostic, without a timing threshold.

RM-4 passes iff every required case completes and every gate above holds.
No replacement, trimming, parameter tuning, conditional extension or
selection of successful runs. Report any rejection, missing result or
disagreement as failure. Disclose software repairs and keep all logs.
Synthetic unit tests and mutation trials are separate QA controls.
RM-1 and RM-2 remain failed regardless of outcome.
