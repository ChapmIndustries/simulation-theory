# Quantum chain 5: authenticated beacon on real NIST values, Go checker, paired steering, second review

Date: 2026-12-16 (2 PM Eastern run). Branch `claude/project-thread-ri5y2i`. Everything below was run in this
repository by Claude; an agent's own report of a result is not counted.

## 1. Authenticated public random values (ChatGPT wrote it, checked here)

`src/simtheory/quantum/qblock_beacon.py` is an offline checker for NIST Randomness Beacon 2.0 pulses. It uses only the
Python standard library: RSA signature (4096-bit, SHA-512, strict PKCS#1 v1.5 comparison), the output hash, and the
links between consecutive pulses. It plugs into chain 5 as the pulse lookup and raises the chain's own typed errors.

- `tests/test_qblock_beacon.py` (ChatGPT's 18 tests on a synthetic signed chain): 18 passed.
- Real data: pulses 2066072 to 2066091 of chain 2 and their signing certificate were fetched from
  beacon.nist.gov and stored in `experiments/golden/nist_beacon_chain2_pulses_2066072_2066091.json`.
  `tests/test_qblock_beacon_real_pulses.py` verifies all 20 offline (9 tests): the certificate's SHA-512 equals the
  `certificateId` in every pulse, all 20 signatures, hashes and 19 links verify, a changed random value, output,
  signature, precommitment or timestamp is refused, a key that differs by 2 is refused, and a gap is a missing pulse.
- The values ChatGPT reported (beacon id `ae2fc7e8...`, first output `3f81638c...`, last `457778a0...`) are the ones
  obtained here.

What this does not show: that any chain used these values; that a schedule was registered before its pulses were
published; that the certificate itself is the right one (the certificate chain is not checked; the descriptor must be
approved by someone independent). The fixture is historical test data.

## 2. Go checker for the chain 5 reference file (Grok wrote it, corrected here)

`impl/go/qblock5` compiles (Go 1.24.7), `go vet` is clean, its three unit tests pass, and it recomputes from
`experiments/golden/qblock_chain5_golden.json`: the start fingerprint, all 6 chain fingerprints, all 6 next states, and
all 72 next-state examples, with its own BLAKE2b.

As received it printed "OK 121 checks", but for any rejected record it could not decide it took the answer from the
file (`code = rc.Rule`). That fallback is removed. The checker now decides 21 of the 30 rejected records by itself and
prints the other 9 as NOT COVERED (wrong embedded height or parent, reused receipt, failing histogram, wrong verdict,
wrong successor, wrong successor root, wrong calibration sidecar, wrong shot count). It reports 112 checks.
`tests/test_qblock5_go.py` pins both numbers. It is a partial second implementation, not yet an independent verifier:
it does not parse the embedded measurement record, check sidecars against it, or recompute acceptance.

Tamper test (every one of the 532 values in the reference file changed, one at a time): changes to records, chain
fingerprints, pulses, next states and the 72 examples are caught; changes to sidecars, the manifest, the accepted
alternative REVEAL and the stored measurement-chain fingerprints are not.

## 3. Paired steering experiment (Grok wrote it, run here)

`experiments/qblock_steer_v6.py`, 500 trials per attack, every alternative submitted through `Chain5.append`, attacked
and honest chains compared trial by trial. Output in `runs/2026-12-16_qblock_steer_v6.json`: presign 16 (8,000 built,
500 admitted), withhold 16 (7,500 built, 0 admitted, all `C5-SELECT-INDEX`), abort and retry 10, histogram shaping 8,
grind previous 64 (1,000 built, 1,000 admitted). Paired disagreements: 0 in all five. Selective verification is
reported as undefined, not as a number.

Limit: these attackers are mild. Every REVEAL they build already carries the forced successor, so the run shows that
the alternatives do not change the state, not that a determined attacker was tried. ChatGPT's criticism of version 5
(finding P1-C5R-11) is only partly answered. A harder version is handed to Grok.

## 4. Second adversarial review (ChatGPT) and what was fixed

Raw: `handoff/raw/RAW_QBlockChain5_Rewrite_AdversarialReview_ChatGPT_2026-12-16b.md`, at commit e6eb3a3 (before the
chain 4 original-bytes fix and the whole-horizon check). Of its first twelve findings: seven closed, three partly
closed, two open. Eleven new findings (four P0), mostly in the registration layer. Whole Quantum score 5.5
(hardware evidence 4.0, ledger integration 6.0, adversarial integrity 5.0, reproducibility 7.0).

Fixed in the core this run, each with a test in `tests/test_qblock_chain5_review.py`:

| Finding | Fault | Fix |
|---|---|---|
| P0-C5R-02 | A manifest built on a list could be edited after the start, so an uncommitted circuit was admitted | `Chain5.start` keeps its own strictly typed, immutable copy of genesis and manifest |
| P1-C5R-03 (sidecar half) | A text sidecar raised `TypeError`; a `bytearray` sidecar was admitted | each sidecar must be exactly `bytes`, else `C5-SIDECAR`, before the embedded record is read |
| P1-C5R-04 (first half) | A typed REVEAL with an empty record cost a beacon lookup first | the argument is checked before any lookup |
| P1-C5R-07 (core half) | Malformed genesis or manifest escaped as `ValueError`; any `LookupError` (an adapter bug's `IndexError`) counted as a missing pulse | `C5-GENESIS`; only `PulseMissing` and `KeyError` mean missing, anything else is `C5-BEACON-ERROR` |

Registration layer ([`archived: src/simtheory/quantum/qblock_registration.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_registration.py), Grok's rewrite, checked here against ChatGPT's
counterexamples; 88 tests including 17 mutants, each with the unchanged-copy check):

| Finding | Before | Now |
|---|---|---|
| P1-C5R-03 (horizon half) | at the horizon an empty record or a wrong height reported the horizon | `C5-FORMAT` and `C5-HEIGHT` come first; a valid next record gets the horizon reject |
| P0-C5R-01 (part) | the wrapper's registration could be reassigned (horizon raised after the start) | the wrapper is frozen; the registration hash is bound into the registered chain's fingerprint, so two registrations that differ only in beacon id give different fingerprints. Unregistered fingerprints and the reference file are unchanged |
| P1-C5R-05 | only the first pulse was checked against 64 bits | a horizon whose last pulse does not fit is refused |
| P1-C5R-06 (part) | `stride=True` and a `bytearray` anchor encoded like the real thing; an all-zero experiment id was accepted | fields are exactly `int` and `bytes`; an all-zero id is refused (Claude's addition) |

Still open from this review: registration format with beacon descriptor and policy (rest of P0-C5R-01), validation
order and an authoritative registry (rest of P1-C5R-06), a FAIL reason other than the registered one is still
admitted under a registration, proof that
registration came before publication and suspension after a beacon conflict (P0-C5R-08), registered policy and attempt
accounting (P0-C5R-09), golden and mutant coverage claims (P1-C5R-10), steering (P1-C5R-11), hardware manifest gate
(P2-C5-12). No run may be called registered until these are closed.

## 5. Documents

Roadmap v1.4.2 (Gemini's rewrite, checked by script: no number, path or table row of v1.4.1 lost) with this run's
facts added. White paper v1.0.8 whole-paper score from Grok: 8.5 (accuracy 9, honesty 9, clarity 8, usefulness 9),
no unsupported sentence found; the first-time reader's score stays 7.5.
