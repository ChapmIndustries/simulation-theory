# REVIEW RG | Gemini | 2027-01-02d (saved by Claude, condensed)

Chat: https://gemini.google.com/app/0b4fdf9c0e6d7625 . Gemini said it could not open pages (snippet-only search); no value is [verified].

| Item | Physical soundness | Method | Interpretation | WHOLE |
|---|---:|---:|---:|---:|
| RM-53 (3D capture window) | 4.0 | 6.5 | 4.5 | 4.5 |
| RM-54 (law 32) | 5.5 | 5.0 | 6.5 | 5.5 |
| RM-55 (law 33) | 3.5 | 4.5 | 7.0 | 4.5 |

RM-53: P0 home-cell-only gather gives a self-force (up to 3x the pair force at 2 cells), so the capture boundary may test a lattice artifact. P1 exact div B and small drift do not validate the force law when gather is not momentum-conserving. P2 2D-vs-3D contrast is a diagnostic only.
(Claude note: RM-53 kept the pair in the central cell, where Grok RF measured zero net self-force; RA's CIC v0.3 removes the static self-force by construction.)
RM-54: P0 3/8 barriers lack verified saddles. P1 H2..HOCO 0.45 eV spurious well. P2 single-barrier matches can hide compensating errors.
RM-55: P0 N+N+N 0.015x needs explicit three-body stabilization. P1 free-N depletion (144/176) biases NO counts. P2 flattened N-H-H barrier may overstate radical shuffling.

Reference values: none verified. [recalled] N+N+M termolecular ~1e-33 to 1e-32 cm6/molecule2/s with T^-n dependence; verify against NIST.
Momentum-conserving assignment: same shape function for deposit and gather makes the coupling matrix adjoint, enforces Newton's third law and removes net self-force from a symmetric self-field; on Yee meshes staggered E/B components still leave a residual self-force off-centre (WarpX docs, snippet only).
