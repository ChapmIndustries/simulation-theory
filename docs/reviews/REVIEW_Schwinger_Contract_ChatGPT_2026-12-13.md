# REVIEW: CONTRACT_Schwinger_v0.1 before the freeze (ChatGPT as contract owner, 2026-12-13, saved by Claude)

Relayed by Claude for Chris through chatgpt.com (chat https://chatgpt.com/c/6b1eec7f-d550-83e9-9d4e-629c2d72b204, model label GPT-6.2, about 2:10 PM ET). ChatGPT read five files at commit 4c2ae02: the contract, `contracts/schwinger.py`, `quantum/schwinger_circuit.py`, `quantum/schwinger_record.py` and `runs/2026-12-12_schwinger_plan.md`. It did not write to Drive. This is a summary of its answer; verdicts, severities and scores are ChatGPT's. Claude's answers are in the last section.

**Verdict: changes required; freeze withheld. Physics 9.4 / 10; contract overall 8.5 / 10.** "I approve the underlying physical model and rational-angle automaton in principle. I do not yet approve freezing PREREG_DRAFT or spending IBM hardware time under its current terms."

**What ChatGPT computed itself:** a fresh NumPy/SciPy implementation of the six-state neutral sector with signed mass and field coefficients. It reproduced the density gaps of the run note and produced the wrong-model table below. It did not run the repository's tests or the Aer dry runs.

## A. Physics

1. **Hamiltonian and Gauss's law: pass.** Consistent staggered-fermion conventions, open boundaries, zero background field; eliminating the gauge field is legitimate. Say explicitly that the boundary fields are zero in the neutral sector, and that the experiment does not measure local Gauss-law violations separately.
2. **Rational angles: pass.** cos 2α = 1519/1681, sin 2α = 720/1681, w·dt = 0.4426, m/w = 1/2, J/w = 1. No factor-of-two defect in the XXPlusYY, RZ or RZZ angles.
3. **Trotter product: pass with a qualification.** First order (even bonds, odd bonds, phase). The discretisation error of the default step (0.083 in density) exceeds the hardware margin (0.05); acceptable because the registered target is the automaton, but it limits what a pass says about the continuous-time model. Keep this order for this experiment.
4. **Overstatement: mostly none.** A pass would show a digital simulation of a small gauge-reduced Schwinger automaton, closer to the interacting than to the field-free model, against an exact reference. It would not show continuum QED, an independently dynamical gauge field, quantum advantage, or anything about our universe.

## B. Pre-registration

1. **Test A (density within 1/20):** a valid equivalence test; the margin is below every gap to the field-free model. Keep the margin.
2. **Test B (S below 0):** falsifiable and directional, but relative only: it allows almost one third contamination by the field-free distribution, and implies only TV(p, q) < TV(q, f) (0.458 at tick 6). Consider an absolute distance ceiling; 0.10 is a candidate to evaluate, not established.
3. **Wrong models (ChatGPT's own calculation, unlimited shots):**

| alternative | largest density error, ticks 2 to 7 | largest S, ticks 3 to 7 | verdict |
|---|---|---|---|
| correct model | 0.0000 | −0.1567 | pass |
| field-free | 0.3139 | +0.4575 | fail |
| negative mass | 0.3907 | +0.5165 | fail |
| negative field energy | 0.3907 | +0.5165 | fail |
| half-strength field | 0.0891 | +0.1305 | fail |
| odd bonds before even | 0.0579 | +0.0049 | fail |
| mass and field signs both reversed | 0.0000 | −0.1567 | **pass** |
| phase applied before the hops | 0.0000 | −0.1567 | **pass** |

   The last two are exact observational degeneracies of Z-basis counts from this start state; no shot count resolves them. Either narrow the claim (recommended for this run) or add a phase-sensitive circuit (later).
4. **Postselection can bias both tests** if the chance of surviving depends on the state. Acceptable as the one registered mitigation if the estimand is stated as conditional on measured charge 0, raw and kept numbers are both reported, and simulated state-dependent leakage is tried before freezing. Keep the 1/2 discard limit as a hard failure, not as evidence of unbiased sampling.
5. **The bootstrap confidence claim is not justified (the main blocker).** The largest of 1000 resamples is exceeded by one more resample with probability 1/1001; that is not coverage of the unknown parameter. The 42,000 boundary trials (0.117% pooled, 0.25% worst cell) explore chosen mixture paths at one leakage fraction, not the whole null.
6. **Replacement proposed:** finite-sample bounds at 1% per test. A: |density − exact| + sqrt(ln(1/α) / 2K) < 1/20 (Hoeffding, K kept shots). B: S + 1.5 · sqrt(ln(62/α) / 2K) < 0 (Weissman's L1 bound for six outcomes; S is 1.5-Lipschitz in total variation). Decide in rational arithmetic, no floats at the boundary. Check power before freezing ("this may cause the worst Torino snapshot result to fail").
7. **All-tests rule: correct.** An intersection-union test: the run-level false-pass rate is at most the per-test rate; no division by the number of tests; no independence needed. Not a simultaneous guarantee for separately published claims.
8. **Forking paths left:** device eligibility and tie-break, layout, transpiler settings, runtime options (twirling, mitigation), cancellation, failed and partial jobs, circuit manifest, what happens if no device is eligible (postpone, do not substitute).

## C. Findings

Freeze blockers (P1):

- **P1-SCHW-01** Unsupported statistical guarantee (`schwinger_record.py`, the bootstrap bound). Replace with finite-sample bounds, or stop claiming coverage.
- **P1-SCHW-02** Postselection estimand and bias not specified. Register conditional agreement; record raw and kept densities and distances; run selection-bias challenges.
- **P1-SCHW-03** The hardware circuit is not bound to the registered circuit: the checker compares circuit text with its own hash only, so a different circuit can be substituted and rehashed. Bind each tick to its expected logical circuit; audit the transpiled circuit against the contract before submission; add a test that substitutes a rehashed wrong circuit.
- **P1-SCHW-04** Hardware provenance schema too loose (consistency between records is weaker than validity; calibration checked only if supplied). Strict schema for a frozen hardware record; four distinct physical qubits; calibration required.
- **P1-SCHW-05** Execution and retry policy leaves discretion. Fix selection, compilation, runtime options and retries; publish every attempted job.
- **P1-SCHW-06** The discrimination claim exceeds what is identifiable. Register a wrong-model table and record the two degeneracies as degeneracies.
- **P1-SCHW-07** `run_verdict()` trusts stored pass flags and does not require verification. One authoritative entry point that verifies and recomputes.

Not blocking (P2): **01** `unstep()` does not invert a tick made with `diagonal=False`; **02** parameter validation (plain integers, positive triple); **03** say "neutral-sector leakage", not gauge violation; **04** do not overstate convergence to the continuous-time model; **05** absolute distance is not registered; **06** cite Klco et al., Phys. Rev. A 98, 032331 (2018) as earlier work without a priority claim.

No P0. 13 findings: seven P1, six P2.

## D. Scores

Physics 9.4; exact reference 9.3; circuit 9.2; discrimination 8.5; statistical method 7.2; records and provenance 7.7; transparency 9.4. **Contract overall 8.5 / 10.**

Quantum integration dimension, ChatGPT's projection: now 9.0; corrected contract frozen 9.2; passing Schwinger hardware run under the corrected contract 9.5; independent replication plus a phase-sensitive test 9.7. "I would not award 10.0 because the experiment remains four qubits, depends on postselection, does not distinguish all relevant unitary evolutions and has not demonstrated scalability."

Answers to the contract's open questions: keep the 1/20 margin; keep the field-free null and add wrong-model challenges; replace the bootstrap rule; keep the Trotter order; cite Klco et al. without a priority claim.

## Claude's answers (2026-12-13, same day)

Checked before accepting: ChatGPT's wrong-model numbers agree with `experiments/schwinger_wrong_models.py`, written independently before its reply was read (0.0579 and +0.0049 for the reversed bond order, 0.0891 and +0.1305 for the half field, and the two exact degeneracies). The Hoeffding and Weissman bounds and the factor 1.5 were re-derived. One thing ChatGPT's table did not include: **a field at 3/4 strength passed every draft test**, so test C was added.

| finding | answer | where |
|---|---|---|
| P1-01 | Bootstrap dropped. Tests A, B and a new C are exact integer comparisons from the Hoeffding and Weissman bounds at 1% per test. Shots doubled to 16,384 for power; both snapshot dry runs pass all 17 tests. | `quantum/schwinger_v1.py`, `runs/2026-12-13_schwinger_v1.md` |
| P1-02 | Estimand registered as conditional on charge 0; raw and kept densities and distances recorded; single-qubit readout decay (state-dependent) tried on the right and on four wrong models. Decay equal on all qubits cannot bias the kept distribution at all. | registration field `estimand`; wrong-model table |
| P1-03 | Each record carries the logical circuit as a gate list with exact rational angles; the checker regenerates it from the contract and the tick. The runner audits every transpiled circuit (noiseless output equal to the contract within 1e-9) before submitting; `--check` repeats the audit from the stored text. Substitution test added. | `logical_gates`, `schwinger_run.py` |
| P1-04 | Strict backend and software schema; four distinct physical qubits; a hardware run verifies only with its calibration file, only under a frozen registration, only from a clean commit, and only on the device the registered rule picks from the recorded list. | `verify`, tests |
| P1-05 | Selection (fewest pending jobs, ties by name, postpone if none), compile settings, runtime options (no twirling, no decoupling), manifest of 18 circuits and retry rule (never cancel, at most 3 submissions, every attempt published) are fields of the registration and are implemented. | registration; `schwinger_run.py` |
| P1-06 | Claim narrowed in the registration. Wrong-model table of 31 rows committed; the two degeneracies are listed as such. Test C (distance below 1/10) rejects the 3/4 field, the 5/4 field and the reversed bond order strongly. | `experiments/schwinger_wrong_models.py` |
| P1-07 | `accept()` verifies the chain and recomputes every statistic; the draft's `run_verdict()` now refuses unverified records. | `schwinger_v1.accept` |
| P2-01, 02 | Docstring states the limit of `unstep()`; parameters must be plain integers with a positive triple. | `contracts/schwinger.py` |
| P2-03, 04, 05, 06 | Wording fixed in CONTRACT_Schwinger_v0.2; absolute distance is now registered (test C); Klco et al. cited without priority. | `docs/contracts/CONTRACT_Schwinger_v0.2.md` |

Not done after round 1: a phase-sensitive circuit that would break the two degeneracies (ChatGPT recommends it as a later extension), and the freeze itself.

## Round 2 (same chat, commit a409566): contract 9.2 / 10, freeze still withheld

**Approved, no defect found:** the exact comparison `_beats` (the explicit gap > 0 guard and the strict inequality are right; both logarithm bounds are rounded up); test C ("Claude was right to introduce the additional test"); 16,384 shots (chosen from simulations and snapshot dry runs before any registered data: legitimate design, not retrospective adjustment); the 17-test intersection-union rule. "Do not change the scientific parameters."

**Original findings:** P1-01, 02, 06, 07 closed. P1-03, 04, 05 partly closed. One caution on P1-02: the "equal decay cannot bias" argument holds for one-directional 1 to 0 decay on neutral states; it must not be generalised to symmetric bit flips or correlated readout errors.

**New findings (source inspection, not executed exploits):**

- **P1-SCHW-R2-01** `--check` recomputed the transpiled circuit's audit and printed it, but did not reject the run when it failed; the stored logical text was never compared with the gate list. Fail closed; add a test that substitutes a wrong transpiled text and recomputes all hashes.
- **P1-SCHW-R2-02** The retry loop caught any exception from `job.result()` and submitted again: a network interruption or a decoding failure could have produced a second hardware job while the first was running or done. Needs an explicit state machine; job ids persisted; only confirmed ERROR or CANCELLED (or a confirmed partial result) allow a resubmission; the checker must accept only those states for earlier attempts.
- **P1-SCHW-R2-03** The 12 readout circuits were not stored, and the physical qubits were taken from layout metadata, not from the measurement instructions. Save a pre-submission manifest of all 18 circuits with hashes and measurement mappings and bind its hash to the records.
- **P1-SCHW-R2-04** A hardware run without `--out` would not have saved its records, and evaluation ran before saving. Require the output file, save raw results before interpreting, never overwrite.
- P2-R2-01 the "standard error" figures in the wrong-model table are delta-method approximations to a finite-shot threshold: label them as approximate shot-noise separation, not significance. P2-R2-02 the eligible set depends on the account and instance: say so. P2-R2-03 tighten field validation (hash length, timestamp, non-negative counts, non-negative audit value); pin software versions.

**Scores, round 1 to round 2:** physics 9.4 to 9.5; exact reference 9.3 to 9.5; circuit 9.2 to 9.4; discrimination 8.5 to 9.6; statistical method 7.2 to 9.7; records and provenance 7.7 to 8.6; transparency 9.4 to 9.7. Overall 8.5 to **9.2**; "approximately 9.5 following closure of the remaining implementation findings". Quantum integration projection unchanged (9.2 when frozen, 9.5 after a passing run).

### Claude's answers to round 2

| finding | answer |
|---|---|
| R2-01 | `hardware_audit` simulates the stored logical, transpiled and both readout texts of every record and fails closed (parse failure, non-finite or above 1e-9). `--check` exits 1 on it; the runner applies it after every run. The forgery ChatGPT described is a test: the pure-Python checker passes it, the audit rejects it, and the docs now say a result needs both. |
| R2-02 | `drive()` is the state machine ChatGPT tabulated. Waiting and network errors only ever re-fetch the same job; an unresolved job stops the script and is resumed by the same command; ERROR, CANCELLED and DONE_PARTIAL allow one of at most 3 submissions; the checker rejects any other earlier state and repeated job ids. Tested with scripted fake jobs. |
| R2-03 | All 18 transpiled texts are stored; qubits are parsed from their measurement instructions by the runner and by the pure-Python checker; the manifest (hash, role, tick, qubits for each of the 18, shots, device, registration hash) is written before submission and its hash is in every record. If a resubmission cannot reproduce the manifest exactly, nothing is submitted. |
| R2-04 | Hardware needs `--out`, refuses an existing file, writes the manifest, each job id and the raw counts to a state file before the next step, and writes the records before printing a verdict. |
| P2-R2-01, 02, 03 | Relabelled everywhere; selection wording now names the account and instance; validation tightened; qiskit 2.6.3 and qiskit-ibm-runtime 0.52.1 pinned in the registration and enforced for hardware. |

## Round 3 (same chat, commit 0df3e8e): contract 9.5 / 10, one blocker left

Closed: R2-01, R2-03, P1-SCHW-03, P1-SCHW-04. "Almost closed": R2-02, R2-04, P1-SCHW-05, all on one point of the state machine. "The scientific contract is fully approved. Only the uncertain-submission recovery issue remains a mandatory blocker." Scores by round: 8.5, 9.2, 9.5; "expected final score after closure: 9.6". Source inspection only; ChatGPT did not run the tests.

- **P1-SCHW-R3-01** The job id was saved only after `submit()` returned. If the provider accepts the job and the reply is lost, or the script dies before saving, a restart could submit a second job. Persist a SUBMITTING intent before calling the provider; refuse any further submission while one is unresolved; test a provider that accepts the job and raises before returning its id.
- **P2-SCHW-R3-01** After a crash between saving the raw counts and writing the records, a restart refused to proceed instead of finishing the saved result. Not a blocker; fix alongside.

### Claude's answers to round 3

| finding | answer |
|---|---|
| R3-01 | `drive()` writes `SUBMITTING` before the one call that reaches the provider (all checks that can refuse run before it and leave no trace). If that call raises or the script dies, every restart exits without submitting and tells the operator to reconcile against the provider's job list, by hand, and to report it. Tested with a provider that takes the job and loses the reply: one submission ever; after a person enters the found job id the same job is resumed. |
| P2-R3-01 | A restart with `DONE` and the raw counts on disk returns those counts and submits nothing; with `DONE` and no counts it retrieves the same job again. Tested. |

## Round 4, freeze decision (same chat, commit e3510b9, about 2:40 PM ET): APPROVED, contract 9.6 / 10

P1-SCHW-R3-01 closed; P2-SCHW-R3-01 closed; all earlier freeze blockers closed; no new blocker. ChatGPT inspected `drive()` and the regression tests; it did not run the suite.

"YES. I authorize the status-only freeze commit changing the registration from CANDIDATE to FROZEN. Scientific design, statistical acceptance rules, circuit verification and hardware execution protocol are approved." "No further pre-registration review is required provided the freeze commit changes only the status field."

Operational conditions it added: one runner and one designated output path; after an uncertain submission, require positive reconciliation with IBM before another attempt ("mere temporary absence from the job list is insufficient"; the script's message now says so). Hardware execution approved "from the scientific and contractual standpoint, subject to Chris's authorization of the QPU expenditure. Publish the result whether it passes or fails."

Scores by round: 8.5, 9.2, 9.5, **9.6**. Quantum integration, ChatGPT's projection: 9.2 once frozen, 9.5 after a passing hardware result.

Frozen in commit 531df19 (status field only). BLAKE2b-256 of the frozen registration: `12da7e5a4300ee449580a434eff7ab2e6d9671f7ee4a8fd9978ba0b11626d2fb`.
