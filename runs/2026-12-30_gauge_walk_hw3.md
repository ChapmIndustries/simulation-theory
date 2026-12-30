# XC | A signed quarter-turn in a one-qubit gauge walk

Registration SHA-256 `d00c957f287a341e5f11735e0eef7c7ccf1dd7e5fd5d2ee445b881cecd3a1208`

**Choose B. Offline PASS. Hardware unrun.** Both directions of the
quarter-turn are distinguishable in the noisy rehearsal. With one
source held fixed, the four flux settings also gave four separated
detector rates, in the predicted order. This qualifies a small static
interference test for review. The service, available budget, live
calibration and real charge are unknown. Submit nothing while the
independent ceiling or any other approval remains unresolved.

## Why this test

The [WC HeH analysis](2026-12-29_quantum_heh_wc.md) reports 0/512
qualified jobs and minimum observed SEMs of 2.382 and 2.424 mEh. An
ideal eigenstate measured in the exact energy basis can have zero
variance. The quoted 59,945.28 shots instead describe the best linear
intercept in the published noisy model with perfect calibration for
free, at 1.6 mEh. Its optimized variance scales as 1/N. For **0.5 mEh**
at both geometries the continuous bound becomes 59,945.28 × 3.2² =
613,839.67 shots. That is about 216.84 s at 350 µs plus 2 s, before
calibration or witness shots. The corresponding strict 20 s allowance
is 51,428 shots. Even allocating that entire allowance to the intercept
would leave a best common SEM near 1.73 mEh. This comparison cannot
rule out a new basis change or estimator. No HeH v0.3 qualification
is claimed.

The base contains more history than the draft alone. See the
[WE-AB-1 report](2026-12-27_WE-AB-1_ibm_fez.md) and its
[second reading](2026-12-27_WE-AB-1_second_reading.md). The saved
earlier hardware claim already switches D+ from 8093 to 368 of 8192,
with 13 s reported. Provider origin needs separate corroboration.
Reversing the loop sign leaves those two predictions invariant.
[WE-AB-2](2026-12-27_WE-AB-2_REGISTRATION.md) tests an explicit
position register but plans 27.8048 s for the complete frozen batch.
XC keeps all five original circuits and their native exports,
changes shots and scoring prospectively and adds seven cases. Its
new identifier separates it from both older freezes. The requested
new module reuses the original loop, fringe, native checks, snapshot,
journal and provider helpers. No older code or registration changed.

## What the new data show

The installed FakeFez snapshot dates to 2025-02-26, 15:16:25 −05:00.
The [registration](2026-12-30_gauge_walk_hw3_REGISTRATION.md) fixes
the layout, inputs, forecasts, thresholds and both simulation modes.
A fresh EM snapshot supplies the oriented links. Only the reference
walk updates integer state. The circuit encodes which of two paths
is occupied. It has no position register or two-qubit operations.
K uses u=1+i and v=−i. After the first mixer its arms have amplitudes
1 and 1+2i. Thus the D+ weight is |1+2i+i^F|² out of 12. Three quarter-turns are equivalent to minus one in this Z4 model.
Y uses u=1 and v=−i, so the two imaginary phases have opposite deterministic
predictions. The detector reads 0 at D+. The gate uses outward-rounded Wilson
limits with z=3.5. The table displays six decimal places per noisy row.
Both batches have 3072 shots per circuit. There is no conditioning.

| Case | Native depth | Forecast D+ | Ideal Aer D+ | FakeFez D+ | D− | L | U |
|---|---:|---:|---:|---:|---:|---:|---:|
| X0 | 8 | 3036.75 | 3072 | 3033 | 39 | .978053 | .992686 |
| Xpi | 9 | 35.25 | 0 | 47 | 3025 | .009253 | .025196 |
| single0 | 11 | 1536 | 1541 | 1540 | 1532 | .469786 | .532808 |
| Outside | 8 | 3036.75 | 3072 | 3027 | 45 | .975611 | .991237 |
| Y1 | 13 | 3036.75 | 3072 | 3018 | 54 | .972005 | .989006 |
| Y3 | 13 | 35.25 | 0 | 31 | 3041 | .005444 | .018630 |
| K0 | 14 | 2036.25 | 2050 | 2035 | 1037 | .631981 | .691599 |
| K1 | 15 | 2536.5 | 2540 | 2516 | 556 | .793446 | .842041 |
| K2 | 15 | 1035.75 | 1018 | 1036 | 2036 | .308084 | .367688 |
| K3 | 15 | 535.5 | 519 | 548 | 2524 | .155502 | .203824 |
| all0 | 1 | 3036.75 | 3072 | 3028 | 44 | .976015 | .991481 |
| all1 | 2 | 35.25 | 0 | 37 | 3035 | .006840 | .021125 |

