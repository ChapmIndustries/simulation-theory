# Viscosity by a second method: forced Poiseuille channel (preregistered)

Date: 2026-12-12, 07:15 to 07:30 ET. Code: `experiments/fhp_poiseuille.py`, preregistered in commit d38ebac before any
run on seeds 100..107 and 200..203 (pilots used generator seeds 1..4 only, for timing and the fit). 44 runs,
46 billion cell-ticks, 13 min on 4 cores. Raw values: `runs/2026-12-12_fhp_poiseuille.json`.

## Why this test

Every earlier viscosity number came from one method, a decaying shear wave in a periodic box. This test measures the
same quantity a completely different way: FHP-I gas in a channel between two walls of obstacle cells (bounce-back),
driven by a steady body force, measured in its steady state from the curvature of the velocity profile. Walls, forcing
and steady state are all absent from the shear-wave method. The widths H = 64 and H = 128 rows give exactly the
shear-wave wavenumbers k1 = 0.0567 and k2 = 0.0283 (lowest channel mode k = pi / H_y), so the two methods can be
compared head to head.

The body force is a new local contract: a fluid cell with a particle moving -x and none moving +x flips it (3 -> 0)
with a small probability, adding exactly 2 units of x-momentum. **Momentum is no longer conserved by design, and the
ledger still balances exactly**: at every check (every 500 ticks and at the end of all 44 runs), particle count is
unchanged and fluid momentum = initial momentum + 2 x (forcing flips) - (impulse given to the walls), in integers.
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

All intervals are 95% (Student t over seeds, 7 dof; shear-wave half-widths combined in quadrature).

## Reading it (Claude, 2026-12-12, about 07:35 ET)

1. **A passes: a second method gives the same viscosity to within a few percent.** At every width the channel
   viscosity is 2 to 8% above the Boltzmann value 0.665, the same size and sign of excess the shear wave found.
2. **R passes: the long-wavelength rise is real, seen by a method with walls and forcing.** Going from H = 32 to
   H = 128 raises nu by +0.035 ± 0.018, i.e. +0.026 ± 0.013 per e-fold of wavelength, against b = 0.0165 ± 0.0125
   from the shear waves (consistent; both are 2D long-time-tail territory). This is now three preregistered tests
   and two independent methods agreeing that FHP-I's viscosity at d = 1/4 grows logarithmically with scale.
3. **C fails, narrowly, and that is reported as a failure.** At k1 the two methods agree (+0.008 ± 0.014). At k2 the
   channel value is 0.016 to 0.017 higher (+2.4%), and the 95% interval (± 0.015) just misses 0 and does not fit
   inside the preregistered ± 3% band. Possible causes, none tested yet (post hoc, speculation): (a) chance (one of
   two comparisons at about 2.1 sigma); (b) a confined channel and a periodic box are different geometries, and
   the mode-coupling tail that makes viscosity scale-dependent is cut off differently by walls than by
   periodicity, so "same k" is only an approximate match; (c) the channel profile is a parabola, not a single
   sine mode, and the effective width includes the slip layer. A larger-seed rerun of H = 128 and H = 256 would
   decide (a); a Green-Kubo calculation with walls would address (b).
4. **H = 16 is not on the trend** (0.692, above H = 32): at 16 rows the kinetic wall layer (the no-slip plane sits
   about one row beyond the wall cells) is a sizeable fraction of the channel. Not part of any hypothesis.
5. **M passes:** the result does not depend on the drive strength between centre speeds 0.025 and 0.1 within the
   (wide) precision, so the main runs at 0.05 are in linear response.

## What it shows for the project

- The ledger can carry an **open system** (external forcing, absorbing walls) without losing exactness: every unit
  of momentum entering through the forcing contract and leaving through the walls is accounted for in integers.
  This is the template for inflow/outflow contracts.
- The scientific claim "the lattice gas's viscosity is scale dependent" no longer rests on one method.
- Next: H = 128 and 256 with 16 seeds (decides C's chance reading; ~1 h on 4 cores, or minutes on Chris's GPU),
  and the Green-Kubo prediction of b registered before that run.
