# VE | Explorer lesson 8 | 25 December 2026

Local pre-run plan against e9f3389335d52cd0e3cafaf5909933750868ab3e.
Hash this UTF-8 file (LF, including the final newline) before any trial.
These are classroom checks of the specified model. No fit or new physical law.

## Inputs

Use four periodic 224 by 3 boxes. All rows start identical. Start at tick
zero, all unspecified planes zero. Use the unmodified Python EMState.step
as reference. Vacuum uses v0.1. Plasma uses v0.2 with both counts initially
2^28 per node, mass 2^32. Every drive uses the v0.3 sheet on the plasma
codec. All divisions in the following launch and drive formulas use floor,
with nonnegative operands except the final signed source product.

* Free pulse, vacuum and plasma, 128 steps each. Let d = x - 24.
  Define g(z) = max(0, 4096 - z*z)^4. Start ey = g(4d) // 2^26 and
  bz = g(4d + 3) // 2^27. This offsets the magnetic pulse by the half
  cell and the half tick of the staggered grid for travel to the right.
* Cold plasma, low and high, 320 steps each. Drive column zero. For the
  transition n to n+1 use a 32-sample sine at index n (low) or 2n (high).
  The first quarter including both endpoints is 0, 818268, 1605091,
  2330230, 2965821, 3487436, 3875032, 4113712, 4194304. Reflect then
  negate for the other quarters. For a gentle start, m = min(n, 96).
  Sheet increment = sign(sample) times
  (abs(sample) * m*m * (288 - 2*m) // 96^3).

## Predictions and fixed pass rules

1. JavaScript and Python will give identical canonical state roots at
   genesis and every subsequent tick of all four runs, 900 comparisons.
   Any difference fails. On the Python trajectories require unchanged
   token totals and Gauss residuals at every tick. Check the browser's
   embedded sources against the tested JavaScript.
2. The wide pulse in vacuum should travel about half a cell per tick.
   At ticks 64 and 128 the x of the largest absolute ey in row zero
   (first on ties), minus 24, must be within two cells of 32 and 64,
   respectively. Make no such speed claim for the plasma pulse.
3. At fixed density the cutoff is 2 asin(1/8) radians per tick. The
   32-tick oscillation lies below it and the 16-tick one above it, inside
   the pass band. Measure the amplitude of each source rhythm at x = 24
   relative to x = 0. Use the modulus of the sum of row-zero ey at ticks
   n = 128 through 319 times sin(pi*(n-128)/192)^4 times exp(i*2*pi*n/P)
   with P = 32 or 16. Require nonzero denominators, a low ratio below
   0.05 and a high ratio between 0.80 and 1.20 inclusive. This window
   reduces startup leakage. The opposite travelling wave would need to
   cross 200 cells to reach the probe from the far side. No reflected
   energy or exact zero-field claim is made.
4. Open the HTML by itself offline. Exercise both experiments, pause,
   single step, reset, answer reveal and return to the gas and quiz.
   Require working controls, no missing asset or script error, and
   measured readings consistent with the checks above.

Record failures and any fixes explicitly. Do not retune these thresholds.
