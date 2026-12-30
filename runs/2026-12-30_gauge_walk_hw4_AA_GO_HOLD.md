# WE-AB-4 | AA independent hardware decision

30 December 2026 · [AA registration](2026-12-30_gauge_walk_hw4_AA_REGISTRATION.md)
SHA-256 `cadb57cd7bb9c26865b77aed5fe6c53c75189f8ad47648502d77ba340c6cf231`

**Hardware HOLD. The AA numerical screen is GO for one Fez candidate.**
The independent replay found zero differences. Both fake devices cleared
every strict gate. The largest point estimate is 14.9024 QPU seconds,
leaving 25.488% of 20 s. That clears the requested reserve by 0.0976 s.
There is no independent assurance of one subjob, live timing, overhead
or physical usage within budget. The frozen launch conditions still apply.
All simulation was local. There was no IBM service contact, dry run,
calibration refresh or credential use. QPU use was **0 s**.

## What separates the two decisions

The [ZD registration](2026-12-30_gauge_walk_hw4_REGISTRATION.md) limits a
future proposal to one job on Fez. Kingston is a second offline sensitivity
check. Neither a second hardware job nor a split is included. Allowing 4 s
of overhead at the published 350 µs shortcut gives 16.9024 s, leaving
15.488% of the budget. The registered 18.7456 s planning limit leaves only
6.272%. Both are below 20 s but neither preserves 25% of it. A second subjob with
2 s of added overhead would also miss the reserve in the shortcut model.

Keep the launch on HOLD until independent evidence covers a single subjob,
overhead ≤4 s, current timings with the intended options, the 25% estimate
margin, physical usage <20 s and both budget checks. Require the reviewed
frozen implementation and circuits, independent witness and Chris's explicit
authorization. Retain the 19 s option and accepted-usage limit. IBM warns
that cancellation may lag and that usage measurement is periodic. A timeout
and a later usage check cannot guarantee a hard cap. AA grants no permission.

## Clean-room boundary

Base `d04067ec5874ba95161eaaa8f4c809d154cbdb26` from brief `09af924`.
The clone failed TLS certificate validation. Verification stayed enabled.
The GitHub ZIP comment matched the full base and its file SHA-256 was
`abfe904e66d9fed8a0242910e14c8e9eb8b668daeb6cee0d9c6fd2d02f67ab60`.
The walk reference used the registration and the published
[ZD run note](2026-12-30_gauge_walk_hw4.md) as its specification. The published results
were visible, so the reference was written independently with known targets.

| Local clock, UTC | Event |
|---|---|
| 17:24:49 | AA freeze above, before computing AA predictions |
| 17:26:58 | [Reference](../impl/gauge_walk_hw4_ref.py) complete and hashed, production source, evidence and tests still unextracted |
| 17:27:15.892148 | First opened `src/simtheory/quantum/gauge_walk_hw4.py` |
| 17:27:15.897827 / .900178 | First opened packet and production tests |

These are local records without a trusted timestamp. The reference stayed
byte-identical after the freeze. It imports no project code. The adapter
in [the tests](../tests/test_gauge_walk_hw4_ref.py) came afterward.
The production batch helper imports its older hw2 dependency. The sparse
checkout loaded that dependency read-only from the original ZIP. No source
or frozen input was edited. A temporary Python audit hook blocked socket
connections, name resolution and datagram sends during local SDK work.

| SHA-256 identity | Digest |
|---|---|
| ZD registration | `8cdd80038c933d0db18d7baca20484941835e35f9b9bcf9a3edc86be505ab081` |
| AA reference before reveal | `3eafe3b98e738995bfd5c4b367a0fc8996c141937f6fc13d82e9023819989881` |
| Ordered manifest on each target | `89f5bd267fc212a55bd887867e52d4ee2bf680253990caa9cd35c26858ece270` |
| [Pinned packet](quantum/2026-12-30_gauge_walk_hw4.json) with final LF | `fb484f0e1c55021fcc83b9c89c2f90247762ae6d58bea4fb3964fe1a8eefc6da` |
| Compact production replay | `ee5d84e9178ed48245e836768a9130b87481663e938ea2231d6cba3b2841ad2f` |
| Projection ignoring only CPython patch | `89193cdf7c0a18087f5cd2e00c9b62a91f1da00a634315143f21a633a9f40853` |

## What matched

For each output coin and position, the reference pulls the sum or
difference from the previous or next ring vertex. A crossing of the
3–0 seam changes sign at π. This reduced ring describes a pair of
nearest-neighbour ticks in the contract. The endpoint phase change
between gauges preserves every squared amplitude. Integer weights divided
by 2^k give all eight probabilities. There is no EM advance, state write
or floating-point input to the ledger. SDK amplitudes are audit data.

