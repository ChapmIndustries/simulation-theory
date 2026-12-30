# VC | QuantumHeH v0.1 | 2026-12-29

Registration SHA-256 fbfe1ca57813ef229768b32347e1deb050565f3f0528258fd481d38ad88a403b

**Offline FAIL. Hardware HOLD, UNRUN.** The HeH⁺ implementation passes
its molecular and software checks. A single entangling gate prepares
the spin-encoded ground state. All 512 noisy jobs missed the required
precision at both geometries. A second independent limitation is the
minimal basis, which gives a long, shallow bond. Keep this as a
two-qubit benchmark. Do not transfer its curve to ReactiveMD.

## Forecast and device decision

**HOLD.** Of 512 scheduled synthetic jobs, zero met the full rule.
The two-sided 95% Wilson interval for the pass probability conditional
on this simulation is [0, 0.007447], below the required lower limit 0.90.
The hardware verdict remains UNRUN. The failed qualification explicitly
blocks the proposed job. Do not use any standing submission permission
to run this frozen design.

The offline target was the bundled FakeFez snapshot of 2025-02-26,
15:16:25 −05:00, fixed layout 136/143. Physical science depths were
15 for ZZ and 18 for XX, ZX and XZ. There was one CZ in each, no CZ in
calibration and no routing. All compiled ideal probabilities agreed
within 6.67e−16. Ideal grouped energy residuals were 0 and −4.44e−16 Eh.
Neither the snapshot nor a simulated calibration establishes current
machine quality.

### Numerical gates

| Test | Model minimum | 1.20 Å | Both |
|---|---:|---:|---:|
| Mitigated absolute error ≤1.6 mEh | 117 | 160 | 40 |
| SEM ≤0.5 mEh | 0 | 0 | 0 |
| Every nonidentity Pauli within 1 + 3 SEM in magnitude | 512 | 512 | 512 |
| W−3 SEM(W) > 1 | 512 | 512 | 512 |
| All conditions | 0 | 0 | 0 |

All calibrations passed. The worst observed diagonal was 0.9838867 and
the largest condition number was 1.027383. Every row below is a marginal
5th / 50th / 95th percentile across 512 jobs. Errors are estimate minus
the matching noiseless FCI total. No jobs were replaced.

| Quantity | 0.913522 Å | 1.200000 Å |
|---|---:|---:|
| Raw error, mEh | 6.155 / 10.680 / 15.233 | 4.764 / 8.348 / 11.986 |
| Corrected error, mEh | −1.883 / 3.373 / 8.336 | −1.107 / 2.661 / 6.989 |
| Corrected SEM, mEh | 2.954 / 3.105 / 3.262 | 2.207 / 2.372 / 2.526 |
| Raw W | 1.0814 / 1.1041 / 1.1269 | 1.0478 / 1.0737 / 1.0975 |
| Corrected W | 1.1004 / 1.1240 / 1.1488 | 1.0666 / 1.0929 / 1.1183 |
| W−3 SEM(W) | 1.0563 / 1.0803 / 1.1049 | 1.0226 / 1.0491 / 1.0743 |

The empirical between-job standard deviations of corrected energy were
3.023 and 2.455 mEh. These are close to the median propagated errors.
Mean signed errors remained +3.279 and +2.656 mEh after calibration.
A more precise estimate of the same noisy mean would still be biased.
The sign or magnitude of any particular provider error is unmeasured.

### Why increasing shots inside the cap cannot fix this design

For ideal independent product-basis measurements let s_g be the
single-shot SD of the full weighted contribution in basis g. Using
N_g shots per group and N total for one distance, Cauchy-Schwarz gives

    Var(E) = Σ s_g²/N_g ≥ (Σ s_g)²/N.

