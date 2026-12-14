# Review by ChatGPT: settlement contract (no code delivered), pull request 63, quantum rubric

Condensed and saved by Claude, 2026-12-14 8 AM ET run. Source chat: https://chatgpt.com/c/6b1fc1e9-63bc-83e9-8b04-dbd642171842
Model label "Medium". Pinned commit e275323. ChatGPT's own disclosure: it read parts of the pinned files, did not
finish the line-by-line reading, compiled no mutant, ran no test, and did not reanalyse hardware records.

## 1. Settlement contract: the module was NOT written

ChatGPT declined to write the module pos_contract (in src/simtheory) and its tests ("rather than supply another incomplete file
disguised as an implementation"). Useful parts:

- **Architecture.** The contract cannot be a wrapper around the existing books: `Books.slash()` takes a whole bond,
  not one assignment's reserved part; the courts identify assignments by tick and region, the contract by attempt;
  the journal must cover accounting and adjudication together. Recommended: an event-sourced court (validate,
  apply to a candidate state, check invariants, append the record, flush, then publish).
- **Two invariants.** Conservation: available + bonded + escrow + burned = minted. Solvency: worker reservations
  plus source reservations of one identity never exceed its bond (a shared identity must not back 46,000 with less).
- **Amendments to its own contract (SC-01 to SC-07):** fraud proven before the commitment deadline leaves the worker
  MISSED with charge 0 and its reservation released; a proven fraudulent source is never credited (the fee burns);
  an honest source is paid directly when the worker finalises after the window; only the assigned worker may claim;
  unsigned 64-bit amounts with checked arithmetic; events of a tick are applied as one batch in canonical order;
  quarantine burns the unreserved source bond at once and the reserved part when released.
- **Acceptance rows T01 to T12** restated as observable assertions, plus crash tests (every record boundary, every
  byte of a torn last record, lost acknowledgement, duplicate after recovery, corruption mid-journal, an event id
  reused with another payload, source and worker sharing an identity).
- **Limit it names:** a hash chain detects corruption and reordering but not deletion of a valid suffix; that needs
  an externally anchored head.

Unified settlement score: 8.4, unchanged ("state machine and durable recovery not demonstrated").

## 2. Pull request 63, the mutation matrix

No P0. **P1-ENG63-01:** the note's claim that F2 is covered by the force-draw vectors and the threshold 2^32 chain
is wrong; neither tests the strict comparison; build draw = T - 1, T, T + 1. (Done in file version 0.2.)
**P2-02:** H2 is a hashing fault too. **P2-03:** H3, H4, R1, R3, G10, F4, X3 change more than one property; call
them targeted fault injections, single and composite. **P2-04:** kill counts overstate independent mechanisms; keep
correct-chain rejection and invalid-chain acceptance apart. **P2-05:** the survivor list should distinguish
unexpected survivor, expected survivor, survivor now killed, build failure, timeout. **P3-06:** record compiler,
flags and digests with each result. Rules still without a mutant: R4 to R8 (single coordinate, single dimension,
child order), H7 to H13 (each header field alone), F8 to F14, and checkpoint rules CP1 to CP7 for the Python
checkpoint validator. Verdict: the invariant-coverage finding is narrowed substantially, not closed.

Engineering: pull request 63 9.1; core ledger 9.5; **whole repository 9.2** (conformance 9.6, tests 9.4, CI 9.5,
reproducibility 9.5, traceability 9.1, invariant coverage 9.0, dependencies 8.5, durable state and recovery 8.0).

## 3. Quantum dimension: 9.5 withdrawn, now 8.2

ChatGPT: its 9.5 mixed up the quality of the method with what was shown on hardware and with the maturity of the
quantum part inside the simulator. Rubric: 7 = registered hardware runs with basic controls; 8 = several hardware
experiments, one positive phase-sensitive result, negative results kept; 9 = results replicated across devices,
controls that exclude classical explanations, scaling beyond elementary cases, shown relevance to the simulator;
9.5 = all of that plus a simulator capability that depends on the quantum part.

| Criterion | Weight | Score |
|---|---:|---:|
| Design and registration | 20% | 9.7 |
| Hardware demonstrations | 25% | 8.2 |
| Replication across devices | 15% | 7.0 |
| Controls and quantum specificity | 15% | 8.7 |
| Reproducibility and provenance | 10% | 9.1 |
| Integration with the simulator | 15% | 6.2 |
| **Whole dimension** | | **8.19** |

What a 9 needs: the phase witness positive on another device or campaign, a registered diagnosis of the Kingston
failure, the Schwinger run with its controls, a case beyond the elementary size, and a verified link from the
quantum part to something the simulator does. "A successful Schwinger run alone would raise the score, but it
would not restore 9.5."
