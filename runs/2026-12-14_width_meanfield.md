# Width laboratory: how much of Q(W) does the mean-field closure give? (2026-12-14)

**Not a registered test.** The laboratory's four widths were already measured (`runs/2026-12-13_width_lab.md`), so
this is a calculation compared with known numbers after the fact. It is recorded because it answers a question the
laboratory left open: is the fall of Q with channel width an effect of correlations between particles, or does the
simplest closure, which has none, already give it?

**Program.** `experiments/width_meanfield.py`, written by Grok (review saved at
`docs/reviews/REVIEW_MeanField_Mutants_TamperV02_PR63_Grok_2026-12-14.md`), rerun here with identical output. Each
cell's six channels are independent probabilities; collision table with both tie bits averaged, bounce-back wall
rows, force of probability 1/256 along direction 0, order collide, stream, force; iterated to a change below 1e-13
per sweep; u_max from the laboratory's free quadratic fit; Q = 8 rho u_max / (F W^2), W = rows x sqrt(3)/2.

    python experiments/width_meanfield.py     # 24 s

| Rows | Sweeps | Mean-field Q | Measured Q (mean ± sample sd, 4 seeds) | Measured minus mean-field | in standard errors |
|---:|---:|---:|---:|---:|---:|
| 8 | 616 | 3.847 | not measured | | |
| 10 | 615 | 2.957 | not measured | | |
| 12 | 640 | 2.486 | 2.610 ± 0.112 | +0.124 (+4.8%) | 2.2 |
| 14 | 680 | 2.205 | not measured | | |
| 16 | 760 | 2.024 | 2.072 ± 0.036 | +0.047 (+2.3%) | 2.7 |
| 18 | 890 | 1.899 | not measured | | |
| 20 | 1041 | 1.809 | 1.860 ± 0.013 | +0.051 (+2.8%) | 7.9 |
| 24 | 1373 | 1.686 | 1.705 ± 0.030 | +0.019 (+1.1%) | 1.3 |

## Reading it

- **Most of the width dependence is already in the closure without correlations.** Between 12 and 24 rows the
  measured Q falls by 0.905 and the mean-field Q by 0.800, so 88% of the fall is a property of the wall rows and
  the finite width in the Boltzmann picture, not of particle correlations.
- **The simulation lies above mean field at all four widths, by 1% to 5%.** The sign is the one expected if
  correlations lower the viscosity seen by the channel slightly, but only the 20-row gap is large against its
  standard error, and four seeds per width give a poor estimate of that error. No power law can be read from four
  points and none is claimed.
- **What it does not show.** The program's mean density (1.421 at 12 rows) differs from the laboratory's measured
  1.409 ± 0.033 by less than its spread, and its force rate 0.001302 from the measured 0.001281 ± 0.000019 by 1.1
  sample standard deviations; a density mismatch of that size could account for part of the gap. The program was
  not differential-tested cell by cell against the JavaScript ledger; agreement of rho and F with the laboratory is
  the only check that it solves the same channel.
- **Next, if this is pursued:** the widths 8, 10, 14 and 18 rows are unmeasured, so the table above is a prediction
  for them made before any run. A registered test would state the band (mean field to mean field + 5%), run those
  four widths with enough seeds for a 1% standard error, and count how many land in it.
