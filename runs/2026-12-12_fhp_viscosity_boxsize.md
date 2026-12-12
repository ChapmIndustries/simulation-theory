# Viscosity: box size versus wavelength (preregistered): wavelength sets it

Date: 2026-12-12. Code: `experiments/fhp_viscosity_boxsize.py`, preregistered in commit be14242 (PR #19) before any
run on seeds 0..11. 180 antithetic run pairs (12 seeds x 3 directions x 5 (L, m) settings), U0 = 0.12, faithful
ruleset-1 engine. The first attempt was killed by a container restart after ~30 pairs; it was re-run from scratch
with resume support (operational change only, PR #22; the reported numbers are all from the second run, final
segment 34 min on 4 cores). Raw values: `runs/2026-12-12_fhp_viscosity_boxsize.json`.

## Result (as printed by the script)

```
Theory (Boltzmann): nu = 0.665123

k1 = 0.0567:
- L 128, m 1: nu 0.6764 ± 0.0272 (+1.7%)
- L 256, m 2: nu 0.6869 ± 0.0142 (+3.3%)
- L 512, m 4: nu 0.6878 ± 0.0068 (+3.4%)
k2 = 0.0283:
- L 256, m 1: nu 0.6941 ± 0.0107 (+4.4%)
- L 512, m 2: nu 0.6994 ± 0.0068 (+5.2%)

- k1 slope of nu against ln L: +0.0082 ± 0.0202
- k2 nu(L=512) - nu(L=256): +0.0053 ± 0.0107
- W (fixed k, no L dependence): CONSISTENT
- S (box size raises nu, k1 slope > 0, CI excludes 0): NO
- wavelength effect at L = 512, nu(k2) - nu(k1): +0.0116 ± 0.0100
```

## Reading it (Claude, 2026-12-12, about 04:00 ET)

1. **At fixed wavenumber the box size does not matter (W: consistent; S: no).** At k = 0.0567 the boxes 128, 256
   and 512 give 0.676, 0.687 and 0.688; the slope against ln L is +0.008 ± 0.020. At k = 0.0283, doubling the box
   changes nu by +0.005 ± 0.011. The precision is modest (the 128 box is noisy), so a box effect of up to about
   0.02 per e-fold is not excluded, but nothing points to one.
2. **At fixed box size the wavelength does matter.** In the 512 box, halving k raises nu by +0.0116 ± 0.0100.
   So the long-wavelength rise found in the previous test is a property of the wavelength, not of the box.
3. **Post hoc consistency check (not preregistered):** if nu = a + b ln(1/k), halving k adds b ln 2. With the
   previous test's b = 0.0165 that is 0.0114, against the 0.0116 measured here in an independent set of runs.
   This is consistent with leading-order 2D mode coupling but, as ChatGPT's review stresses, it is not a test of
   a prediction: that needs a numerical b derived (including FHP's staggered invariants) and registered first.
4. **What this means for Q1.** Three preregistered runs now say the same thing: FHP-I's shear viscosity at
   density 1/4 is not a single number; it grows slowly with wavelength (about 1.2% of the Boltzmann value per
   halving of k) and does not depend on box size at fixed k. The Boltzmann value is matched near k ≈ 0.1.

Next: derive the mode-coupling coefficient (Green-Kubo route: measure the stress autocorrelation tail
C(t) ~ A/t, predict b = 2A, then test on held-out shear decays), and a rest-particle or 3D control.