The optimum continuous allocation has N_g proportional to s_g. At equal
per-geometry budgets of 14,336 science shots the fixed SEMs are 2.5003
and 1.7623 mEh even at zero noise. The best reallocations yield 2.4645
and 1.7478 mEh. The 0.5 mEh goal requires at least 348,302 + 175,172 =
523,474 ideal science shots combined, before calibration. At the frozen
350 µs planning rate those shots alone would take 183.216 seconds.
This bound applies only to these independent group estimators on the
intended ideal states. Other observables and collective measurements
would require a new design and registration. Do not relax the criterion
in retrospect. A future study could test a low-variance measurement of
the full Hamiltonian, charging all basis-changing entanglers and checking
the witness independently. Retain a separate test for residual bias.

### Frozen payload, no submission

One SamplerV2 job, 12 PUBs. In name order vc_cal_00, 01, 10, 11 take
6,144, 2,048, 2,048, 2,048 shots. Then at the minimum and at 1.20 Å
take ZZ 7,168, XX 5,120, ZX 1,024, XZ 1,024 shots each. This totals
40,960. Nominal planning time 16.336 or 18.336 QPU s for one or two
subjobs. At 2 s overhead per subjob the per-shot bound must be strictly
below 439.453125 or 390.625 µs respectively. The operator must enforce
the cap independently and reject unknown splitting or timing. Even a
verified cost estimate could not cure this failed offline gate.

### Evidence

Replay checked all 20,971,520 ordered two-bit words including calibration,
reconstructed the 6,144 histograms and reproduced every saved score.
An independent block-covariance calculation agreed within 1e−11 on the
energy, each Pauli and witness SEMs. The command record contains that
check and the first complete synthetic job. Hashes of the three full
synthetic streams, including final LF, are

    memory.txt  d2a9321a0d9928462e33d7fcda0538aded3128a2a792a9b591419da59da80456
    counts.txt  99476f0f580866ec6e58a75c0864064101feab028f3ff88287c2c37a0c2de646
    scores.txt  81b03e9e1611ba22687787fc1d45aac33a1f8f56c3647132ee5b18094cce26af

Raw memory lines give trial index, PUB name and concatenated two-bit
words in shot order. Counts lines give trial index, name and counts in
00,01,10,11 order. Scores lines use the index, Point records and failure
tuple. The real-device requirement to archive original bit arrays and
calibration with hashes remains in force.

## Molecular result

Use the [contract](../docs/contracts/CONTRACT_QuantumHeH_v0.1.md) for the
equations and [registered protocol](2026-12-29_quantum_heh_REGISTRATION.md)
for pass criteria. Ground energies in this note include the fixed nuclear
repulsion exactly once. The interaction energy subtracts the same-basis
isolated helium limit −2.807783957540 Eh. At 20 Å the residual is
4.44×10⁻¹⁶ Eh. This only checks internal dissociation consistency.

| R (Å) | FCI (Eh) | V (eV) | Concurrence |
|---:|---:|---:|---:|
| 0.400000 | −2.372301837914 | +11.850072 | 0.095577 |
| 0.500000 | −2.640714591136 | +4.546189 | 0.109111 |
| 0.600000 | −2.770009378307 | +1.027899 | 0.120740 |
| 0.700000 | −2.830482959258 | −0.617671 | 0.128963 |
| 0.774300 | −2.851467686281 | −1.188695 | 0.132159 |
| 0.800000 | −2.855708627308 | −1.304097 | 0.132618 |
| 0.900000 | −2.862617578805 | −1.492099 | 0.131097 |
| 0.913522 | −2.862694867178 | −1.494202 | 0.130487 |
| 1.000000 | −2.860205122543 | −1.426453 | 0.124408 |
| 1.200000 | −2.845425337793 | −1.024274 | 0.098866 |
| 1.400000 | −2.830489063350 | −0.617837 | 0.066916 |
| 1.700000 | −2.816589831197 | −0.239620 | 0.028992 |
| 2.000000 | −2.810780099118 | −0.081529 | 0.010259 |
| 3.000000 | −2.807834895538 | −0.001386 | 0.000162 |

