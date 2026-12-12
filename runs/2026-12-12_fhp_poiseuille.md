# Viscosity by a second method: forced Poiseuille channel (preregistered)

Date: 2026-12-12, about 07:08 to 07:21 ET. Code: `experiments/fhp_poiseuille.py`, preregistered in commit d38ebac before any
run on seeds 100..107 and 200..203 (pilots used generator seeds 1..4 only, for timing and the fit). 44 runs,
46 billion cell-ticks, 13 min on 4 cores. Raw values: `runs/2026-12-12_fhp_poiseuille.json`.

## Why this test

Every earlier viscosity number came from one method, a decaying shear wave in a periodic box. This test measures the
same quantity a completely different way: FHP-I gas in a channel between two walls of obstacle cells (bounce-back),
driven by a steady body force, measured in its steady state from the curvature of the velocity profile. Walls, forcing
and steady state are all absent from the shear-wave method. The widths H = 64 and H = 128 rows give exactly the
shear-wave wavenumbers k1 = 0.0567 and k2 = 0.0283 (lowest channel mode k = pi / H_y), so the two methods can be
compared head to head.

The body force is a new local rule (an experiment-harness operation for now, drawn from a seeded NumPy generator; not yet
a versioned ledger contract with its own PRF): a fluid cell with a particle moving -x and none moving +x flips it (3 -> 0)
with a small probability, adding exactly 2 units of x-momentum. **Momentum is no longer conserved by design, and the
books still balance exactly**: at every check (every 500 ticks and at the end of all 44 runs), particle count is
unchanged and total lattice-particle momentum (including particles momentarily inside wall cells) = initial momentum
+ 2 x (forcing flips) - (impulse given to the walls), in integers. The walls reflect particles and exchange momentum;
they never absorb particles.
5,167,020 forcing flips were accounted for to the last unit.

## Result (as printed by the script)

```
Boltzmann nu0 = 0.665123

H  16 (k = 0.2267): nu 0.6918 ± 0.0161 (+4.0%), u_centre 0.0576, forcing CV 0.034, no-slip plane beyond wall rows 1.03 / 1.02
H  32 (k = 0.1134): nu 0.6801 ± 0.0048 (+2.3%), u_centre 0.0485, forcing CV 0.039, no-slip plane beyond wall rows 0.41 / 0.45
H  64 (k = 0.0567): nu 0.6960 ± 0.0117 (+4.6%), u_centre 0.0453, forcing CV 0.047, no-slip plane beyond wall rows 0.18 / 0.24
H 128 (k = 0.0283): nu 0.7162 ± 0.0139 (+7.7%), u_centre 0.0435, forcing CV 0.076, no-slip plane beyond wall rows 0.17 / 0.37

A (every width within 10% of nu0): PASS
- Poiseuille H 64 - shear wave same k: +0.0082 ± 0.0135 -> ok
- Poiseuille H 128 - shear wave same k: +0.0168 ± 0.0154 -> disagree
C (cross-method agreement): FAIL
R: nu(128) - nu(32) = +0.0354 ± 0.0175 (b ln 4 = +0.023 for reference) -> PASS (rise)
- H 32, u_max 0.025: nu 0.6804 (n = 4)
- H 32, u_max 0.05: nu 0.6789 (n = 4)
- H 32, u_max 0.1: nu 0.6954 (n = 4)
M: slope of nu vs u_max^2 = +1.765 ± 3.132 -> PASS (linear response)
```

All intervals are 95% (Student t over seeds; shear-wave half-widths combined in quadrature).

**Correction found by the tcrit fix (review P2-05):** the H = 32, u_max = 0.05 cell pools 12 runs (seeds 100..107
plus the M seeds 200..203, as the registered analysis code does), and the old t lookup fell back to 2.0 for 11 dof.
With the correct 2.201 its half-width is ± 0.0053, not ± 0.0048. No verdict changes (R uses only the paired seeds
100..107 and 7 dof). Re-running `analyse()` on the committed JSON prints the corrected line.

## Reading it (Claude, 2026-12-12, about 07:25 ET; wording tightened after ChatGPT's review, see below)

1. **A passes: a second method gives the same viscosity to within a few percent.** At every width the channel
   viscosity is 2 to 8% above the Boltzmann value 0.665, the same size and sign of excess the shear wave found.
2. **R passes: the long-wavelength rise is real, seen by a method with walls and forcing.** Going from H = 32 to
   H = 128 raises nu by +0.035 ± 0.018, i.e. +0.026 ± 0.013 per e-fold of wavelength if the rise is logarithmic,
   against b = 0.0165 ± 0.0125 from the shear waves (difference 0.009 ± 0.018, compatible). Two distinct protocols
   now show that FHP-I's effective viscosity at d = 1/4 increases with spatial scale, compatible with leading-order
   2D long-time-tail predictions. A two-width contrast cannot by itself show the functional form is logarithmic.
