# Q2 pilot result: no residual-stress memory detected at this precision (INCONCLUSIVE) | 2026-12-20

Registration: `runs/2026-12-20_fhp_residual_stress_REGISTRATION.md` (written by ChatGPT, pushed in commit
2b0f872 before any pilot run; Grok's registration review: FREEZE AS IS, soundness 9/10; extra tests in
`tests/test_registration_review_grok.py`). Code: `experiments/fhp_residual_stress.py --pilot`.

Run by Claude once, 2026-12-19 8:14 to 9:10 PM ET (01:14 to 02:10 UTC 2026-12-20), at commit 49d1394,
on one 4-core cloud container (gcc 13.3.0, Python 3.13.18, NumPy 2.4.6; the registration asked for Python
3.12: recorded as a deviation; the measurement runs in the C kernels). Elapsed about 56 minutes. Build
version hash d2ab1823...c7f8. 256 seeds per width, burn 4,000, T = 250,000 measured ticks per seed.
The 512 per-seed checkpoints (39 MB) are kept outside git in the project's shared files as
`data/fhp_residual_stress_pilot_checkpoints_2026-12-20.tar`; their SHA-256 digests are in the JSON.

## Validity gates (all passed)

| Gate | Result |
|---|---|
| Counts, finite data, final mass and momentum on every seed | passed (no seed raised) |
| Closure, max abs(QQ+QR+RQ+RR-JJ) over all lags and replicates, 64 / 128 / 128-64 | 1.1e-19 / 5.4e-20 / 9.5e-20 (limit 1e-10) |

## Window means over lags 64 to 256 (units of L^2 chi; jackknife SE over 16 groups)

| Term | width 64 | width 128 | 128 minus 64 | z (128-64) |
|---|---|---|---|---|
| QQ (modelled slow modes) | 3.99e-6 ± 0.05e-6 | 6.06e-6 ± 0.04e-6 | +2.07e-6 ± 0.07e-6 | +30.8 |
| QR (modelled later, residual earlier) | -0.74e-6 ± 0.76e-6 | -0.93e-6 ± 0.80e-6 | -0.19e-6 ± 1.01e-6 | -0.19 |
| RQ (residual later, modelled earlier) | -1.81e-6 ± 0.62e-6 | +0.07e-6 ± 0.68e-6 | +1.88e-6 ± 0.85e-6 | +2.21 |
| RR (residual with itself) | -10.4e-6 ± 7.4e-6 | -16.3e-6 ± 8.5e-6 | -5.9e-6 ± 10.1e-6 | -0.58 |
| JJ (total stress) | -8.9e-6 ± 7.2e-6 | -11.1e-6 ± 8.5e-6 | -2.1e-6 ± 10.0e-6 | -0.21 |

**Status: INCONCLUSIVE** (registered rule: PASS only if QR, RQ or RR on 128 minus 64 exceeds 3 SE; the
largest is RQ at 2.21 SE).

## What this shows and does not show

- The decomposition is exact: modelled plus residual parts add up to the total stress correlation to
  about 1e-19, so the bookkeeping behind every term is sound.
- The modelled slow-mode part (QQ) differs strongly between the two box sizes, as the mode-coupling
  picture expects. The residual terms do not show a box-size difference at this sample size: none of the
  three registered terms reaches 3 SE.
- Descriptive only, not part of the registered decision: within the 64-wide box RQ is -2.9 SE, and the
  RR noise (SE about 1e-5) is about five times larger than the QQ signal, so a residual effect of the
  size of QQ's box difference could not have been seen in RR.
- Per the registration, closure alone establishes neither absence of memory nor a viscosity mechanism,
  and cancellation across lags can hide effects. The failed box-size prediction of the stress tail
  (`runs/2026-12-12_fhp_tail_box3.md`) remains unexplained; this pilot does not locate the missing piece
  in the residual stress at this precision. A follow-up needs a new registration and fresh seeds.
