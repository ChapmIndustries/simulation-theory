# VC | QuantumHeH v0.1 | prospective offline tests and conditional device plan

2026-12-29. Base f3c79cc, relay archive 12ea57aa9102a60d2353cf2383f063444835371d.
Hash this UTF-8 file including final LF, before model evaluation, tests,
compilation or forecasting. This is a local ordering record. Prior information
includes SD/TC, Gemini UK, published spectroscopy, STO-3G basis metadata and
software availability. Preserve misses and incomplete runs. No live service,
account, submission or ledger transition. No tuning from synthetic outcomes.

## Chemistry gate

HeH+, two electrons in two 1s STO-3G functions, He at 0, H at R, charges
2 and 1. Compare own normalized AO S, kinetic plus attraction h, all 16
chemist ERIs, nuclear repulsion and four sorted total (1,1) spin-sector
roots to PySCF 2.15.1 using its library basis and geometry in bohr. Limit
1e-8 absolute per entry (atomic units). Fixed R in angstroms

    0.40 0.50 0.60 0.70 0.7743 0.80 0.90 1.00 1.20 1.40 1.70 2.00 3.00

Also check the model minimum. Find it by lowest hundredth-A grid energy
over [0.4,3], refine in the neighboring bracket to <1e-7 A. Require interior
bound minimum relative to isolated He + proton in the same basis, and
absolute residual <1e-7 Eh at 20 A. The two hardware geometries in order
are this model re rounded to 6 decimals in A (nearest, ties even) and 1.20 A.
Check those too. Empirical re, De and 4HeH+ line comparisons are descriptive.
Use a reduced radial equation with nuclear masses, report box/grid sensitivity.
No fitting or feed into the force law.

Symmetric orthogonalization then a common real orbital rotation minimizing
the closed-shell product energy (RHF). Eliminate two spin-block parities.
Use alpha choice q0, beta q1. Report the full 4x4 matrix via Pauli labels
q1 q0. Include all I,X,Z products, signs and nuclear constant. Check matrix
reconstruction, singlet ground state and real one-CX state preparation
(up to sign, 1e-10 absolute) over the fixed grid and device points. At both
device points require concurrence >1e-5 and rank 3 of [e,He,H²e] at
absolute SVD threshold 1e-8 in atomic units, e=RHF determinant. Also test
the stacked commutator map on 3x3 singlet matrices at the two points in
the fixed Lowdin convention for rank 8 at 1e-8. This tests the absence
of a shared nontrivial projector. No assertion about arbitrary nonlocal
or solution-dependent encodings. Require ideal probability errors <=1e-10
for all logical and compiled PUBs and reconstructed ideal energy errors
<=1e-10 Eh. Require targeted pytest, Ruff, mypy and >=12 distinct semantic
mutations killed by behavioral assertions. Infrastructure failures do not count.

## Fixed payload

One ordinary SamplerV2 job, exactly 12 PUBs. Retain TC's ibm_fez layout
136 (q0), 143 (q1), level 0, transpiler seed 29, num_processes=1, no routing,
only these wires, terminal qi -> c[i], single register c, initialize 00 each
shot. No extra circuits, dynamical decoupling, twirling, provider mitigation,
postselection or retries. No geometry, pair or shot reselection.

- First vc_cal_00, vc_cal_01, vc_cal_10, vc_cal_11 in order. Apply X on
  set bits then measure Z. Use 6144,2048,2048,2048 shots respectively.
- Then vc_j_B for j=0,1 in order and B=ZZ,XX,ZX,XZ fastest, respectively
  7168,5120,1024,1024 shots per j. Use full classical ground-state
  coefficients in RHF orbitals. Diagonalize the symmetric real coefficient
  matrix by a proper rotation U(phi), largest absolute eigenvalue d0
  positive by global phase, first eigenvector oriented toward orbital 0.
  Prepare Ry(2 atan2(d1,d0)) on q0, CX(0,1), Ry(2 phi) on both qubits,
  barrier then H on each X axis. Exactly one compiled CZ per science
  circuit, zero in calibrations. No parameter search on device.

