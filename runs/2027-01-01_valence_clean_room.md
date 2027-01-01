# KE | Can the written law reproduce PR 151?

1 January 2027 · VALENCE_CHEMISTRY, law 27, ruleset `0x434D001A`

Registration SHA-256 `4e08fae2dc9360d94cca3aac5cf1ce703490b3131eaa0ead12c129294a9bcb6a`  
Frozen reference SHA-256 `88954c74d938b8a1715a48ef837c11ef640b2687cbe2f398d14d462fb2ff40c9`

**FAIL on exact reproduction from text. Hold the reproducibility claim.** The
written rounding instructions leave room for different integer results.
After specifying the missing operations, every pair and full-frame difference
is accounted for. I found no unexplained error in the law-27 pair code.
I also found shallow extra-H wells on both CH4 and NH3. Correct the claims
of free H and the benchmark interpretation before using this as evidence
that the model excludes extra binding.

## What was independent

I read AGENTS.md, the Drive project guidance and the written contracts. I did
**not** read `src/simtheory/contracts/reactive_md/valence.py` or
`experiments/mixed_box.cpp`, any production kernel, benchmark code or tests
before freezing `impl/valence_ref.py`. The archive's commit is
`769fa898d611b0726d5f98d76c1bc491acd23515` (PR 151). The relay base
`54eac60` lacks this law. The clone failed TLS verification. I used the
pinned GitHub ZIP with TLS verification enabled and initially extracted
only contracts, AGENTS.md and build configuration. The test came after
the freeze. No production code or existing registration changed.

The [law 27 text](../docs/contracts/CONTRACT_ValenceChemistry_v0.1.md)
incorporates [law 23](../docs/contracts/CONTRACT_MixedChemistry_v0.1.md).
I followed the written law 21/22 definitions of Q32 distance, radial tables,
signed rounding, projection, preparation and barrier, and ReactiveMD v0.2,
v0.7–v0.9 for the H/O switch, wells, angles, torsion and finite differences.
The reference has no project imports. It builds its own graph, knots, star
sums, pair energy, derivatives, kick projection, H/O replacement, closed N–O
repulsion and N–O–O barriers. The 20 Å box has two cells per dimension.
Every atom lies within the 27-cell neighborhood after deduplication. The
Decimal knot compiler is outside the ledger. The calculation uses integers.

**Limit of independence.** The text does not provide the carbon table or
a complete reproducible specification for HOCO_PATH. These inputs were
declared before the freeze. Afterward the driver provided four Morse
rows and the carbon mass, re-expressed the unchanged O–C–O bend, and supplied
the original four-site correction as law 20 minus the legacy pair result
on the active graph. This last difference is shared and cannot audit a
defect common to the two paths. Production calls the bend inside `pairs`,
so the driver adds it once at that comparison boundary too. The law-27
pair calculation itself never consumes the production pair result. The
H/O-only subtraction uses the frozen ordinary pair rule. No separate
clean-room claim is made for the inherited HOCO patches, input calibration,
receipt mechanics or trajectories.

## Registered comparison

I reran `experiments/valence_benchmark.py`. All 22 data rows match
[the archived TSV](2027-01-01_valence_benchmark.tsv) byte for byte,
SHA-256 `a066f2ea14136548226183b1e487cfacd97aecefab77f9c8fa570936441d5cf7`.
For the 13 requested points I also ran its `relax(27,...)` from each
listed start, 20 Å, seed 7, 2000 K, at most 400 numerical steepest-descent
iterations, central step 0.0001 Å, stopping norm 0.001 or exhausted line
search. This is a local relaxation. I rounded the resulting inputs to Q32
once and pinned every coordinate in the test. The comparisons themselves
use no float tolerances.

