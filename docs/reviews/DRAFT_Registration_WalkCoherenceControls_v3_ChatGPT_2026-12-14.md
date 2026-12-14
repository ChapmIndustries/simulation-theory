<!-- DRAFT by ChatGPT (GPT-6.2), 2026-12-14; saved by Claude from the chat. NOT registered, nothing frozen, no job submitted. -->

2.3 Proposed file: runs/2026-12-14_walk_coherence_controls_v3_registration.md
Markdown
# Controlled replication of the momentum coherence witness

Registration: hwalk-coherence-controls-v3
Date: 2026-12-14 UTC
Status: DRAFT — no hardware submission authorized before freeze.
Author: ChatGPT (GPT-6.2)

## 1. Background

The first registered momentum experiment failed on IBM Kingston.
The second passed on IBM Fez.

The historical headline remains one of two devices passed.

This experiment tests reproducibility across a fixed device panel
and introduces an end-to-end deliberately dephased control.

It also replaces approximate bootstrap-extreme decision bounds
with guaranteed finite-sample coverage bounds.

The previous registrations remain closed and their outcomes
are not overwritten.

## 2. Primary question

Can the registered Hadamard walk produce a momentum distribution
with the required interference contrast and closeness to the
contract prediction, while an otherwise matched deliberately
dephased walk produces the expected phase-erased distribution?

The claim concerns the observed circuits and measurement apparatus.

It is not a device-independent quantum witness, demonstration
of quantum advantage, or evidence that the universe is simulated.

## 3. Device panel

The panel contains exactly three devices:

1. ibm_kingston
2. ibm_fez
3. A third operational IBM Heron r2 or newer device.

Choose the third device from the eligible devices at the first
recorded discovery snapshot, excluding Kingston and Fez.

Selection:

- fewest pending jobs;
- ties broken by ascending lexicographic backend name.

Commit the complete discovery snapshot and resulting three
device names before submitting any circuit.

Once fixed, there are no substitutions.

An unavailable panel device produces an incomplete programme,
not permission to select a more favourable replacement.

## 4. Calibration replication

Two completed jobs are required from each panel device.

The two jobs must:

- use distinct provider calibration snapshots;
- have distinct calibration timestamps;
- be submitted at least 24 hours apart;
- use the same logical circuit definitions;
- use the same physical-qubit mappings where available.

Record all calibration identifiers, timestamps, mappings and hashes.

If the original physical mapping becomes unavailable, do not
silently select another mapping. Record the affected slot as
incomplete under this registration.

No intervening unregistered experimental jobs may inform changes
to the circuit, layout, compiler configuration or decision rule.

## 5. Experimental configurations

The full programme uses:

ticks = [2, 3, 4, 5, 6]
verdict_ticks = [2, 3, 4]
shots_per_circuit = 8192
start_coin = L

For each tick, retain the steps-grow position-register encoding
and the Fourier transform without swaps from
hwalk-momentum-L-v2.

The integer-contract momentum prediction is q_t(k,c).

The fully position-dephased rival is

d_t(k,c) = P_t(c) / N_t

where N_t is the encoded position-register dimension.

Use the exact registered contract predictions.

Do not fit either prediction to hardware observations.

## 6. Coherent circuit

For each tick t:

1. Initialize the original walk register and coin.
2. Prepare the registered start state L.
3. Apply the original registered Hadamard walk for t steps.
4. Insert a compiler barrier across position and coin.
5. Apply the registered momentum measurement transform.
6. Measure the position register and coin.

The measured outcome order must agree with the existing
momentum record encoding.

No readout mitigation, postselection or noise extrapolation.

## 7. Dephased control circuit

Let the position register contain r qubits.

Allocate r additional ancillas, all initialized to |0>.

Execute:

