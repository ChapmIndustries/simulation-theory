# TC | QuantumH2 v0.2 | 2026-12-29 | offline registration and fixed hardware protocol

Base ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db. Hash these UTF-8 bytes,
including the final LF, before any TC calculation, circuit test or scoring.
Local order only. The SD results, dependency availability, source text and
packaged device metadata are prior information. Preserve first outcomes,
including misses. A later hardware operator must externally freeze the
identical text and a physical manifest before data. This file grants no
access or submission authority. No provider query or account in TC.

## Model and independent checks

Use the existing normalized H STO-3G integrals in h2_curve.py, including
1/R once, and the conversions and assumptions of CONTRACT_QuantumH2_v0.1.
No ledger transition, parameter change or quantum input to consensus.
For spin order (gα,uα,gβ,uβ), fix odd α and even total particle parity,
use b0=n(uα), b1=n(uβ), and write strings as b1 b0. In Eh, for SD values
i,z,x,triplet and D=triplet+x use the named spin-parity encoding

    H2 = (i+D)/2 II + z/2 (ZI+IZ) + (i-D)/2 ZZ + x XX.

Prepare Ry(theta) on q0 then CX(0,1) from 00. Test both eigenvalues of
the 00,11 block against the SD matrix, the 01,10 roots against triplet
and triplet+2x, and the paired state at atan2(-x,-z) against the SD
ground energy. Absolute error <=1e-11 Eh on every SD GRID point in Å
(0.4, 0.5, 0.6, 0.7, 0.74144, 0.8, 0.9, 1.1, 1.4, 1.7, 2, 3).
Compare all four ordered roots to a separate PySCF STO-3G (1,1) FCI
in bohr within 1e-8 Eh. Verify all scheduled logical and compiled
probabilities to 1e-11 absolute, including calibrations. Use 1e-11 Eh
for scheduled ideal energy contractions. Require targeted pytest, ruff,
mypy and >=12 distinct TC semantic mutants killed by behavioral assertions.
No syntax errors, import failures, skips or timeouts count as kills.

## One fixed physical design

Only ibm_fez, q0 on 136 and q1 on 143. Chosen using bundled FakeFez
metadata before evaluating TC. Among operational a<b CZ edges with both
endpoints operational, minimize 2*err(CZ)+sum of readout and SX errors
on both qubits, then (a,b). No reselection. Use Qiskit 2.6.3, level 0,
initial layout [136,143], seed 29, num_processes=1. Require one physical
CZ in each science circuit, none in calibrations, no routing, no extra
active wire and terminal measurements qi -> c[i], one register c.
Verify target support and ideal probabilities after removing idle wires.
Separate preparation from basis changes with a barrier. X analysis
applies H to both qubits. Z has no analysis rotation.

One ordinary SamplerV2 job, 22 PUBs. Initialize each shot in 00.
No twirling, decoupling, provider mitigation, extra circuits or retries.
In order, first prepare 00,01,10,11 via X on each set bit and measure Z,
named tc_cal_00 through tc_cal_11 with 4096,2048,2048,2048 shots.
Then use the Cartesian product in this order, with basis fastest.

    j    R (Å)               0.50, 0.74144, 1.40
    k    theta (radians)     -0.65, -0.226152585255770, +0.25
    b    basis               Z, X

Zero-based name tc_j_k_b with the indices and letter substituted.
Cell (1,1) is the sole primary, with 10240 Z and 8192 X shots.
Use 768 shots per remaining PUB. No angle fitting or noisy minimization.
The 40960 executions include every calibration and cost 16.336 s under
the SD planning estimate (2 s/sub-job + 350 µs/execution), 18.336 s
for two sub-jobs. Permit at most two and require a verified total below
20 QPU seconds. Use the greater of the planning figures and conservative
actual bounds on overhead per sub-job and shot time including reset,
gates, measurement and repetition delay. A nominal estimate cannot
guarantee billing. Abort if the cap cannot be enforced, timing/splitting
is unknown, the target or pair is unavailable or any check fails.

