# REVIEW UP | Grok | WA/WC collection at 0cdfbb2 | 2026-12-30 (saved by Claude)

Chat: https://grok.com/c/14214b00-2cdd-4137-9407-30fb2fda65e4 (condensed by Claude; mutant diffs and summary lines verbatim).

Native `_qct.so` not built (no gmpxx.h in Grok sandbox); native tests skipped. Baseline of targeted suite
`python -m pytest -q tests/test_rm15.py tests/test_heh.py tests/test_reactive_md*.py`:
`1 failed, 174 passed, 12 skipped, 1 xfailed` (test_wc_service_guard: `datetime.UTC` missing on Python 3.10).

Physics checks: thermal sampler Gamma(2,kT) flux weighting correct; impact area-uniform; internal Maxwell, no ZPE (classical, as documented);
200 fs product-survival rule implemented (WAIT=ceil(200/DT)); Wilson 95% interval correct; scorer G = point ratio in [1/3,3].

Scores. WA: correctness 9, exactness 8, engineering 8, tests 7, clarity 9. WC: correctness 7, exactness 7, engineering 7, tests 6, clarity 8. **WHOLE 8.** No P0.

Findings
- P1 scripts/heh_preflight.py:9 `from datetime import UTC` fails on Python 3.10 (repo requires 3.11+; Claude: not a repo defect, pyproject requires-python >=3.11).
- P2 native build blocked in sandbox; WAIT / observer not executed.
- P2 scoring flags (1/3..3 band, interval-overlap bit, precise 0.7..1.3 band) not pinned by runnable tests.

Mutants (13; one-line, targeted suite; killed = failures > 1)
| # | mutant | summary |
|---|---|---|
| 1 | Gamma(2) -> Exp energy | 2 failed, 173 passed |
| 2 | impact = bmax*random() | 2 failed |
| 3 | Wilson z 1.6449 | 2 failed |
| 4 | point band [1/2,2] | **SURVIVOR** 1 failed, 174 passed |
| 5 | WAIT 100 fs | **SURVIVOR** (check inside importorskip("_qct")) |
| 6 | mean_speed mass index 0 | 2 failed |
| 7 | Baulch ch1 exponent 1.5 | 2 failed |
| 8 | unit scale 1e-10 | 2 failed |
| 9 | HeH SHOTS last 512 | 2 failed |
| 10 | KB x10 | 2 failed |
| 11 | RADIUS case0 4.1 | 3 failed |
| 12 | overlap criterion 2 / 1/2 | **SURVIVOR** |
| 13 | precise band 0.5/1.5 | **SURVIVOR** |
