# REVIEW US | Gemini (Ultra) | RM-16, RM-17, RM-18, gauge-walk hw3 | 2026-12-30

Saved by Claude from https://gemini.google.com/app/41e3d9e966c944d9 (condensed). Input Doc INPUT_GeminiUS_2026-12-30.

| Target | Score |
|---|---|
| RM-16 | 8 |
| RM-17 | 7 |
| RM-18 | 8 |
| gauge-walk hw3 | 7 |
| WHOLE | 7.5 |

## Main points
1. RM-17 saddle placements: heights reproduce the classical barriers (H2+OH 0.2437 eV, O+H2 0.591 eV). The ~5x rate drop in channels 1-2 is an acceptance-volume collapse (largest reactive b 1.834 -> 1.232 A; inner approaches 116 -> 21), not barrier height; classical dynamics also lacks ZPE/tunnelling. Kraka/Gauss/Cremer JCP 99, 5306 (1993) and Zanchet et al. arXiv:1906.01497 cited; Gemini did not re-read table digits (unverified).
2. RM-16 + RM-18 HO2 persistence: mainly a thermostat artefact. Bulk T matched within 0.34%, but species temperatures diverge (H-O spread 41 K at P256, 612 K at P1024, 734 K at P4096). Buffered census cuts HO2 -> H+O2 splits 150 -> 9, so strict-graph counting is mostly vibrational chattering.
3. H + HO2 -> 2OH: the 4-site coupling is defensible in principle but blunt. The cleanest structural fix is spin-surface weighting: 1/4 singlet (barrierless into HOOH -> 2OH) and 3/4 triplet (abstraction -> H2 + O2). Cites Jasper et al. 2022 doi:10.3389/fphy.2022.1003010 (IVR factor 0.81 at 300 K -> 0.47 at 2500 K; not checked by Claude). Proposed fair test: 2x2 factorial (deadline 300 vs 1200/2000 fs) x (control / coupling / spin-weighted), all exit channels pre-registered.
4. hw3: good engineering smoke test but scientifically a single-qubit Ramsey interferometer (no position register, no two-qubit gates). Save the ~18.7 s QPU budget for a position-register multi-step walk with controlled shifts.

## Priorities
- P0 calibrate separate H and O kinetic temperatures (equivalence gate) and use a buffered/escape endpoint before citing HO2 persistence (RM-18 "Sensitivity and remaining confounding").
- P0 multi-deadline factorial for H + HO2 (RM-17 "Where events changed").
- P1 spin-surface weighting for H + HO2; near-collinear energy-stratified H2+OH test (RM-16 "One bottleneck and a test").
- P1 document the classical-only (no ZPE/tunnelling) gap explicitly.
- P2 hold hw3; spend QPU on a position-register walk instead.
