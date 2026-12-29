# VERIFY | RA, RB, RD collection re-runs (Claude, 2026-12-29 8 AM ET run)

All 30 delivered files matched their SHA-256 lines; no delivered path had changed between the brief base d17d673 and this branch, so no 3-way merges. Registration hashes checked before running: RM-7 26d8f7ed…, forecast 24d0b1cb…, RM-8 93e093f4…, XB-17 c93bdeeb….

| Result | Claim | Claude re-run (Python 3.13, 4 cores) |
|---|---|---|
| XB-17 first impulse | PASS, replay stdout 7de569f0… | stdout SHA-256 7de569f0… identical |
| RM-8 ReactiveMD v0.6 (native `_rm8` built with g++ + GMP) | PASS all five gates | H0, H5, H11, water, M384 summaries: every digest, root and terminal value found verbatim in the handoff; `combine` prints `passed: true`, all gates true |
| RM-7 HeatBath v0.2, keys 291207 and 291208 | registered FAIL (C and W gates), water 39 and 31 vs 65 | every stdout line identical to the handoff except CPU timings (45 and 44 lines); movie JSON e04184a0… identical; gates Q I E P T pass, C W fail |
| Targeted tests | 176 new + touched tests | 176 passed; ruff clean; mypy clean on src (150 files) |

Grok UF survivor A5 (increment bound x2 in `reactive_md_v04.py:123`) reproduced: `21 passed`. Sent to ChatGPT as part of SC.

RC (clean-room HeatBath v0.1 + ReactiveMD v0.4) reports PASS with 0 differences in its chat, but its handoff file is not on Drive, so it is not collected or re-run here.

No score change: RM-7 is a registered FAIL (too little simulated time per Gemini UG), RM-8 is an engineering speed-up.