The independent PySCF run covered the 13 fixed distances, the refined
minimum 0.91352191094 Å and its six-decimal device coordinate. The last
two are close, so the fixed grid alone supplies 13 separated comparisons.
Maximum absolute errors over all 15 in atomic units were 2.23e−16 for S,
3.31e−14 for h, 2.73e−15 for all AO ERIs, zero for nuclear energy, 2.58e−14
for RHF and 1.18e−13 across all 60 FCI roots (bounds rounded upward).
Matrix reconstruction, spin exchange and analytic one-CX state errors
were each below 9e−16. This agreement validates the calculation inside
the chosen basis.

### Why retain the second qubit

In the chosen RHF orbital convention the two Hamiltonians in Eh are

| Term | 0.913522 Å | 1.200000 Å |
|---|---:|---:|
| II | −1.935120591695 | −2.052485521860 |
| ZI and IZ, each | −0.519856308733 | −0.486245520371 |
| ZZ | +0.120556574507 | +0.183879243465 |
| XX | +0.128922612568 | +0.087808485919 |
| IX and XI, each | +0.115199407154 | +0.120906631272 |
| ZX and XZ, each | −0.115199407154 | −0.120906631272 |

The 11-to-each-single coupling is 0.230399 or 0.241813 Eh. The smallest
singular values of [e,He,H²e] are 0.009501 and 0.006391. Both ranks are
three. The two smallest singular values of the common singlet commutator
map in the symmetric orthogonal frame are 0.14377 and 5.97e−17. Only
the scalar survives. The RHF-to-FCI changes are −8.41823 and −4.32802
mEh. Spin-encoded concurrence excludes a product preparation, even after
local rotations. The faithful singlet representation needs two qubits
under this symmetry reduction. A generic two-qubit H₂ smoke test would
not establish this dimension claim.

| R (Å) | Ry on q0 before CX | Ry on each after CX | ideal ZZ−XX |
|---:|---:|---:|---:|
| 0.913522 | −0.130859702697 | +0.030168346039 | 1.12842939 |
| 1.200000 | −0.099027389303 | +0.032588362890 | 1.09653245 |

These are rounded radians. Use the code to generate the exact payload.
FCI supplies the angles. The device test asks whether a prepared state
can be measured accurately. It performs no optimization or bond dynamics.

## Comparison with spectroscopy

The first two references are parameters inferred from a spectroscopic
fit [1,2]. The final three are laboratory transitions [3,4]. For ⁴He¹H⁺,
indices are (v,J). The errors below are (model/reference−1)×100.

| Quantity | STO-3G | Reference | Error |
|---|---:|---:|---:|
| Equilibrium R (Å) | 0.913522 | 0.7743 | +17.98% |
| Electronic De (cm⁻¹) | 12051.55 | 16456.24 | −26.77% |
| (0,0) → (0,1) (cm⁻¹) | 48.4612 | 67.05250 | −27.73% |
| R(0), (0,0) → (1,1) (cm⁻¹) | 2531.9634 | 2972.57424 | −14.82% |
| P(1), (0,1) → (1,0) (cm⁻¹) | 2438.6265 | 2843.90566 | −14.25% |

De is the depth before zero-point energy. It is 1.49420 versus 2.04031 eV.
For the lines use measured 2010.183312(8) GHz, 89115533.66(1.38) MHz
and 85258146.86(0.35) MHz respectively, with the latter two parentheses
giving absolute MHz uncertainties. Divide MHz by 29979.2458. The nuclear
calculation solves the reduced radial equation with a three-point kinetic
operator, V_BO + J(J+1)/(2μR²), μ=1466.89860356 electron masses and
Dirichlet endpoints at 0.1 and 4 Å. All four levels are bound. Use
(4ν₀.₀₀₁−ν₀.₀₀₂)/3 with steps in Å. Halving the step changes the lines by
at most 0.051 cm⁻¹ and extending the outer wall to 6 Å shifts the fine
results by less than 5e−9 cm⁻¹. These are numerical sensitivity checks,
not bounds on basis or physical error. The model omits finite-nuclear-mass
electronic corrections, relativistic and radiative corrections. The lab
frequencies are not harmonic constants.

### Implications for ReactiveMD

