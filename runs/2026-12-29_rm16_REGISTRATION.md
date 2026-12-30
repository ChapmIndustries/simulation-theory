# RM-16 | Matched inward encounters, WB, 29 December 2026

Base aa725ef34d509fe607f9554555cfdb56356916d7. Freeze by local SHA-256
before rebuilding the checkpoint or inspecting trajectories. The RM-13
and RM-14 publications are known. Their reruns and the diagnostic screens
are descriptive. Only the 64 matched two-law outcomes below score.

## Sampling

Replay both RM-13 histories. Identify strict complete H2 and OH components
by permanent ID, observing all integer fine ticks including zero once.
Define a contact spell as consecutive frames of the same two components
with minimum-image mass-center separation strictly below 2.50 Angstrom.
Use mass-weighted centers after unwrapping each molecule about one atom.
Select actual inward entries from both laws, with the same two components
strict on the previous tick at or outside 2.50, negative radial velocity
at entry and unchanged strict reactant graph on isolation. Use the
synchronized pre-refresh momentum at a coincident redraw. If no such
entries exist pool all inward spell starts strict on isolation, including
initial contacts and relabelings. If even this is empty report no test.
Sort by source law (8 then 9), tick, numerical IDs (H,H ascending then O,H).
Entries are weighted equally. The population is conditional on this box,
its shared starting geometry and its two laws, not independent gas samples.

Draw 64 times with replacement. Trial i=0..63 uses fresh seed 291601+i
and Python 3.12 Random(seed).randrange(N) on those rows. Preserve all
four coordinates in the 24 Angstrom box. In local ID order H,H,O,H,
use the scheduled RM-10 redraw at 1500 K, key (seed,elapsed) for elapsed
0..9999 to first inward relative COM velocity in the observed incidence
stratum. Define b/r as sine of angle between relative velocity and
separation. Use bins floor(4 b^2/r^2), capped at 3, with exact products.
Abort on exhaustion. This samples new velocities conditional on entry,
retaining the empirical geometry and coarse impact distribution. No
reuse of the original momentum, fitted aiming, or result-based exclusion.

## Measurements and forecasts

Run isolated 4-atom branches under ATCT and TRANSFER with identical
synchronized U, stagger R=U-J for each. No further bath or spectators.
Use 1024 audited blocks (8192 fine increments), exact integer dynamics,
0.1 eV reference band, unchanged momentum and species. Fail admission
on any ledger, matching, or history discrepancy. Keep every outcome.
This probes a free collision over many box refresh intervals. Also report
512 and 2048 phase endpoints, without rescoring.

At T=8192, reactive requires a complete strict water with the original
OH and the same one incoming H plus the other H free on all final 128
frames T-127..T. Otherwise recrossing requires a strict bond from either
incoming H to the O at some time and later restoration of both original
complete strict reactants by T. All remaining cases are non-reactive.
Record transient and unresolved outcomes separately. No distance-only
contact counts as bond recrossing. Use these same rules at shorter T.

Prediction in 64 paired launches, totals by law
* ATCT 4 reactive (6.25%), 5 recrossing, 55 other.
* TRANSFER 1 reactive (1.5625%), 3 recrossing, 60 other.

The directional gate requires strictly more reactive under ATCT and
at most 4 reactive under TRANSFER. The recrossing gate requires 1..10
in each law. Both gates plus admission must pass. Report numerical errors,
paired discordances, and template reuse even on failure. No rate inference.

## Box diagnostics, outside scoring

Use the same 2.50 Angstrom COM cut also for H+HO2 and OH+HO2. Retain
initial, re-labeled and right-censored contact spells. Follow exact IDs
through contact loss to diagnose reaction and recrossing. Compare entry
line-of-centers kinetic energy against 0.244182 eV as a scale only.
Count actual reach to 1.68 and 1.42061 Angstrom for incoming H to O,
radial energy, and identity survival through redraws. Compare unchanged
strict census to a passive radial memory graph initialized strict, on
HH/OH/OO below 1.10/1.30/1.60 for 32 elapsed fine steps, off above
1.35/1.60/2.00. No analysis may feed back into the laws. The budget is
about three process CPU hours. Prioritize complete historical windows
and all paired cases over additional controls.
