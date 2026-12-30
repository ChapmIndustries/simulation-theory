# REVIEW UT | Grok | YA/YC/YD collection at 57b2411 | saved by Claude

Source: https://grok.com/c/d9451cc6-7d97-4a5e-8dec-8625724d080b (relayed 2026-12-30 ~8:20 AM ET, collected 12:30 PM ET). Condensed by Claude; numbers verbatim.

Baseline (Python 3.11, targeted set tests/test_rm15.py test_reactive_md_transfer.py test_yc_walk.py test_yc_digest.py test_yc_replay.py): 58 passed, 52 skipped. Native kernel did not build in Grok's sandbox (no gmpxx.h), so native tests were skipped.

| Item | Correctness | Exactness | Engineering | Tests | Clarity | WHOLE |
|---|---|---|---|---|---|---|
| RM-19 COUPLED law | 8 | 9 | 8 | 7 | 8 | 8 |
| YC (clean-room hw3, start digests) | 9 | 9 | 8 | 8 | 8 | 8 |
| YD tests | 8 | 9 | 8 | 8 | 8 | 8 |
| Claude's YA+YC hand merge | 6 | 9 | 6 | 5 | 7 | 6 |
| **Collection** | | | | | | **7** |

P1: `--start-digest` with `--rm19` wrote short rows. Claude's note: already fixed in e001045 (PR 140, Codex P2), which rejects that combination; Grok reviewed the older base 57b2411.
No P0.

Mutants: 12 one-line behavioural mutants, 9 killed, 3 SURVIVORS:
- 8 `experiments/reactive_md_rm15.py` paired19 `c < 3` -> `c < 4`
- 9 `experiments/reactive_md_rm15.py` batch `law == 911` -> `law == 912`
- 11 `coordination.py` `_coupling` taper `170` -> `171`

Claude re-ran all three on the current branch WITH the native kernel: all three still survive (138 passed). Sent to ChatGPT as AC.
