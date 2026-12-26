# WE-AB-1 | Gauge walk hardware registration | 26 December 2026

**FROZEN for CC rehearsal and prospective scoring. Hardware on HOLD.**
This is a local registration, to be hashed before any CC simulation.
It has no independent timestamp. A public, reviewed commit of this exact
plan, software and runner must precede any provider job. Chris must then
approve this test separately. This document gives no approval.

Base `8f21374b8721f297a7c716db4b16cdb37585a63c`.
Keep [the historical proposal](2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md)
and its [earlier rehearsal](2026-12-25_walk_gauge_hardware_REHEARSAL.md)
intact. Reuse the integer targets and scoring parameters of the immutable
WE-AB-1 draft dictionary, canonical BLAKE2b-256
`e2f30aa255762b823dd59c0ccf2a3534cc45f5f862d48e34a4769e30a98e175e`.
The identity for this packet is the SHA-256 of this file as UTF-8 with LF
and final LF. Historical DRAFT files cannot be relabelled as this run.
The [position walk](../src/simtheory/quantum/record.py) PREREG v2 is unchanged.

## Prediction and circuit freeze

Can a compiled path qubit switch detectors when the enclosed flux changes,
while giving a balanced one-arm control? Use [QuantumWalk v0.2](../docs/contracts/CONTRACT_QuantumWalk_v0.2.md)
on a 12 by 10 periodic vacuum. Hold the field fixed with bz[4][4] = f,
bz[4][8] = −f. Charge +1 starts at (2,2) in channels (u,v,0,0). Mix at
ticks 1 and 9, swap E and N locally at (6,2) and (2,6) at tick 5, and
otherwise route straight. Keep the Gaussian integer state, local link reads
and norm check at each tick. At (6,6) the incoming E,N amplitudes are
u−v and (u+v)i^f. After tick 9 the weights are |(u−v) ± (u+v)i^f|²,
denominator 4(|u|²+|v|²). Bit 0 means D+ (7,6), bit 1 D− (6,7).
The wire represents occupied arms only. It starts in |0>. Slashes are
barriers, I is an empty slot. Use the oriented loop from the links for
the phase S^(−f). X restores channel order before the final H.

| Order | Name | f | (u,v) | Gates before measurement | Ideal bit 0 | Ideal zeros of 8192 |
|---:|---|---:|---|---|---:|---:|
| 1 | X_0 | 0 | (1,0) | H / I / X H | 4/4 | 8192 |
| 2 | X_pi | 2 | (1,0) | H / Z / X H | 0/4 | 0 |
| 3 | single_0 | 0 | (1,1) | H / H / I / X H | 4/8 | 4096 |
| 4 | all0 | — | — | I | 1 | 8192 |
| 5 | all1 | — | — | X | 0 | 0 |

One ordered batch, 8192 raw shots per entry, 40960 total. Use Python 3.12,
Qiskit 2.6.3, Aer 0.18.4, qiskit-ibm-runtime 0.52.1 and
qiskit-qasm3-import 0.6.0. Pin NumPy 2.3.5 for replay. Physical qubit 0,
one register c with one bit, optimization 0, layout [0], routing none,
seed_transpiler 11. Native H = rz(pi/2), sx, rz(pi/2), Z = rz(pi).
Require depths 8,9,11,1,2 with measurement and zero two-qubit gates.
Audit sequence, barriers, angles, wire, measurement, logical and native
ideal probabilities and both QASM round trips (per-bin error ≤ 1e−9).

Freeze the following exact SHA-256 values from the existing Fez native
texts, predicted identical for every authorized template. Hash
`qasm3.dumps(transpiled).encode("utf-8")` as emitted, including final LF.
Require each digest on each backend. No adaptive recompilation.

| Ordered entry | Native OpenQASM 3 SHA-256 |
|---|---|
| X_0 | d231d7e3c670299172906da34090d6cecf1576b83770aea4fd43c744f40ecdb8 |
| X_pi | 95f61f7fc9b47818297d3b4eb5b80c42be69aa50d801dfdf00fcfbcd6410aabf |
| single_0 | 4573becc0e35257df6ce426091c1b5b49309258d8d13250cd4555396785a5bc7 |
| all0 | 0929bbb9cb951acd74d19af54dd98bddd39c5464bfc23eda1752aedf6d22aba2 |
| all1 | 300f683f65f188d5a0445760a713a45853bf113768418cf269e8af42ece47af1 |

| Family | Backends | Ordered manifest SHA-256 |
|---|---|---|
| Heron r2+ | fake_fez, fake_kingston, future selected IBM device | 67b40681ee452afdaf9eddd587fdca05330f450551b1252cd9afc0e6bc32982c |
| Heron r1 | fake_torino only | 67b40681ee452afdaf9eddd587fdca05330f450551b1252cd9afc0e6bc32982c |

Manifest bytes are the JSON array of five [name, lowercase digest, 8192]
arrays, compact ASCII without spaces or final newline. All five texts
are required even when the ideal histogram alone would fit a shortcut.

## Noisy predictions before the CC run