The other 2,048 inputs use `Random(0x4B45_001A)` in the order in
`draws()`. Each has H/C/N/O, 4–9 sites, alternating forced C–H/N–H,
0.7 Å minimum spacing, cube half-widths 1.20, 1.65, 2.35 and 4.30 Å for
additional sites, shuffled indices, periodic translations, independent
60-bit simulation seeds and cycling 2000/2500/3000 K tags. There were
774 seam-crossing configurations, 1,055 with excess valence, 2,485
nonzero C–H and 2,444 nonzero N–H amplitudes, and 1,415 closed N–O
edges. This deliberately stresses local contacts and cannot estimate a
thermal error frequency.

Counts below are **configurations with a difference**, except the component
column. Pair includes the inherited bend. Full includes the H/O subtraction
and replacement, HOCO terms, electronic preparation and barriers.

| Sample | Stage | Cases | ΔV | ΔJ | Either | Unequal J components | Max abs ΔV, Q59 | Max abs ΔJ, Q28 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Relaxed | Pair | 13 | 4 | 0 | 4 | 0 / 141 | 4194304 | 0 |
| Relaxed | Full | 13 | 3 | 0 | 3 | 0 / 141 | 3145728 | 0 |
| Random | Pair | 2048 | 1334 | 113 | 1337 | 248 / 39666 | 48234496 | 1 |
| Random | Full | 2048 | 1332 | 117 | 1335 | 258 / 39666 | 46661632 | 1 |
| Directed | Pair | 13 | 3 | 0 | 3 | 0 / 87 | 1572864 | 0 |
| Directed | Full | 13 | 2 | 0 | 2 | 0 / 87 | 1572864 | 0 |

The union over stages is **4 relaxed, 1,351 random and 3 directed**.
All 2,074 graphs, marks, bond lists and net kicks agreed. Every net kick
was zero. All ten independently compiled knot tables, all ten equilibrium
amplitudes and both barrier heights matched. The largest full energy
difference is 89 Q40 units, about 8.09 × 10⁻¹¹ eV at r0936. One kick
unit is 3.7253 × 10⁻⁹ eV/Å. These differences fail integer equality.

Signed Δ means PR 151 minus the frozen reference. All relaxed kicks agreed.
Energies below use Q59 integers. Binding is the positive depth in eV.

| Geometry | PR 151 binding | Pair ΔV | Full ΔV |
|---|---:|---:|---:|
| CH | 3.643156 | 0 | 0 |
| CH2 | 8.276469 | 0 | 0 |
| CH3 | 13.351249 | 0 | 0 |
| CH4 | 18.227997 | 0 | 0 |
| CH5 | 18.227995 | 0 | 0 |
| NH | 3.598039 | 0 | 0 |
| NH2 | 8.249042 | 0 | 0 |
| NH3 | 12.924000 | 0 | 0 |
| NH4 | 9.811883 | 0 | 0 |
| HCN | 11.078461 | +3145728 | +3145728 |
| H2CO | 18.349503 | +3145728 | +3145728 |
| H2O | 9.513000 | −4194304 | 0 |
| CO2 | 16.878039 | +524288 | +524288 |

For the directed cases the overlapping C,H,H and the no-hydride C,O,N,O
graphs gave +1572864 at both stages. The O,H,O,H graph gave +1048576
at pair level and zero after replacement. The empty graph, coincident C,H
pair, and eight C–H/N–H cutoff probes matched. The H/O-only discrepancies
cancel in the full evaluation. PR 151 retained law 23 exactly in the
tested no-active-hydride cases.

## Every discrepancy and its classification

The handoff includes the full 2,074-row TSV. Regenerate it with the commands
below. Zero-based atom number plus axis identifies a component, e.g.
`0x=1,5x=-1`. A dot means every component is zero. Omitted components are
exactly zero. All nonzero entries are **contract gaps**, as follows.

