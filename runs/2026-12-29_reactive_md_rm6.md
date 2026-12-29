# RM-6 | What the second hydrogen changes

QC · 2026-12-29 · ReactiveMD v0.5 draft · proposed rule 0x434D0005
Registration SHA-256 9fb243e5c72b02e59c7f050a920ee548453d498d45151d4000ef22e68a6ce1cc

**PASS on G1–G5.** The water correction raises the harmonic stretch
splitting from 54.084 to 111.295 cm⁻¹ and the equilibrium atomization
energy from 9.2420 to 10.0872 eV. The largest frequency error over both
starts and all three grids is 0.030961%. The water geometry, local force
constants and depth were supplied to the model. The check establishes
that the integer implementation realizes this calibration while retaining
the old diatomics. Formation rates, products and other environments
remain untested by RM-6.

## Reference data and conventions

1. NIST CCCBDB, neutral H2O. Read the experimental harmonic column at
   https://cccbdb.nist.gov/compvibs3x.asp?basis=12&casno=7732185&charge=0&method=65
   (same experimental rows as the registered comparison page).
   Modes 1, 2, 3 are symmetric stretch A1, bend A1, antisymmetric stretch
   B2. The adjacent fundamentals 3657, 1595, 3756 give a 99 cm⁻¹ split.
   The rounded harmonic data give 111 cm⁻¹. As a precision cross-check,
   Table 5 at https://pmc.ncbi.nlm.nih.gov/articles/PMC3787481/ quotes
   Benedict et al. values 3832.17, 1648.47, 3942.53. Harmonic values
   are inferred from spectroscopy. We keep the frozen rounded column.
2. NIST CCCBDB equilibrium geometry (distance matrix and angle)
   https://cccbdb.nist.gov/expgeom2x.asp?casno=7732185
   gives 0.9578 Å and 104.4776°. The model uses the nearby mass-dependent
   adiabatic geometry, 0.95785 Å and 104.500° for H2-16O in Table II,
   Császár et al., JCP 122, 214305 (2005), DOI 10.1063/1.1924506.
   https://www2.sci.u-szeged.hu/czako/papers/JCP_122_214305_H2O.pdf
3. NIST-JANAF gas 0 K standard formation enthalpies in kJ/mol
   https://janaf.nist.gov/tables/H-001.html for H (+216.035),
   https://janaf.nist.gov/tables/O-001.html for O (+246.790),
   https://janaf.nist.gov/tables/H-064.html for H2O (−238.921).
   For H2O → 2H + O the ground-state total is
   2(216.035)+246.790+238.921 = 917.781 kJ/mol = 9.51212977 eV.
   This is D0. To go from the vibrational ground state down to the
   potential minimum, add the water zero-point energy. The atoms have
   no molecular vibrational zero-point energy.
4. Császár et al., JQSRT 111 (2010), 1043–1064, §3.1 p.1046,
   DOI 10.1016/j.jqsrt.2010.02.009.
   https://www.ucl.ac.uk/mathematical-physical-sciences/sites/mathematical_physical_sciences/files/472.pdf
   We use the quoted CVRQD surface's 4638.3 cm⁻¹ anharmonic zero-point
   energy, equivalent to 0.57507591 eV. This gives an estimated
   De = 10.08720568 eV, frozen at 10.0872 eV. The same section gives
   the four CVRQD valence constants used in the contract. This reference
   combines thermochemical data and an isotope-specific calculated
   correction. Its last decimals are not experimental precision.
5. Ruscic et al., J. Phys. Chem. A 106 (2002), DOI 10.1021/jp013909s,
   https://publish.uwo.ca/~ysong56/Publications/Pub22_H2O_JPC.pdf
   give 76720.7 ± 8.3 cm⁻¹ for total atomization from thermochemical
   data. With the same zero-point correction the estimate is 10.08723 eV.
   These estimates share inputs and cannot be treated as independent.

Conversions use 96.48533212331 kJ/mol per eV and hc = 0.0001239841984332
eV cm. The normal modes use the actual parent ledger masses
1.0078125 and 15.9990234375 amu. The OH knot compiler retains its own
parent constants. No isotope mass was substituted to improve agreement.

## Frozen outcomes

| Gate | Criterion | Measured | Verdict |
|---|---|---|---|
| G1 | Both starts, within 0.002 Å and 0.2°, below linear, peak kick ≤100, two OH bonds | 0.95785000004 Å, 104.49999974°, 1.31526748 eV below linear, peak 2, exactly two OH | PASS |
| G2 | All grids, each positive assigned mode within 1%, split within 10 cm⁻¹, rigid magnitudes <20 | Worst 0.030961%, split error ≤0.295 cm⁻¹, rigid max 2.234 cm⁻¹ rounded up | PASS |
| G3 | Free atoms F=J=0, total De within 0.05 eV | Zeros exact, 10.0872 eV | PASS |
| G4 | Diatomic energies, kicks, bonds identical | 0 differences in 6076 cases | PASS |
| G5 | 512 steps, 10⁻⁵ eV band, all bounds, momentum, species, block and inverse | Max departure 9.937×10⁻⁹ eV, all checks held | PASS |

Both searches ended at the same integer geometry. In the 16 Å cube
with O at its centre, both H x offsets are 2518621751 and y offsets
are ±3252845051. No single ±1 Cartesian increment lowers the energy.
The potential integer is −5814874900635093409. Its residual relative to
the rounded depth input is +1.47×10⁻¹⁸ eV in De. That is a numerical
residual of the fit. It says nothing about uncertainty in real water.
The fixed-radius collinear comparison has energy −8.77193252048 eV.

