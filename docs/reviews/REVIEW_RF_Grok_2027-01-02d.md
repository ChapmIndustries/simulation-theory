# REVIEW RF | Grok | 2027-01-02d (saved by Claude, condensed)

Chat: https://grok.com/c/29db9478-99e7-4470-a535-7290b2306e9e (Grok "Auto", thought 15m).
Scope: 51818d7 vs a3f4828, plus QC patch on f887380 (PR 151). Python 3.11.2, NumPy 2.4.6, g++ 12.2, _rm36.so built.

| Component | Correctness | Tests | Docs-to-code | WHOLE |
|---|---:|---:|---:|---:|
| ChemistryEM3D v0.2 / RM-53 | 8.0 | 6.5 | 9.0 | 7.5 |
| Law 33 / RM-55 | 4.5 | 6.0 | 8.0 | 5.5 |
| QB tests | 9.0 | 8.5 | 9.5 | 9.0 |
| Law 32 / RM-54 | 6.5 | 8.5 | 9.0 | 7.5 |

Every replay it ran matched the recorded evidence (RM-53 forecast bb45d1c7, 4 lattice rows, summary ddf4c8bc; RM-55 survey tables; 3 RM-55 batch SHAs; QB traces 2b96d70b / a9e6adf0; rm54 restart table).

## Findings
P0
1. Law 33 binds NH to other H-bearing molecules by ~1.2 eV (nitrogen_recombination.py:180-197, mixed_box.cpp:363). C(s) reaches -1.65 eV at 1.31 A and applies to every N-H-H path even when the outer H is bonded. Relaxed N-H..H-X complexes 1.21 eV (H2, OH, H2O), 1.07 eV (NH) deep; real H2-NH ~0.014 eV. Paired ablation on 1,024 OH+NH addresses: N+H2O hits 127 -> 92 (ratio 2.92 -> 2.11, McNemar p 1.1e-5). Fix: scale C(s) by competing contacts on both H; NH+H2 / NH+OH spectator tests.

P1
2. Law 32 same defect at 0.71 eV (valence_screen.py:137-143): NH3/NH2/NH bind H2 or H2O via H..H ~1.34 A; real NH3-H2 ~0.03 eV. Fix: _bonded-style vacancy check on both H.
3. RM-53 window holds only for near head-on launches (max b = 1/32 A, 1.05 deg). At b = 1/16 A, 40 ueV, model and lattice both turn back before entry (class other). Reference energy to each heading's own entry threshold.
4. RM-53 factor-two gate accepts 3 of 6 monotone brackets per heading; gate on individual misses.
5. RM-53 model and gate untested: R2 (gate x20), R3 (GAMMA halved), R4 survive.
6. Self-force inherited unchanged in v0.2 (chemistry_em_3d.py:99): static attraction 0.071-0.567 eV/A by cell position; off-centre net force 0.22 eV/A. (RA's CIC v0.3 addresses this.)
7. Law 32 NH3+H saddle in wrong place (N-H 1.01, H-H 1.32 A, 4450i cm-1 vs ab initio 1.31/0.89 A, 1660i). Add geometry/frequency checks.
8. RM-55 angle scan understates bent barriers (2D minimax 43.5 at 120 deg vs scan 33.6; 56.8 at 90 vs 40.9).
9. Law 33 audit/wrapper tests miss faults: N4, N5, N6, N8, N10 survive.

P2
10. "Finite-time confinement" plainer than capture. 11. No pinned v0.2 root / predictor check (E3, E8 survive). 12. rm53 defaults reuse planar JSON; FAIL exits 0. 13. Collider streams swamped by guards (N+N+Ar 632 unresolved vs 5 hits). 14. H exchange through N cheap and angle-blind (5.2 kcal/mol vs ~22-23). 15. QB leaves normal-incidence gate open (B4 survives). 16. nitrogen_competition.py:347 unmasked marks (latent). 17. Law 32 drops ids unnoticed (Q7 survives).

Div B from zero-divergence initial data: none found (16k fuzz steps, max |divB| = 0).

## Mutants
26 run: 14 killed, 12 SURVIVOR, 0 UNRUN.
Killed: E1, E2, E5, R1, N1, N2, N3, N11, B1, B2, B3, B7, Q1, Q6.
SURVIVORS: E3 (v0.2 root person), E8 (predictor uses trial for EDGE_CURL), R2 (rm53.py:655 gate 20x), R3 (GAMMA 0.48), R4 (rm53.py:83 drop entry<outer[0]), N4 (nitrogen_recombination.py:247 drop temperature), N5 (:263 band x100), N6 (:263 drop genesis check), N8 (rm55_surface.py:41 fc>fd), N10 (rm52.py:269 impact no **0.2), B4 (rm39_capture.py:2141 5*peak), Q7 (valence_screen.py:154 drop ids).
Diffs and witnesses are in the chat.