1. The identical initial preparation and t-step walk.
2. A barrier across the walk register, coin and ancillas.
3. For j = 0, ..., r-1, apply CNOT(position[j], ancilla[j]).
4. A barrier across all qubits.
5. The identical Fourier measurement transform on position.
6. Measure the position register and coin exactly as in the
coherent circuit.

The ancillas are not part of the scored output.

If measured for provider or diagnostic reasons, marginalize
over every ancilla outcome without postselection.

The coin must not be copied or dephased.

Do not replace the CNOT operation by a deterministic Z mask.

## 8. Proof of the ideal control

The walk can be written

|psi> = sum_(y,c) a_(y,c) |y,c>.

The ancilla-copy operation produces

sum_(y,c) a_(y,c) |y,c>|y>_A.

Tracing out the ancillas produces

rho_D =
sum_(y,c,c')
a_(y,c) conjugate(a_(y,c'))
|y,c><y,c'|.

Every coherence term between different positions is zero.

For the Fourier transform,

|<k|F|y>|^2 = 1/N.

Therefore the joint measured distribution is

p_D(k,c)
= sum_y |a_(y,c)|^2 / N
= P(c)/N
= d(k,c).

This equality holds exactly in the ideal circuit.

The absence of final swaps only permutes the momentum labels
and does not alter the flat conditional distribution.

## 9. Physical implementation and validation

Choose layouts and transpilation settings before hardware
submission.

The coherent and dephased variants must share the same physical
position qubits, coin qubit and measurement-transform mapping.

The dephased variant additionally requires reachable ancillas.

Publish the ancilla mapping and additional two-qubit gate counts.

Compiler optimization must not remove the dephasing operations
or move them across the Fourier transform.

Before freezing:

- simulate every coherent circuit noiselessly;
- verify equality to the contract distribution q;
- simulate every dephased circuit noiselessly;
- verify equality to d after marginalizing ancillas;
- verify logical and transpiled measurement bit ordering;
- retain and hash all compiled circuit descriptions.

Use exact arithmetic where possible.

For numerical statevector checks use maximum absolute
probability error <= 1e-10.

A failed ideal check prevents hardware submission.

## 10. Readout controls and phase diagnostics

For each verdict tick and each physical measurement mapping,
include the v2 all-zero and all-one readout circuits.

Include the v2 momentum-one phase-check circuit in the full
programme.

These remain diagnostics and do not alter the registered
primary decision thresholds.

Publish ideal-outcome rates and bitwise error rates.

Good performance on these diagnostics does not exclude
state-dependent or correlated measurement errors.

## 11. Interleaving

For each tick t the full circuit bundle contains:

coherent walk
dephased walk
all-zero readout
all-one readout
momentum-one phase check

Each circuit has 8192 shots.

Construct the ordered submission manifest before obtaining
hardware counts.

For first-calibration jobs use ascending tick order.

For second-calibration jobs use descending tick order.

Within each bundle alternate coherent-first and dephased-first
as a function of tick parity and calibration slot.

The readout and phase diagnostics follow the paired walk
circuits in their fixed order.

This is submission-order interleaving.

Do not claim provider execution-order interleaving unless
execution metadata establishes that ordering.

## 12. Per-circuit statistics

Let p_hat be the normalized raw outcome counts.

For every tick define

v_i = q_i - d_i
D = sum_i v_i^2
w_i = v_i / D

The contrast statistic is

C_hat = sum_i p_hat_i * w_i.

It is a normalized projection and may exceed one.

It is not a literal percentage or fraction of coherence.

Define

TV(a,b) = sum_i |a_i-b_i| / 2

and

delta_t = TV(q_t,d_t) / 2.

The coherent thresholds are unchanged from v2:

true C > 1/2
true TV(p,q) < delta_t

## 13. Guaranteed finite-sample bounds

Use one-sided alpha = 1/1000.

The sampling assumption is independent, identically distributed
outcomes within a circuit conditional on its compiled circuit
and physical device state.

Let n = 8192 and m = 2*N_t.

Define

R_w = max_i(w_i) - min_i(w_i)

h_C = R_w * sqrt(log(1/alpha)/(2*n))

h_TV = sqrt(log((2^m-2)/alpha)/(2*n)).

The guaranteed contrast bounds are

L_C = C_hat - h_C
U_C = C_hat + h_C.

The guaranteed upper distance bounds are

U_q = TV(p_hat,q) + h_TV
U_d = TV(p_hat,d) + h_TV.

Each relevant one-sided bound has failure probability at most
alpha under the stated sampling assumptions.

Proof for contrast: Hoeffding's inequality for bounded
independent random variables.

Proof for distance: total variation is the maximum discrepancy
over outcome subsets. Apply the one-sided Bernoulli Hoeffding
inequality and union bound over 2^m-2 nontrivial subsets.

Apply the triangle inequality to obtain U_q and U_d.

Use conservative outward rounding of all numerical bounds.

If a comparison cannot be resolved numerically, treat that
criterion as not passed.

No empirical bootstrap coverage assumption enters the verdict.

For historical comparison, also publish the original 1000
bootstrap resamples using a new committed random seed.

The bootstrap results are diagnostic only.

## 14. Coherent circuit decision

A coherent circuit passes if and only if both

L_C > 1/2
U_q < delta_t.

Equality is not a pass.

All three verdict ticks must pass.

Ticks 5 and 6 are secondary diagnostics in the full programme.

## 15. Deliberately dephased control decision

A dephased control passes its control requirements if

U_C < 1/2
U_d < delta_t.

Both inequalities are required.

The first establishes that the deliberately dephased circuit
does not satisfy the coherent contrast threshold.

The second establishes that the result is sufficiently close
to the specific phase-erased prediction.

Failure of the ordinary coherent test alone is insufficient.

A dephased circuit that fails either control requirement
invalidates that job as a successful controlled replication.

It does not justify discarding the job.

## 16. Job verdict

A job passes if and only if for every t in [2,3,4]:

- its coherent circuit passes both coherent requirements;
- its dephased circuit passes both control requirements;
- provenance and record validation succeed.

Missing counts, invalid records or unresolved comparisons
cannot be classified as passes.

A completed valid job not meeting these requirements is FAIL.

A slot without a valid completed job is INCOMPLETE.

## 17. Programme verdict

PASS requires:

- all six planned jobs completed and published;
- at least five of the six jobs pass;
- every device has at least one passing job.

Otherwise the programme is FAIL or INCOMPLETE, according to
whether all required valid records exist.

No early successful stopping is allowed.

No extra hardware attempts may replace a completed valid job.

Any subsequent experiment receives a different registered id.

## 18. False-pass probability

Define a false job pass as a passing result for a job whose
true distributions violate at least one required inequality.

Because all requirements must pass, at least one false
inequality must have been incorrectly certified.

The probability of this event is at most alpha = 0.001
for each such job, conditional on the sampling assumptions.

Consider the strong global null:

All six planned jobs violate at least one required
coherent or control inequality at a verdict tick.

Without assuming independence between jobs, let X denote
the number of falsely passing jobs.

E[X] <= 6*alpha.

The programme requires X >= 5, hence Markov's inequality gives

P(programme false pass) <= 6*alpha/5
= 0.0012.

This is 0.12%.

If the six job verdict errors are independent, the stronger bound is

6*alpha^5*(1-alpha) + alpha^6
= 5.995e-15.

Do not advertise the independence bound as unconditional.

The programme may also be evaluated against the composite null
that fewer than five jobs truly qualify.

Under that broader null, at least one false job pass is
necessary. A conservative union bound is

P(false programme pass) <= 6*alpha = 0.006.

Calibration separation alone does not establish independence.

No claimed error probability applies to arbitrary correlated
shot errors, a dishonest measurement apparatus or violation
of the sampling assumptions.

## 19. Full-budget configuration

Six jobs.

Five ticks per job.

Five circuits per tick:

coherent walk
dephased walk
readout zero
readout one
phase diagnostic

Total:

circuits = 6*5*5 = 150
shots = 150*8192 = 1,228,800

The full programme requires a provider usage estimate of at
most 450 processor seconds before submission.

This corresponds to an average of at most 3 processor seconds
per circuit, inclusive of allocated job overhead.

Record actual provider-reported processor usage separately
from elapsed wall time.

## 20. Reduced-budget configuration

The reduced configuration retains:

three devices
two calibration jobs per device
verdict ticks [2,3,4]
8192 shots per circuit
coherent and dephased pairs
all-zero and all-one readout
phase diagnostics

It omits ticks 5 and 6.

Total:

circuits = 6*3*5 = 90
shots = 90*8192 = 737,280

At the same planning allowance of 3 processor seconds per
circuit, the projected usage is 270 processor seconds.

The remaining 30 seconds is a budget margin, not a guarantee.

The reduced programme sacrifices information about the
higher-depth decay of interference and control performance.

It does not change the primary verdict ticks, thresholds,
sample size, device replication or programme pass rule.

Before freeze select exactly one configuration.

The reduced configuration is the recommended default when
the total available budget is 300 seconds.

Do not switch configuration after seeing hardware results.

## 21. Budget and incomplete execution

Before submission obtain provider usage estimates for the
frozen compiled circuits where supported.

Record the assumptions used in the estimates.

If the estimated total exceeds the selected configuration's
budget, do not submit under this registration.

If actual usage prevents later jobs from being submitted,
publish the completed slots and mark the programme INCOMPLETE.

An incomplete programme cannot pass.

## 22. Failed submissions and stopping

A job that was completed and returned a valid record is final.

A failed or cancelled submission without usable counts is
published with its provider status and consumed resources.

Replacement of a technically failed submission is allowed only
with identical frozen configuration and before the fixed
budget is exhausted.

Record every attempt, including failed attempts.

No selection based on measured counts is allowed.

## 23. Required record format

For each circuit record:

- registration id and frozen registration hash;
- configuration id;
- device and calibration slot;
- provider job id;
- logical and transpiled circuit descriptions and hashes;
- logical and physical qubit maps;
- complete outcome counts;
- expected shot count;
- control or coherent circuit role;
- walk tick and exact q and d predictions;
- contrast estimate and guaranteed bounds;
- distance estimate and guaranteed bounds;
- diagnostic bootstrap results;
- circuit verdict;
- software and compiler versions;
- calibration snapshot hash;
- submission manifest position;
- provider usage metadata where available.

The verifier independently reconstructs the registered
configuration and decision rule.

It refuses mixed registration ids, duplicate slots,
changed shot counts and inconsistent circuit roles.

## 24. Publication

Publish regardless of outcome:

- the complete device-selection snapshot;
- the frozen configuration and registration;
- every planned slot and its status;
- all completed job records;
- failed submission metadata;
- all coherent and dephased counts;
- readout and phase diagnostics;
- both finite-sample and historical bootstrap statistics;
- per-tick, per-job and programme verdicts;
- actual resource consumption;
- discrepancies between ideal control predictions and hardware;
- all deviations from this registration.

Retain the earlier Kingston failure and Fez pass alongside
the v3 results.

## 25. Interpretation

PASS supports reproducible controlled performance of these
specified walk circuits across this device panel and the
sampled calibration periods.

FAIL means that the registered controlled replication
requirements were not achieved.

INCOMPLETE means the registered programme was not completed.

A positive contrast alone does not establish closeness to
the contract prediction.

A failed dephased control does not establish failure of
quantum mechanics.

No result establishes quantum advantage, scalable fault
tolerance, independence from trusted measurement transforms,
or the Simulation Theory project's cosmological hypothesis.
