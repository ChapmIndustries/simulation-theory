# Schwinger contract after the owner's review: exact pass rule, bound circuits, wrong-model table (Claude, 2026-12-13, 2 PM ET run)

Reproduce (needs `pip install -e ".[hardware-plan]"`):

- `python experiments/schwinger_wrong_models.py` (NumPy only, a few seconds; raw values `runs/2026-12-13_schwinger_wrong_models.json`)
- `python experiments/schwinger_run.py --backend fake_fez --out runs/quantum/2026-12-13_schwinger_v1_fake_fez.jsonl` (and `fake_torino`), about 20 seconds each
- `python experiments/schwinger_run.py --check runs/quantum/2026-12-13_schwinger_v1_fake_fez.jsonl` re-verifies the records and re-audits the stored circuits

**Nothing here is hardware data.** The device numbers come from Aer with the noise model of an IBM calibration snapshot. The registration was frozen in commit 531df19 after the fourth review round, before any hardware time; the snapshot records in this note were made while it was still a candidate, and differ from the frozen registration in the status field only.

## Why this run

ChatGPT, the contract's owner, reviewed CONTRACT_Schwinger_v0.1 at 2:10 PM ET (`docs/reviews/REVIEW_Schwinger_Contract_ChatGPT_2026-12-13.md`): physics 9.4, contract 8.5, **freeze withheld** on seven findings. While it was writing, the wrong-model script below was written independently; the two agree on every number they share. This note records the answers. The new contract text is `docs/contracts/CONTRACT_Schwinger_v0.2.md`.

## 1. Would a clean device running the wrong model pass?

Under the **draft** rule (tests A and B), at unlimited shots:

- no field, half field, double field, either sign alone, no mass, double mass, wrong hopping: fail, as intended;
- **a field at 3/4 strength passes all 11 tests.** The draft could not tell J from 0.75 J;
- reversed bond order fails only just (S = +0.005 at tick 3, density error 0.058 at tick 7; within about 3 standard errors of passing at 8,192 shots);
- reversing the signs of mass and field together, and moving the phase layer to the start of the tick, give exactly the contract's distributions. These are symmetries of Z-basis counts from this start state, not a weakness of the margins.

Under **registration v1** (tests A, B and the new test C, distance to the contract below 1/10), the same table at the registered 16,384 shots, with an approximate shot-noise separation for the strongest rejecting test (a first-order sensitivity diagnostic, not a significance level; the formal guarantee is the finite-sample rule of section 2):

| case | tests failed at unlimited shots | approximate separation |
|---|---|---|
| no field | 17 of 17 | 116 |
| half field | 13 | 62 |
| 3/4 field | 4 (all test C) | 83 |
| 5/4 field | 4 | 46 |
| double field | 16 | 201 |
| mass or field with the wrong sign | 17 | 363 |
| no mass / double mass | 15 / 16 | 123 / 111 |
| hopping at 1/2, 3/4, 5/4 strength | 14 / 10 / 11 | 391 / 95 / 68 |
| odd bonds before even | 7 | 56 |
| continuous-time Hamiltonian at the same times | 6 | 22 |
| device returns the start state; uniform noise on 16 outcomes | 17 | discard limit |
| uniform noise inside the neutral sector | 16 | 140 |
| contract mixed half and half with uniform noise | 5 | 15 |
| no field, half, 3/4, 5/4 field, each with 30% readout decay on the worst single qubit | 17 / 15 / 10 / 5 | 90 / 45 / 31 / 28 |
| mass and field signs both reversed; phase before the hops | 0 | identical output: cannot be rejected |
| contract mixed 3 to 1 with uniform noise | 0 | passes (the noise allowance) |
| contract with 15% readout decay on every qubit | 0 | passes: identical kept distribution |
| contract with 30% readout decay on one qubit | 0 at unlimited shots | borderline at the registered shots (2.6 to 3.5): would probably fail |

Two things worth keeping. Readout decay that is equal on all qubits cannot bias the postselected distribution at all, because every neutral outcome has exactly two 1s and survives with the same probability. (That is a statement about one-directional 1 to 0 decay acting on neutral states only; it does not carry over to symmetric bit flips or correlated readout errors.) Decay on one qubit only is state-dependent, which is the reviewer's worry; it does not rescue any of the four wrong fields tried.