* All 96 ideal probabilities matched the table and the production integer
  predictions exactly, including the controls and all zero bins. Across
  both targets, 24 ordered case/hash/hash/shot rows and 48 QASM3 strings
  matched byte for byte. The 768 probability comparisons on logical,
  native and both reimports had maximum absolute error 1.5543122344752192e−15
  against 1e−12. The ten walk circuits also matched every basis column
  after the specified endpoint phase change.
* The first independent simulation matched each of 110,592 recorded
  three-bit outcomes in place and all 288 count bins. A separate process
  replayed the frozen seed. The production rehearsal reproduced the
  compact packet exactly, including the Python patch. Replays add no
  statistical observations.
* Independent integer inversion of the Wilson score inequality used
  binary search on billionths, reflecting the lower endpoint for the
  upper bound. All 3,073 hit counts agreed with production and with
  90-digit decimal evaluation. Every event interval, wrong-parity
  upper bound, total variation, fitted model and diagnostic agreed.
  The reference exposes 59 slacks per batch. Taking the minimum of each
  pair of band slacks and merging three algebraically identical bright
  inequalities gives all 44 production slacks, 132 exact matches.
  The 81 fits include the coherent, dephased and zero-flux models.

| SHA-256 of 12 concatenated shot strings, without LF | Digest |
|---|---|
| Ideal | `1b675dc2bd32a6411dfb6443fa850be3b94e4e9ea71921e829825151c6c339b9` |
| FakeFez | `6fed7dcb6a2f7e9c42a836608116b65d95c9fe6706a50ca1eefa56b37cc55a38` |
| FakeKingston | `cab52fc9562965ffdb1de4f04dbe78a1bdaa84e95a31a12d719c68e3503b2de1` |

### Gates on the recorded counts

Each lower gap uses the bright lower Wilson endpoint minus the other
arm's upper endpoint. All strict comparisons use fractions before display.
The weakest primary gap clears 0.45 by 0.203494162 on Fez and 0.214351169
on Kingston. The closest gate on each model is the step-two control.

| Statistic | Required | Ideal Aer | FakeFez | FakeKingston |
|---|---:|---:|---:|---:|
| Step 4, zero − π | >0.45 | 0.716719845 | 0.653494162 | 0.670395342 |
| Step 6, π − zero | >0.45 | 0.722434065 | 0.653667335 | 0.664351169 |
| Step 3, zero − π | >0.25 | 0.462896155 | 0.428992135 | 0.432734709 |
| Step 5, zero − π | >0.25 | 0.468733216 | 0.406711587 | 0.431145239 |
| Step 2, absolute upper | <0.12 | 0.054472695 | 0.057642796 | 0.056825863 |
| Smallest slack | >0 | 0.065527305 | 0.062357204 | 0.063174137 |
| Reference and ZD | All gates | PASS | PASS | PASS |

The conditional one-bit fractions were 257/355 and 254/285. Both noisy
batches exceeded 3/7 on the lower bound. Ideal had no peak errors, so
its diagnostic was inconclusive. This check has no vote. The intervals
assume stationary independent shots and carry no joint guarantee.
The walk tests phase-sensitive interference in a small Clifford model.
It supplies no hardware success probability, field-free solenoid result,
quantum advantage or evidence of molecular binding.

## Independent cost estimate

IBM's published [workload usage guide](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/estimate-job-run-time)
models roughly 2 s per subjob plus repeated initialization, instruction
duration and repetition delay. Its shortcut for a basic job uses 350 µs
per execution. Twelve fixed circuits at 3,072 shots give 36,864 executions
per device, with no PUB expansion, mitigation, twirling, extra calibration
circuits or retry. Use job mode. Queue time is outside this estimate.
The [plan definitions](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview)
equate a standard resource unit to 60 seconds of QPU lock time. The shortcut
is about 0.24837 RU, versus 0.33333 RU for 20 seconds. No account-specific
price or available balance is assumed. See also IBM's
[maximum execution time](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/max-execution-time)
and [cost controls](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/manage-cost).
Only indexed documentation was consulted.

For a second estimate I read the four pinned wheel JSON files directly,
without using the production timing code. For each circuit add the 250 µs
default delay, initialization on each of wires 2, 3 and 4, and every
physical gate and readout on its actual wires. RZ is virtual and barriers
have no pulse duration. Sum in series, rounding each shot up to ps.
Multiplying each of the twelve times by 3,072 and adding 2 s yields
the serial estimate. The two snapshots date to 2025-02-26 and 2026-04-15.
Neither measures current QPU timing or control overhead.

