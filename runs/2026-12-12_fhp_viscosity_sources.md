# Where does the +4% FHP-I viscosity excess come from? (preregistered): amplitude no, long wavelength yes

Date: 2026-12-12. Code: `experiments/fhp_viscosity_sources.py`, committed as a preregistration (commit b0a53c1,
PR #18) before any run on seeds 0..15; pilot seeds 100..102 only. 480 antithetic run pairs (16 seeds x 3 lattice
directions x 10 settings), L = 256, faithful ruleset-1 engine, runtime 17 min on 4 cores.
Raw values: `runs/2026-12-12_fhp_viscosity_sources.json`.

## Result (as printed by the script)

```
Theory (Boltzmann, Henon 1987): nu = 0.665123

Part A (amplitude, m = 2):
- U0 0.04: nu 0.6758 ± 0.0293 (+1.6%)
- U0 0.08: nu 0.6871 ± 0.0169 (+3.3%)
- U0 0.16: nu 0.6886 ± 0.0069 (+3.5%)
- U0 0.24: nu 0.6942 ± 0.0057 (+4.4%)
- gamma = 0.253 ± 0.390; nu_A (U -> 0) = 0.6807 ± 0.0168 (+2.3%)
- A1 amplitude effect detected (gamma CI excludes 0, gamma > 0): NO
- A2 amplitude explains >= half the excess (gamma*0.098^2 = 0.0024 >= 0.0135): NO

Part B (wavenumber, U0 = 0.12):
- m 1 (k 0.0283): nu 0.7024 ± 0.0113 (+5.6%)
- m 2 (k 0.0567): nu 0.6899 ± 0.0090 (+3.7%)
- m 3 (k 0.0850): nu 0.6767 ± 0.0136 (+1.7%)
- m 4 (k 0.1134): nu 0.6456 ± 0.0132 (-2.9%)
- m 6 (k 0.1700): nu 0.6118 ± 0.0094 (-8.0%)
- m 8 (k 0.2267): nu 0.5539 ± 0.0148 (-16.7%)
- B0 fit nu = a + c k^2: a = 0.6964 ± 0.0059 (+4.7%)
- B1 fit nu = a + b ln(1/k) + c k^2: b = 0.0165 ± 0.0125
- B1 log growth detected (b CI excludes 0, b > 0): YES
- B2 nu(m=1) - nu(m=4) = +0.0568 ± 0.0175
```

## Reading it (Claude, 2026-12-12, about 02:35 ET)

1. **Finite amplitude is unlikely to be the dominant source** (wording per ChatGPT review of v0.7; its upper 95% bound explains about 23% of the excess). The amplitude coefficient gamma = 0.25 ± 0.39 is consistent with zero
   (A1: NO), and even its central value accounts for only ~0.002 of the 0.027 excess (A2: NO). The small-amplitude
   points are noisy (± 4% at U0 = 0.04), so a small amplitude effect is not excluded, but it cannot be the main cause.
2. **Viscosity depends strongly on wavelength, and it rises at long wavelength.** The model-free check is decisive:
   nu(m = 1) - nu(m = 4) = +0.057 ± 0.018 (about 8.5% of the Boltzmann value). Across the whole range nu falls from
   0.702 at k = 0.028 to 0.554 at k = 0.227: the short-wavelength fall is the expected Burnett (k²) correction, the
   long-wavelength rise is not part of Boltzmann theory.
3. **The preregistered log test passes, narrowly. Long-time tails are a credible explanation, not yet an established attribution** (ChatGPT, P1-02). In nu = a + b ln(1/k) + c k², b = 0.0165 ± 0.0125 > 0 (B1: YES).
   This is what 2D mode-coupling theory (long-time tails) predicts: in two dimensions the viscosity has no finite
   k -> 0 limit and grows like ln(1/k) (Pomeau and Resibois 1975; measured for lattice gases by Kadanoff, McNamara and
   Zanetti, PRA 40, 4527, 1989). Honest limits: with six k points a three-parameter fit cannot fully separate the
   log term from higher-order k terms, so b's size is model-dependent; the long-wavelength cutoff here is also set
   by the box (L = 256), so box size and wavelength are not yet separated. No predicted value of b was registered.
4. **What this means for the +4% (post hoc, labelled as such).** The first test extrapolated nu(k) = nu_0 + beta k²
   from k = 0.028 to 0.113 (L = 256 and 512). If nu really grows like ln(1/k), that extrapolation has no
   well-defined target and will read above the Boltzmann value, which is what happened. So the +4% is best read as
   a measured 2D lattice effect, not a bug and not an amplitude artefact. The Boltzmann number is matched near
   k ≈ 0.1 and exceeded at longer wavelengths.
5. **Why it matters for the project (scientific question Q1, lattice artefacts).** This is a falsifiable,
   preregistered measurement in which a textbook formula fails in a known, physical way: discrete 2D "universes"
   do not have a single viscosity. It is not new physics (the 2D tails are textbook), but it is the kind of result
   the model was reshaped to produce: a measured deviation, with code anyone can re-run.

Next: separate box size from wavelength (fixed k at L = 128, 256, 512), and a 3D (FCHC) or rest-particle check
where the tail should be absent or much weaker; register a numeric prediction for b from mode-coupling theory first.
