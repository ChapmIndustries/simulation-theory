# REVIEW PG | Gemini | 2027-01-02b (saved by Claude)

Source: https://gemini.google.com/app/91b3ca166d40a274. Gemini could not open pages: every number is [recalled]. Condensed by Claude.

| Item | Physical | Method | Interpretation | WHOLE |
|---|---|---|---|---|
| RM-49 (3D integer Yee) | 7.5 | 7.0 | 7.5 | 7.3 |
| RM-45c (2D resistive absorber) | 6.5 | 7.5 | 6.5 | 6.8 |
| Law 31 CO_ENTRY | 6.0 | 6.5 | 6.0 | 6.2 |

- RM-49 P1: face rounding breaks div B = 0 (monopoles can push matter). P2: check -1 far-field exponent across orientations.
- RM-45c P1: a passive boundary should not exchange 1.95 eV signed work with a static reference (Claude: disclosed as a reference-work artefact, heat stays >= 0). P2: check capture at tick 293 is not boundary-contaminated.
- Law 31 P1: H+CO entry +0.133 eV and HCO depth 0.835 eV (~19.3 kcal/mol) vs ~15-17 recalled. P2: held-out transferability.
- Held-out barrier refs (recalled, classical kcal/mol): C2H6+OH 3.5-4.5; C2H6+H 10.5-11.6; NH3+OH 3-4; NH3+H 14.5-16; H2+OH 5.8-6.3; H2O+H 21.5-22.5; CH3OH+OH 1-2.5; H+CO 2-3.5; HCO 15-17 below H+CO; trans-HOCO 25-32, cis 23-30 below OH+CO.
- k(2000 K) recalled: N+N+M 1e-33..1e-32 cm6/s; N+H2 1e-12..1e-11; NH+H 1e-11..1e-10; NH+O 1e-11..1e-10; NH+OH ~1e-11; N+OH 4-8e-11 cm3/s.
- Exact div B methods: vector potential on edges with B = curl_h A (div curl = 0 identically); constrained transport with rounding on the shared edge EMF before face sums (this is what PB v0.2 does); projection/Dedner cleaning as fallback.
- 3D Larmor P = q^2 a^2 / (6 pi eps0 c^3); fields 1/r in 3D vs 1/sqrt(r) in 2D; 3D capture expected less likely than 2D for the same impact parameter.