| Quantity | ibm_fez model | ibm_kingston model |
|---|---:|---:|
| Longest serial shot | 261.304 µs | 265.744 µs |
| Serial with 2 s, seconds | 11.602260992 | 11.764438016 |
| Time left to 18.7456 s | 7.143339008 | 6.981161984 |
| Time left to 20 s | 8.397739008 | 8.235561984 |
| Budget remaining | 41.989% | 41.178% |
| All shots at longest duration with 4 s | 13.632710656 | 13.796386816 |
| 1.25 × serial estimate | 14.502826240 | 14.705547520 |

The primary reserve test requires an estimate at or below 15 s so 5 s
of the 20 s budget remains. The shortcut gives 2 + 36,864 × 0.000350
= 14.9024 s, 3.8432 s below the planning limit. As a separate sensitivity,
1.25 × 14.9024 = 18.628 s, also below 18.7456 s. At 350 µs per shot,
total overhead can reach only 2.0976 s while keeping a 5 s reserve.
With 4 s overhead the mean inclusive shot time must stay at or below
298.394097 µs. The static estimates fit, but the registered 400 µs
ceiling alone cannot establish that.

## Test record

The [test module](../tests/test_gauge_walk_hw4_ref.py) compares complete
records and perturbs counts, events, controls, manifest order and shot
order. A one-position rotation of a raw memory row left the histogram
unchanged and failed the replay check. On each primary pair, moving 378
shots out of the bright event and 378 into the dim event gave gap
0.450665965 and PASS. Moving 379 per arm gave 0.449988790 and FAIL.
Both implementations agreed on both sides.

**Mutation summary.** Each named test ran first on the unaltered
reference, then on a single in-memory source substitution. Only an
assertion failure counted as detection. All 27 clean controls passed,
27 mutants were detected and none survived. The source bytes were
checked again afterward. The handoff command appendix contains the
complete substitution driver and its per-mutant stdout.

| IDs | Changed behaviour | Detecting test(s) | Killed |
|---|---|---|---:|
| M01–03 | Drop seam sign, reverse shift, prepare wrong control | exact_ideals | 3/3 |
| M04 | Score the wrong word | recorded | 1/1 |
| M05–07 | Change z, round either endpoint inward | full_grid_and_endpoints | 3/3 |
| M08–09 | Admit equality, allow diagnostic veto | strict_cut_and_nonvoting_diagnostic | 2/2 |
| M10–12 | Event-only TV, wrong parity bit, one-sided control | redistribution | 3/3 |
| M13–16 | Reverse step six, optimistic gap, lower primary or secondary gate | recorded, cross_thresholds | 4/4 |
| M17–20 | Wrong mixture weight, omit rival gap, bias fit, reverse bins | recorded | 4/4 |
| M21–22 | Sort manifest, increase shots | ordered_manifest | 2/2 |
| M23–26 | Change phase, CX, barrier or measurement wiring | logical_exports_and_basis | 4/4 |
| M27 | Price 300 µs per shot | timing_limits | 1/1 |

The local run used CPython 3.12.16, NumPy 2.3.5, Qiskit 2.6.3,
qiskit-aer 0.18.4, qiskit-ibm-runtime 0.53.0 and qiskit-qasm3-import
0.6.0. The registered initial layout was [2,3,4], optimization 0,
routing disabled, transpiler seed 11 and simulator seed 20261230.
All three batches used density matrices, memory and a single simulator
thread. No parameter search was performed.

Run from the base plus the AA files with a fresh output path.

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 QISKIT_NUM_PROCS=1 QISKIT_PARALLEL=FALSE
    ruff check impl/gauge_walk_hw4_ref.py tests/test_gauge_walk_hw4_ref.py
    MYPYPATH=src:. mypy --explicit-package-bases impl/gauge_walk_hw4_ref.py tests/test_gauge_walk_hw4_ref.py
    AA_HW4_REPLAY=1 python -m pytest -q -s tests/test_gauge_walk_hw4.py tests/test_gauge_walk_hw4_ref.py
    python -m simtheory.quantum.gauge_walk_hw4 --frozen
    python -m simtheory.quantum.gauge_walk_hw4 --rehearse ../zd-aa.json
    python -m simtheory.quantum.gauge_walk_hw4 --verify ../zd-aa.json

Ruff and mypy passed. The 34 original tests and 23 ordinary reference
tests passed together. The additional pinned SDK test ran separately
and passed, giving 58 total. The environment's AnyIO plugin emitted
a pytest deprecation warning. The first test draft moved 820 shots
from a bin containing 768. The scorer correctly rejected it. The
corrected fixture moves 768 and exercises the intended mixture bound.
Explicit package bases resolve the namespace of the reference when
checking both files together. These corrections changed no prediction,
reference bytes, frozen data or gate.
