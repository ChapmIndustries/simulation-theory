# REVIEW UA: ReactiveMD v0.1 + XB-13 physics (Gemini, saved by Claude, condensed)

Chat: https://gemini.google.com/app/a82c4c96142e8bda. Input Doc INPUT_GeminiUA_2026-12-28.

## Scores
A ReactiveMD v0.1 7.5 · B XB-13 8.5 · WHOLE 8.0

## Constants
- OH De 4.621 eV checked against NIST WebBook. H2, O2 De/re/omega_e and the 0.416 eV / 0.930 A collinear H3 saddle: consistent with Huber & Herzberg and BKMP2-type surfaces but marked UNVERIFIED (not retrieved this turn).
- Masses 1.00794 / 15.9994 (conventional atomic weights, ~0.01-0.03% shift in mu vs single-isotope spectroscopy). dt = 0.0795352 fs checked.

## Mass-action deficit (RM-1, -12%)
Most likely: census/reference mismatch plus free-pair attraction in the 1.10-1.70 A Morse switch shell (non-ideal second virial). Decisive test: recompute the prediction with the census cutoff and the truncated-Morse B2(T) over 1.10-1.70 A, then a dilute 70-80 A box with dev vs density extrapolated to zero. (Agrees with OA's independent RM-2 diagnostic: removing only the direct 1.10-1.70 A shell energy recovers 95.5% of the dense dimer deficit.)

## Water
Minimal fix: oxygen-centred angle term k_theta W_ij W_jk (cos theta - cos 104.5)^2 fitted to nu2 = 1595 cm^-1; nu1/nu3 (3657/3756) splitting needs stretch-stretch coupling or H-H intramolecular repulsion. Refs (DOIs checked by Gemini): Stillinger & Weber 1985 10.1103/physrevb.31.5262; Brenner et al. 2002 10.1088/0953-8984/14/4/312; van Duin et al. 2001 10.1021/jp004368u.

## XB-13
Escape from the XB-12 obstruction is real within scope: the register is an independent degree of freedom that pays W = J(E+E')/2 and feeds back into the hop angle. As a model of a real massive charge: toy only (constitutive register, immobile mount absorbs impulse at zero work, integer-bin freezing).

## Priorities
- P0 RM-1 run note: census-matched prediction + 1.10-1.70 A B2 correction, then dilute box. P0 contract G5: distinguish transient saddle complexes by lifetime.
- P1 contract: impulse J = floor(dX*D/2^27) -> round_half_even (suspect for slow energy wander). P1 add angle term (done by OA in v0.2).
- P2 MassiveWalker: free-recoil mount; smoother energy-to-angle coupling.
