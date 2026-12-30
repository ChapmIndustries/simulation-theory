# RM-14 | Hydroperoxyl identity, loss and heat-bath interval

VB, 2026-12-29. Base f3c79cc3bb82a885d0c19ab7f689236678cfc7e2.
Prospective local SHA-256 before preparation, pilots, tests or trajectories.
No external timestamp. RM-10 and TA's RM-11 outcomes already known.
Freeze this document. Retain failures and report repairs. No tuning or
replacing a seed on account of outcomes.

## Intervention

Rebuild RM-10 Ignited by its prepare procedure. Require checkpoint SHA-256
43b87b3d5f19e7a257b282bace6cef1dd48180486a0b3ea84761911519e80765
and state 6ca3f0f6578c9d4b34ad71b7bef069ffe40a099048276a78e09fb845dbe64b78.
Keep positions, reset time and replace all momenta as in RM-10. Use
PEROXIDE 0x434D0007, eight phases/block, the published adaptive schedule
and 0.1 eV cumulative heat-corrected cross-energy band. Track recoil.
Only validate complete admitted blocks. No change to forces or census.

P = 256, 1024, 4096 fine phases (32, 128, 512 original blocks).
Use RM-10 synchronized ALL-atom redraws at 1500 K at t=0 and every P
before the last endpoint, using elapsed block index t/8 as RM-10 draw
counter and R=16p-J. This varies the RM-10 interval (formerly 512 fine
phases), distinct from per-atom Bernoulli gating in RM-9. Use three
independent seed streams 291401, 291402, 291403 at each P, paired across
P at shared redraws. Record positions and strict molecules before refresh
and kinetic changes across it. No selection on measured temperature.

Target T=16384 phases per cell (2048 blocks as in RM-10). Budget about
10800 process CPU seconds including preparation and diagnostics. Cap
trajectory work at 985 CPU seconds per cell checked every 32 blocks.
Use largest common complete T in {16384,12288,8192} under that cap.
Do not lengthen or choose by outcome. Report unscored tails. A failure of
physical admission or a shorter common run leaves forecasts unevaluated.
A pure exact optimization is allowed with reference comparisons.

## Endpoints, all measured on fine phase states 0 through T

Identity = ordered permanent (H,central O,terminal O) IDs in an entire
strict H-O-O component. One absent state ends a raw spell. A changed
centre ends a spell. Keep all new spells including returns. A spell
[start,stop) ends on the first absent frame, or at T+1 if censored.
Initial six are left-censored. Histograms separate initial from incident
and closed from right-censored. Mark recrossing when the identical ordered
triple returns within 64 phases of first absence. Also inspect 16 and 256.
Attribution is to the changed union component of bond_events, with full
stoichiometry including partners. A threshold loss can be transient.

A. Predict mean late strict HO2 for P=256 exceeds P=4096 by >=1 molecule.
Late is the arithmetic mean over T/2 < t <= T, then equal seed weights.
Also publish every 128th phase on that interval for comparison to RM-10.
B. Predict longer raw persistence at P=256 than 4096 by >=10%. Within
each seed average min(stop-start,2048) over all incident spells with
1 <= start <= T-2047 (complete 2048-frame opportunity), then average the
three means equally. Empty eligible cell means B inconclusive. Report
individual contrasts. For both A and B expect 1024 between endpoints
as a secondary ordering check, inclusive and separate from A and B.
C. Predict HO2->H+O2 is the unique modal strict loss reaction pooled over
all nine cells, counting one vote per ending triple, including initial
spells. A tie or no losses cannot pass. Report separately the leaders
after removing returns within 64, requiring 64 observable future phases.
Overall success requires all three primary predictions.

## Mechanism diagnostics (descriptive)

Record internal energy relative to separated atoms via isolated PEROXIDE
potential plus synchronized kinetic energy after removing COM motion.
Project rigid rotation and residual vibration separately. No such
quantity enters a ledger. For a loose energetic screen compare with
-5.213 eV for isolated O2 + H, with no claim of a dissociation rate.
Examine quenching at actual redraws, early returns and persistence.
Track nearest complete H, OH and other HO2 by minimum pair separation
under periodic wrapping. Tabulate shell contacts at <=2.5 angstrom,
counting contiguous spells for the same partners once. Compare to
free H + O2 opportunities. Distinguish graph entries, contacts and
durable products. Threshold changes alone do not prove reaction.
Quote seed spread, missing channels and censoring. No IID treatment
of frames, no calibrated rates or equilibrium claim. A common initial
geometry and a thermostat sweep cannot uniquely identify a force defect.