Use the local Runtime snapshots, AerSimulator.from_backend, seed 2026,
one batch per backend in table order, no refresh. A transparent forecast
takes the symmetric wire-0 readout_error e from the installed properties
and predicts P(0) = e + (1−2e)q for ideal q. It omits gate noise, relaxation
and readout asymmetry. These are forecasts of means, not seeded counts.
The previous Fez result (8087,114,4055 zeros) was already known. This is
a replay there. Kingston and Torino use their own calibration inputs.

| Snapshot | e | X_0 | X_pi | single_0 | all0 | all1 | Predicted science |
|---|---:|---:|---:|---:|---:|---:|---|
| fake_fez | 0.011474609375 | 8098 | 94 | 4096 | 8098 | 94 | PASS |
| fake_kingston | 0.009521484375 | 8114 | 78 | 4096 | 8114 | 78 | PASS |
| fake_torino | 0.166748046875 | 6826 | 1366 | 4096 | 6826 | 1366 | FAIL on both flux cases |

Expect the one-arm control to pass on all three. For a future eligible
device predict the same direction, all three rows passing and contrast
above 0.84. No fake data determine device selection or alter a gate.
For CI require the three ordered case patterns PPP, PPP, FFP, successful
file verification and identical replay stdout. A Torino FAIL must stay
visible even if the rehearsal meets its predictions.

## Single science decision

For cases i = 1,2,3, T = |n0/8192 − q| is binary total variation.
Use the existing record.bootstrap_upper with ratio zero. Resample 8192
shots 1000 times from the empirical bins in order 0,1 using
record_engine.resamples (SplitMix64 seed 20261225+i). U is the 995th
smallest resampled T, one-based. Use exact fractions throughout scoring.
Require **B = max(T,U) + 1/50 < 1/10 on every case**. Equality fails.
Publish n0,n1,T,U,B and signed contrast (n0[1]−n0[2])/8192. Readout
controls must be present with full counts. Their values are descriptive.
No mitigation, exclusions, postselection, retries or optional stopping.

For independent identically distributed binary shots within each case,
Hoeffding plus a union bound gives P(any sampling error > 0.02)
≤ 6 exp(−2 × 8192 × 0.02²) < 0.00855. Otherwise true TV ≤ T + 0.02 ≤ B
simultaneously. This controls false acceptance if any true TV ≥ 0.10,
even with degenerate bootstrap samples. No assumption of independence
between cases is needed. Drift, correlated shots and fabricated evidence
are outside the bound. A valid miss is FAIL. Incomplete, inconsistent or
over-budget evidence is INVALID and cannot pass. Report every outcome.

## One-job limits and aborts

- Current authority is local simulation only. Before a later live launch,
  archive a clean, reviewed Git commit, runner, registration and manifest
  outside the operator's control. Use a pushed commit plus independent
  timestamp where available. Require a witness and Chris's separate typed
  approval for this exact commit and budget. No account scouting jobs.
- Take all operational nonsimulators accessible to the service. Among
  Heron revision 2 or higher minimize (pending jobs, backend name) once.
  Record the eligible queues. Stop for no candidate, ambiguous queue,
  wrong device, unavailable wire 0, missing calibration, failed audit,
  version drift, dirty or unbound source, prior intent or missing approval.
  Never fall through to a different wire, layout, backend or shot count.
- One SamplerV2 job, classified, initialization on, default repetition,
  no dynamical decoupling or twirling. Use the pinned server-side sampler
  for recoverable ordered input PUBs. No cloud dry run. Baseline
  2 + 0.00035 × 40960 = **16.336 QPU seconds** assuming one sub-job.
  Require 20 seconds available and set max_execution_time to 20 seconds.
  Abort before sending for an estimate above 20 s, uncertain allocation
  or evidence the plan will split or exceed the budget. Check the
  [usage estimate](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/estimate-job-run-time)
  again at release. The [service timer](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/max-execution-time)
  can lag. If a guaranteed physical ceiling is necessary, do not launch.
  Hold missing or pending usage for reconciliation. Publish any overrun.
- Record and witness intent including software, selection, calibration and
  ordered manifest before sending. Reserve one fixed journal before the
  single call. Preserve the job ID immediately on receipt and have the
  witness archive it externally. On loss of response, timeout, cancellation,
  partial or failed return, stop and reconcile history. Never cancel,
  resubmit or replace. Retrieval may only recover the same known job.
  Save raw returns before scoring. Preserve all evidence even on failure.
- Offline, require trusted registration, exact plan and ordered inputs,
  complete one-bit counts, matching identity, final status and usage.
  Recompute from raw data. A local hash establishes consistency only.
  Independently retrieve all five inputs and shot sequences, reconcile
  account history and verify the witness record before attributing a
  result to IBM. Without that evidence origin stays unverified.

A pass tests a compiled detector fringe. Rz(pi) can be a virtual frame
change. The zero and pi inputs cannot detect phase-sign reversal.
No inference about physical magnetic flux, spatial hardware propagation,
entanglement, quantum advantage or backreaction follows.