The current reactive_md package has H and O codes and H-H, O-H, O-O
tables with a two-angstrom maximum range. A helium center, a proton
and a neutral H are distinct chemical entities. Relabeling O or using
H-H would give incorrect masses, valences and energy. A direct residual
against a current HeH⁺ pair law is undefined.

A supplementary comparison to Pachucki [5, Table II] uses separately
zeroed He + H⁺ limits. These are theory benchmarks, separate from the
predeclared tests and experimental rows. No parameter is fitted.

| R (a₀) | R (Å) | accurate BO (eV) | STO-3G (eV) |
|---:|---:|---:|---:|
| 1.10 | 0.58209 | −1.01263 | +1.48281 |
| 1.46 | 0.77260 | −2.04037 | −1.17979 |
| 1.60 | 0.84668 | −1.97464 | −1.43562 |
| 2.00 | 1.05835 | −1.44468 | −1.32836 |
| 2.50 | 1.32294 | −0.79887 | −0.76213 |
| 3.80 | 2.01087 | −0.13687 | −0.07829 |
| 6.00 | 3.17506 | −0.01606 | −0.00063 |
| 10.0 | 5.29177 | −0.00193 | ≈0 |

At 1.10 bohr even the sign of V relative to dissociation is wrong.
The compressed-side error exceeds 2 eV. Curvature near the accurate
minimum by a centered 0.01-bohr difference at 1.46 bohr is about
31.16 eV/Å². STO-3G gives 22.26 eV/Å² at its own minimum. For a local
Morse model, a=√(k/2De) would be roughly 2.76 versus 2.73 Å⁻¹.
Their apparent similarity hides errors in depth and stiffness.

A credible extension would need the following work.

1. Version the species, integer masses, charge and electron-count
   conventions, pair lookup, valence and census. Preserve charge +1,
   total nuclei, energy and vector momentum through every accepted
   interaction. A mass or charge change cannot be implicit in a bond flag.
2. Tabulate an accurate potential and consistent force with the correct
   asymptote. Check finite differences, turning points, absence of false
   outer wells, spectra and scattering after integer quantization. Measure
   the largest force and timestep error on the repulsive wall. The
   high-accuracy table is a better independent reference than STO-3G.
3. Test radial support and the switch explicitly. At 2.01 Å the accurate
   interaction is still −0.137 eV. The long-range ion-induced-dipole
   interaction approaches −α_He/(2R⁴) in atomic units [6]. An isolated
   single 1s orbital lacks the p response needed for that polarization.
   A bigger local cell covering a validated finite cutoff or a separate
   local field update would need an explicit tail-error budget. Keep all
   reads within the cell and its 26 neighbors.
4. A positive-energy incoming pair on a conservative two-body surface
   cannot lose energy to become a stable bound molecule. Model radiative
   association [7] with photon energy and recoil or a local third body
   carrying away excess energy and momentum. Use deterministic integer
   or rational receipts and record any sampling seed. Test forward and
   reverse processes, bound-state residence and conservation. This
   potential alone supplies neither a rate nor a capture mechanism.

## Verification and reproduction

The tested stack was CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0,
PySCF 2.15.1, Qiskit 2.6.3, Aer 0.18.4, qiskit-ibm-runtime 0.53.0,
pytest 9.2.0, Ruff 0.17.8 and mypy 2.5.0. Use dev, fast, chem-audit and
hardware-plan extras with these versions, plus the two checking tools.
The archive with the relay briefs had SHA-256
b2611b149e1e69875db2fcbce40cab92af987ee5b929933b482e1a77ec012955.
After a verified-TLS clone failure we used the pinned GitHub ZIP. The
commit added relay briefs only. For the local checks we extracted the
relevant source and tests excluding the prohibited paths. No change to
the earlier registrations or measured results. No IBM service or account.

