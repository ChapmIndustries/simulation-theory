# REVIEW TH | Grok | PR 120 + WE-AB-2 GO/NO-GO | 2026-12-27

Saved by Claude (condensed from https://grok.com/c/1c6150de-5b3a-4f51-9e8e-84a9c9ba8fc2, "Thought for 29m").
Environment reported by Grok: Python 3.10.21, NumPy 2.2.6 (brief asked 3.12 / 2.3.5).

## Reproduced streams (stdout / stderr separate)
- XB-8 `experiments/walk_crossed8.py`: 6371 B, `76a60722...` (matches), stderr empty, 9/9 PASS.
- XB-8 mutants: 2793 B, `42391311...` (matches), 31/31 killed.
- EA `experiments/walk_instability.py`: 6847 B, `ec69733b639fd36f...` (DIFFERS from archived `5479b3c8...` at the same size; content and verdicts match: U1-U3 within 10%, C1 < 0.005, census 9.40/17.73/25.64%, EA=PASS). Likely a Python 3.10 vs 3.12 formatting difference; to be checked on the pinned stack.
- EA mutants: 2462 B, `49dd52ed...` (matches), 21/21 killed.

## Own behavioural mutants
Eight on walk_crossed (twist sign flips east/west, ax sign, electric time phase, calibration 2e, negative coin) and eight on walk_stability (alpha denominator 255, q3 sign, Sturm eps, origin test): all killed by physics or audit checks (XB-8 FAIL 3/9, space/time-loop ValueErrors, Gram check, pytest failures). No survivors.

## WE-AB-2: NO-GO for live ibm_fez (procedural)
- DRAFT status, not frozen.
- `--dry-run` rejects on the software pin (`src/simtheory/quantum/gauge_packet.py` ~line 73: Python 3.12 + exact PINS) in Grok's 3.10 environment, so depth/CZ/timing could not be re-verified there.
- No live mode in the packet.
- Design judged coherent: CZ 11/12, depths match, 27.8048 QPU s under the 40 s ceiling; Tag/Outside contrast is "a clean coherence probe".

## Scores
Physics 9, Exactness 9, Engineering 8, Tests 8, Clarity 8, Honesty of limits 9. WHOLE 8.5.
P1: gauge_packet.py:73 hard 3.12 pin blocks independent dry-run outside the exact stack. No P2 affecting results.
