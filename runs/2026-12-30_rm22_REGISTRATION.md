# RM-22 | Can the short-period HO2 excess survive species matching?

ZE, 30 December 2026. Archive 57b241126e53f1f7e0f75f55c16b1c4213eb9d1b.
Local prospective SHA-256 before building, preparation, tests or simulation.
RM-14/16/18 tables and US review known. No third-party timestamp. Freeze this file.

## Interventions and sample

Use the identical RM-10 3072-block Ignited checkpoint (require both rm14_core
pins), resetting time and velocities as in RM-18. One geometry, PEROXIDE,
24 Å, 256 H + 128 O, same eight-phase blocks, exact cross-energy, global
0.1 eV band after bath correction and exact recoil. No force modification.
Fresh paired seeds 302201, 302202, 302203. Cross each with P = 256, 1024,
4096 fine phases. Require all nine to complete T = 8192. No early scoring,
retuning, seed selection or downshift. A missing cell or failed audit
makes the comparison UNEVALUATED. Allow implementation fixes with disclosure.

Setpoint means the RM-18 entry and long-arm bath target 1500 K. The heated
gas mean around 2780 K was an outcome, and RM-18 had no single common
short-arm redraw setpoint. Do not target that outcome or reuse those tapes.
Use a species-resolved radial bath at fixed cadence 16 fine phases plus
complete direction resets at P. Draw at t = 0,16,...,8176 only. For each
permanent ID use RA02, seed, t/8, its mass and its species target (both
1500 K), period one and zero kick, exactly as in ignited.redraw. Write
D = 16 times this drawn vector. On P boundaries including entry set the
synchronized vector U = R+J to D. Otherwise keep the direction of U and
give it the length of D. For nonzero U use integer multiplier
floor(2^64 |D| / |U|) and round components after scaling by 2^-64 to
nearest, ties even. For zero U take D. Store R' = U' - J. No collectives,
live feedback, calibration or outcome-dependent targets. Book each species'
old minus new synchronized kinetic numerator and old minus new R separately
for all bath contacts. Separate initialization from post-entry exchange.
Use pre-redraw observations only. The radial contacts thermostat speed even
at long P. P remains the interval between full Andersen replacements. This
is a controlled intervention on that interval under a common extra bath,
not a way to infer isolated or original-bath kinetics.

## Equivalence before outcomes

Use every fine phase t = 1,...,8192, then separately 4097,...,8192.
K_s = sum_i in s (BASE/m_i) |R_i+J_i|² / blocks.DEN. Temperature is
2 mean(K_s)/(3 N_s kB), with the heat_bath rational kB. No COM subtraction.
Take the equal seed average for each species and P. In BOTH windows at
EVERY P require max(T_H,T_O,1500)/min(T_H,T_O,1500) <= 103/100,
using exact rationals. Also require max/min <= 103/100 across the three
period means for each species in each window. Forecast all pass. Print
cell means and 1024-phase bins as diagnostics, not extra gates. A failed
equivalence check is a thermal FAIL and makes chemistry INCONCLUSIVE.
These are numerical tolerances on these arms, not population equivalence
tests. Do not treat phases, graph spells or shared histories as replicates.

## Conditional readout

Use the existing causal RM-16 buffered census. Seed strict t=0, require
33 consecutive frames strictly inside 1.10/1.30/1.60 Å for HH/HO/OO
formation, release strictly above 1.35/1.60/2.00 Å respectively. No
backdating. Count whole HO2 components in ordered IDs, average counts
over 4096 < t <= 8192 and then seeds. Also report strict counts, the
contribution of initial identities including returns, all paired endpoint
differences and whether the middle arm is between the others.

Primary forecast: short P retains a positive but attenuated buffered
late excess. PASS exactly for 0 < mean256 - mean4096 < 4.558 HO2 per box
(the published RM-18 strict difference, rounded), otherwise FAIL, conditional
on equivalence. Frequent reorientation may inhibit separation, but speed
control and hysteresis should remove much of the earlier contrast. Report
the sign separately from the magnitude. The old number is a benchmark,
not a matched causal estimate. Occupancy conflates formation and survival.

Separate directional prediction: fewer confirmed H + O2 escapes per box
at P256 than P4096. Start on a direct buffered HO2 -> H + O2 loss with
first absent phase t. Allow exactly 1 <= t <= 6145 for full follow-up.
Count later splits as censored. Require the same isolated H and the same
intact isolated O2 in BOTH graphs without interruption at every phase
t through t+2047, and BOTH minimum-image H-O distances strictly above
2.50 Å throughout the final 128 phases of that window. No failed attempt
can count on a later crossing without a new loss. Report splits, eligible,
censored, interrupted, near, escapes, and escape share of eligible (NA if
none). Compare total confirmed counts over equal exposure. If either
extreme has zero eligible or neither has a confirmed escape, mark this
prediction UNRESOLVED. Otherwise PASS for strictly fewer, FAIL for tie or
more. This stringent finite-window separation is neither asymptotic escape
nor a rate. Keep this secondary verdict separate from the primary.

## Checks and budget

Verify old bath tapes against unmodified code and published pins for
RM-13/14/16/18. As a diagnostic, attempt the original RM-18 replay
including pilots, compare deterministic outputs and measure changes of
synchronized species kinetic energy between contacts vs actual post-draw
energy. Apply identical buffered and separation metrics to reproduced
scored movies. These old data never calibrate or enter the gate. Prioritize
new cells and tests over optional additional long replays within roughly
14,400 CPU seconds. Use native RM-18 force evaluation with Python checks,
integer receipts, chart no stochastic independence, preserve raw hashes
and disclose incomplete replays. Use behavioral mutants and static checks.
