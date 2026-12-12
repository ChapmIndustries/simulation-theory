# Preregistered FHP-I shear-viscosity test (CONTRACT_LatticeGas_v0.1 section 7): PASS

Date: 2026-12-12. Code: `experiments/fhp_viscosity_prereg.py`, committed as a preregistration (commit 696b3a8 in PR #15)
before any run on seeds 0..7; pilot seeds 100, 101 only. Raw per-seed, per-direction, per-(box, mode) values:
`runs/2026-12-12_fhp_viscosity_prereg.json`. Faithful ruleset-1 engine (lazy tie bits). Runtime 39 min.

Setup: density 1/4, boxes 256² and 512², directions q, r, q+r, 8 seeds, shear modes m = 2, 3, 4 superposed
(U₀ = 0.08 each), decay fitted per mode, ν(k) = ν₀ + βk² regressed over the six (box, m) points.
Prediction (Hénon 1987, Boltzmann level): ν = 1/(12 d (1-d)³) − 1/8 = 0.665123.

## Result

- Pooled nu_0 = 0.6918 ± 0.0114 (95%, t_7), theory 0.665123, deviation +4.00%
- By direction: q 0.6873, r 0.7010, q+r 0.6869; spread 2.12%
- pooled within 15%: PASS
- each direction within 20%: PASS
- direction spread <= 10%: PASS
- 95% half-width <= 10%: PASS
- every decay slope positive: PASS
- OVERALL: PASS

## Raw log

```
seed 0   q: nu0 0.7200 (beta -0.44), nu(k) 0.655 0.844 0.652 0.677 0.731 0.748   [96 s]
seed 0   r: nu0 0.6524 (beta +11.43), nu(k) 0.691 0.782 0.772 0.610 0.707 0.685   [188 s]
seed 0 q+r: nu0 0.6545 (beta +3.42), nu(k) 0.602 0.634 0.724 0.671 0.687 0.708   [286 s]
seed 1   q: nu0 0.6621 (beta +7.48), nu(k) 0.621 0.695 0.784 0.709 0.725 0.656   [382 s]
seed 1   r: nu0 0.6455 (beta +5.85), nu(k) 0.614 0.663 0.738 0.678 0.662 0.688   [478 s]
seed 1 q+r: nu0 0.7278 (beta -9.06), nu(k) 0.704 0.644 0.611 0.674 0.739 0.732   [577 s]
seed 2   q: nu0 0.6968 (beta -6.82), nu(k) 0.590 0.721 0.581 0.685 0.710 0.696   [675 s]
seed 2   r: nu0 0.7204 (beta -9.29), nu(k) 0.707 0.606 0.609 0.658 0.716 0.756   [778 s]
seed 2 q+r: nu0 0.6751 (beta -6.16), nu(k) 0.620 0.604 0.616 0.695 0.685 0.650   [877 s]
seed 3   q: nu0 0.6340 (beta +9.99), nu(k) 0.578 0.734 0.778 0.762 0.635 0.607   [981 s]
seed 3   r: nu0 0.6891 (beta -13.18), nu(k) 0.556 0.679 0.489 0.693 0.671 0.662   [1082 s]
seed 3 q+r: nu0 0.7012 (beta +5.50), nu(k) 0.729 0.830 0.719 0.657 0.685 0.747   [1175 s]
seed 4   q: nu0 0.6744 (beta -2.59), nu(k) 0.661 0.674 0.631 0.647 0.699 0.658   [1266 s]
seed 4   r: nu0 0.7187 (beta -0.17), nu(k) 0.719 0.706 0.723 0.713 0.740 0.705   [1361 s]
seed 4 q+r: nu0 0.6975 (beta -3.05), nu(k) 0.656 0.727 0.631 0.663 0.706 0.714   [1450 s]
seed 5   q: nu0 0.7316 (beta -10.96), nu(k) 0.680 0.736 0.539 0.648 0.728 0.739   [1547 s]
seed 5   r: nu0 0.7315 (beta -2.59), nu(k) 0.709 0.820 0.643 0.698 0.709 0.734   [1648 s]
seed 5 q+r: nu0 0.6558 (beta +7.88), nu(k) 0.577 0.779 0.736 0.681 0.683 0.709   [1750 s]
seed 6   q: nu0 0.6500 (beta +2.60), nu(k) 0.591 0.652 0.704 0.701 0.664 0.663   [1850 s]
seed 6   r: nu0 0.7311 (beta -13.34), nu(k) 0.658 0.597 0.570 0.706 0.698 0.769   [1946 s]
seed 6 q+r: nu0 0.7071 (beta +1.08), nu(k) 0.714 0.723 0.716 0.721 0.674 0.726   [2044 s]
seed 7   q: nu0 0.7297 (beta -18.61), nu(k) 0.555 0.516 0.536 0.713 0.783 0.734   [2138 s]
seed 7   r: nu0 0.7196 (beta +3.75), nu(k) 0.684 0.686 0.810 0.746 0.803 0.697   [2235 s]
seed 7 q+r: nu0 0.6762 (beta +8.31), nu(k) 0.640 0.671 0.828 0.720 0.751 0.690   [2332 s]
```

## Reading it (Claude)

- **All five preregistered criteria pass.** ν₀ = 0.692 ± 0.011 against 0.665, and the three lattice directions
  agree to 2.1%.
- **The 4.0% excess is real, not noise:** the 95% interval (0.680 to 0.703) excludes the prediction. The contract
  set a 15% tolerance precisely because Hénon's formula is a Boltzmann (no-correlation) result; correlated
  re-collisions ("ring" corrections) are known to shift lattice-gas transport coefficients by a few per cent.
  The finite amplitude (U₀ = 0.08) could also contribute. This is the kind of measured lattice-model deviation
  scientific question Q1 asks for; separating the two causes (an amplitude sweep at fixed k) is the next step.
- Per-mode estimates are noisy (single values 0.52 to 0.83), which is why the protocol pools six points per seed
  and direction and treats the seed as the unit of replication.
- Deviations from the contract text (U₀ = 0.08 instead of 0.02, signed-projection estimator, numpy-seeded
  initial occupations) were fixed before the run and are listed in the script docstring.
- With section 6 (sound) and section 7 (viscosity) both passing, and cross-machine replay roots agreeing in CI,
  the Phase 1 exit condition of CONTRACT_LatticeGas_v0.1 section 11 is met except for an outside re-run.
