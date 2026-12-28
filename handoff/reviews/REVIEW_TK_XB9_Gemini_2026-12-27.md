# REVIEW TK: XB-9 physics (Gemini), saved by Claude 2026-12-27

Chat: https://gemini.google.com/app/07e4f076ff7b9707 (input Doc INPUT_GeminiTK_XB9_2026-12-27). Condensed by Claude; numbers copied verbatim.

## 1. Is damping the right prediction? No.
An isolated classical charge in static B loses energy (Larmor; static B does no work), but XB-9 is not isolated: induced E, the pinned countercharge and the integer phase staircase all exchange energy with the walker. In the one-way control the support account already supplies +5.87468023 (q=16) and +4.55209325 (q=32) to the field while K stays fixed, so a 0.009-0.055 shift in K cannot be read as radiative damping. A semiclassical (mean-field) Yee field driven by the expectation current gives no spontaneous decay to a lower Landau level, and a Floquet walk has no ground state to relax to.

## 2. Why K rose
Primary: support pumping through discrete link-phase switches (first at tick 11 for q=16, 16 for q=32, before any wave can return); the nonnegative diagnostic 1 - Re<psi,U psi> also rose (+0.13504274, +0.02514082), i.e. heating/scattering. Contributing: K = -Im<psi,U psi> has no sign bug but is a non-monotone Floquet proxy, not mechanical energy (K first fell to -0.569087 at tick 31 then rose to -0.498645 at tick 124). Secondary, genuine: near-field/countercharge pull and staircase kicks slow the orbit (-27.72%, -13.96%).

## 3. Correct XB-9b
Smooth or convergence-tested coupling lambda; neutral mobile pair or Helmholtz split of E into longitudinal/transverse; closed-contour Poynting flux at two radii on a larger grid (L >= 192) with R-independent outward flux scaling as q^2 (or lambda^2); claim damping only in an energy-closed walker+field sector in the weak-coupling limit, with |dE_walker| ~ integral of flux after Schott subtraction.

## 4. Literature (Gemini's list; Claude checks)
- arXiv:1508.00038 Arnault & Debbasch, Quantum walks and discrete gauge theories (already checked and cited in WP).
- arXiv:2203.06346 (electric field of a quantum walk, 2022) - see Claude check below.
- arXiv:2509.19010 Olyaei, causal finite-tick radiation reaction (2025) - see Claude check below.
- arXiv:1409.1273, arXiv:1802.04173 background.

## 5. Scores
Physics correctness of registration 4, honesty of run note 10, value of the FAIL 9, WHOLE 7.
- P0 (registration "Energy test and prediction"): damping criterion ill-posed (non-monotone Floquet proxy in an open system).
- P1 phase staircase dead zone gives impulsive kicks dominating back-action.
- P1 short late window (2.4-3.6 cycles) and four point probes instead of a closed Poynting surface.
- P1 fixed arrival windows miss the extended q=32 packet (differential delay 16 ticks / 8 cells = 0.50 exact).
- P2 pinned countercharge mixes longitudinal field into the feedback.
Note: the P0 is against the registration's physics, not against the run or the code; the FAIL stands.

## Claude checks (2026-12-27 12 PM ET, arxiv.org abs pages)
- arXiv:2509.19010 exists: "Causal Finite-Tick Dynamics as a Resolution of the Classical Radiation Reaction Problem", Hadi Z. Olyaei, submitted 2025-09-23 (v2 2025-10-07). Gemini's title wording slightly off.
- arXiv:2203.06346 exists: "Spatial distribution of electric field of equal probability quantum walks based on three-level quantum system", Xiaoguang Chen, 2022-03-12. Only loosely related (one-way field from a walk).
