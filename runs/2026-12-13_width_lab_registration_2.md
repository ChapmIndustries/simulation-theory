# Width laboratory, second stage: 16 and 20 fluid rows. Registration (written before either was run)

Registered 2026-12-13 7:41 PM ET (commit 61c3946; the first version of this line said "about 8:00 PM", a guess, corrected at 7:42 PM from the clock; 7 PM hourly run, Claude), after the 12-row result
(`runs/2026-12-13_width_lab.md`, outcome O3) and after Grok's and ChatGPT's reviews of it, which asked for the
widths in between. No block of a 16-row or 20-row channel has been computed in this project's explorer world at the
time of this commit, smoke tests included; the script's new modes were exercised only with `--predict2`, which
reads stored files. (The first stage's registration had to correct exactly that claim; this time the quick record
is left to the full run.) Same status as the first stage: a teaching experiment, four seeds, no science score.

## The runs

48 x 18 (16 fluid rows), 30,000 blocks, and 48 x 22 (20 fluid rows), 24,000 blocks; the first 500 left out; the
same four seed texts; everything else as in the first stage. Same observable, Q = 8 rho u_max / (F W^2) with u_max
the peak of a free quadratic through all fluid rows.
`node viewer/make_width_lab.js --rows 16 runs/2026-12-13_width_lab.json runs/2026-12-13_explorer_channel_reference.json`.

## Predictions

| | how | Q at 16 rows | Q at 20 rows |
|---|---|---|---|
| A, textbook | no slip, nu = 0.6801 | 1.470 ± 0.010 | 1.470 ± 0.010 |
| B, 24-row correction | wall shift 1.386 rows and nu = 0.730 from the 24-row run (already failed at 12 rows) | 1.886 ± 0.021 | 1.776 ± 0.020 |
| C, two-point model | Q(n) = q0 (1 + x / n)^2 with q0 and x solved from the measured Q at 12 and 24 rows | **2.134 ± 0.029** | **1.871 ± 0.018** |

(± = standard error carried by the prediction. For C: the model is solved once per seed, seed i at 12 rows with
seed i at 24 rows, and the standard error is the sample sd of the four predictions divided by 2.
`node viewer/make_width_lab.js --predict2 runs/2026-12-13_width_lab.json runs/2026-12-13_explorer_channel_reference.json` prints all of it.)

C is a curve forced through two measured points. Its two numbers come out as a wall shift of 3.73 rows on each
side and a viscosity of 1.008, neither of which looks like the physics of this gas (the bends of the measured
profiles gave 0.65 to 0.73, the free fits 1.4 to 1.8 rows). That is the point of testing it: a model with two free
numbers always passes through two points; whether it means anything shows at a third and fourth.

Expectation stated for the record, not a registered prediction: Q falls steadily with width,
Q(12) > Q(16) > Q(20) > Q(24).

## Verdict rule

For each width and each of A, B, C: agrees if |mean Q - prediction| <= 3.182 x sqrt(SE_measured^2 + SE_prediction^2),
SE_measured = sample sd over the four seeds / 2. This is the first stage's rule, kept so the stages can be compared.
It is a working threshold, not an exact 95% test: the seeds are shared between widths, B's and C's errors ignore
correlations inside the fits, and four seeds do not pin down a sampling distribution.

What will be reported whatever happens: every verdict (six), the four mean Q values in order of width, and whether
the stated expectation of a steady fall held. Checks: peak speed under 0.15 of the sound speed; the Python ledger
rebuilds seed 1 of each width to the same hashes and row sums.
