# Second quantum contract: the Schwinger model, exact and planned before hardware (Claude, 2026-12-12, 13:04 ET run)

**Historical draft.** Use the [archive instructions](../docs/ARCHIVE.md#schwinger-bootstrap-draft-pr-104-review)
to check the original records. Only in that worktree does `python experiments/schwinger_plan.py` reproduce
the bootstrap study with `.[hardware-plan]`. The live command retains the exact tables and exploratory
diagnostics. For the registered hardware experiment see the [Kingston result](2026-12-23_schwinger_v1_ibm_kingston.md).

**Nothing here is hardware data.** Every device number below comes from Aer with the noise model of an IBM calibration snapshot. The draft rule was never frozen.

## What was built

1. **`src/simtheory/contracts/schwinger.py`: an exact lattice gauge theory.** The Schwinger model (electrons, positrons and the electric field between them, in one dimension) as a discrete automaton whose gate angles all have rational cosine and sine (40/41, 9/41). Every amplitude is a Gaussian integer over a common integer denominator, so unitarity (sum of squares = denominator squared), charge conservation and reversibility hold as integer identities, and every target probability is an exact fraction. Parameters m/w = 1/2, J/w = 1. Contract draft: `docs/contracts/CONTRACT_Schwinger_v0.1.md`.
2. **`src/simtheory/quantum/schwinger_circuit.py`: the circuit.** Statevector equals the exact amplitudes up to a global phase for 2, 4 and 6 sites (CI). The final diagonal phase is dropped because it cannot change any measured probability.
3. **[`archived: src/simtheory/quantum/schwinger_record.py`](https://github.com/ChapmIndustries/simulation-theory/blob/0315e2546d1b20243378f26db353bfbd2b9b391d/src/simtheory/quantum/schwinger_record.py): records and a draft pass rule.** Same chained, exactly re-checkable records as the walk. Two tests per circuit on the charge-0 shots: A, density within 1/20 of exact; B, output closer to the model than to the same model without the electric field.
4. 51 tests (`tests/test_schwinger.py`, `tests/test_schwinger_circuit.py`, [`archived: tests/test_schwinger_record.py`](https://github.com/ChapmIndustries/simulation-theory/blob/0315e2546d1b20243378f26db353bfbd2b9b391d/tests/test_schwinger_record.py)), including an independent dense-matrix check, 13 kinds of tampering caught before and after re-hashing, and full recomputation of the committed dry-run records.

## 1. Exact results (4 sites)

| tick | w·t | density, automaton | density, continuous H | density, no field | TV(model, no field) |
|---|---|---|---|---|---|
| 1 | 0.443 | 0.2415 | 0.2355 | 0.2415 | 0.000 |
| 2 | 0.885 | 0.5003 | 0.4631 | 0.5758 | 0.107 |
| 3 | 1.328 | 0.3581 | 0.2811 | 0.5236 | 0.342 |
| 4 | 1.771 | 0.1965 | 0.1335 | 0.3355 | 0.399 |
| 5 | 2.213 | 0.2653 | 0.2463 | 0.4647 | 0.429 |
| 6 | 2.656 | 0.3779 | 0.3361 | 0.6918 | 0.458 |
| 7 | 3.098 | 0.3507 | 0.2680 | 0.5241 | 0.313 |

Pairs are created from the vacuum, then pulled back by the field: with the field off the density keeps climbing to 0.69, with it on it stays below 0.38 after tick 2. That difference is what test B asks hardware to resolve.

The automaton differs from the continuous-time Hamiltonian by up to 0.083 in density at this step size (0.251, 0.083, 0.027, 0.011 for w·dt = 0.79, 0.44, 0.21, 0.10). Hardware is judged against the automaton, which is exact; the distance to H is a stated modelling error, not hidden.

## 2. Dry runs on snapshots (draft rule, 8192 shots, bound = largest of 1000 resamples)

| snapshot | tick | two-qubit gates | dropped | density kept / exact | \|dev\| (upper) | S (upper) | A | B |
|---|---|---|---|---|---|---|---|---|
| fake_fez | 2 | 22 | 8.3% | 0.495 / 0.500 | 0.005 (0.017) | −0.041 (−0.025) | pass | n/a |
| fake_fez | 3 | 38 | 12.0% | 0.370 / 0.358 | 0.012 (0.025) | −0.143 (−0.121) | pass | pass |
| fake_fez | 4 | 54 | 15.6% | 0.211 / 0.197 | 0.015 (0.027) | −0.156 (−0.131) | pass | pass |
| fake_fez | 5 | 70 | 17.1% | 0.282 / 0.265 | 0.016 (0.027) | −0.164 (−0.141) | pass | pass |
| fake_fez | 6 | 86 | 20.1% | 0.383 / 0.378 | 0.005 (0.020) | −0.166 (−0.137) | pass | pass |
| fake_fez | 7 | 102 | 21.8% | 0.369 / 0.351 | 0.018 (0.032) | −0.118 (−0.090) | pass | pass |
| fake_torino | 2 | 22 | 11.7% | 0.493 / 0.500 | 0.008 (0.021) | −0.043 (−0.029) | pass | n/a |
| fake_torino | 3 | 38 | 15.6% | 0.373 / 0.358 | 0.015 (0.029) | −0.138 (−0.108) | pass | pass |
| fake_torino | 4 | 54 | 19.1% | 0.219 / 0.197 | 0.022 (0.035) | −0.151 (−0.125) | pass | pass |
| fake_torino | 5 | 70 | 22.0% | 0.289 / 0.265 | 0.024 (0.035) | −0.130 (−0.105) | pass | pass |
| fake_torino | 6 | 86 | 24.8% | 0.394 / 0.378 | 0.016 (0.029) | −0.150 (−0.121) | pass | pass |
| fake_torino | 7 | 102 | 27.3% | 0.382 / 0.351 | 0.031 (0.044) | −0.089 (−0.058) | pass | pass |

Both snapshots pass the draft rule; both record files verify ([`archived: runs/quantum/2026-12-12_schwinger_fake_fez.jsonl`](https://github.com/ChapmIndustries/simulation-theory/blob/0315e2546d1b20243378f26db353bfbd2b9b391d/runs/quantum/2026-12-12_schwinger_fake_fez.jsonl), [`archived: runs/quantum/2026-12-12_schwinger_fake_torino.jsonl`](https://github.com/ChapmIndustries/simulation-theory/blob/0315e2546d1b20243378f26db353bfbd2b9b391d/runs/quantum/2026-12-12_schwinger_fake_torino.jsonl), kind `fake-snapshot`). Their calibration hashes equal the snapshot files already stored for the walk dry run, so no second copy is stored.

Honest margins: on fake_torino tick 7 the agreement bound is 0.044 against a margin of 0.050. A real device somewhat noisier than its snapshot would fail test A there. That would be a result, and it would be published.

### Where today's noise ends the experiment: 6 sites

Same circuits on 6 sites (exploration, not registered). The field couples every pair of the first five qubits, so two-qubit gates grow fast.

| tick | two-qubit gates (fez / torino) | dropped | TV(kept, model) | TV(model, no field) |
|---|---|---|---|---|
| 2 | 68 / 60 | 20% / 27% | 0.023 / 0.032 | 0.176 |
| 3 | 108 / 109 | 27% / 35% | 0.049 / 0.081 | 0.347 |
| 4 | 172 / 177 | 36% / 44% | 0.129 / 0.179 | 0.428 |
| 5 | 232 / 230 | 43% / 49% | 0.136 / 0.169 | 0.424 |
| 6 | 302 / 287 | 48% / 52% | 0.174 / 0.195 | 0.507 |
| 7 | 345 / 341 | 51% / 55% | 0.140 / 0.188 | 0.472 |

On these snapshots 6 sites keep the signal for about 3 ticks (about 100 two-qubit gates); beyond that roughly half of all shots break charge conservation. This is one measured point on the project's "where does the classical/quantum boundary show up in practice" question, for snapshots only.

## 3. Is the draft rule honest about its error rate?

First version of the rule: the 999th smallest of 1000 resamples, read as a "99.9% bound". Measured at the acceptance boundary (true distribution placed exactly on the boundary by mixing the exact one toward the field-free one or toward uniform, 20% of shots outside the charge sector, 2000 trials per cell, 21 cells): false passes 0.21% pooled (90 of 42,000), 0.40% worst cell, twice the label. Grok's review asked for this to be fixed before freezing.

The cause is arithmetic, not the bootstrap: the k-th smallest of B resamples is exceeded with probability (B + 1 − k)/(B + 1), so the 999th of 1000 is a 99.8% bound. **The rule now takes the largest of the 1000 resamples** (expected false-pass rate 1/1001). Re-measured the same way: **0.117% pooled (49 of 42,000), 0.25% in the worst cell (5 of 2,000)**, in line with the expected 0.1% (a worst cell of 5 among 21 cells of 2,000 is ordinary scatter around 2). The dry-run verdicts did not change. The same arithmetic explains the walk's earlier measurement (995th of 1000: expected 0.6%, measured 0.7%, budget 1%); its frozen rule is unaffected.

The run rule requires all 11 tests to pass, so a false run-level pass is no more likely than the false one among them passing. Statements about a single tick carry the per-test rate.

Diagnostic outside the rule (Grok's suggestion): against the same model with half the field strength, the kept shots are closer to the full model at every tick on both snapshots (total-variation distance 0.015 to 0.042 against 0.066 to 0.262 on fake_fez).

## What this does and does not show

- Shows: an exact, reversible, integer reference for a lattice gauge theory; a circuit proven equal to it; a draft test that noise-model devices pass at 4 sites and that the field-free model fails; a record format anyone can re-check.
- Does not show: anything about real hardware. No quantum advantage (6 basis states). The continuous-time or continuum physics is approximated with a stated error.
- Not yet done: outside review of the contract and the draft rule; freezing; the hardware run (needs an IBM Quantum account, as for the walk).
