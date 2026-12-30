# XC | WE-AB-3 v1 | Can the detector distinguish the direction of a quarter-turn?

Frozen 2026-12-30, base 0cdfbb2adf578732ce10f5bca0122b088dcb7d5a.
Record the SHA-256 of these bytes (UTF-8, LF including final LF) before
any new walk evaluation, compilation or sampling. No launch authority.
WE-AB-1 already tested X at 0 and pi, plus single-arm and readout controls.
Its reported hardware record and the old FakeFez counts are prior evidence.
This separate test adds sign sensitivity, a four-point interference curve
and a displaced field. It leaves both previous registrations intact.

## Physical input and observable

Use CONTRACT_QuantumWalk_v0.2, TC-AB-1 geometry and charge +1. Freeze
a periodic 12 by 10 LatticeEM vacuum at EM tick 0, bz[4][4]=f and
bz[4][8]=-f. Only for Outside move the positive face to bz[4][9].
Form Links.from_em. Audit all curls, the two oriented arms, zero raw
incident electric and magnetic fields on the perimeter and exits, and
the unchanged EM root. Start (E,N,W,S)=(u,v,0,0) at (2,2). Apply the
contract's local mixer at ticks 1 and 9 and swap E,N at (6,2),(2,6)
at tick 5. Other routes and coins are identity. Use Gaussian integers
and require total weight (|u|²+|v|²) times 2 to the number of mixes
at each tick. Audit covariance under chi(x,y)=xy+2x+y+1 mod 4.
No changes to the ledger, contract, stored state or EM evolution.

East then north and north then east each take eight hops to (6,6).
Let F be the difference of the two sums of oriented hop exponents mod 4.
At tick 9 D+ at (7,6) and D- at (6,7) have probabilities proportional
to |(u-v) ± (u+v)i^F|². X=(1,0), Y=(1,-i), K=(1+i,-i), single=(1,1).
K is the primary four-point curve. The signed Y comparison checks the
orientation with maximal contrast. Inverting the phase leaves X0 and
Xpi unchanged but interchanges Y1/Y3 and K1/K3.

## One batch and predictions

In this order use 12 scalar SamplerV2 PUBs, 3072 classified shots
each. One bit per shot, register c, wire 0 to bit 0, D+ is 0. Use
all shots, no correction, exclusions, alternate seeds, pooling or fits.
The frozen forecast is the symmetric assignment channel of FakeFez
wire 0 from props_fez.json, e=0.011474609375. For ideal p predict
3072 [e+(1-2e)p] zeros. Ones are 3072 minus that number. The full
Aer rehearsal additionally includes native gate noise and relaxation.
The forecast deliberately omits those, drift and asymmetric assignment.

| Case | Input | f | ideal zeros | FakeFez mean zeros |
|---|---|---:|---:|---:|
| X0 | X | 0 | 3072 | 3036.75 |
| Xpi | X | 2 | 0 | 35.25 |
| single0 | single | 0 | 1536 | 1536 |
| Outside | X | 2 | 3072 | 3036.75 |
| Y1 | Y | 1 | 3072 | 3036.75 |
| Y3 | Y | 3 | 0 | 35.25 |
| K0 | K | 0 | 2048 | 2036.25 |
| K1 | K | 1 | 2560 | 2536.5 |
| K2 | K | 2 | 1024 | 1035.75 |
| K3 | K | 3 | 512 | 535.5 |
| all0 | prepare zero | 0 | 3072 | 3036.75 |
| all1 | prepare one | 0 | 0 | 35.25 |

Use QuantumCircuit(1,1), default registers. X has no preparation.
For single apply H, for Y apply H then Sdg, for K apply
Ry(2 atan(1/sqrt(2))) then Rz(-3 pi/4). End each nonempty preparation
with a barrier. Then use gauge_walk_hw.fringe on the actual links
with its single flag false, namely H, barrier, S^(-F) as I (omit),
Sdg, Z or S in F order, barrier, X, H, measure. Readout cases are
measure alone and X then measure. No entanglers. Never use predicted
counts to select phases or gates. Require identical X0/Outside exports
and different EM roots. Their difference tests repeatability only.

