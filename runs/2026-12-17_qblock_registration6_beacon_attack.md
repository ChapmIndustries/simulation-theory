# 2026-12-17: strict registration layer (QRG6) and an attack on the beacon checker

Catch-up run (Opus), after PR 74 was merged.

## 1. Strict registration layer, written by ChatGPT

ChatGPT built the registration layer its second review asked for: `src/simtheory/quantum/qblock_registration6.py`, with tests `tests/test_qblock_registration6.py` and 31 planted faults in `tests/test_qblock_registration6_mutants.py`. A registration record now binds a beacon description and an experiment policy by hash. A chain can only be opened through a registry, and a second registration with the same experiment id and other bytes is a conflict. The policy is enforced on every block (allowed FAIL reasons, one circuit per neutral basis, the registered shot count, every attempt counted). After a beacon conflict the chain is suspended and a retry on the same state is refused. Publication evidence is a typed object; without it a run is "provisional only".

Checked here, not taken on trust:

- The four source files pasted from the chat have exactly the SHA-256 hashes ChatGPT reported from its own run.
- `pytest tests/test_qblock_registration6.py tests/test_qblock_registration6_mutants.py`: 47 passed. Each planted fault is also run against an unchanged copy of the module loaded the same way, which must behave like the real one.
- `ruff` clean, `mypy --strict` clean on the new module.
- `PYTHONPATH=src python experiments/qblock_registered_nist_demo.py` rebuilt `experiments/golden/qblock_registered_nist6.json` (six registered blocks on 20 real NIST beacon pulses) byte for byte: SHA-256 `0a39694a66262debfbe284a43f7df6ac59ddca5adba4b54bdc86886ca948b8b6`, the same hash ChatGPT reported.

Limits, stated by ChatGPT and confirmed: the demo is retrospective (the pulses were public before the registration) and its histograms are synthetic. Proof that a registration was public before the first selecting pulse is only checked against a synthetic trusted list; real publication, a durable registry and provider-signed accounting of hardware attempts remain open. Findings P1-C5R-10 (full conformance and an independent verifier) and P1-C5R-11 (full steering statistics) stay open.

## 2. Attack on the beacon checker, by Grok

Grok attacked `src/simtheory/quantum/qblock_beacon.py` (forged padding, short or even modulus, re-serialised fields, duplicate keys, integers as strings or floats, wrong certificate, timestamps outside the key window, gaps, forks, non-normal status, wrong chain, a 70 MB evidence file, beacon id collisions). Every case was refused with the expected error. It re-checked all 20 real signatures with the `cryptography` package: 20 of 20 agree with the checker. Its scores for the checker alone: correctness 9, strictness 9, test evidence 6 (before its tests landed).

Its 12 tests are in `tests/test_qblock_beacon_adversarial.py`. One was wrong as delivered (it expected the descriptor constructor to refuse a short modulus; the check happens when the descriptor is serialised): fixed here, and an even-modulus case added. 12 passed.

Behaviour worth knowing: after a gap in the pulse file, later pulses are not served either (a lookup past the gap raises `PulseMissing`). That is the cautious choice; the contract should say so.

## 3. Sent back

- Grok's Go checker round 3 does not run: it fails to read the golden file (a 64-bit height into an `int`), it only prints a note when its computed reject code differs from the expected one, and it prints "NOT COVERED 0" as a constant. Not landed; sent back with the error.
- Grok's steering experiment v7 ran here in 1 min 51 s but its numbers are artifacts: when every attack candidate is rejected the attacked chain never advances, so heights 2 and 3 are compared against a chain still at height 1 (up to 1,654 "disagreements" with 0 admitted candidates). Its gain bound is not a bound on a difference. Not landed; sent back with five specific fixes.

Raw replies: `handoff/raw/RAW_Registration_QRG6_ChatGPT_2026-12-16c.md`, `handoff/raw/RAW_BeaconAdapter_Attack_PR74Review_Grok_2026-12-16c.md`, `handoff/raw/RAW_QBlockChain5_GoVerifier_Round3_Grok_2026-12-16c.md`, `handoff/raw/RAW_QBlockSteer_v7_Grok_2026-12-16c.md`.
