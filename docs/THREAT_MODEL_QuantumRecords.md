# When can a quantum run show a false PASS?

At commit `25c29318d01abf229fab6ef658078335ae91de31`, a verified PASS means the supplied counts meet the registered rule. Establishing that the named device produced them on the first complete attempt takes independent evidence.

The December 23 Kingston Schwinger run is a valid **FAIL**. Only the density test at tick 4 missed its target. In a copy, moving 50 of 16,384 measurements from `1010` to `0101` preserves the total. The old result now contradicts the counts. Recomputing the result and chain gives **PASS**, even after the circuit audit. The density error drops from 0.0401 to 0.0365, below the 0.0371 limit. The original file and verdict stand.

## Who could change what?

- An operator seeking a success could switch devices, relax a limit, repeat the job or publish only a winner.
- An editor could replace the records, calibration snapshot and submission log together. Each line has a hash (a fingerprint) and, after the first line, the previous line's hash. Anyone rewriting the files can calculate fresh fingerprints.
- A faulty export, compromised runner or dishonest supplier could change counts, circuits, software labels or times before the first fingerprint exists. A reviewer could also trust a saved flag without checking it.

Assume the reviewer has trusted copies of the checker and intended registration. **FAIL** means a valid run missed the rule. **INVALID** means the evidence failed a check. A tick is one step of the model. A shot is one execution of a circuit. Simulations can pass too. Check the hardware label and corroborate it separately.

## How to check a claim

Under `src/simtheory/quantum/`, S means `schwinger_v1.py`, R means `record.py`, M means `momentum_record.py` and E means `record_engine.py`. H means `experiments/schwinger_run.py`. Lines refer to the commit above.

For Schwinger, call `S.accept` (468–476) with the trusted registration and decompressed calibration. It calls `S.verify` and recalculates the verdict. Also run the circuit audit with `experiments/schwinger_run.py --check` followed by the records path. `H.check` (420–432) recognises known registrations ignoring status text and calls `H.finish` (395–402). Exit code zero includes FAIL (446–447). The comparisons use measurements with zero net charge. Discarding more than half fails the tick (`S.evaluate` 258–262, 281–287). Different operations can give the same measured probabilities (S 66–68, 81–84).

For walks, verify with recomputation before using `E.Engine.run_verdict` (107–116), which reads stored flags. Supply calibration explicitly. `E.Engine.verify` (164–165) checks it only when supplied. See `momentum_run.py`, `dry_run` (107–108).

Add `test_` to each row name to find its function in `tests/test_record_threats.py`. **XFAIL** means the current check misses the change. Some edits hide warning signs without changing the score themselves.

### Position and momentum walks

| Test | Change to the stored run | Check or missing evidence |
|---|---|---|
| `replication` | Give the position replication the first job's ID | `R.verify_replication` 172–185 rejects reuse. |
| `walk_flag` | Flip momentum v1's failing tick 2 to PASS | `M.verify` 362–365 calls `E.Engine.verify` 159–162. Recalculation exposes the false flag. |
| `phase` | Inflate the phase diagnostic's ideal count | `M._phase_check_problems` 330–331 rebuilds it. This diagnostic does not affect the score. |
| `excluded` | Name Kingston on momentum v2 | `M._extra` 338–340 checks the exclusion. |
| `reuse` | Claim the momentum v1 job under v2 | `M._extra` 341–342 recognises that closed job. |
| `walk_text` | Substitute another tick's compiled circuit and hash | **XFAIL**. `E.circuit_errors` 58–62 checks text against its supplied hash. Replay the circuit and compare with independently retrieved job inputs. |

### Schwinger hardware records

