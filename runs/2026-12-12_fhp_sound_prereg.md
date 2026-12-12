# Preregistered FHP-I sound-speed test (CONTRACT_LatticeGas_v0.1 section 6): PASS

Date: 2026-12-12. Code: `experiments/fhp_sound_prereg.py`, committed as a preregistration (commit 436bedd, "PREREGISTRATION: ...")
before any run on the reported seeds 0..7. Windows and estimators were chosen on pilot seeds 100..103 only.
Raw per-seed, per-direction estimates and every dispersion point: `runs/2026-12-12_fhp_sound_prereg.json`.
Engine: faithful ruleset 1 (NumPy, lazy tie bits, bit-exact with the reference ledger). Runtime 7.8 min.

Setup: density 1/4, boxes 256² and 512², directions q, r, q+r, 8 seeds; dispersion from travelling waves m = 2..5
(fit ω = c₀k + αk³), peak from a split Gaussian pulse (w = 16).

## Result

- Pooled dispersion estimate c_s = 0.7078 ± 0.0013 (95%, t_7), theory 0.7071, deviation +0.10%
- Pooled peak estimate c_s = 0.7194 (deviation +1.74%)
- By direction (dispersion): q 0.7071, r 0.7074, q+r 0.7089; spread 0.25%
- Peak vs dispersion: 1.65%
- pooled within 5%: PASS
- each direction within 5%: PASS
- direction spread <= 3%: PASS
- peak vs dispersion within 3%: PASS
- 95% half-width <= 2.5%: PASS
- OVERALL: PASS

## Raw log

```
seed 0   q: c_disp 0.7078 (alpha +0.468), c_peak 0.7434 / 0.7047   [21 s]
seed 0   r: c_disp 0.7076 (alpha +0.800), c_peak 0.6728 / 0.7244   [42 s]
seed 0 q+r: c_disp 0.7020 (alpha +1.463), c_peak 0.5552 / 0.7081   [63 s]
seed 1   q: c_disp 0.7112 (alpha +0.372), c_peak 0.7038 / 0.7207   [81 s]
seed 1   r: c_disp 0.7054 (alpha +1.173), c_peak 0.7554 / 0.7090   [100 s]
seed 1 q+r: c_disp 0.7084 (alpha +0.954), c_peak 0.7899 / 0.7233   [121 s]
seed 2   q: c_disp 0.7014 (alpha +1.072), c_peak 0.7239 / 0.7114   [139 s]
seed 2   r: c_disp 0.7081 (alpha +0.800), c_peak 0.6021 / 0.7147   [158 s]
seed 2 q+r: c_disp 0.7127 (alpha +0.179), c_peak 0.7043 / 0.7249   [178 s]
seed 3   q: c_disp 0.7124 (alpha +0.471), c_peak 0.7462 / 0.6955   [198 s]
seed 3   r: c_disp 0.7056 (alpha +0.504), c_peak 0.8556 / 0.7082   [217 s]
seed 3 q+r: c_disp 0.7118 (alpha +0.121), c_peak 0.7383 / 0.7086   [236 s]
seed 4   q: c_disp 0.7076 (alpha +0.429), c_peak 0.7089 / 0.7042   [256 s]
seed 4   r: c_disp 0.7101 (alpha +0.185), c_peak 0.6809 / 0.7105   [276 s]
seed 4 q+r: c_disp 0.7124 (alpha +0.128), c_peak 0.6034 / 0.7120   [295 s]
seed 5   q: c_disp 0.7077 (alpha +0.920), c_peak 0.7327 / 0.7109   [313 s]
seed 5   r: c_disp 0.7071 (alpha +0.717), c_peak 0.6625 / 0.7185   [330 s]
seed 5 q+r: c_disp 0.7070 (alpha +0.840), c_peak 0.8686 / 0.7099   [350 s]
seed 6   q: c_disp 0.7048 (alpha +1.285), c_peak 0.7879 / 0.7257   [368 s]
seed 6   r: c_disp 0.7064 (alpha +0.807), c_peak 0.6690 / 0.7146   [388 s]
seed 6 q+r: c_disp 0.7089 (alpha +0.028), c_peak 0.7976 / 0.7076   [408 s]
seed 7   q: c_disp 0.7039 (alpha +0.707), c_peak 0.7426 / 0.7169   [428 s]
seed 7   r: c_disp 0.7089 (alpha +0.098), c_peak 0.7616 / 0.7183   [446 s]
seed 7 q+r: c_disp 0.7077 (alpha +0.899), c_peak 0.7956 / 0.7284   [467 s]
```

## Reading it (Claude)

- **Kind (d) fidelity, first preregistered pass.** The dispersion estimate is 0.7078 ± 0.0013 against the
  predicted 1/√2 = 0.7071 (+0.10%), and the three lattice directions agree to 0.25%: at long wavelength the
  hexagonal lattice is isotropic for sound, as theory says. This answers scientific question Q1 for sound at
  one density; viscosity (section 7) is next.
- **The cubic term is positive** (α ≈ +0.1 to +1.5 per seed and direction): shorter waves run slightly faster.
  That is a lattice artifact we can now measure, not a failure.
- **The peak estimator is noisy and biased high** (+1.7% pooled; single 256² runs range 0.555 to 0.869). It
  passes the 3% agreement rule, but a pulse centroid moves at a group velocity that the positive cubic term
  pushes above c₀, and 256² boxes leave few clean ticks. Treat the dispersion number as the measurement.
- Deviations from the contract text (numpy-seeded initial occupations, pulse amplitude 1/8, a different peak
  estimator) were fixed before the run and are listed in the script docstring.
- Outside review still needed for a 9: ChatGPT wrote this protocol; a reviewer should re-run the script.
