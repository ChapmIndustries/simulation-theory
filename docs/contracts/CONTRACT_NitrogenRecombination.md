# NITROGEN_RECOMBINATION | experimental law 33

[RM-55](../../runs/2027-01-02_rm55.md) tests whether three corrections
to the local energy can improve the free-N budget. Keep the historical
laws and the reference network fixed. Never infer an association from
an approach, force a product, or remove heat on a successful collision.

## Domain and accounting

Use [law 30](CONTRACT_NitrogenCompetition.md), including its seed, marks,
permanent IDs, ordered atoms, integer Q32 positions, staggered momenta,
eight phases, and unchanged graph definition. Identity is 33,
0x434D0020, person `st-chem-v32`. The reference implementation is
`src/simtheory/contracts/reactive_md/nitrogen_recombination.py`.
Every new reactive contribution belongs to an edge or a pair of
incident edges. No extra stored bits or time history. A whole frame
has side at least 7 Å and below 28 Å. It fits in one periodic
neighbourhood of at most three cells per axis with width at least 7 Å.
Keep the original 2.52 Å chemistry search. For the single nonreactive
Ar collider use a 4.5 Å search with a one-quantum halo and side >9 Å.
Only N atoms can accompany Ar. Code 4 has mass 40907 in 1/1024 u.
Remove all its edges before calling law 30, preserving site indices.
No nitrogen, hydrogen, carbon or oxygen mass changes.

Law-33 boundary energies are integers with common denominator
1024 × 2^59 × lcm(1032,16383,14339,12288,40907). The native experimental
wire reduces the common denominator to the original four-species value
for ordinary runs and 1024 × 2^59 × 14339 × 40907 for N,N,Ar. The
numerators scale by the same factor. The latter mode accepts only
the ordered vacuum triple. Every phase must conserve momentum.
The signed work from each drift must equal the energy increment.
The external ledger tracks the opposite correction and, for mixed
runs, the existing bath heat and recoil. No thermostat in scattering.

## Potential

Let F = 2^40. All added energies and derivatives are Q40. Lengths are
integer square roots of squared Q32 displacements. Multiply with
nearest-even rescaling to Q40. Convert the energy sum to Q59 by a
left shift of 19. W(a,b;r) is one through a, zero from b, and
1 − 10t³ + 15t⁴ − 6t⁵ for t = (r−a)/(b−a) between. The code fixes
rounding order for each expression.

1. Every NH edge gains 0.200 W(1.35,1.85;r) eV. The legacy H/O
   substitution already uses a zero-point adjusted H2 depth. This
   puts NH near the same convention. It changes the NH dissociation
   work and all routes with an NH edge. The launch well is shifted by
   a constant throughout the sampled inner ball.
2. For each N–H–H path, r is N–H, s is H–H and θ is the angle at H.
   Add W(1.35,1.85;r) C(s) [(1−cos θ)/2]². Both H centers may contribute.
   The scalar C vanishes outside 1.05–1.70 Å. At knot k, s=k/200,
   subtract the shifted two-arm minimum from a cubic Hermite bridge.
   The minimum over 1.01–1.25 Å uses the actual H/O isolated well plus
   0.200 + R_NH + A_HH − sqrt(A_HH² + A_NH²), where R and A are the
   law-15 repulsive and attractive terms. Use integer ternary search,
   then check the final interval of at most nine integer radii.
   The bridge begins at k=210 with the minimum's value and centered
   slope, peaks at k=236 at −3.297299 eV and ends at k=340 at
   −3.398039 eV. Set both latter slopes to zero. Tabulate differences,
   zero endpoints and endpoint slopes, centered interior slopes in knot
   units, +2 eV storage offset, and the existing fixed-point cubic.
   Subtract the offset on evaluation. The fitted peak is a construction
   target. The saddle after interpolation is measured separately.
3. For each pair of N neighbours at N, radii r and s, add
   2.05 W(1.45,2;r) W(1.45,2;s) [1−((r−s)/0.65)²]₊³ eV once.
   This penalizes sharing a nitrogen equally. No pairwise N2 change.
   There is no angular fit of the full N3 potential or inelastic
   electronic-state model.
4. For N–Ar use the empirical Morse constants from Shui, Appleton and
   Keck, [Table I](https://doi.org/10.1063/1.1674368), with an explicit
   finite-range approximation. Use 0.01723466652429 g(g−2) W(3.5,4.5;r)
   eV, g=exp(−1.49(r−3.18)). Generate energy and derivative knots
   at 1/200 Å by decimal arithmetic at precision 70, ties even,
   with the same storage offset. Ar has no bond, attraction share,
   preparation draw or reactive arm.

Apply each radial derivative with `mixed._pulse`. For the angle, form
rounded unit vectors x and y from the center outwards. Clamp their
Q40 dot product c to [−1,1]. The derivative along the first arm is
its radial slope times x plus (∂V/∂c)(y−cx)/r. Interchange arms for
the second. Round the negative gradient divided by 4096, and give
the center the opposite integer impulse. No division by zero at a
coincident NH site, where the angular term is omitted. Coincidence
is outside the native trajectory domain.

## Worked limits

* Isolated NH at 1.05 Å gains exactly nearest(F/5) shifted left by
  19. Its kick is unchanged.
* At N–N–N with both distances 1.23 Å and angle 180°, the increment
  is nearest(41 F/20) shifted left by 19, with zero added impulse.
  Removing one arm gives zero increment.
* Isolated N and Ar at 3.18 Å give about −0.017235 eV and no bond.
  At 4.51 Å their contribution vanishes.

Native-free cases including permutations, seam crossings, differentiated
energy checks and receipt undo are in `tests/test_nitrogen_recombination.py`.
The optional differential test compares full eight-phase trajectories,
including the distinct wire denominators. `tests/test_rm55.py` checks
launches, classifications, sample normalization and the static landmarks.