Total 40960 shots including calibration. Bound QPU seconds by
n*max(2,overhead_s)+40960*max(350,shot_us)/1e6, n=1 or 2 subjobs only.
Nominal 16.336 or 18.336. Include reset, gates, readout and repetition in
the verified upper bound. Abort if bound >=20, timing/splitting unknown,
no enforceable cap, offline gate misses, or any preflight check fails.
Require functioning pair and gates, CZ error <=0.01, each readout <=0.02
and SX <=0.002 from dated calibration. Missing metadata stops execution.
This text confers no permission. No live work in VC.

Before any permitted future data, externally timestamp the reviewed
registration, code, versions, source and compiled QPY hashes, approval,
target/calibration snapshot, layout, names, actual per-PUB shots and
options and timing proof. Archive every attempt, job ID, usage, raw result,
ordered raw bitstrings including calibration, observed histograms, A,
mitigation code, signed estimates, uncertainties and verdict with SHA-256.
Verify provenance and hashes independently before scoring. Any mismatch,
duplicate, incomplete, wrong order, extra registers, invalid words or
noninteger (including bool), negative or wrong shot counts means INVALID.
No job means UNRUN. Numerical routines cannot authenticate a record.

## One scoring rule for hardware and each simulated job

Outcome order 00,01,10,11. Fill absent words with zero after validation.
Use calibration frequencies as columns of A. Fail if a diagonal <0.90 or
2-norm condition >2. Solve p_g=A^-1 f_g for each measured distribution.
Do not clip. For ZZ take ZI,IZ,ZZ. For XX take XX. For ZX take IX,ZX.
For XZ take XI,XZ. Use bit signs (-1)^b and products, include II exactly.
Compare to lowest total FCI/STO-3G energy at the matching coordinate.
Add trusted-axis entanglement witness W=ZZ-XX, separable bound 1.

For any linear outcome functional sum_g h_g^T p_g use the plug-in
first-order standard error. Define q_g=A^-T h_g, d_j=sum_g p_g[j] q_g,
C(f,N)=(diag(f)-ff^T)/(N-1). Variance is sum_g q_g^T C(f_g,N_g) q_g
plus sum_j d_j^T C(A[:,j],N_j) d_j. Use whole grouped weights and
one shared calibration, including for W. No independence between terms
in a PUB. No joint coverage or systematic-error guarantee.

PASS iff valid, calibration accepted, all quantities finite and at BOTH points

- absolute mitigated error <=0.0016 Eh and energy SEM <=0.0005 Eh,
- all eight mitigated nonidentity |P| <=1+3 SEM(P),
- W-3 SEM(W)>1. Raw W and raw energies are diagnostics only.

Any failed numerical condition on valid data is FAIL. Report overlapping
misses, signed error, SEM and witness summaries. As a diagnostic only,
give ideal independent shot-noise floors for these four groups under the
fixed design and optimal reallocation with perfect calibration. Do not
change the thresholds or promote a partial pass.

## Registered forecast

Use qiskit 2.6.3, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.53.0, numpy 2.3.5.
Bundled FakeFez only. No refresh. Check conf_fez.json and props_fez.json

    74e356537d86a2d6ca057a954556e5d140f2aeeca6c447a71a5710af6d45093f
    7657d388bba0530c0c3cb7ebbb55d4f66c7cf5d21f81e55b4f97aaaf804b8693

Use AerSimulator density_matrix, default NoiseModel.from_backend(fake)
including readout and gate errors, truncation on, max_parallel_threads=1.
512 synthetic records in 32 batches of 16. Within each batch, ascending
distinct shots, repeat the matching compiled circuits in PUB order 16
times, seed_simulator=29100000+10000*batch+group (both zero based).
Record memory. Hash ordered raw words and counts including calibration.
Score all trials with their own calibration. No replacement. Report the
two-sided Wilson 95% interval with z=1.95996398454. Require lower endpoint
>=0.90 for offline qualification in addition to all chemistry and software
gates. Any observed miss of a required gate gives offline FAIL. Missing
evidence alone means INCONCLUSIVE. Both require HOLD. Even PASS would
only permit review. No claim of current hardware performance or advantage.