Pin CPython 3.12, numpy 2.3.5, qiskit 2.6.3, qiskit-aer 0.18.4,
qiskit-ibm-runtime 0.53.0, qiskit-qasm3-import 0.6.0. FakeFez config
and properties SHA-256 in order
74e356537d86a2d6ca057a954556e5d140f2aeeca6c447a71a5710af6d45093f
7657d388bba0530c0c3cb7ebbb55d4f66c7cf5d21f81e55b4f97aaaf804b8693.
Never refresh the snapshot. Use initial_layout=[0], optimization 0,
routing none, transpiler seed 11. Preserve both qasm3.dumps exports
with LF and SHA-256. Pin the first audited ordered manifest (compact
JSON array of [case, logical hash, native hash, 3072] rows) in the
module before sampling. Require same live exports and no operations
on any other wire. Audit logical, native and both QASM round trips
against the integer targets to absolute probability error <=1e-9.

## Gate

For every row let k be the zero count, n=3072, z=7/2. Form the
two-sided Wilson score interval for p. The endpoints are
(2k+z² ± z sqrt(z²+4k(n-k)/n)) / (2(n+z²)).
Define L by flooring the lower endpoint to multiples of 10^-9 and
U by ceiling the upper to the same grid. Use exact integer arithmetic
for these directed roundings and rational comparisons. Require every
following inequality strictly. No rounding of displayed decimals
enters a decision.

* For each row L > p_ideal - 0.10 and U < p_ideal + 0.10.
* L(X0)-U(Xpi) > 0.80 and L(Y1)-U(Y3) > 0.80.
* max(U(X0)-L(Outside), U(Outside)-L(X0)) < 0.10.
* In order K1, K0, K2, K3 every adjacent lower minus next upper
  must exceed 0.05. Additionally L(K1)-U(K3) > 0.50 and
  L(K0)-U(K2) > 0.20.

Predict PASS. Report all counts, intervals, contrasts and slacks.
Report maximum absolute count departure from the means descriptively.
Intervals are marginal score intervals with nominal normal coverage
about 99.95% each under independent stationary shots. They give a
conservative comparison rule, no exact simultaneous coverage promise.
A complete miss on any gate means FAIL. Missing, conflicting or
malformed evidence is INVALID. A pending charge or return means HOLD.
Report failures. No retuning, partial credit, rescue or replacement.

## Local qualification and time

Run one ordered AerSimulator.from_backend(FakeFez()) batch, standard
noise model, method density_matrix, memory=True, seed_simulator
20261230, max_parallel_threads=1. Also run the same compiled batch
in ideal Aer with the same seed and settings except no noise. Both
must pass. Save all ordered words, histograms, exports and decisions.
Require byte-identical replay in a fresh process. Replays are checks,
not additional trials. No cloud dry run. Zero QPU seconds locally.

Use ibm_fez only, one job, one subjob, no sessions. Baseline 2 s +
36864 × 350 µs = 14.9024 s. Check default repetition delay + serial
reset, all non-barrier gates and measurement for each circuit on this
target. Require each inclusive sum <=400 µs. Reject missing or invalid
timings. Budget at most 4 s total overhead and the full 400 µs on
every shot. Conditional upper bound 4 + 36864 × 0.0004 = 18.7456 s.
Set max_execution_time=19 s. Require positive final usage <=19 s,
treat an overrun as INVALID. A service timer can lag. This planning
bound depends on the overhead, shot and split limits. If a physical
ceiling below 20 s cannot be assured independently, do not submit.

## One attempt

Use the reviewed clean tracked Git release and an independently
witnessed registration and local PASS. Require explicit authorization
for this attempt on the designated machine and QISKIT_IBM_TOKEN only
as credential. Require active operational real Heron r2+ ibm_fez,
fresh offset-aware calibration no older than 24 h, operational wire
0, fault checks, sufficient batch capacity and at least 20 s available
on the bound billing instance and in the project. Check before intent
and again before submission. Stop on material drift. Initialize
qubits, classified output, default repetition delay, no twirling,
decoupling or mitigation. Keep recoverable inputs, private false.

Before sending reserve ~/.simtheory/WE-AB-3 exclusively, persist
the intent including release, snapshot of live properties, instance
digest, options, timing and exact circuits, and require typed approval
bound to the witnessed SHA-256. No second reservation even after
crash, rejection or timeout. Disable submission transport retries and
redirects. Make exactly one server_side.SamplerV2.run call, save and
witness the job ID immediately. Preserve the journal forever. Reconcile
uncertain submission against provider history. Only read-only recovery
of the same witnessed job and intent is allowed. Require matching
backend, sampler, instance, ordered inputs, shots, DONE, final charge
and complete one-bit raw data. Preserve earlier reads. Verify scores
offline. A local journal cannot prove provenance or prevent deletion
or a launch from another machine. Require external corroboration.

This is a compiled one-qubit test of a static lattice phase. It cannot
demonstrate a physical solenoid, spatial transport on the device,
backreaction, molecular binding, quantum advantage or simulation of
our universe.