3. **C fails, narrowly, and that is reported as a failure.** At k1 the two methods agree (+0.008 ± 0.014). At k2 the
   channel value is 0.016 to 0.017 higher (+2.4%), and the 95% interval (± 0.015) just misses 0 and does not fit
   inside the preregistered ± 3% band (a Welch-Satterthwaite sensitivity analysis gives ± 0.0148, same verdict).
   Note that "same k" means the same nominal fundamental mode: the channel fit is an effective coefficient weighted
   over modes, at zero frequency, while the shear wave is a single decaying mode. Possible causes, none tested yet (post hoc, speculation): (a) chance (one of
   two comparisons at about 2.1 sigma); (b) a confined channel and a periodic box are different geometries, and
   the mode-coupling tail that makes viscosity scale-dependent is cut off differently by walls than by
   periodicity, so "same k" is only an approximate match; (c) the channel profile is a parabola, not a single
   sine mode (odd modes with weights 1/n^3), and the effective width includes the slip layer (a 1 to 2 cell width
   change moves k by only 1 to 2%, too little alone); (d) a finite-drive bias at H = 128, which M (tested only at
   H = 32, upper bound about 1.8% at u = 0.05) does not exclude. More seeds narrow (a) but cannot by themselves
   separate (b) to (d): that needs controls (sine-mode forcing, lower drive at H = 128).
4. **H = 16 is not on the trend** (0.692, above H = 32): at 16 rows the kinetic wall layer (the no-slip plane sits
   about one row beyond the wall cells) is a sizeable fraction of the channel. Not part of any hypothesis.
5. **M passes, narrowly read:** no drive dependence was detected at H = 32 between centre speeds 0.025 and 0.1, but
   the precision (slope +1.8 ± 3.1) does not exclude a bias of up to about 0.012 (1.8%) at u = 0.05, comparable to
   the C discrepancy. M does not establish linear response at H = 128.

## What it shows for the project

- The engine can carry a system **open to momentum** (external forcing, momentum-exchanging walls) without losing exactness: every unit
  of momentum entering through the forcing contract and leaving through the walls is accounted for in integers.
  This is the template for inflow/outflow contracts.
- The scientific claim "the lattice gas's viscosity is scale dependent" no longer rests on one method.
- Next: H = 128 and 256 with 16 seeds (decides C's chance reading; ~1 h on 4 cores, or minutes on Chris's GPU),
  and the Green-Kubo prediction of b registered before that run.

## Follow-up (preregistered in 4d9ca36 before any run): the C failure did not replicate

`experiments/fhp_poiseuille_followup.py` re-ran H = 128 with 16 fresh seeds (300..315), identical method. Raw values and
saved profiles: `runs/2026-12-12_fhp_poiseuille_followup.json`. 13 min on 4 cores, about 07:21 to 07:34 ET.

```
H 128, 16 fresh seeds: nu 0.6982 ± 0.0079
C2: minus shear k2 = -0.0012 ± 0.0104 -> PASS (consistent with chance)
pooled 24 seeds (not tested): 0.7042 ± 0.0073
skip 0: nu 0.6965 ± 0.0074
skip 1: nu 0.6973 ± 0.0076
skip 2: nu 0.6982 ± 0.0079
skip 3: nu 0.6990 ± 0.0081
skip 4: nu 0.6997 ± 0.0083
skip 5: nu 0.7004 ± 0.0087
```

Reading (heading and this paragraph tightened after ChatGPT's second review): the original C failure did not
replicate, and the fresh result supports cross-method agreement. With twice the seeds, the channel and the shear wave agree at k2 to 0.2% (0.6982 vs 0.6994). The first
batch's 0.716 was a high draw (its 8 values, 0.685 to 0.731, overlap the fresh ones, 0.668 to 0.721). The original C
result stays FAIL as registered; C2, registered before the new data, passes, and its interval [-0.012, +0.009]
lies wholly inside the ±3% band. Caveat (exploratory): the two batches differ by 0.018 ± 0.007 (Welch t 2.6,
p about 0.02), so chance is supported, not proven. The follow-up's preregistration says a second failure would
have shown geometry dependence; strictly it would have shown a reproducible discrepancy, whose cause would still
need controlled experiments. The wall-skip rule moves nu by under
0.001 per row (P2-01 answered). Not registered, for orientation only: with the fresh value, nu(128) - nu(32) =
+0.018 ± 0.010, still a rise, now closer to the shear-wave b ln 4 = +0.023. As the review notes, chance agreement
does not rule out small systematic effects (sine-mode forcing and a lower drive at H = 128 remain the controls).

## Forcing as a ledger contract (review P1-07)

`src/simtheory/contracts/forcing.py` (draft FORCING v0.1) replaces the harness draw for future runs: eligibility as
above, a counter-based PRF of (key from seed, tick, q, r) with an integer 32-bit threshold, exact books
(momentum += 2 x fired x OFFSETS[k]), a pure-Python reference and a NumPy engine that agree bit for bit
(`tests/test_forcing.py`, including pinned golden draws and a walled channel whose books balance every tick). The
results above used the harness draw, as preregistered.
