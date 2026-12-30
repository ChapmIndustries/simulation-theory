# WC | QuantumHeH v0.2 prospective protocol | 2026-12-29

Base aa725ef34d509fe607f9554555cfdb56356916d7. Hash these UTF-8 bytes
including final LF before any evaluation. Local ordering record only.
Prior information is the VC report, repository, software interfaces and
the shot bound derived from VC. No pilot, parameter search, replacement,
dropping rows or optional stopping. Preserve failures. No IBM access
or ledger changes. A future run needs separate approval and external
timestamping, real calibration, evidence and cap checks per VC.

## Frozen payload and analysis

Reuse VC STO-3G Hamiltonians including nuclear energy at 0.913522 and
1.200000 A in order. Same real RHF ground-state preparation (Ry, CX and
two Ry), measurement map q1 q0, c register, physical 136/143 on Fez,
transpile level 0 seed 29 single process. Keep a barrier after preparation.
No optimizer across this barrier. No routing or other active wires. No
provider mitigation, twirling, postselection, DD or retries.

One job, 14 ordered PUBs. wc_cal_{00,01,10,11} use X on each set bit,
4096/512/512/512 shots. For each j=0,1 take wc_j_{E1,E3,E5,ZZ,XX}
with 10240/1536/5120/512/2304 shots respectively. ZZ,XX reuse VC axes
and one entangler. For energy measure the *entire* matrix in its eigenbasis:
eigh ascending, orient each real column by a positive largest-magnitude
entry (first exact tie), apply transpose after preparation. Outcome k has
the kth total eigenenergy even when k is excited. Validate the observable
on all four dimensions, logical and compiled probabilities (max error
1e-10), terminal readout and entanglers. Fold each native CZ or X or SX
of the compiled energy circuit G -> G(G†G)^k for k=0,1,2. SX† uses SX
conjugated by virtual Z(pi). No added noise on virtual phases. Check
counts scale, do not reoptimize. Gates in both preparation and analysis
are charged. No folding on calibration or witness.

Total 45056 shots. Bound = max(2, overhead_s)*subjobs +
45056*max(350,shot_us)/1e6 seconds. Include reset, gates through longest
fold, measurement and repetition. Unknown timing, no independently
enforceable cap, subjobs outside 1..2 or bound >=20 means HOLD.
This is a planning assumption, never a guarantee of provider billing.

Validate histograms and invert the same-job empirical 4x4 response
once as VC (observed rows, prepared columns, min diagonal 0.90, condition
number <=2). Keep signed weights. Primary estimate is the linear zero-noise
intercept using weights (19,2,-5)/16 for scales (1,3,5). They sum to one,
cancel the linear term and have L1 1.625 vs 3.5 for quadratic Richardson.
Retain raw and readout-only scale 1, corrected scale means, and a
quadratic intercept (15,-10,3)/8 as diagnostics only. For all reported
primary SEMs use VC's grouped delta method with actual shots and shared
calibration gradients summed over groups before squaring, denominators
N-1. Do not treat scales as separately calibrated.

PASS for a job requires valid calibration, finite estimates and SEMs,
and at BOTH R absolute ZNE error <=1.6 mEh vs the exact same-basis
ground energy AND energy SEM <=1.6 mEh. This matches the reference
scale at one standard error, not a confidence guarantee. Keep the
separate accuracy requirement. Also require |ZZ|, |XX| <= 1+3 SEM
and W=ZZ-XX with W-3 SEM(W)>1 on the unfolded witness. Other Pauli
terms are not separately measured. No clip or floor. Report marginal,
joint and overlapping failures, 5/50/95 percentiles, bias, empirical SD,
Wilson 95% interval with z=1.95996398454. Offline qualification requires
Wilson lower >=0.90, ideal checks, pytest, Ruff, mypy and >=12 killed
WC behavioral mutants. A failed gate is FAIL, missing proof alone
INCONCLUSIVE. Either blocks hardware. PASS allows review only.

## Sampling and diagnostics

Use VC's pinned tc.offline_device() version/hash checks and FakeFez
Aer density-matrix noise, 512 complete jobs in 32 batches of 16, same
grouping (sorted unique shot counts, repeat PUB subsequence 16 times),
seed_simulator=29200000+10000*batch+group zero-based. Retain ordered
memory, histograms and scores with SHA-256 as in VC. Verify replay.
No other run can replace these data.

Reproduce VC with its own seeds. Diagnose bias and variance separately.
Toggle readout, one-qubit and CZ channels in the compiled VC payload,
evaluate population probabilities exactly under the device noise model,
and simulate 8192 independent multinomial records per condition using
PCG64(29260000+mask), flags 1 readout, 2 one-qubit, 4 CZ. Report joint
accuracy with and without calibration, raw and corrected bias, empirical
SD, calibration contribution and compiled ideal discrepancies. These
counterfactuals diagnose mechanisms, not unique causes per trial.

Preflight takes an injected backend service, refreshes properties, uses
current dated T1,T2, assignment and gate data, constructs Aer device
channels and repeats the complete score on 4096 multinomial jobs with
PCG64(29270000). Check the fixed pair, functioning gates, CZ <=0.01,
readout <=0.02, SX and X <=0.002, dates within 24h and operational status.
ECR-only or other incompatible targets HOLD. GO for review requires
both offline and predicted Wilson lower >=0.90, all metadata and timing
proofs. Missing or bad inputs HOLD. Demonstrate with offline FakeFez
and degraded calibration. No contact with any live backend.

Optional separate benchmark, no feedback to WC: cc-pVDZ, PySCF singlet
FCI and two active orbitals from its leading natural occupations at
each R. Check projected 4x4 Pauli reconstruction <1e-10 Eh, CASCI
agreement <1e-8 Eh and variational bound to 1e-9 Eh. Grid 0.70, 0.7743,
0.80, 0.913522, 1.20 A. Refine bounded minima in [0.65,0.98] with
xatol 1e-7 A. Target >50% reduction of absolute bond-length error vs
VC relative to 0.7743 A. Report lost correlation energy explicitly.
