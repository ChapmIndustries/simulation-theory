# VALENCE_CHEMISTRY v0.1 · law 27

Ruleset `0x434D001A`, domain `st-chem-v26`. Experimental, not registered.
Law 27 is [MIXED_CHEMISTRY (law 23)](CONTRACT_MixedChemistry_v0.1.md) with
one change: the bond order of C–H and N–H bonds knows that carbon has
valence 4 and nitrogen valence 3. Module `reactive_md/valence.py`.

## Why

Laws 18–23 divide each bond's attraction `a_e` by the norm
`n_e = sqrt(sum of a_j^2 over every bond j touching either end of e)`. For
n equal bonds on one atom this gives `n R − sqrt(n) A`; for a Morse pair the
relaxed minimum of that is the depth of a single bond, whatever n is. So
carbon and nitrogen held one hydrogen each: relaxed CH2, CH3 and CH4 all
bound 3.64 eV (the CH depth) and NH2, NH3 3.60 eV, against measured 8.27,
13.35, 18.23 and 7.92, 12.92 eV. The natural-abundance chamber therefore
made CH and NH but never methane or ammonia.

## Rule

Everything is law 23 (graph, N preparation, TRANSFER substitution, HOCO
terms, barrier, mechanics, energy denominator, receipts) except the pair
kernel `pairs`, which replaces `carbon._evaluate` inside HOCO_PATH's
evaluation of the active graph. The four-site HOCO basin keeps subtracting
the law-20 pair energy of its isolated motif. The H/O-only subtraction is
unchanged, because it has no C or N.

Constants, all Q40 (F = 2^40):

- Valence `V`: C 4, N 3.
- Valence units per bond kind `NU`: N–H 1, N–O 2, N–N 3, C–H 1, C–O 2,
  C–N 3, C–C 1 (H–H, H–O, O–O unused).
- `ALPHA[kind]` = the tabulated attraction `A(r_e)` at the kind's
  equilibrium length, `r_e` rounded to the Q grid.
- `BETA`: C `round(0.118408799 F)`, N `round(0.094220757 F)`.
- `KAPPA` = 4.

For each bond j with NU > 0: fullness `t_j = round(a_j F / ALPHA)`, and
`w_j = F − (F − t)^3/F^2` (rounded products) for `t < F`, else `F`;
`w'_j = 3 (F − t)^2 / F` (zero for `t ≥ F`). At each C or N atom k,
`P_k = sum of NU_j w_j` over its bonds.

For a C–H or N–H bond e between centre k and hydrogen h:

- excess `E = P_k − V_k F`; `PSI = 0` for `E ≤ 0`, `KAPPA round(E^2/F)`
  below `F/2`, `KAPPA (E − F/4)` above; `PSI'` is `KAPPA 2E` or `KAPPA F`.
- others `x = P_k − w_e`; for `x ≥ (V−1) F`, `g = F + BETA`, `g' = 0`;
  else `q = F − round(x/(V−1))`, `g = F + BETA (F − q^2)`,
  `g' = BETA round(2q/(V−1))`.
- `n_e = isqrt(S_h + a_e · round(a_e PSI / F))`, where `S_h` is the sum of
  `a_j^2` over all bonds at h (including e).
- `share = g · round(a_e F / n_e)`.

All other bonds keep the law-23 norm over both stars (C–H and N–H
attractions still enter a C–O or C–N norm at the carbon, as before).
Energy per bond is `R − a · share`. The radial slope uses the exact
derivative of the sum of `a · share` with respect to each `a_j`; the
module's `pairs` gives the integer expression term by term, with the
rounding order that the native kernel (`experiments/mixed_box.cpp`,
`stars_valence`) reproduces bit for bit. Bond census: as law 23, more than
half the norm in attraction amplitude and inside the inner radius.

## Frame hash

Law-23 frame hash computed with law 27's domain, ruleset and ID, then
BLAKE2b-256 personalized by `st-chem-v26` over ASCII `valence` and that
32-byte hash.

## Worked examples (tests/test_valence_chemistry.py)

1. Tetrahedral CH4 at 1.063 Å binds 18.228 eV (measured De 18.228,
   fitted). NH3 at 0.997 Å with tetrahedral angles binds 12.88 eV
   (relaxed 12.924, measured 12.923, fitted).
2. A fifth H at 1.15 Å from the carbon of CH4 raises the energy; relaxed,
   CH5 is CH4 plus a free H. A fourth H on NH3 likewise.
3. Molecules with no C–H or N–H bond (CO2, N2 + O, water with a distant CO,
   H/O) evaluate bit-identically to law 23.
4. Every kick equals the finite-difference gradient at law 23's scale.
5. A block conserves energy within the band, replays and undoes.

## Measured checks (runs/2027-01-01_valence_benchmark.md)

Fitted only to CH4 and NH3. Out of sample: CH2 +0.1%, CH3 +0.0%, NH2
+4.2%, HCN −18.5%, H2CO +13.0%, C2H2 −31%, C2H4 −19%, C2H6 −9%. Law 23
left all of these at a single bond's depth or in fragments.

## Known limits

- Heavy–heavy pairs are still single diatomic curves: C–C is the C2
  molecule and C–O is carbon monoxide, with no single/double/triple
  distinction, so multiple-bonded hydrocarbons are underbound, methanol
  splits into CH3 + OH, and C–C in ethane is short (1.27 Å).
- H/O TRANSFER (laws 9 and up) was fitted to D0 (H2 4.478, H2O 9.51 eV),
  while the C–H, N–H and heavy pairs follow De. Against H2, methane is
  favoured by about 0.5 eV more than the De difference.
