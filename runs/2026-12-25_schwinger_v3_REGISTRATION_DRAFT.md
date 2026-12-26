# Can the same job tell us how noisy its CZ gates were?

**schwinger-n4-v3 · DRAFT · 25 December 2026**

Two outside reviewers must read this draft before any freeze. Only a local simulator can run this draft.
It does not authorize a hardware submission. Changing the status alone still
leaves the hardware path closed.

## Why a third test?

[Kingston v1](2026-12-23_schwinger_v1_ibm_kingston.md) missed particle density at tick 4.
[Fez v2](2026-12-24_schwinger_v2_ibm_fez.md) missed distribution distance at tick 6.
Both finished 16/17 and remain closed failures. In the
[noise control](2026-12-24_schwinger_noise_v1_RESULT.md), all four calibration
snapshots passed. On the fixed Fez layout, independent two-qubit depolarization
with average error 0.004 per CZ passed 17/17. At 0.008 it passed 10/17.
The [replay](2026-12-24_schwinger_noise_v1_REPLAY.md) reproduced all 42 records.
That repeated the same random draws. These are two reference points from one
seed per setting. The earlier guess of about 0.005 remains exploratory.

Do all 17 checks pass for the retained science outcomes in this one job?
Where do the same-job, isolated-pair echo intervals fall relative to the two
prespecified simulation reference rates?

The echo comparison is descriptive. No goodness-of-fit test, prediction of the
probability of PASS, or inference about either earlier device run is registered.

## One job and one primary verdict

Use the v1 queue rule again. Both prior devices remain eligible because this
question concerns conditions on the day. Among reachable operational Heron
revision 2 or newer devices, choose fewest pending jobs, breaking ties by name.
Record the full list. Postpone if none qualifies. No scouting or selection by error.

Keep the original four sites, parameters, gate sequence, ticks 2 through 7,
16,384 shots per circuit, compiler level 3 and seed 11. Keep twirling and
dynamical decoupling off. A single SamplerV2 job would contain the following circuits in order.

1. Six science circuits in tick order.
2. For each tick, an all-zero then all-one readout check on that tick's measured qubits.
3. Four echo circuits per physical pair, ordered as described below.

Retain every raw count. For science only, score the shots with measured total
charge zero. Losing more than half at any tick fails it. The exact v1 rule checks
density and total variation distance at six ticks, plus closeness relative to
the field-free model at ticks 3–7. It retains the 1/20 density margin, 1/10
distance ceiling, 1/2 comparison ratio and all finite-sample corrections.
**PASS requires all 17. Any miss is FAIL.** Under the v1 independent,
identically distributed shot assumptions, the false-pass bound remains 1%
for this run. A pass concerns the retained measurement outcomes. Different
quantum operations can give the same outcomes.

## How the echo measures error

A CZ is a two-qubit gate that reverses the sign of the 11 component. Two ideal
CZs cancel. Scan every compiled science instruction, including routing gates.
Count each CZ on its unordered physical pair. Take the union across ticks.
Both earlier jobs used six pairs, only three of them at tick 7. Publish every
pair and its number of science uses. Sort by lower index, then higher index.

Each pair has four settings of (CZ count, starting bits), in the order
`(0,00), (0,11), (64,00), (64,11)`. Flip both bits for 11. Apply a Hadamard
to each qubit to make superpositions, separate the gates with compiler barriers,
apply the chosen CZ sequence, undo the Hadamards and measure. The lower index
feeds classical bit 0. Pin the layout, disable routing, use optimization level
zero and check the actual wires, CZ count, measurement map and ideal output.
A shortcut that deletes 64 gates would still give the right ideal answer.
Reject a bad compilation before execution. Use no other pairs.

Let `N = 16384`. For each circuit compute `A = (n00 − n11)/N`.
Outcomes 01 and 10 contribute zero and stay in the denominator.
For each depth compute `Ck = (A(k,00) − A(k,11))/2`.
Under the control model each CZ replaces the pair by the completely mixed
state with probability `4r/3`, where `r` is average gate infidelity.
After 64 gates the input-dependent part survives with factor
`(1 − 4r/3)^64`. Subtracting the two inputs cancels a common offset.
Dividing by the zero-depth contrast removes a fixed contrast loss.

    f(x) = (3/4) × (1 − x^(1/64))
    estimated r = f(C64/C0)

This inversion assumes stationary preparation and readout, independent
depolarization and 0 ≤ r ≤ 3/4. At 0.004 and 0.008 the expected ratios are
about 0.710 and 0.503. The 64-gate depth separates them while retaining
measurable contrast. The ratio and root introduce finite-sample bias.

## Reading fixed before collection

Allow for sampling error on all M pairs at once. Each shot contributes a
number in [−1,1]. With independent shots within each circuit, Hoeffding's
inequality and a union bound over 4M circuits give at most
`8M exp(−N e²/2)` probability of any arm missing its mean by more than e.
Use `e = ceil(sqrt(2N ln(160M)))/N`, giving at least 95% simultaneous coverage
for the arm means. Each contrast then has at most the same error e.

If either contrast is at most e or C64 exceeds C0, mark the pair UNRESOLVED.
Otherwise compute `L = (C64−e)/(C0+e)`, `U = min(1,(C64+e)/(C0−e))`.
The model-based interval is `[f(U), f(L)]`. Compare the unrounded ratios
to the exact powers at both cut points. This uncertainty allowance covers
shot variation only.