1. **All potential differences** come from ordinary bonds. The explicit
   law-21 credit is `R(a²,n)`. I chose that in the absence of a written
   carbon algorithm. The carbon code uses `M(a,R(aF,n))`. The same norm
   does not determine where the division rounds. Law 27 lines 54–60 do
   not define the ordinary share completely. The inherited law 23
   requires the carbon order by reference. The frozen choice fails that
   code convention. It gives no evidence that PR 151 miscomputed a hydride
   energy. HCN, H2CO and CO2 are small witnesses.
2. **Ordinary derivative rounding** changes 124 pair components in 57
   random cases when applied first. The frozen calculation uses a
   single rounded quotient for each denominator term and the law-21
   equal-square shortcut where applicable. The carbon convention rounds
   each normalized amplitude and nested product, without that shortcut.
3. **Hydride derivative rounding**, applied second, changes 160 components
   in 77 random cases. The reference differentiates the credit as
   `g a²/n` and rounds the separate hydrogen-star and center chain terms.
   PR 151 rounds partial dimensionless products before accumulation.
   The equivalent real expressions give different fixed-point answers.
   In r0024 this adds +1 to atom 0 x and −1 to atom 5 x. In eight cases,
   including r0289, this second step cancels all earlier pair kick changes.
   Stage counts therefore cannot be added.

To classify any TSV row exactly, let H be its last column, the signed kick
change from step 3, with zero energy. The ordinary change on the active
graph is pair Δ minus H. The ordinary change on the subtracted H/O graph
is pair Δ minus full Δ. Their difference plus H is the full discrepancy.
This is a sequential decomposition. The last column is a diagnostic,
not another difference to add to full Δ. The first five columns hash to
`4a6ae0dfa92e571ea05cf5f33af5d9fa902293ad5c5b2753c844b59d43100686`.
The full TSV hashes to
`ac4f72bfa3dc2da43aadf10e71a109cf514fe2f606dbd7cca28b28c0062bbf3c`.

The driver recomputes the proposed arithmetic by gathering contributions
at each argument. It checks the signed pair and full differences against
the predicted corrections for every input. **Zero residual differences**
in potential, kicks or census. This diagnostic was written after seeing
the code. It does not turn the frozen run into a pass. A sanitizer-enabled
native build also agreed with Python on 2,061 zero-tick evaluations
(13 relaxed and 2,048 random). With zero momentum the checked wire energy
is proportional to V. The native driver can call the shared H/O fallback.
I excluded the separate directed probes from this optional check because
the native interface restricts atom count and minimum distances.

## Proposed normative errata

Insert the following rules in the pair section, replacing the reference
to implementation-defined arithmetic. F = 2⁴⁰, Q = 2³². R(a,b) means
nearest a/b with half ties to even. M(x,y) = R(xy,F). Preserve each
indicated rounding. Use unbounded signed integers. The following text
keeps the PR 151 behavior.

