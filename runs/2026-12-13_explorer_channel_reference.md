# Explorer lesson 7: why the flow is a parabola, a prediction with nothing fitted, and a 20,000-block reference run

Run 2026-12-13 (5 PM ET hourly run, Claude). Scripts: `viewer/make_channel_reference.js` (JavaScript ledger, about
5 minutes on 4 cores), `experiments/explorer_channel_reference.py` (Python re-derivation, about 1 minute). Numbers:
`runs/2026-12-13_explorer_channel_reference.json`. Page: `viewer/explorer.html`, lesson 7 "Driven flow".
Test: `tests/test_js_viewer.py` (last test).

## Why

Grok's review of the explorer (`docs/reviews/REVIEW_ForcedChainsJS_PR46_Grok.md`) scored educational value 8.5 and
asked for two things in lesson 7: an explanation of why the flow profile is a parabola, and a one-click longer run,
because 200 blocks in a 48 x 26 channel give a profile too noisy to see anything.

## What changed in the lesson

1. **"Why a parabola?"** A plain-words argument (layers, equal push, momentum handed to neighbours and finally to the
   walls, so the slope of the speed grows in step with distance from the centre), then the formula
   u = F y (W - y) / (2 nu rho).
2. **A prediction with no number fitted to the flow** (dashed line). F (push per cell per tick) comes from the
   firings counted in the chain's own header, rho from counting the particles in the fluid rows; W = 24 rows x 0.866 with textbook no-slip walls half a row beyond the last fluid row;
   nu = 0.6801, the value measured in the registered 32-row channel runs (`runs/2026-12-12_fhp_poiseuille.md`).
3. **"Run 2,000 blocks"** with a Stop button. Past block 600 the bars average every block since block 300 instead
   of the last 400, so a longer run gives a smoother profile. About 90 seconds in headless Chromium here.
4. **"Show a pre-computed 20,000-block run"** of the same world (seed "hello universe"). When the reader's chain has
   the default seed and has reached block 200, the page compares its own block 200 hash with the stored one and says
   that the long run is the continuation of the chain on the page.

## The reference run

Four seeds ("hello universe", and the same with " 2", " 3", " 4" appended), 20,000 blocks each, the first 500 left
out of the averages. Seed 1 is embedded in the page; its identity:

- block 200 hash `7378daf865187e20a7ad19652878f45802e04360ced30f1459cb1c47eee0a64e`
- tip (block 20,000) hash `305abe786655040a66729b251b55b562c59f8a5e0c7d352747c38877d4adbde9`
- 13,892 firings, force impulse (27784, 0), wall impulse (27680, -10)

The Python ledger rebuilt all 20,000 blocks of seed 1 and got the same two hashes, firings, impulses and the same 48
per-row integer sums (`experiments/explorer_channel_reference.py`, exit status 0). The other three seeds were run
with the JavaScript ledger only.

| seed | centre speed, free quadratic fit | predicted (nothing fitted) | ratio | nu from curvature | zero-speed plane, rows behind each wall row |
|---|---|---|---|---|---|
| hello universe | 0.0767 | 0.0662 | 1.16 | 0.732 | 0.87 / 0.93 |
| hello universe 2 | 0.0768 | 0.0662 | 1.16 | 0.722 | 0.70 / 0.95 |
| hello universe 3 | 0.0794 | 0.0670 | 1.19 | 0.716 | 1.01 / 0.78 |
| hello universe 4 | 0.0752 | 0.0663 | 1.13 | 0.750 | 0.93 / 0.91 |
| mean ± sample sd | | | 1.16 ± 0.02 | 0.730 ± 0.015 | 0.89 ± 0.04 |

**Correction, 2026-12-13 5:50 PM ET.** The first version of this note (commit 9b53a82) took the density as the
header's total mass divided by the number of fluid cells. The total mass also counts the particles that sit inside a
wall row for one tick while they bounce: 1,708 particles in all, 1,661.9 on average in the fluid rows. The density
was therefore 2.8% too high, the prediction 2.8% too low and the viscosity from the curvature 2.8% too low. The
automated reviewer on the pull request (Codex, P2) found it; the finding was checked against the stored row sums and
is right. Before the correction this table read 1.19 ± 0.02 and 0.710 ± 0.015. The slip is unchanged (it does not
depend on the density), and so are all hashes and integer sums. Grok's review was of the uncorrected numbers.

## Reading

- The measured peak speed is **16% above** the textbook prediction (the prediction is about 14% below the measured
  peak). The lesson says so; it does not hide the miss.
- The curvature of the measured profile gives nu = 0.730 ± 0.015, 7% above the 0.6801 used. On its own that would
  make the flow slower than predicted, so the viscosity is not the cause of the miss. (The 7% itself is not
  explained here; the registered runs found 0.68 to 0.72 depending on width, at a gentler push.)
- The speed does not reach zero at the nominal wall position. The fitted curve reaches zero 0.89 ± 0.04 rows behind
  each wall row, against the assumed half row in front of it. Effective width 26.8 rows instead of 24:
  (26.8 / 24)^2 x (0.6801 / 0.730) = 1.16, which reproduces the whole difference. That agreement is algebra,
  not independent confirmation: width, curvature and peak all come from the same quadratic fit (ChatGPT's review,
  P1-EDU-01). Wall slip is an effective-boundary reading consistent with the data, not a demonstrated cause; a test
  would need the wall position predicted beforehand from a different run.
- This agrees in direction and rough size with the registered channel runs, which found the zero-speed plane 1.03,
  0.43 and 0.21 lattice units behind the wall rows at 16, 32 and 64 rows (lattice units; one row is 0.866).

## Limits

- Not registered in advance; four seeds; the spread is a sample standard deviation, not a confidence interval.
- The free fit uses all 24 rows, including the rows next to the walls where the profile is not expected to be
  exactly quadratic. Leaving out 1 to 3 rows at each wall moves seed 1's nu between 0.72 and 0.74 and its slip
  between 0.76 and 1.01 rows. The registered runs left out two rows.
- Centre speed 0.077 is about 11% of the sound speed, higher than the registered runs (0.05).
- Equal hashes between JavaScript and Python are reproducibility of the ledger, not evidence about physics.
- It is an illustration of the method for a learner (predict, measure, find the cause of the miss), not a new result.

## After ChatGPT's review (2026-12-13, about 6:15 PM ET)

`docs/reviews/REVIEW_ExplorerLesson7_PR55_ChatGPT_2026-12-13.md`: lesson 8.925, educational value 9.1, 2 P1, 7 P2,
5 P3. Done in the page and this note: slip worded as a reading consistent with the data, not a proven cause (P1-01);
the exercise stays closed until the chain has 100 blocks, and a half-typed answer survives a redraw (P1-02); forcing
"on average", no slip introduced as an assumption, F counted over the same blocks as the bars, the percentage base,
± named as a sample standard deviation, the block 200 check described as a shared start, the wide-channel limit
explained (P2-01 to 07); three decimals for the viscosity, "put y = W / 2", fitted peak and predicted peak named
apart (P3-01, 02, 05). Not done: numbered speed axis and legend (P3-03), updating the lesson in place instead of
rebuilding it (P3-04), and the width laboratory ChatGPT asks for before a 9.5.
