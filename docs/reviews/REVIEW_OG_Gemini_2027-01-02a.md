# REVIEW OG | Gemini | 2027-01-02a (saved by Claude)

Chat: https://gemini.google.com/app/6e64dee79328c02c (material pasted).
Gemini states it could not open pages; only search-snippet figures are
marked verified. Treat all reference numbers as recalled unless checked.

| item | physical | method | interpretation | WHOLE |
|---|---|---|---|---|
| Law-28 HOCO defect | 2.0 | 3.5 | 3.0 | 2.8 |
| RM-47 (law 28 -> law 29) | 4.5 | 3.0 | 3.5 | 3.7 |
| RM-36g (law 30, 2000 K box) | 5.0 | 5.5 | 4.5 | 5.0 |
| RM-45b (2D integer EM) | 6.5 | 7.0 | 6.0 | 6.5 |

Findings
- HOCO P0: stale -2.9 eV correction on a 5 eV deeper kernel (over-binding);
  P1 spurious CO entry barriers. (Addressed by OB law 31 CO_ENTRY.)
- RM-47 P0: law 29 fits three barriers to 0.006 kcal/mol = tuned, not a
  prediction; P1 needs held-out transition states (other abstractions).
- RM-36g P0: isolated N+OH rate does not prove box NO production; P1
  nitrogen network calibration, not a single-reaction fix.
- RM-45b P1: 6.13% pulse reflection is a real boundary defect (OE's
  RM-45c resistive option now 0.17% normal, 2.02% at 45 deg); P2 integer
  rounding may alias oblique/evanescent modes.

References (Gemini's labels)
- trans/cis-HOCO 298 K heats -46.5 / -41.4 kcal/mol [verified snippet];
  wells ~25-31 kcal/mol below OH+CO [recalled].
- TS barriers 3.4 / 11.8 kcal/mol in a JPCA hydration paper
  (pubs.acs.org/jpcafh/article/120/33/6596) [verified snippet, not the
  bare OH+CO values].
- H+CO barrier ~0.08-0.12 eV, HCO D0 ~0.6-0.7 eV [recalled]. (OB's law 31
  gives HCO depth 0.835 eV; H entry 0.133 eV high.)
- N+OH, N+NO k(2000 K): not found.
- Graded PML 16-32 cells: 1e-4..1e-6 in floating point [recalled];
  Berenger PML > 40 dB better than Mur [verified snippet]; integer
  quantization sets a floor.
- 3D Yee dispersion: standard sin^2 relation [recalled]; dipole far field
  1/r in 3D, 1/sqrt(r) in 2D [recalled]. Claude: OC's RM-49 measured
  exponents -0.998/-1.003 (3D) and -0.4999/-0.5026 (2D), consistent.