| Test | Change to the stored run | Check or missing evidence |
|---|---|---|
| `digest` | Edit circuit depth without rehashing | `S.verify` 400–401 recomputes the fingerprint. |
| `parent` | Link the last line to the wrong predecessor and rehash it | `S.verify` 402–403 checks the link. |
| `splice` | Change one tick's job ID | `S.verify` 407–408 requires common job and software details. |
| `flag` | Mark tick 4 and its failed density test as passing | `S.verify` 449–451 compares the entire result with a fresh calculation. |
| `width` | Give an outcome three bits | `S.verify` 409–410 requires four. |
| `shots` | Drop a measurement and reduce the declared total | `S.verify` 411–412 checks the registered total too. |
| `counts` | Move the 50 measurements but keep the old result | `S.verify` 449–451 finds the disagreement. |
| `registration` | Double the allowed density error and refresh the registration hash | `S.verify` 404–406 compares against the expected registration. |
| `missing_tick` | Remove tick 4 and rebuild the circuit list and chain | `S.verify` 462–464 requires every tick in order. |
| `gates` | Delete a logical operation and refresh its hash | `S.verify` 417–419 regenerates the operations. |
| `text` | Replace the logical circuit text alone | `S.verify` 420–423 checks its hash. |
| `mapping` | Measure another physical qubit and refresh the hashes | `S.verify` 434–438 reads the measurement instructions. |
| `readout` | Drop one all-ones calibration measurement | `S.verify` 445–448 checks readout totals. |
| `compile` | Change the compiler seed | `S.verify` 424–427 compares settings. |
| `manifest` | Substitute the all-zero circuit and its hash for science | `S.verify` 454–456 rebuilds the manifest (the ordered list of 18 circuits for submission) and compares its fingerprint. |
| `audit` | Also replace that fingerprint | `H.hardware_audit` 104–125 simulates four texts per tick, checking the logical circuit, its compiled form and both readout circuits. `H.finish` 397–400 rejects the wrong output even when `S.accept` sees no error. |
| `calibration` | Claim another snapshot's hash while supplying the original or no file | `S.verify` 457–461 requires matching decompressed bytes. |
| `queue` | Make Fez tie Kingston at zero pending jobs | `S._backend_problems` 361–366 picks Fez alphabetically from the recorded list. |
| `retry` | Admit an earlier complete attempt | `S._backend_problems` 341–349 permits up to three distinct jobs. Only ERROR, CANCELLED or DONE_PARTIAL may precede DONE. |
| `version` | Report a different IBM Runtime version | `S._backend_problems` 350–357 checks Qiskit and IBM Runtime (S 89). Python and Aer only need nonempty version strings. |
| `dirty` | Mark the source tree modified | `S._backend_problems` 354–355 requires 40 lowercase hexadecimal characters. |
| `time_format` | Replace the retrieval timestamp with “yesterday” | `S._backend_problems` 335–336 checks the format. |
| `pre_ingest` | Score the altered counts from the outset | **XFAIL**. `S.accept` 472–476 has no separate copy. Recount IBM's measurements. |
| `invented_job` | Invent a job ID consistently | **XFAIL**. `S._backend_problems` 341–349 checks local agreement. Retrieve that job independently. |
| `selective` | Hide the first completed failure and show only a later apparent winner | **XFAIL**. `S._backend_problems` 341–349 sees only listed attempts. Reconcile provider history with a witnessed log. |
| `rebound_calibration` | Replace snapshot and hash together | **XFAIL**. `S.verify` 457–461 lacks an independent snapshot. Have a witness archive device properties at submission. |
| `hidden_device` | Hide Fez in that tie so Kingston wins | **XFAIL**. `S._backend_problems` 361–368 cannot reconstruct past queues. Independently capture the full list at selection. |
| `source` | Claim another plausible source revision | **XFAIL**. `S._backend_problems` 350–357 trusts labels. Require a signed build and witnessed execution environment. |
| `backdate` | Give a date before registration in the right format | **XFAIL**. `S._backend_problems` 335–336 lacks trusted time. Compare provider times with independent publication timestamps. |

## What would establish origin?

`H.pick_device` (197–205), `H.drive` (240–300) and `H.run_hardware` (305–319, 338–371) constrain an honest runner. It records intent before sending, blocks uncertain resubmissions and saves counts before scoring. The momentum runner refuses fresh IBM jobs under either closed registration (`dry_run` 26–30). Have an independent witness record the registration, manifest, every attempt and final chain hash as they become available.

[The roadmap](ROADMAP.md) schedules a two-identity IBM rehearsal on December 29, 2026 (110, 260–262). One identity has read-only access through the Reader role. Both must retrieve the same explicitly non-private completed job and match standardised results, measurement order and counts live and offline. The January 10, 2027 signed review requires that rehearsal and independent retrieval (133, 274). These safeguards are planned for hardware blocks. The current rehearsal reader expects just one circuit result (`ibm_readonly.py`, `derive_counts` 141–147). Comparing all 18 Schwinger results requires extending that reader.

Compare the job, device, submitted circuits and measurements with provider evidence. If the job cannot be queried, leave its origin unverified. Two readers can detect a local substitution when IBM retains the original. Both can receive the same false provider response. That risk needs independent device evidence or replication elsewhere. One retrieved job cannot rule out hidden attempts.
