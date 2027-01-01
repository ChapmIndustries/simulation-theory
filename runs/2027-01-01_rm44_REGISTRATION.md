# RM-44 | Transfer of law 28 to eight held-out molecules

Prospective local registration, 2027-01-01, MA. No external timestamp.
No RM-44 molecule has been relaxed or scored for this task before this
freeze. The requested panel examples, source data, older diatomic depths
and RM-43 results were visible. This is a transfer test of a fixed model.
The only calibration set is RM-43. No re-fitting, replacement, new starts
or gate changes after the first evaluation.

## Freeze

- Base 55ac74463812ed1ca48ac66097da7169f2c778d2 plus LE from b6c2c1d
  with the RM-43 law file pin updated. Law 27 remains byte-identical.
- Law 28 BOND_ORDER_VALENCE, 0x434D001B, st-chem-v27. SIGMA 3940,
  PI 2770 and NN_SIGMA 1710 meV. The module bond_order.py has SHA-256
  586407aa015ff15e685bc48e45d3f3e600b18427439e8fa3620fa08622e35f2c.
- experiments/rm44.py defines the exact initial coordinates, types,
  order, scales, offsets, search, cuts, reference inputs and score.
  Its SHA-256 with only the REGISTRATION string set to "REPLACE_HASH"
  is 884787f696fcae62039546b713bf208d511ffd7db7e6e1de223151985bf6f973.
  The populated field will contain this file's LF-normalized SHA-256.
- Run the same search on law 27, SHA-256 of valence.py
  acff9c5372683709db33c947553b2ece93e532712397237f7e09e4fffdcf0e4b,
  for context only. Exclude all RM-43 and both law-27 fits CH4 and NH3.

## References fixed before scoring

Use the gas phase, neutral ground-state target connectivity in the table.
ATcT 1.148 gas formation enthalpies at 0 K in kJ/mol, H 216.034,
C 711.404, N 470.583, O 246.844. Subtract molecular formation from the
stoichiometric atomic sum, divide by the exact SI kJ/mol per eV to
obtain D0 and add the NIST CCCBDB ZPE once in eV. Use the half sum of
fundamentals reported there for polyatomics and the Irikura spectroscopic
entry for diatomics. These are derived estimates of electronic atomization
energy, with approximate polyatomic ZPE. Use exact SI h, c, e and N_A.
No reference or graph constraint enters the descent.

| Sample | Structure | ATcT ID | Hf0 | NIST CAS query | ZPE cm^-1 |
|---|---|---:|---:|---|---:|
| primary | N≡C–C≡N | 278 | 308.19 | 460195&charge=0 | 3404.0 |
| primary | H2C=NH | 105 | 96.40 | 2053294 | 8440.9 |
| primary | CH3–NH2 | 58 | -6.44 | 74895 | 13061.0 |
| primary | CH3–CH=O | 51 | -154.89 | 75070 | 11738.5 |
| primary | H–N=C=O | 139 | -115.92 | 75138&charge=0 | 4572.2 |
| primary | CH3–C≡CH | 52 | 192.68 | 74997 | 11818.5 |
| primary | CH3–C≡N | 78 | 81.15 | 75058 | 9623.0 |
| primary | H2C=C=CH2 | 60 | 197.43 | 463490 | 11660.0 |
| control | N≡N | 4 | 0 | 7727379 | 1175.778 |
| control | CO | 40 | -113.799 | 630080 | 1081.747 |

Sources opened at https://atct.anl.gov/Thermochemical%20Data/version%201.148/
and individual species pages (append species/?species_number= and the ID).
NIST pages use https://cccbdb.nist.gov/exp2x.asp?casno= and the CAS query.
Publish both full URLs per row. Report N2 and CO separately because the
inherited pair kernels already use their well depths. Neither can lower
the eight-species primary mean.

## Search and identity

Use the Python contracts on mixed.neighbours, 20 Å periodic box, seed 7,
2000 K preparation tag, integer Q32 coordinates and Q59 energy. Check
zero potential with no interactions. Use five starts in fixed order for
each structure. Use nominal coordinates, 94% and 106% uniform scales with
deterministic component perturbations of at most 15 mÅ, then 88% and 116%
scales on heavy positions only with H offsets preserved. No dynamics,
external potentials, native code, frozen atoms or imposed bonds.

Use RM-43 steepest descent with strict energy decrease, initial step
0.02 Å²/eV, up to 0.04 Å displacement per component, halve on rejection,
increase step by 30% rounded up in 10^-14 units up to 1 on acceptance.
Stop on maximum kick component divided by 2^28 at most 0.0002, grid or
step exhaustion, or 4000 accepted steps. Test every endpoint by independent
central potential differences on all coordinates at ±2^-14 Å. Require
maximum absolute component at most 0.002 eV/Å regardless of stopping flag.

Require the complete bond census to equal the intended tree up to
permutation of like sites. This checks adjacency and H attachment, not
multiplicity or electronic spin. For each matched tree, delete each edge
in turn to define two groups, remove all cross-group interactions and
re-evaluate with positions, IDs and preparation fixed. Every cost must
exceed 0.0001 eV. A species is retained iff at least one start passes
all three checks. Choose lowest energy among qualifying endpoints with
first-start tie break. Publish all starts including failures. A lower
stationary endpoint with different connectivity is a warning, never
a substitute De. This procedure tests local retention, not formation.

## Decision

For each retained species use De = −V of the chosen endpoint. Signed
percent error is 100 (De − reference) / reference. PASS requires 8/8
primary identities, unweighted MAPE ≤ 10% and largest absolute error
≤ 25%, all inclusive and decided with unrounded fractions. Failure of
any condition is FAIL. Report incomplete metrics only as descriptive
statistics over retained species. Controls and comparator have no vote.
The entire MA task has a three CPU-hour cap.
