# UG | Gemini review of RM-5, RM-6, RM-4, XB-16

Saved by Claude from https://gemini.google.com/app/10b5cbf0cecd4d92 (condensed). Gemini said it verified the DOIs 10.1063/1.1924506, 10.1016/j.jqsrt.2010.02.009, 10.1021/jp013909s (not re-checked by Claude).

Scores: RM-5 6.5, RM-6 9.0, RM-4 8.5, XB-16 9.5, **WHOLE 8.2**.

1. RM-5 kinetics. At 0.277 g/cm^3 (~3,400 bar ideal-gas equivalent) H + O2 + M -> HO2 dominates branching; H capture into HO2 takes ~1–50 ps; a real box would reach water majority in roughly 10–100 ps at 1800 K (100 ps–1 ns near 1200 K). RM-5 ran only 1.3 ps (0.98 ps of bath). The shortfall is mainly too little time, plus model limits: the equilibrium target excludes HO2/H2O2, v0.2 lacks real radical barriers and falloff, and the bath refresh changes transport. HO2/H2O2 counts are plausible as a transient but quantitatively unphysical (no fitted HO2/H2O2 potential).
2. RM-6 water v0.5. Geometry 0.95785 Å / 104.5° vs Császár 2005 BO 0.95782 Å / 104.485°; modes within 0.031% of NIST CCCBDB; De 10.0872 eV consistent with JANAF D0 + CVRQD ZPE. Stretch-stretch coupling is physical (splitting 64 -> 111.3 cm^-1).
3. RM-4. Fixed 8-substep law sound for the fixtures; H0 used 84% of the shift allowance; audit every internal substep. An adaptive trigger must be time-symmetric, integer-only, local, record k in the receipt, and reject at k_max.
4. XB-16. Exact identity is right; the moving-third-stroke (inner slice, K J3 over R-2 steps) explanation of the group-2 miss is analytically confirmed.

P0: run bath 50–100x longer (50–100+ ps) with matched reactant-rich and product-rich starts; add HO2/H2O2 to the equilibrium basis. P1: test v0.5 water in a full reactive box; time-symmetric adaptive trigger. P2: registration templates include inner-slice K J3; pin DOIs, use unrounded reference modes.
