# HF | Grok review of the GA-GE collection (ee0b5fa vs e984d16)

Saved by Claude from https://grok.com/c/31241eca-83f9-49ad-8cb4-b61dfc66f5a5 (2027-01-01 ET). Condensed; scores and findings verbatim in substance.

Setup: Python 3.11.2, natives not built. Baseline on the targeted set: 1 failed (tests/test_rm34.py::test_mirror_and_table_pins float slope equality; fixed on the PR branch in b10dc99), 164 passed, 55 skipped.

| Part | correctness | exactness | engineering | tests | clarity | WHOLE |
|---|---|---|---|---|---|---|
| (A) law 22 ZELDOVICH_SURFACES | 9 | 9 | 8 | 9 | 8 | 8.7 |
| (B) GC clean-room (CONTRACT_ZeldovichSaddle_v0.1) | 9 | 9 | 9 | 8 | 8 | 8.8 |
| (C) RM-33 | 8 | 8 | 7 | 8 | 7 | 7.8 |
| (D) RM-27e | 8 | 7 | 8 | 8 | 7 | 7.6 |

Findings
- A P1 test_rm34.py:155 platform-sensitive float pin (already fixed b10dc99). A P2 magic numbers (7*Q, sheet codes) and partition tables lack cross-refs; _PARTITIONS hard-coded.
- B P2 contract omits explicit HEIGHT default and some kick-scaling constants; no explicit "independent of electronic label/temperature" sentence.
- C P1 no explicit residual-heating gate for the bath; P2 dense bath-coupling code with few comments.
- D P1 several "published matched median" cells remain unverified, so the gate cannot close; P2 secondary citations flagged as such. Verified DOI 10.1021/acs.jpclett.7b03439.

Mutants (Grok's labels; Claude re-ran the three it marked SURVIVOR on the HA-HE branch with natives, targeted set incl. test_zeldovich_surfaces_ref.py, baseline 122 passed):
- zeldovich_surfaces height(3) return 0 -> 1: Grok SURVIVOR; Claude: 2 failed (KILLED by HB's new tests).
- zeldovich_surfaces prepare locality 7Q -> 6Q: Grok SURVIVOR; Claude: 1 failed (KILLED).
- zeldovich_saddle.py:30 barrier cut s >= 2Q -> 3Q: Grok SURVIVOR; Claude: 122 passed (STILL SURVIVES -> next brief: kill or prove equivalent).
- NOO weights, OON weights, closed-sheet forces, nonce check, barrier +1: killed per Grok. Mutants 9-12 given without diffs (discarded per brief rules).