> Build knots exactly as in law 21, adding mass 12 for C. Extra rows
> (depth eV, equilibrium Å, wavenumber cm⁻¹, low/high in 0.01 Å) are
> CH (3.643156400, 1.1199, 2858.5, 140, 190), CO (11.245021420,
> 1.128323, 2169.81358, 150, 200), CN (7.851834, 1.17182, 2068.59,
> 150, 200), CC (6.359316, 1.24253, 1854.71, 160, 200). Take ALPHA
> from the interpolated attraction at R(rₑ Q,1), using the exact decimal
> length. Remove only all-zero radial rows from the pair stars. Do not
> remove them from the graph used for other interactions.
>
> For each NU-positive row take t = R(aF,ALPHA), u = max(F−t,0),
> w = F−M(M(u,u),u), w′ = 3M(u,u). Sum NU times w at each heavy center.
> Use PSI and PSI′ as printed, both zero for excess ≤ 0. At equality
> F/2 use the upper branch. In the unsaturated gain use
> g = F+M(BETA,F−M(q,q)) and g′ = M(BETA,R(2q,V−1)).
> A hydride has n = isqrt(S_h+a M(a,PSI)). Otherwise n is the integer
> square root of the sum of squared attractions in the union of endpoint
> stars, including this edge once. Set z = R(aF,n) or zero for n = 0.
> Share s = M(g,z) for hydrides and z otherwise. Every pair contributes
> rep−M(a,s) in Q40. Flag only when 2a > n and
> 10000 dot(d,d) < (low Q)². A zero norm contributes no derivative.
>
> Initialize f[j] = 2 s[j]. For each edge e with n > 0 apply these
> increments once. The following block specifies the rounding order.

    ordinary e:
        for j in union of incident stars, including e once:
            f[j] -= M(R(a[j]*F,n), M(z,z))
    hydride e with center k and H site h:
        b = M(s,z)
        c = M(b,z)
        f[e] -= M(c,F+PSI)
        for j at h except e:
            f[j] -= M(R(a[j]*F,n), b)
        for j at k including e:
            rho = M(R(a[e]*F,ALPHA[j]), w'[j])
            gain = 0 if j == e else M(g',M(rho,z))
            f[j] += NU[j] * (gain - R(M(c,M(PSI',rho)),2))

> For j use slope = rep′−M(a′,f[j]). For r = isqrt(dot(d,d)) > 0,
> add R(−slope d_axis,4096 r) at the lower index and subtract it at the
> other. At r = 0 retain energy and skip projection. Sum Q40 energies
> before shifting left 19. There is no equal-norm shortcut. Include the
> inherited O–C–O bend once at the pair boundary. Keep all isolated
> HOCO subtractions on their original rule. On the H/O-only subtraction
> use the same ordinary arithmetic.

For the O–C–O term add the following to the parent contract.

> At each carbon retain C–O arms with r > 0 and a > 0, oriented
> d = x_C − x_O. Set A₀ = R(44192422881 F,10⁹), B = R(12928893272 F,10⁹),
> t = min(F,R(aF,A₀)), w = M(t,2F−t), w′ = M(2(F−t),R(a′F,A₀)).
> For each unordered arm pair i,j set c = clamp(R(F dot(dᵢ,dⱼ),rᵢrⱼ),−F,F)
> and W = M(B,M(wᵢ,wⱼ)). Add M(W,c) once in Q40. For both arm orders and
> each axis set hᵢ = R(F dᵢ_axis,rᵢ) and similarly hⱼ. Compute
> L = M(c,M(B,M(w′ᵢ,wⱼ))) and
> G = M(L,hᵢ)+R(Q M(W,hⱼ−M(c,hᵢ)),rᵢ).
> Add R(−G,4096) to C and its opposite to Oᵢ.

The parent contract should also publish the unchanged saddle and
basin tables and calculation order. Until then identify the exact
law-20 dependency, including `carbon.py`, `hoco_saddle.py` and
`hoco_path.py` at the above revision, and state that it is shared.

**Documentation fixes.** The `valence.py` introduction describes raw t
in the valence sum and an upper slope of one. Executable code uses w
and KAPPA = 4. The native comments calling this law 24 should say 27.
Replace worked example 4 with “Radial kicks use the specified rounded
analytic slopes. A centered difference checks them approximately at a
stated displacement and tolerance.” For CH along +x at exactly 1 Å the
H kick is 1281831383. The one-grid-step V(r−h)−V(r+h) is 1281884160.
Even at h = 65536, dividing the energy difference by h gives 1281831384.
The original gradient test deliberately uses a relative tolerance. Literal
integer equality with a finite difference is false.

## The two extra-hydrogen controls

The [benchmark](2027-01-01_valence_benchmark.md) reproduces its starting
geometries. It does not establish the fate of an additional H. In its NH4
row all four N–H distances end at **1.4321245 Å**, with no census bonds.
The 9.811883 eV point is 3.112117 eV above NH3 + H. No H left during that
relaxation. Stretching one starting arm by 0.0001 Å gives 10.514495 eV,
by 0.1 Å gives 12.952169 eV, and by 1.5 Å gives 12.924000 eV. The solver
is sensitive to symmetry and starting distance.

**Exploratory follow-up, separate from the registered sample.** Hold each
relaxed core fixed. Put H at a distance r from the center along (−1,−1,−1)
for CH4 or (−1,−1,+1) for NH3, normalized to unit length. The Q32 absolute
offset on each axis is isqrt((r_milliangstrom Q)² // 3000000). I compared
1.15 Å and a 1.600–2.100 Å scan in 0.001 Å steps to 3 Å, then relaxed
all sites with the benchmark optimizer starting from each scan minimum.

| Core + H | V(1.15) − V(3), eV | Low point Å | V(low) − V(3), meV | Relaxed distance Å | Relaxed binding eV | Below relaxed core + H, meV |
|---|---:|---:|---:|---:|---:|---:|
| CH4 + H | +19.4015 | 1.830 | −20.1872 | 1.829558 | 18.248196 | 20.199 |
| NH3 + H | +11.9441 | 1.762 | −28.1525 | 1.762117 | 12.952168 | 28.168 |

Both lower-energy configurations retain the original four or three
census bonds. The extra H has no flag. The new test checks the signed
energy change on both fixed-core cuts. For both low points and both
separated points the frozen and production energies and kicks agree
exactly. Near the outer cutoff the hydride attraction is first order
in small amplitude, while the new penalty begins quadratically in
excess. A weak attractive region is plausible even when close approach
is costly. These are static examples. Neither lifetimes nor the existence
of a physical bound quantum state can be inferred.

The eight extra comparisons (two sets of three fixed points and two
additional relaxed points) also matched native Python-to-C++ checks.
Outside the registered TSV the only nonzero differences are as follows.

- CH4 + H at 1.150 Å has full ΔV +1572864 from the H/O subtraction.
- Relaxed NH3 + H from the 1.762 Å start has zero pair differences and
  zero full ΔV. Full ΔJ at H sites 1, 2, 3 is (−1,−1,−2), (−1,+2,+1),
  (+2,−1,+1), respectively. The H/O-only subtraction explains all of it.
  This additional case has a two-unit maximum. The registered maximum
  remains one. All other components vanish.

Replace worked example 2 and the “H leaves” conclusion with “An
additional H costs energy on the specified short approach. The benchmark
start for CH5 reaches the CH4 + H energy to displayed precision. The
symmetric NH4 start remains symmetric. Other starts yield shallow
extra-H wells for both molecules without an extra census bond.”
This is a counterexample to an interpretation of the benchmark and a
limit of the chosen potential. It is not an arithmetic implementation bug.

## Independent thermochemical comparison

All 20 numerical inputs agree with the REF2 best estimates in
[Minnesota MGAE109/11](https://comp.chem.umn.edu/db/dbs/mgae109.html),
rows 1, 2, 4–10, 20–25, 27, 29, 31, 35 and 74. The displayed eV
conversions also check out. Call that column **adopted reference De**. A single reported
number cannot be assumed to be a direct measurement of a potential minimum.
I compared each row to neutral gas-phase atomization into ground-state
atoms using the 0 K column of [ATcT network 1.228](https://atct.anl.gov/Thermochemical%20Data/version%201.228/).
For C, H, N and O the respective formation enthalpies are 711.370,
216.034, 470.655 and 246.843 kJ/mol. Use doublet CH and triplet CH2 and
NH. Use the ground-state molecule, not the NH4 or CH5 cation.

For h in kJ/mol, D0 = (Σ nᵢ hᵢ − h_molecule) / 96.48533212331 eV.
The estimated De* is D0 plus molecular zero-point energy (ZPE).
Diatomic ZPE below is in cm⁻¹, multiplied by hc/e per cm⁻¹
(about 1/8065.54394 eV). Polyatomic ZPE is in kcal/mol, multiplied
by 4.184/96.48533212331. The latter corrections are published estimates.
ZPE conventions and spin-orbit reference choices can move the final
digits. See [NIST's ZPE discussion](https://cccbdb.nist.gov/zpenotesx.asp).
These estimates use evaluated thermochemical data and spectroscopic or
calculated corrections. The table shows calculation digits, not claimed
measurement accuracy. ATcT inputs can be correlated. No significance
ranking is intended at the meV level.

- Diatomics use the spectroscopic ZPE column from Irikura,
  [doi:10.1063/1.2436891](https://doi.org/10.1063/1.2436891), via NIST
  CCCBDB for [H2](https://cccbdb.nist.gov/exp2x.asp?casno=1333740),
  [OH](https://cccbdb.nist.gov/exp2x.asp?casno=3352576),
  [CH](https://cccbdb.nist.gov/exp2x.asp?casno=3315375&charge=0),
  [NH](https://cccbdb.nist.gov/exp2x.asp?casno=13774920),
  [CO](https://cccbdb.nist.gov/exp2x.asp?casno=630080),
  [N2](https://cccbdb.nist.gov/exp2x.asp?casno=7727379&charge=0),
  [NO](https://cccbdb.nist.gov/exp2x.asp?casno=10102439&charge=0)
  and [CN](https://cccbdb.nist.gov/exp2x.asp?casno=2074875&charge=0).
- Polyatomics use Petruzielo, Toulouse and Umrigar,
  [supplementary Table 5, pp. 2–3](https://www.lct.jussieu.fr/pagesperso/toulouse/publications/PetTouUmr-JCP-12-sup.pdf),
  [doi:10.1063/1.3697846](https://doi.org/10.1063/1.3697846).
  I used its ZPE column and independently computed D0 with ATcT.

B is the displayed benchmark target. ΔB = 1000(B − De*) in meV.
The model column is law 27 as printed. Error is 100(model/De* − 1).

| Species | h₀ kJ/mol | ZPE | D0 eV | De* eV | B eV | ΔB meV | Model eV | Error % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| H2 | 0 | 2179.307 | 4.4781 | 4.7483 | 4.748 | -0.3 | 4.478 | -5.69 |
| OH | 37.285 | 1850.688 | 4.4110 | 4.6404 | 4.648 | +7.6 | 4.411 | -4.94 |
| H2O | -238.895 | 13.26 | 9.5124 | 10.0874 | 10.093 | +5.6 | 9.513 | -5.69 |
| CH | 592.961 | 1416.074 | 3.4663 | 3.6418 | 3.650 | +8.2 | 3.643 | +0.03 |
| CH2 | 391.046 | 10.55 | 7.7980 | 8.2555 | 8.268 | +12.5 | 8.276 | +0.25 |
| CH3 | 149.892 | 18.55 | 12.5364 | 13.3408 | 13.347 | +6.2 | 13.351 | +0.08 |
| CH4 | -66.531 | 27.74 | 17.0185 | 18.2214 | 18.228 | +6.6 | 18.228 | +0.04 |
| NH | 358.88 | 1623.563 | 3.3975 | 3.5988 | 3.604 | +5.2 | 3.598 | -0.02 |
| NH2 | 188.987 | 11.84 | 7.3974 | 7.9108 | 7.918 | +7.2 | 8.249 | +4.28 |
| NH3 | -38.544 | 21.33 | 11.9946 | 12.9195 | 12.923 | +3.5 | 12.924 | +0.03 |
| CO | -113.803 | 1081.747 | 11.1107 | 11.2448 | 11.250 | +5.2 | 11.245 | +0.00 |
| CO2 | -393.111 | 7.24 | 16.5638 | 16.8778 | 16.895 | +17.2 | 16.878 | +0.00 |
| N2 | 0 | 1175.778 | 9.7560 | 9.9018 | 9.908 | +6.2 | 9.905 | +0.03 |
| NO | 90.687 | 948.6467 | 6.4964 | 6.6141 | 6.622 | +7.9 | 6.625 | +0.17 |
| CN | 436.67 | 1031.133 | 7.7251 | 7.8529 | 7.861 | +8.1 | 7.852 | -0.01 |
| HCN | 129.621 | 9.95 | 13.1464 | 13.5779 | 13.588 | +10.1 | 11.078 | -18.41 |
| H2CO | -105.386 | 16.52 | 15.5015 | 16.2179 | 16.233 | +15.1 | 18.350 | +13.15 |
| C2H2 | 228.79 | 16.50 | 16.8525 | 17.5680 | 17.578 | +10.0 | 12.122 | -31.00 |
| C2H4 | 60.879 | 31.66 | 23.0708 | 24.4437 | 24.436 | -7.7 | 19.717 | -19.34 |
| C2H6 | -68.40 | 46.23 | 28.8888 | 30.8935 | 30.910 | +16.5 | 28.075 | -9.12 |

- **Fits.** CH4 and NH3 are close by construction. The tabulated fit
  targets differ from this estimate by +6.6 and +3.5 meV. The CH3
  holdout changes from a rounded +0.0% to +0.08%. CH2 gives +0.25%
  and NH2 +4.28%. The good methane and ammonia wells do not imply
  accurate HCN, formaldehyde or hydrocarbon chemistry.
- **Unchanged rows.** Against the displayed benchmark numbers CN differs
  by about 0.1145% and CO2 by about 0.1006%. “≤0.1%” needs a rounding
  qualifier. Against De*, NO differs by +0.17%. The H/O depths closely
  match D0 as intended. The mixed convention favors C + 2H2 → CH4 by
  about 0.547 eV in binding relative to De*. No second ZPE correction
  was applied to the simulated H/O wells.
- **Controls.** ATcT 1.228 gives h₀ = 190.03 kJ/mol for the neutral
  ammonium radical. NH4 → NH3 + H is downhill by 12.540 kJ/mol at
  0 K. This channel energy cannot decide a barrier or a lifetime.
  I located no suitable neutral CH5 De in the cited data. I give
  neither extra-H row a numerical De accuracy score.

## Reproduction

Use the PR 151 tree, Python 3.11+ and the three supplied files. The
reference hash is checked before comparisons. The registration text,
signed TSV and per-command transcripts accompany the three bodies in
the KE handoff. The first command below intentionally exits 1 for the
frozen discrepancies. The pytest regression instead checks the entire
measured signed pattern and that the explicit errata account for it
exactly. The native path is optional.

    PYTHONPATH=src:. python3 tests/test_valence_differential.py --strict --tsv /tmp/ke.tsv
    ruff check impl/valence_ref.py tests/test_valence_differential.py
    MYPYPATH=src mypy --explicit-package-bases impl/valence_ref.py tests/test_valence_differential.py
    PYTHONPATH=src python3 experiments/valence_benchmark.py /tmp/bench.tsv
    cmp /tmp/bench.tsv runs/2027-01-01_valence_benchmark.tsv
    g++ -std=c++20 -O3 -march=native -fPIC -shared -fno-sanitize-recover=all -fsanitize=signed-integer-overflow,shift,integer-divide-by-zero $(python3-config --includes) experiments/mixed_box.cpp experiments/mixed_transfer.cpp -lgmpxx -lgmp -o experiments/_rm36.so
    PYTHONPATH=src:. python3 tests/test_valence_differential.py --native --tsv /tmp/ke-native.tsv
    cmp /tmp/ke.tsv /tmp/ke-native.tsv
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q tests/test_valence_chemistry.py tests/test_valence_differential.py

Python 3.12.16, g++ 14.2.0, Ruff 0.17.8, mypy 2.5.0 and pytest 9.2.0.
Both modules passed lint and type checks. Plain joint mypy without
explicit package bases sees the namespace module twice in this tree.
Both files also pass individually. The two targeted test files gave
13 passes with the native build, including the original three-period
trajectory test. This is a focused PR audit. The repository-wide suite
was outside this comparison.