Apply the first matching row. None changes the primary verdict.

| Across all pairs | If PASS | If FAIL |
|---|---|---|
| UNRESOLVED if any pair is unresolved | Agreement, no reliable noise reading | Miss, no reliable noise reading |
| LOW if every upper endpoint is below 0.004 | Agreement with LOW echo proxies on every pair. | Miss with LOW echo proxies on every pair. This result alone does not reject the noise model. |
| HIGH if every lower endpoint exceeds 0.008 | Agreement with HIGH echo proxies on every pair. | Miss with HIGH echo proxies on every pair. The cause remains undetermined. |
| OPEN in every other case, including equality, mixed pairs and overlapping intervals | Agreement, comparison inconclusive | Miss, comparison inconclusive |

Requiring all pairs on one side reflects the control's uniform rate. An average
could conceal a weak link. This deliberately sacrifices the chance of a decisive
reading. Even a LOW miss cannot refute a stochastic model from a single draw.
The bands describe effective rates under the echo model. A pair can be OPEN even
when its point estimate is below 0.004 or above 0.008. Report all intervals even
when the aggregate is OPEN or UNRESOLVED, with unavailable intervals marked as
such. The two reference rates were simulated on one fixed Fez compilation with
one seed per setting. They do not calibrate a decision boundary for another
layout or device.

## QPU budget

The local rehearsal costs **zero QPU seconds**. For planning, use
[IBM's usage estimate](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/estimate-job-run-time)
with default repetition delay, no extra mitigation and one sub-job.
Budget approximately `2 + 0.00035 × 16384 × (18 + 4M)` seconds.
The [Open Plan](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview)
provides up to 600 QPU seconds per rolling 28 days.

| Layout example | Pairs | Circuits | Executions | Estimated seconds | Share |
|---|---:|---:|---:|---:|---:|
| Earlier science and readout only | — | 18 | 294,912 | 105 | 18% |
| Torino snapshot | 4 | 34 | 557,056 | 197 | 33% |
| Either historical hardware layout | 6 | 42 | 688,128 | 243 | 40% |
| Fez snapshot | 9 | 54 | 884,736 | 312 | 52% |

Kingston actually used 80 seconds for the original 18. Durations and internal
sub-job splitting vary. Before any future submission, price the complete
compiled plan against the remaining allocation. Postpone if it cannot fit.
Never prune ticks or pairs to make room. Report actual usage afterward.

## What could mislead us?

An isolated echo misses concurrent activity on other qubits. Repeated coherent
errors can build up or cancel. Leakage, relaxation, drift, changing readout
and gate direction can move the estimate either way. A shared job ID does
not establish simultaneous execution. Treat the estimate as an effective
error under the stated model. It cannot diagnose the earlier jobs.

For a future hardware run, publish the frozen registration, software and
source revision, device list, calibration and ordered circuit manifest with a
witness before submission. Log intent, then the job ID immediately. Allow
one submission. Never cancel, replace or repeat it. Resolve uncertain sends
against provider history and retrieve only that ID. Save raw counts before
scoring. Publish failures, interruptions and all available data. Incomplete,
oversized or corrupt evidence is INVALID. Publish any recoverable science
checks separately. A noisy but well-formed echo always leaves the primary
verdict in place.

The [record threat model](../docs/THREAT_MODEL_QuantumRecords.md) applies.
A writer can replace counts and recompute every hash. Have an independent
reader retrieve the entire ordered job and compare circuits, mappings, times
and counts, reconcile account history, and witness the final chain hash.
Without that evidence leave origin unverified. Two readers can still share
a provider error.

## Rehearse and audit locally

From an editable install use Qiskit 2.6.3, Aer 0.18.4, IBM Runtime 0.52.1
and qiskit-qasm3-import 0.6.0. Use a fresh output name.

    python experiments/schwinger_run.py --registration v3 --backend fake_fez --out scratch/v3.jsonl
    python experiments/schwinger_run.py --registration v3 --check scratch/v3.jsonl

Keep the JSONL, compressed calibration and append-only local state log.
The first six records contain science and readout. Each echo adds one linked
record. Every fourth echo carries a pair estimate and the last carries the
reading. The checker rebuilds the plan from the pinned snapshot, verifies
every record and recomputes the decisions without drawing new shots.
A different compiled plan fails replay. The state log preserves the plan,
job ID and raw batch for inspection. The audit uses the chain and calibration.
Both PASS and FAIL exit successfully. INVALID exits nonzero.

## Revision 2026-12-25 12 PM ET (still DRAFT)

The second outside read (ChatGPT VF, FIX-THEN-FREEZE, WHOLE 8, physics 9,
statistics 8, honesty 9; saved in
`handoff/reviews/REVIEW_SchwingerV3_ChatGPT_VF_2026-12-25.md`) required wording
changes only: the question, the LOW and HIGH interpretation cells, and a
paragraph on what the bands mean. No rule, shot count, echo depth, cut point
or acceptance criterion changed. The registered dictionary hash moved from
`4926a7e9345ce77a3c17880ba042b2b781700b9a2a9e3b4e66403e3bb091c798` (reviewed
draft) to `1809f6aeb62d38329daace4f037e3b5e3d166d89dd4e636917c73d24f6ab8a59`.
The local fake_fez rehearsal at the new hash: PASS 17/17, secondary OPEN,
stored-record audit PASS (42 records). A freeze still needs a status-only
change naming the new frozen hash, then Chris's typed yes for the hardware job.