| Mode | Harmonic reference | v0.2 relaxed | v0.5 at h=1/4096 Å | Signed error |
|---|---:|---:|---:|---:|
| ω1 symmetric | 3832 | 3711.4393 | 3832.9259 | +0.02416% |
| ω2 bend | 1649 | 1589.2925 | 1649.4865 | +0.02950% |
| ω3 antisymmetric | 3943 | 3765.5233 | 3944.2206 | +0.03096% |
| ω3−ω1 | 111 | 54.0840 | 111.2947 | +0.2947 cm⁻¹ |

Frequencies are in cm⁻¹. The v0.2 control uses the same search and
Hessian procedure at its own minimum. RM-2's earlier comparison against
fundamentals is preserved as a historical result.

| Inverse h (Å⁻¹) | Bend | Symmetric | Antisymmetric | Split | Largest rigid magnitude |
|---:|---:|---:|---:|---:|---:|
| 2048 | 1649.48508 | 3832.92554 | 3944.21987 | 111.29433 | 2.23314 |
| 4096 | 1649.48649 | 3832.92594 | 3944.22060 | 111.29466 | 1.11640 |
| 8192 | 1649.48684 | 3832.92604 | 3944.22078 | 111.29474 | 0.55785 |

The three observed grid shifts shrink on refinement. At the middle
grid, signed rigid frequencies are −1.1164, −0.4812, 0.4871, 0.6914,
0.6974 and 0.9894. The two small negative curvatures shrink as well.
Absolute projections on (r* dtheta, symmetric, antisymmetric) are
(1.46308,0.06855,≈0), (0.01447,1.01706,≈0), (≈0,≈0,1.03460).
These are internal derivatives of unweighted displacement vectors.
They identify the modes without relying solely on eigenvalue order.

## What creates the splitting

The report-only calculation uses the internal-coordinate Jacobian B
at the measured minimum, G=B M⁻¹ Bᵀ and G=L Lᵀ. Its eigenvalues come
from Lᵀ F L with F the published force matrix, independent of the
integer energy derivatives. It gives 1649.48696, 3832.92607, 3944.22084
cm⁻¹, within 0.00048 cm⁻¹ of the middle grid. Setting only F12=F21=0
in this analytic control gives 1649.73227, 3856.44487, 3920.42755.
The splitting falls from 111.29477 to 63.98268 cm⁻¹. Kinetic and
stretch-bend coupling account for the remaining separation. The
47.31208 cm⁻¹ increment isolates the cross term in this control.
The full difference from v0.2 includes the other fitted changes.

## Dissociation and limitations

Each fixed-angle outward scan had 1044 samples and no downward interval
above 10⁻⁹ eV. Pulling both arms to 2 Å gave zero energy. Pulling one
arm gave −4.61750911 eV because the surviving OH was held at 0.95785 Å.
Relaxing that OH to the parent diatomic depth gives an implied first
bond De of about 10.0872−4.621 = 5.4662 eV. As a post-run arithmetic
check, the single-bond D0 of 41145.94 cm⁻¹ and approximate zero-point
terms in source 4 give (41145.94+4638.3−1847)hc ≈ 5.4475 eV. The
model is about 0.019 eV high on that channel. Fitting total atomization
while preserving the original OH well leaves this discrepancy.

The scans cover two cuts through a local surface. Neither establishes a
global minimum or excludes barriers on other reaction paths. The model
does not calculate quantum fundamentals, polarization, spin, charge
transfer, liquid water or formation yields. The overcoordination gate
is a design choice outside the fit. No hot collision or combustion
claim follows from the low-amplitude trajectory. Pure H has exactly
the old mechanics, including the known RM-2 hot-H failure at this step.

## Integrity, engineering and reproduction

The diatomics covered 1519 samples per HH, HO, OH and OO order.
The tuple digest in runner order is
47a4c71571c11bf1db63c0888c1171386763fe4614a3f3383b94cccef171f2d6.
The water trajectory's final energy change was −5.151×10⁻⁹ eV. Its
largest one-step bound was 4.356×10⁻¹⁰ eV. Initial and final roots

    58419d9fccab2c916293fa562b7c7f23d65863b35cedb3b5453bbc7ba19122cf
    7125709070d39e537ff67d7ed54bf93e53cb0a3fcbe7403a06504500c66af807

On Python 3.12.16, NumPy 2.3.5, pytest 8.4.2, Ruff 0.17.8, mypy 2.5.0,
all 49 targeted tests passed, including 12 new tests. The mutation
runner loads a fresh in-memory law for each single edit and executes
the fixture-free test functions against it. A clean control passed
all 12. All 23 variants triggered a test assertion. A first pass
continued after an assertion and aborted on mutant 18's subsequent
block rejection. The final harness stops on the first assertion for
each mutant. Unexpected exceptions still abort and never score a kill.
A mypy diagnostic on deliberately invalid test input was fixed by
typing that boundary dynamically. No law, registration, scoring or
measurement changes followed the initial run.

From the pinned repository root, install the dev and fast extras plus
ruff and mypy. Preserve LF. The runner verifies the registration and
both implementation hashes before taking measurements.

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python3 experiments/reactive_md_rm6.py
    python3 -m pytest -q tests/test_reactive_water5.py tests/test_reactive_bend.py tests/test_reactive_md.py
    python3 experiments/rm6_mutants.py
    ruff check src/simtheory/contracts/reactive_water5.py experiments/reactive_md_rm6.py tests/test_reactive_water5.py experiments/rm6_mutants.py
    python3 -m mypy src/simtheory/contracts/reactive_water5.py experiments/reactive_md_rm6.py tests/test_reactive_water5.py experiments/rm6_mutants.py

The registration was hashed locally before model execution. The
command log records that ordering without an external timestamp.