| Bound | Required | Ideal Aer | FakeFez |
|---|---:|---:|---:|
| X0 − Xpi, lower | > .80 | .992056 | .952857 |
| Y1 − Y3, lower | > .80 | .992056 | .953376 |
| Absolute X0 − Outside, upper | < .10 | .003972 | .017075 |
| K1 − K0, lower | > .05 | .105287 | .101848 |
| K0 − K2, lower | > .05 and > .20 | .275229 | .264293 |
| K2 − K3, lower | > .05 | .108466 | .104260 |
| K1 − K3, lower | > .50 | .607731 | .589622 |

The tightest noisy margin was 0.051847583 on K1 minus K0.
All twelve intervals were entirely inside their ±0.10 bands. The
largest forecast miss was 20.5 counts for K1. Outside and X0 have
different field roots but identical QASM. Their small difference
checks repeatability, with no independent physical change of field
on the chip. The shot model excludes drift and correlated errors.
A pair of pointwise Wilson endpoints provides a decision statistic.
It does not supply exact simultaneous coverage.

As a descriptive check after the run, under the **assignment-only**
forecast each count within 3.5 binomial SDs of its mean would pass
jointly. Testing the endpoints for both signs of every pair gives
minimum slack 0.004462386 because the Wilson limits are monotone.
Summing the 12 numerical binomial tail probabilities outside those
ranges gives 0.007557. Thus model pass probability is at least about
99.24% by a union bound, assuming independent shots within each PUB.
This figure applies only to the simplified forecast. The full noisy
rehearsal is one seeded batch and gives no empirical hardware pass rate.
No inference about a real magnetic field, coupled dynamics, chemistry
or computational advantage follows.

## Evidence and reproducibility

Base `0cdfbb2adf578732ce10f5bca0122b088dcb7d5a`. Git clone failed
certificate verification. The verified HTTPS GitHub ZIP identified
that full SHA in its archive comment. Local freeze ordering is recorded
in the handoff and conversation without independent timestamping.
The manifest was pinned after the first audited compilation and before
any shot sampling. It covers all logical and native OpenQASM texts,
including the five earlier native hashes. All logical, compiled and
round-tripped probabilities agreed with the integer walk within 1e-9.

* Manifest SHA-256 `c56e9a4cfa84ce11f2638b92bb4056a5e7c94b8dc8535c22ad8e96a423cc57a8`
* [Complete packet](quantum/2026-12-30_gauge_walk_hw3.json) SHA-256 with LF
  `ae0e51b59410b123289cb80864fece00d463eef392313e5a08d656bf3318e0cc`
* Canonical compact packet without LF, as written by the CLI,
  `459eea3836d27089f959c4a6278d7c3dbdb94e897392648c03db1016c4c56aea`

Use a clean checkout with all delivered files present. The existing
hardware-plan dependencies suffice. Use CPython 3.12.16 for exact
software metadata, NumPy 2.3.5, Qiskit 2.6.3, Aer 0.18.4,
qiskit-ibm-runtime 0.53.0 and qiskit-qasm3-import 0.6.0. The SDK
imports are deferred. From the repo root in a fresh output location

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 QISKIT_NUM_PROCS=1
    python -m simtheory.quantum.gauge_walk_hw3 --rehearse ../xc-one.json
    python -m simtheory.quantum.gauge_walk_hw3 --rehearse ../xc-two.json
    cmp ../xc-one.json ../xc-two.json
    python -m pytest -q tests/test_gauge_walk_hw3.py tests/test_quantum_walk_gauge.py tests/test_quantum_walk.py tests/test_lattice_em.py
    python scripts/mutate_gauge_walk_hw3.py
    ruff check src tests experiments scripts/mutate_gauge_walk_hw3.py
    mypy src tests/test_gauge_walk_hw3.py scripts/mutate_gauge_walk_hw3.py

