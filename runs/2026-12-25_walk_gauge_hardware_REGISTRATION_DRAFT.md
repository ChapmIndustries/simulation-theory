# Can one qubit reproduce the flux fringe of the gauge walk?

**WE-AB-1 · DRAFT for review · 25 December 2026 · no authorization to submit**

At walk tick 9, does moving the enclosed phase from zero to π switch the
occupied detector, while a separate zero-flux, one-arm input gives an even
split? Test all three distributions on the same wire. The executable path
is restricted to a local calibration snapshot. Any real job needs its own
reviewed freeze, hardware safeguards and Chris's explicit approval.

Base [6b8edc2](https://github.com/ChapmIndustries/simulation-theory/tree/6b8edc21069a8dce43251e01bc271424b273ec96).
The machine-readable draft in [gauge_walk_hw.py](../src/simtheory/quantum/gauge_walk_hw.py)
has canonical BLAKE2b-256
`e2f30aa255762b823dd59c0ccf2a3534cc45f5f862d48e34a4769e30a98e175e`.
This is a proposed new test. The [TC predictions](2026-12-25_walk_aharonov_bohm_REGISTRATION.md)
and the two closed position-walk runs retain their original rules.

## Reference calculation

Use [QuantumWalk v0.2](../docs/contracts/CONTRACT_QuantumWalk_v0.2.md).
For each case take a 12 × 10 periodic vacuum, with magnetic faces
`bz[4][4] = f` and `bz[4][8] = -f`. Hold EM at tick zero. Charge is +1.
Inject (E,N,W,S) = (u,v,0,0) at (2,2). Mix with H before shifts 1 and 9.
At shift 5 exchange E and N at (6,2) and (2,6). Otherwise route straight.
The east-first and north-first arms meet at (6,6) after eight hops, in
channels N and E respectively. Measure after the last mix and hop.

The exact walker propagates Gaussian integers on links lifted from the
field. It checks norm at each tick and requires all final weight at the
detectors. In this gauge E arrives with u−v and N with (u+v)i^f. Thus the
two weights are |(u−v) ± (u+v)i^f|², with D = 4(|u|² + |v|²).
Use these literal cross-checks and recompute the outputs from the contract.

| Case ID | Batch entry | f | (u,v) | D+ (7,6) | D− (6,7) |
|---:|---|---:|---|---:|---:|
| 1 | X_0 | 0 | (1,0) | 4/4 | 0/4 |
| 2 | X_pi | 2 | (1,0) | 0/4 | 4/4 |
| 3 | single_0 | 0 | (1,1) | 4/8 | 4/8 |

X names the source in TC. One unit of f is π/2. The third row is a
separate no-flux control. Its first mixer sends all weight down one arm,
so there is no relative phase to observe. A device returning the same
detector for every no-flux circuit fails. In the shared engine, the field
`ticks` indexes these three cases. The physical `walk_tick` is always 9.

## Smallest occupied-path circuit

One qubit suffices for two orthogonal paths. There are no ancillas, coordinate
registers or two-qubit gates. Start in |0⟩. Prepare the control with an extra H.
Apply H to split. Branch 0 travels east four times then north four times.
Branch 1 travels north first. Sum the oriented link exponents separately
using Links.hop. Their difference is f modulo four, invariant under a static
gauge change because the endpoints coincide. Applying S^(−f) to the qubit
gives (1,i^(−f)), equivalent up to global phase to (i^f,1). At π only the first
arm crosses a nonzero link, at tick 7. At zero all links vanish. X puts E first, then
H mixes the arrivals. Measure q[0] into c[0]. Bit 0 means D+, bit 1 means D−.

| Ordered circuit | Logical gates before measurement, slashes mark barriers | Logical gate count | Fez native depth including measurement |
|---|---|---:|---:|
| X_0 | H / identity / X H | 3 | 8 |
| X_pi | H / Z / X H | 4 | 9 |
| single_0 | H / H / identity / X H | 4 | 11 |
| all0 | identity | 0 | 1 |
| all1 | X | 1 | 2 |

Run all five together, in this order, **8,192 shots each**, one shared pair
of readout checks on the same physical qubit. Report their full histograms.
They never correct counts, gate a valid run or justify discarding it.
No postselection, mitigation, twirling, dynamical decoupling or adaptive stops.
All 40,960 shots count toward the budget.

Use physical wire 0 throughout, optimization 0, seed 11, routing disabled.
Keep the phase boundaries even for identity. Reject altered native sequences,
angles or wire mappings before sampling. The Fez template for H is Rz(π/2),
SX, Rz(π/2). For Z it is Rz(π). Check logical and compiled circuits and
both QASM 3 round trips against ideal probabilities within 10^−9 per bin.
These checks prevent a compiler shortcut to constant-output preparation.
They do not establish the pulse sequence executed by a provider.

## Single decision, fixed before sampling

For each walk case let p̂ = n(0)/8192 and q be the exact D+ fraction above.
For binary outcomes total variation T = |p̂ − q|. Use absolute error because
the one-arm reference itself equals the fully dephased 50–50 comparator.
A relative improvement over that comparator would be undefined at the target.

1. Use the [position-walk bootstrap](../src/simtheory/quantum/record.py)
   with comparison coefficient zero. Draw 1,000 multinomial resamples of
   8,192 from the empirical two-bin distribution, in bit order 0,1.
   Use record_engine.resamples with SplitMix64 seed 20261225 + case ID.
   The one-sided percentile U is the 995th smallest resampled T (one-based).
2. Calculate B = max(T,U) + 1/50 in exact rational arithmetic. Each case
   requires **B < 1/10**. Equality fails. PASS requires all three. Any
   valid miss is FAIL. Missing, malformed or inconsistent evidence is INVALID.
3. Report signed contrast p̂(X_0) − p̂(X_pi), the three T, U, B values,
   raw counts including both readout checks, the manifest and the chain tip.
   No other statistic can rescue a miss.

The guard matters when all observed shots land in one bin and a bootstrap
would always reproduce them. For independent identically distributed binary
shots within each case, Hoeffding and a union bound give

    Pr(any |p̂ − p| > 0.02) ≤ 6 exp(−2 × 8192 × 0.02²) ≈ 0.008550.

On the complementary event, true TV is at most T + 0.02 ≤ B in every case.
Hence a false PASS when any true distance is at least 0.10 has probability
at most 0.00855 under those assumptions. The extra bootstrap requirement
can only tighten the gate. A pass implies observed signed contrast above
0.84, and on that event true contrast above 0.80. The argument needs no
independence across cases. It does assume stable within-case sampling and
cannot cover drift, correlated shots, or substitution of evidence. No
coverage measurement from the earlier position walk is transferred here.

## Audit and local execution

Use Python 3.11+ with Qiskit 2.6.3, Aer 0.18.4, IBM Runtime 0.52.1 and
qiskit-qasm3-import 0.6.0. The [runner](../experiments/walk_gauge_hardware.py)
uses AerSimulator.from_backend with fake_fez and simulator seed 2026.
Use fresh output paths. From the repository root run

    export PYTHONPATH=src
    python experiments/walk_gauge_hardware.py --backend fake_fez --out scratch/we.jsonl
    python experiments/walk_gauge_hardware.py --check scratch/we.jsonl
    python -m pytest -q tests/test_gauge_walk_hw.py

Pin decompressed calibration BLAKE2b-256
`ccf95cffc004d888107d7edf7c3380629c5445b4e4a506159bba603aa40fc185`
and five-entry Fez manifest BLAKE2b-256
`c89dc49b31f562bb7e6e7105673305462c04650969e5d685ddedd53b8c2a72e4`.
Save a linked JSONL record per case and the gzipped calibration. Each record
carries the same readout pair. Both the writer and stand-alone check validate
the saved data. Exit codes are 0 for local PASS, 1 for local FAIL and nonzero
for invalid inputs. Rebuild the circuit plan from trusted code, compare the
calibration with the installed snapshot, check the complete ordered chain,
recompute scores and require canonical agreement. Never use stored flags
alone. A check draws no new shots. Hardware-labelled records are invalid.

## Proposed hardware procedure, disabled in this draft

After review, freeze the registration, tested runner and software versions
at a clean commit before any attempt. Obtain Chris's separate approval.
Select the operational Heron revision 2 or newer device with fewest pending
jobs at selection time, breaking ties by name. Archive the full eligible
list and counts. No scouting runs. If none qualify, wire 0 is unavailable,
the required gate template fails or the total exceeds the remaining approved
allocation, postpone. Never change wire, device rule or shots after a miss.

A future hardware implementation would witness the intent, device,
calibration and ordered manifest before one SamplerV2 submission. Record
the job ID immediately, reconcile uncertain sends against provider history
and retrieve only that ID. No cancellation, resubmission or replacement.
Persist raw results before scoring. Publish the first outcome, failures,
partial results, actual charge and all attempts. Independently retrieve all
five submitted circuits and counts and reconcile the account history.
Leave origin unverified without corroboration. A writer can regenerate
hashes after changing counts. See the [record threat model](../docs/THREAT_MODEL_QuantumRecords.md).
Changing the draft status cannot enable submission.

Review fixes adopted 2026-12-25 (Gemini SP, P1 and P2; Claude): the frozen
record must carry a non-empty `software.repo_commit` from a clean Git
checkout, not a bare archive (the local rehearsal left it empty). Before the
single submission, publish the frozen manifest hash somewhere outside the
writer's control (a pushed commit on GitHub, plus an OpenTimestamps or
Sigstore Rekor entry where available) and archive the IBM Runtime job ID in
the same place right after submission. On Heron devices Rz(π) is a virtual
frame change with no pulse, so X_0 and X_π have the same physical gates:
the test checks logical phase tracking through the compiled circuit, not a
difference in pulse error.

For one sub-job with default repetition delay and no mitigation,
[IBM's baseline](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/estimate-job-run-time)
gives 2 + 0.00035 × 40,960 = **16.336 QPU seconds**, about 3.3% of the
brief's approximate 500 seconds. The [prior Fez walk](2026-12-12_walk_hardware_ibm_fez.md)
cost 34 s for three times as many executions. Straight scaling gives 11.3 s
and neglects fixed overhead. Use 16.3 s for planning and recheck before
any real attempt. Neither estimate is a cap or an account balance.

A pass concerns these three detector distributions for a compiled phase.
The zero and π cases cannot distinguish the sign of the phase. A simulator
or a lookup table can reproduce the probabilities. The test does not
establish a physical magnetic field, explicit spatial propagation on the
device, entanglement, quantum advantage or electromagnetic backreaction.