The continuous-time Hamiltonian is itself rejected (separation about 22): a pass is agreement with the automaton, not with the continuum model.

## 2. The rule, exact

K kept shots; q the contract's distribution, f the field-free one.

- A: |density − exact| < 1/20 − sqrt(4.606 / 2K)
- B (ticks 3 to 7): S = TV(p, q) − ½ TV(p, f) < −1.5 sqrt(8.733 / 2K)
- C: TV(p, q) < 1/10 − sqrt(8.733 / 2K)

4.606 ≥ ln 100 and 8.733 ≥ ln(62 × 100): Hoeffding for a mean of values in [0, 1], Weissman et al. for the L1 error of an empirical distribution on 6 outcomes. Each test is decided as an integer comparison. False-pass probability at most 1/100 per test, and for the run (all 17 must pass), for independent identically distributed shots. This replaces "largest of 1000 bootstrap resamples", which is not a coverage statement.

## 3. Dry runs under v1 (16,384 shots, Aer noise models)

```
-- fake_fez --
tick  2q gates  kept   discarded  density raw/kept/exact   |dev|    TV to model raw/kept   S        A     B     C
   2        22  15065      0.081  0.494/0.495/0.500        0.0057   0.081/0.012            -0.0448  PASS  -     PASS
   3        38  14461      0.117  0.376/0.364/0.358        0.0057   0.122/0.018            -0.1513  PASS  PASS  PASS
   4        54  13890      0.152  0.248/0.216/0.197        0.0193   0.154/0.036            -0.1531  PASS  PASS  PASS
   5        70  13552      0.173  0.311/0.283/0.265        0.0175   0.187/0.037            -0.1587  PASS  PASS  PASS
   6        86  13038      0.204  0.401/0.385/0.378        0.0067   0.217/0.038            -0.1712  PASS  PASS  PASS
   7       102  12767      0.221  0.391/0.370/0.351        0.0196   0.227/0.035            -0.1139  PASS  PASS  PASS
-- fake_torino --
   2        22  14516      0.114  0.493/0.497/0.500        0.0034   0.114/0.008            -0.0470  PASS  -     PASS
   3        38  13793      0.158  0.384/0.370/0.358        0.0121   0.164/0.026            -0.1402  PASS  PASS  PASS
   4        54  13271      0.190  0.261/0.222/0.197        0.0253   0.194/0.046            -0.1408  PASS  PASS  PASS
   5        70  12782      0.220  0.321/0.287/0.265        0.0214   0.238/0.052            -0.1366  PASS  PASS  PASS
   6        86  12278      0.251  0.413/0.392/0.378        0.0144   0.266/0.055            -0.1468  PASS  PASS  PASS
   7       102  11874      0.275  0.405/0.379/0.351        0.0280   0.283/0.047            -0.0980  PASS  PASS  PASS
```

Both pass all 17 tests. Every transpiled circuit's noiseless output equals the contract within 4e-15, before sampling and again from the stored text.

How much room there is: at about 12,000 kept shots the rule allows a density error of 0.036 and a distance of 0.081. The worse snapshot uses 0.028 and 0.055. **That is not a wide margin; a real device on a worse day can fail, and the registration says the result is published either way.**

Why 16,384 shots and not 8,192: the same exact bounds applied to yesterday's 8,192-shot draft records pass on the fez snapshot and fail test A at tick 7 on the torino snapshot (0.031 + 0.020 against 0.050). The shot count was chosen from that, before any hardware data exists. Cost: 18 circuits, about 295,000 shots; estimated near 80 seconds of QPU time from the walk's 34 seconds for 123,000 shots (564 of 600 seconds are left this month).

The raw (not postselected) distance to the contract is 0.08 to 0.28: without the charge check the output is far from the model. The claim is conditional and says so.

## 4. What the checker and the runner now refuse

