# Width laboratory for explorer lesson 7: registration (written before the narrow channel was run)

Registered 2026-12-13 7:08 PM ET (7 PM hourly run, Claude). Scripts: `viewer/make_width_lab.js` (narrow channel,
JavaScript ledger) on top of `viewer/make_channel_reference.js` (the 24-row run already stored in
`runs/2026-12-13_explorer_channel_reference.json`). No block of the narrow channel had been computed when this file
was committed; the only timing run was of the wide channel.

## Why

ChatGPT's review of lesson 7 (`docs/reviews/REVIEW_ExplorerLesson7_PR55_ChatGPT_2026-12-13.md`) asked for a width
laboratory: a second, independently computed channel, a prediction the reader commits to before the reveal, and a
wall-corrected prediction that comes from a different run than the one it is tested on. Lesson 7 already says that
its slip reading "needs a prediction of the wall position made beforehand, from a different run". This is that test.
It is a teaching experiment for the explorer page, small and with four seeds; it is not one of the project's
registered science results and moves no science score.

## The run

- Narrow channel: 48 x 14 (12 fluid rows, walls on rows 0 and 13), density 1/4, force along e1 with threshold 2^24,
  the same four seed texts as the wide run ("hello universe", " 2", " 3", " 4"). 40,000 blocks each, the first 500
  left out. (Twice the wide run's length: half the cells and a flow about a quarter as fast.)
- Wide channel: the stored 24-row run, unchanged (20,000 blocks, four seeds).
- Per seed: F = 2 x firings / (fluid cells x counted blocks); rho = particles counted in the fluid rows per cell;
  u_max = peak of a least-squares quadratic through the speeds of all fluid rows; W = rows x sqrt(3)/2;
  **Q = 8 rho u_max / (F W^2)**. No-slip theory puts Q at 1/nu whatever the width.

## Predictions for the narrow channel's Q (nothing from the narrow channel is used)

| | how | Q predicted | standard error carried by the prediction |
|---|---|---|---|
| A, textbook | no-slip walls half a row beyond the last fluid row; nu = 0.6801 ± 0.0048 (`runs/2026-12-12_fhp_poiseuille.md`, 32 rows) | **1.470** | 0.010 |
| B, wall correction carried over | the 24-row run's virtual wall (0.886 ± 0.042 rows behind each wall row, so 1.386 rows beyond the textbook wall; effective width 12 + 2.773 = 14.773 rows) and its viscosity from the bend (0.730 ± 0.015); nothing refitted | **2.076** | 0.024 |

(`node viewer/make_width_lab.js --predict runs/2026-12-13_explorer_channel_reference.json` prints these.) B's standard
error treats the slip and the bend viscosity as independent and divides each sample sd by 2 (four seeds); they come
from the same fits, so it is rough. By construction B reproduces the wide channel (Q = 1.705); that is no test.

Put as the question the page asks: with half the rows, A says the peak speed falls to a quarter (times the ratio of
the realised F / rho); B says to 1 / 3.28.

## Verdict rule

Mean Q over the four narrow seeds, standard error = sample sd / 2. A prediction **agrees** if
|mean - prediction| <= 3.182 x sqrt(SE_measured^2 + SE_prediction^2) (3.182 = two-sided 95% point of Student's t
with 3 degrees of freedom). Outcomes:

- **O1**: A agrees, B does not. No slip holds in the narrow channel; the wide channel's 16% is something else.
- **O2**: B agrees, A does not. The wall correction measured at 24 rows carries over to 12.
- **O3**: neither agrees. Report which side of each the measurement falls on. Above B would mean the virtual wall
  sits further out in a narrower channel (the registered channel runs point that way: 1.03 rows at 16 rows wide
  against 0.43 at 32, at a gentler push and a different fit window); between A and B, that it sits nearer.
- **O4**: both agree (the measurement cannot separate them; not expected, they are 41% apart).

## Checks that must pass for any verdict to stand

1. The Python ledger rebuilds seed 1 of the narrow channel to the same block hashes (200 and tip), firings,
   impulses and per-row integer sums.
2. Peak speed below 0.15 of the sound speed (0.707) in the narrow channel.
3. The narrow run's realised F / rho is reported next to the wide run's; they need not be equal.

Whatever the outcome, the lesson shows it, with the prediction that failed left on the screen.

**Correction, 7:10 PM ET, before the full run.** "No block of the narrow channel had been computed" is not exactly
true: in the same command that made the commit, the script's 600-block quick record of the narrow channel was run
once as a smoke test, and the first 300 characters of its output (two block hashes, total mass 855, 226 firings)
were printed. No speed, row sum or Q was looked at, and no prediction was changed.

**Note added after the result, 8:15 PM ET (the text above is unchanged).** The outcome was O3, above B. The wording
of O3 above reads that case as "the virtual wall sits further out in a narrower channel". ChatGPT's review pointed
out that B carries two numbers (wall position and viscosity), so a miss above B does not by itself say which one
moved; the run note's reading was rewritten accordingly. The verdict rule's 3.182 is a working threshold, not an
exact 95% test.
