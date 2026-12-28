# FD | Explorer 14 and 15 | Replay plan

27 December 2026. Freeze these LF bytes and hash them locally before running
any generator, simulation, test, browser exercise, mutation or replay.
Base 2688319f0f1e4514d2fa229800e6a20cd03a5aea. The public measurements
and DD delivery are known. This is an engineering and teaching replication.
No new physical effect or learning outcome is being predicted.

## What should a learner see?

* Bring DD forward from d8746ace1a3065a5291d0021350246760a7f8993. Diff
  both commits for every delivered path. Keep DD's registration intact.
  Test both mirrored settings on the shared clock. In both controls the
  rates should tie at 0.432915316 rad/tick. In the connected case expect
  0.461620023 NE and 0.471044695 SE, a 2.04% increase. Require all 390
  signed samples and the DD state checkpoints to agree with Python.
* Use XB-8 on the periodic 16 by 16 grid. Offer independent integer
  sliders e = -2,-1,0,1,2 and b = -16,0,16. Use the original launch
  for each b, including the changed preparation for negative b and the
  symmetric point control for zero b. Only the seven published 16-grid
  pairs are registered XB-8 results. Mark all other pairs as explorations.
  The old forecast for b nonzero is Vy about -e/b in cells/tick. For
  (1,16), (2,16), (-1,16), (1,-16) require the published values
  -0.06115253, -0.12136230, +0.06142970, +0.06115308 respectively,
  rounded to eight decimals. Check signed rotation crossings +5,+5,+5,-5.
  Expect very little motion of the smoothed centre when e=0, b=16
  (each component below 0.002), and zero at printed precision in the
  original two b=0 controls. Never evaluate the ratio at b=0.
* Distinguish the looping displacement, integrated from arrival currents,
  from the three smoothed centre positions at ticks 19,59,99. Use the
  two width-20 box averages, velocity (M2-M0)/80 and the registered
  21-slice residual for crossings. Show the effect of flipping either
  field without implying exact drift, an isolated particle or feedback.

## How to decide

1. Use the unedited Python contracts and XB-8 launch and readout as the
   reference. Regenerate fixtures byte for byte. Require exact integer
   JS steps (four reversing ports, 128 signed powers, departure time),
   including checks in both gauges. Compare full state checkpoints at
   launch, after hopping and at the end of a long run. For every slider
   pair require all 121 integrated position pairs in units 2^-100 cell
   and centre and velocity readouts to match exactly. Floating point is
   allowed for drawing only. The page must offer real JS recomputation.
2. Run Node and pytest parity, embedding and quiz checks. Test at least
   twelve distinct JS behavioural changes for lesson 15 in addition to
   the DD controls. Count only wrong observed values after passing clean
   probes. Syntax errors, timeouts, exceptions and digest changes alone
   cannot count. Wire deterministic checks into CI.
3. In offline Chromium check both lessons, field sliders, reversals,
   prediction and feedback, keyboard, replay, narrow and desktop layouts,
   animation, navigation and quiz. Exercise legacy browser checks and
   compare embedded sources and early lesson content with the base.
   Keep prior lesson mechanics and quiz items. Allow new navigation,
   counts and quiz items. Retain DD's page limit of 1,300,000 bytes.
4. Compare stdout for XB-3 through XB-8, DB and EA with the frozen
   records byte for byte. Preserve their original scientific verdicts.
   Do not change any frozen file, send a hardware job or access secrets.
   Keep separate stdout and stderr with hashes. Report discrepancies and
   repairs. PASS requires all checks above on the delivered version.