The first replay ran in a fresh Python process. It matched the complete
87,365-byte canonical record, including all 73,728 shot bits, both
OpenQASM exports per case and every score. Its scheduled Python stack
snapshots are labeled “Timeout” by faulthandler in the command log.
They record progress during slow noise-model construction and
execution. The process completed normally. The separate CLI replay
also matched. These copies supply no extra statistical observations.

The reference suite passed all 12 TC-AB-1 rows. The initial combined
test run passed 136 tests. Six further tests exercise failure after
reservation, CLI redaction and the frozen means. The final combined
suite passed 142 tests. Blocking Qiskit imports yielded 64 passes
and the one SDK integration test skipped. With the pinned dependencies
that test used real SDK objects and an in-memory client with network
access blocked. It verified one send into memory, pending usage,
refusal of a second attempt, read-only recovery and offline replay.
It provides no evidence of live service availability. Ruff passed.
Mypy passed on 166 files. The tests caught all 18 behavioral mutants.
One additional change to discriminant rounding was identical on
all 3,073 possible counts. The log retains that first survivor and
the exhaustive equivalence check. All 2,110 original files matched
the base archive byte for byte.

## Later hardware procedure for the designated operator

One job of 12 × 3072 shots. The snapshot gives 253.144 to 253.264 µs
inclusive per shot from repetition, reset, serial gates and measurement.
The resulting serial estimate is 11.334997 s. Use the higher baseline
14.9024 s. The conservative planning ceiling is 18.7456 s with one
subjob, no more than 4 s overhead and every inclusive duration at most
400 µs. The program checks durations, advertised batch limits and
allocation twice, sets a 19 s execution timer and rejects usage above
19 s. A provider timer can lag. The program cannot guarantee overhead
or enforce a separate physical billing cutoff. Do not proceed unless
the single subjob, overhead, strict under-20 s ceiling, and availability
of at least 20 s on both project and instance are independently confirmed.

1. Land the six files on a reviewed branch. Use the clean tracked
   checkout at its independently reviewed full SHA. The ZIP alone
   cannot authorize a launch. Verify the freeze and identical local
   replays, archive the hashes with an independent witness, and obtain
   Chris's approval specifically for this job. Confirm there is no
   earlier attempt on any machine. Use an interactive terminal on
   the designated PC. Provision QISKIT_IBM_TOKEN outside the command
   line and repository. QISKIT_IBM_INSTANCE can select the authorized
   instance. Keep the reviewed source and the journal in separate paths.
2. In PowerShell at the checkout root, with the pinned Python active,
   set `$env:PYTHONPATH = 'src;.'` and assign the independently reviewed
   40-character Git SHA to `$Reviewed`. The one launch command is

       python -m simtheory.quantum.gauge_walk_hw3 --live $Reviewed

3. Type `REVIEWED WE-AB-3` only after the conditions above are met.
   Have the witness independently preserve the exact bytes of
   `$HOME\.simtheory\WE-AB-3\intent.json` and verify their SHA-256,
   device, charge ceiling, instance and all circuit hashes. Only then
   type the displayed approval including the exact digest. Record
   the returned ID independently at once. Preserve the entire journal,
   including pending and unsuccessful reads. Do not move, clear or
   recreate it. An ambiguous failure may already have consumed the job.
4. If a receipt exists but final usage or results are pending, use
   only the following read-only command with the same witnessed job ID
   and intent digest. If either is missing, stop for reconciliation.

       python -m simtheory.quantum.gauge_walk_hw3 --collect --job $JobId --intent $Intent

5. Verify a completed packet offline without an API key

       python -m simtheory.quantum.gauge_walk_hw3 --verify "$HOME\.simtheory\WE-AB-3\job.json" --job $JobId --intent $Intent

Exit 0 denotes a complete PASS, 1 a complete scientific miss, 2 a
hold or invalid evidence. A failed attempt never authorizes another.
Archive the data even for a miss. A second reader must compare the
witnessed files, service history, submitted inputs, usage and samples.
The program preserves the ordered one-bit strings and checks the SDK
histograms. Its normalized record is an internal consistency check,
with no independent authentication of provider origin.
