# RM-12 | Does a hot annealing ladder remove start dependence?

TB · 2026-12-29 · base ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db
Local precommit by SHA-256 before dynamics. No external timestamp.
RM-9 is known historical evidence. Its replay, graph reconstruction,
path scan and time projections are exploratory and cannot score RM-12.

## Forecast and decision

I predict NO agreement. The absolute endpoint water gap for key 291207
will exceed eight, with P richer in water. I also predict a gap above
eight on each of the other two keys. R may shed more hydrogen at 3000 K
but a few ps is short relative to the persistent inventory difference.
The primary comparison is the first named key. Also report every pair
and the number passing out of three. Do not pool starts across keys.
For each pair the endpoint gate is |P-R| <= 8 strict waters at tick
135168. The secondary gate applies the same bound to the two means over
the final 16384 children (118785 through 135168), using integer sums.
Report the signs and both gates separately. A brief earlier crossing
does not count. Passing is agreement on this observable only.

## Fixed protocol

Use the two untouched simtheory.rm9_bath.initial gases, 384 atoms in a
periodic 24 angstrom cube, 256 H and 128 O with identical per-ID incoming
momenta. R begins as 128 H2 and 64 O2 and P as 128 waters. Use HeatBath
v0.2 on full ReactiveMD v0.2 ticks with the RM-9 native kernel and exact
integer accounting. No rescaling, substepping, swaps or feedback.
Use three paired annealing replicas, keys 291207, 291208 and 291209.
Each replica visits four successive temperatures. Both arms use the
same key, parent tick, atom gate (period 256) and draw protocol. Global
tick never resets. As in RM-9 the first 4096 transitions are closed,
retaining its ignition before the ladder. Then use constant hot=cold
with delay=4096 and ramp=1, changing the exogenous target only at the
following parent ticks. Carry every position, momentum and account.
The four rows give parent interval, K and final child tick.

    [4096,36864)       3000    36864
    [36864,69632)      2500    69632
    [69632,102400)     2000   102400
    [102400,135168)    1500   135168

Bind the protocol hash alongside all segment roots. A change of target
relabels the schedule at a common boundary with no change to the gas,
heat, recoil, defect or hits. Report both boundary identities. Count
complete components by water_census.census on exact strict bonds, with
an isolated H-O-H path for water. Tabulate endpoint inventories, means
and synchronized kinetic temperatures for each segment, hit totals and
account identities. Use dt = sqrt((1.66053906660e-17/1.602176634e-19)
/16384) fs for conversion only.

## Validity and resources

Every tick must pass the RM-9 work, correction bound, heat, joint energy,
momentum and census checks. Verify the same gas as RM-9 through ignition
by its checkpoint root, check the final transition of every 4096-tick
block against Python HeatBath v0.2 under that block's law, and check
matching hit totals within pairs. Report peak cumulative correction
and whether final-window temperatures fall in 1350..1650 K. These are
diagnostics. A missing or invalid arm makes that pair inconclusive.
No selection, tuning, early success or extension. Run one fixed job
per arm, at most 1750 CPU seconds each (10500 seconds total dynamics).
On resource exhaustion report the last complete block and do not
substitute another length. Exact restart from the latest validated
checkpoint is permitted for infrastructure failure only.