From the repository root, with a new directory name for each replay

    export PYTHONPATH=src MYPYPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
    export RAYON_NUM_THREADS=1 QISKIT_PARALLEL=FALSE
    sha256sum runs/2026-12-29_quantum_heh_REGISTRATION.md
    python3 scripts/audit_heh.py
    python3 -m simtheory.quantum.heh_draft vc_evidence
    python3 -m pytest -q tests/test_heh.py tests/test_h2_curve.py
    python3 scripts/mutate_heh.py
    ruff check src/simtheory/quantum/h2_curve.py src/simtheory/quantum/h2_draft.py src/simtheory/quantum/heh_draft.py scripts/audit_heh.py tests/test_heh.py scripts/mutate_heh.py
    python3 -m mypy src/simtheory/quantum/h2_curve.py src/simtheory/quantum/h2_draft.py src/simtheory/quantum/heh_draft.py scripts/audit_heh.py tests/test_heh.py scripts/mutate_heh.py

The final run passed 61 targeted tests, Ruff and mypy on six Python
files, and 23/23 distinct behavioral mutants. The mutation driver runs
the unchanged targeted controls before injecting single changes into
fresh in-memory modules. Only assertion failures originating in the
tests qualify. The full repository suite was outside this run.

Initial lint and type checks found a stale diagnostic reference to
noise in TC after factoring out its pinned simulator. The print now
uses sim.options.noise_model.noise_instructions. TC's 22 circuits and
VC's 12 both compiled against the packaged target following that fix.
The VC simulation started with the earlier TC diagnostic still in the
file. That print belongs only to TC's generator, which the VC forecast
never calls. The snapshot factory, VC logic and protocol did not change.
The first combined type check also found the same audit script imported
under two module names. The final test now checks PySCF directly via
a second FCI API and the ordinary mypy invocation passes. All initial
outputs are retained in the handoff.

The analysis is specific to the packaged noise model. The first-trial
record and full-stream checksums make the synthetic run auditable. Raw
synthetic streams are regenerated into the specified local directory.
Any future real job needs independently archived raw data, calibration
and manifest as specified in the registration. No simulated record can
serve as a hardware receipt.

## Sources consulted

[1] Coxon and Hajigeorgiou, J. Mol. Spectrosc. 193, 306–318 (1999).
Ground-state potential and breakdown functions from 166 transitions.
https://doi.org/10.1006/jmsp.1998.7740
https://pubmed.ncbi.nlm.nih.gov/9920707/

[2] Montes de Oca-Estévez and Prosmiti, Front. Chem. 9, 664693 (2021).
Table 3, HeH⁺ experimental row attributed to [1]. Source of the two
tabulated fit values used here.
https://www.frontiersin.org/journals/chemistry/articles/10.3389/fchem.2021.664693/full

[3] Asvany et al., Phys. Chem. Chem. Phys. 28, 4662–4667 (2026).
Ground rotational line in the abstract.
https://doi.org/10.1039/D5CP04689K
https://pubmed.ncbi.nlm.nih.gov/41631536/

[4] Perry et al., J. Chem. Phys. 141, 101101 (2014).
Table I, measured P(1) and R(0) in MHz.
https://doi.org/10.1063/1.4895505
https://bjm.scs.illinois.edu/papers/Perry2014.pdf

[5] Pachucki, Phys. Rev. A 85, 042511 (2012). High-precision
Born-Oppenheimer interaction energies, Table II (distances in bohr).
https://doi.org/10.1103/PhysRevA.85.042511
https://arxiv.org/pdf/1203.3927

[6] Miyake et al., ApJ 735, 21 (2011), §2.1, ion-neutral asymptote.
https://doi.org/10.1088/0004-637X/735/1/21

[7] Zygelman, Stancil and Dalgarno, ApJ 508, 151 (1998).
Radiative association of He and H⁺.
https://doi.org/10.1086/306399

[8] NIST, 2022 CODATA recommended values. Nuclear masses, Bohr
radius, Rydberg and energy conversions. Use 1 Eh = 219474.63136314 cm⁻¹.
https://physics.nist.gov/cuu/pdf/all.pdf

Repository context includes the SD contract, TC run and registration,
Gemini UK review of 2026-12-29, and src/simtheory/contracts/reactive_md/.
The device pair and planning overhead follow TC. Their use here makes no
claim about a present-day machine or provider policy.