Before later approved execution, archive this digest, reviewed source
hashes, dated live target and calibration, compiled QPY bytes and hashes,
versions, layout, per-PUB shots, options, timing proof and approval in
a signed or externally timestamped manifest. Require operational wires
and gates, CZ error <=0.01, each readout error <=0.02, SX error <=0.002.
Missing or worse metadata stops the attempt. Log all attempts. Preserve
job ID, original result, bit arrays, actual usage and metadata. One job
only. No job means UNRUN. Reject unauthorized, duplicated, incomplete,
misordered or mismatched records as INVALID before numerical scoring.
The numerical helper cannot establish provenance.

## Frozen hardware score

Accept complete integer counts in order 00,01,10,11, zero-fill missing
outcomes only after checking shot totals. Reject negatives, booleans,
unknown keys, extra registers and wrong names or totals. Divide each row
by its shots. Put the four observed calibration distributions in columns
of A in preparation order. Require min diagonal >=0.90 and condition
number in the 2-norm <=2. A poor calibration on valid data counts as
FAIL. Solve A p = f for every science row. Keep signed weights, all
outcomes and the entire identity term. No clipping or parity filtering.

Compute ZI, IZ and ZZ from Z, XX from X using eigenvalues (-1)^bit or
their products. Contract the full H2. Compare the primary against the
lowest eigenvalue of the SD matrix at 0.74144 Å. Use W=ZZ-XX.
For a product state z1*z0-x1*x0 <= 1 by Cauchy-Schwarz on the local
Bloch vectors. Convexity extends this to separable mixtures. ZZ alone
admits 00. This is a trusted-measurement witness assuming stable local
axes, common preparation across bases and adequate readout correction.

Bootstrap the four calibration rows then primary Z and X in that order.
Reset NumPy 2.3.5 Generator(PCG64(122902)) once per record. For each
row draw 3999 independent multinomials with the original shots and
empirical probabilities, in one vectorized call. Pair draws by ordinal.
Rebuild and validate A for each draw and use the same A for both bases.
Any unusable draw fails the gate. Use one-based sorted ranks 50 and 3950
for lower and upper bounds. Four one-sided tails of nominal size 0.0125
give approximate simultaneous 95% percentile bounds for two energy
tails, one ZZ and one W tail. No claim of exact coverage or protection
against systematic error. The other angles and radii are fixed checks.

PASS requires every condition, otherwise FAIL on valid data.

- Point and both energy interval endpoints within 0.020 Eh inclusive of
  the primary reference. This tests the device at coarse resolution.
- Point and lower bound strictly above 0.90 for mitigated ZZ and 1.05
  for mitigated W. Also require unmitigated primary W strictly above 1.
- Each of nine point energies within 0.090 Eh inclusive of its own ideal
  i+z*cos(theta)+x*sin(theta). The primary must be strictly below both
  angle neighbors at fixed R and both radius neighbors at fixed theta.

## Offline forecast and decision

Use the bundled qiskit-ibm-runtime 0.53.0 FakeFez only, no refresh.
Expected snapshot hashes for conf_fez.json and props_fez.json respectively

    74e356537d86a2d6ca057a954556e5d140f2aeeca6c447a71a5710af6d45093f
    7657d388bba0530c0c3cb7ebbb55d4f66c7cf5d21f81e55b4f97aaaf804b8693

Use qiskit-aer 0.18.4 AerSimulator density_matrix with the default
NoiseModel.from_backend(fake), gate and readout errors enabled, single
thread. Run the actual compiled circuits for 512 synthetic jobs in 32
batches of 16. Within each batch iterate distinct shot counts in ascending
order, repeat the matching PUBs in original order for each of 16 trials,
and use seed_simulator=29000000+10000*batch+group (both zero based).
Score every trial by the identical rule, including fresh calibrations.
Report pass count/512 and a two-sided Wilson interval (z=1.95996398454).
Count calibration failures as misses. Missing simulation records make
the forecast incomplete. Do not replace trials. This tests the supplied
stationary noise model, excluding drift, correlated faults beyond the
model and unmodeled state preparation or readout errors.

Forecast qualifies only if the Wilson lower endpoint is >=0.90. Offline
PASS requires that forecast and all model and software checks. A measured
miss is FAIL, missing evidence alone is INCONCLUSIVE. Hold hardware for
either. An offline pass allows separate review only. It does not establish
the current machine's performance, chemical accuracy, molecular dynamics,
or quantum advantage.
