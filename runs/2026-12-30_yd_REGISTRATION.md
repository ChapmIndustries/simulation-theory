# YD | Native-free RM-15 regression checks | 2026-12-30

Local pre-run plan against 4fb88418eb35f95c3ad24e1b964102db3a013d3e.
Hash this file before the first test. The hash identifies the plan only.
This is an offline test of the Python scorer and clock constants. No new
physics runs, native build, rescoring of campaigns or hardware calls.

Use the UP selection on Python >=3.11, without experiments._qct.
Run python -m pytest -q tests/test_rm15.py tests/test_heh.py tests/test_reactive_md*.py
on the base and on the revised tests. Exercise each of the four one-line
changes below separately against old and revised tests, starting each
process without stale bytecode. The original descriptions are in
docs/reviews/REVIEW_UP_Grok_WA-WC_2026-12-30.md.

| UP | One change | Expected distinguishing case in tests/test_rm15.py |
|---|---|---|
| 4 | rm15_score.cell narrows the inclusive point band from [1/3, 3] to [1/2, 2] | A point at either original endpoint still passes. |
| 5 | reactive_md_rm15.WAIT uses ceil(100/DT) instead of ceil(200/DT) | The first accepted tick spans 200 fs and its predecessor falls short. Test separately from the optional native observer. |
| 12 | rm15_score.cell tests interval intersection with [1/2, 2] instead of [1/3, 3] | An interval entirely above 2 or below 1/2 can still intersect the original band even when the point misses. |
| 13 | rm15_score.cell widens precision bounds from [0.7k, 1.3k] to [0.5k, 1.5k] | An interval beyond 30% but within 50% of a positive estimate fails precision. |

Predict clean unmutated runs and no added failures on the original suite
for these changes. Count a kill only for an assertion failure on the
intended flag or clock with the revised tests. Collection, dependency
errors and skips do not qualify. Require 4/4 kills, restore both production
files byte for byte, repeat the unmutated suite and check the test file
with Ruff and mypy. Report departures and keep the project scores fixed.