Two levels. `schwinger_v1.accept` (pure Python) returns INVALID for: a forged pass flag; a substituted gate list, including the registered circuit of another tick with its hash recomputed; a missing, failing or negative audit value; other compile settings; repeated or wrong physical qubits, or qubits that are not the ones the stored circuit text measures; readout circuits that are missing, altered or on other qubits; any of the 18 circuits differing from the pre-submission manifest; reordered, duplicated or missing ticks; a missing attempt log or job id; an earlier attempt that did not end in ERROR, CANCELLED or DONE_PARTIAL; a repeated job id; a missing commit; a changed registration; and for hardware: a registration that is not frozen, a modified source tree, other software versions, a missing calibration file, or a device that the selection rule would not have picked from the recorded list.

The **hardware audit** (`schwinger_run.py --check`, needs qiskit) simulates all four stored circuits of every record again and exits 1 on any difference above 1e-9, any text that does not parse, or any INVALID from `accept`. Tested with a forgery that keeps the registered gate list, swaps in another tick's transpiled circuit and recomputes every hash and the manifest: the pure-Python checker passes it, the audit rejects it. That gap is why a result counts only if both pass.

The **retry rule** is a small state machine, tested with scripted fake jobs (`tests/test_schwinger_run.py`): network errors and queueing never cause a second submission; a job that cannot be resolved stops the script with the job id on disk, and the same command resumes it; ERROR, CANCELLED and a partial result allow a resubmission, three submissions at most; a submission whose reply is lost is never followed by another one; a result already on disk is finished without submitting; hardware is refused under a candidate registration, without an output file, or over an existing one.

Tests: `tests/test_schwinger_v1.py` (16) and `tests/test_schwinger_run.py` (11).

## 5. Second review round (ChatGPT, 2026-12-13)

Contract 9.2 / 10 (was 8.5). Rule, test C, 16,384 shots and the 17-test run rule approved with no mathematical defect found; P1-01, 02, 06, 07 closed. Freeze still withheld on four findings in the run script (failed re-audit did not invalidate; a retrieval error could trigger a resubmission; the 12 readout circuits were not bound; hardware output was optional). All four were answered in commit 0df3e8e.

## 6. Third review round

Contract 9.5 / 10; "the scientific contract is fully approved"; R2-01 and R2-03 closed. One blocker left: the job id was saved only after the submission call returned, so a lost reply could lead to a second job. Now the intent is written before the provider is called, and an unresolved intent blocks every later submission until a person has checked the provider's job list. A result already on disk is finished on restart without submitting. Both are tested with fake jobs.

## 7. Fourth round and freeze

ChatGPT, commit e3510b9: both remaining findings closed, no new blocker, contract 9.6 / 10. "YES. I authorize the status-only freeze commit." Commit 531df19 changes the status field of `schwinger_v1.PREREG` to FROZEN and nothing else. BLAKE2b-256 of the frozen registration: `12da7e5a4300ee449580a434eff7ab2e6d9671f7ee4a8fd9978ba0b11626d2fb`.

To run it (Chris's PC, where the IBM key is; about 80 seconds of QPU time; ask Chris first):

```
git checkout main   # after pull request 49 is merged; or the branch of pull request 49
pip install -e ".[hardware-plan]"        # qiskit 2.6.3 and qiskit-ibm-runtime 0.52.1 are enforced
set QISKIT_IBM_TOKEN=...                 # never written anywhere by the script
python -c "from simtheory.quantum import schwinger_v1 as V, record as R; print(R.blake(R.canonical(V.PREREG)))"   # must print 12da7e5a...d2fb
python experiments/schwinger_run.py --backend ibm --out runs/quantum/2026-12-XX_schwinger_v1_ibm.jsonl
python experiments/schwinger_run.py --check runs/quantum/2026-12-XX_schwinger_v1_ibm.jsonl
```

One runner, one output path. If the script stops with "outcome is unknown", nothing more is submitted until IBM's job list has been checked.

## Limits

- No hardware data. The run needs Chris's yes for the QPU time.
- The guarantee is for shot noise. Drift within the job, correlated readout errors and charge-conserving gate errors are not covered by any bound; the margins are what absorbs them.
- The checker cannot prove a device produced the counts. It proves the verdict follows from the counts and that the counts were recorded against the registered circuits.
- Z-basis counts cannot separate the two degenerate models. A phase-sensitive circuit is future work.
- Four sites, six neutral states: classically trivial. Not a claim of quantum advantage.
