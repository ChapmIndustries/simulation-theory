# FE · RM-32 | Isolated hot air, law 16 dry run

Local prospective freeze, 31 December 2026. Base
5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec. Known inputs include the
published RM-26c prefixes and rates, RM-30 including its controls, and
the JANAF rows. No simulation, new composition solution or transfer
score before hashing. No external timestamp. Preserve this registration
on any shortfall or failure.

## Prediction and scope

At 2500 and 3000 K predict respectively that the late product quotient
Q7/K7 for N + O2 ⇌ NO + O will be about 14.673 and 11.393, while Q6/K6
for O + N2 ⇌ NO + N will be near unity (RM-30 0.856 and 0.885).
Here K is RM-30 Kmodel. Require Q6/K6 in [0.5,2] and Q7/K7 within a
factor of two of its RM-30 over_model point at each T. Report the
joint quotient NO(NO−1)/(N2 O2) against K6 K7 as a diagnostic.
The law-16 box gates homonuclear targets only. RM-30 used an additional
reverse convention in isolated QCT. Its forward-only control points
the other way. This is deliberately a transfer conjecture. Do not
insert that reverse rule, a thermostat or any surrogate reactions.

Use ratios of sums over positive fine phases in the last quarter of
the analyzed bins. Numerators and denominators respectively are
NO·N and O·N2 for 6, NO·O and N·O2 for 7, and NO·(NO−1) and N2·O2
for the joint diagnostic. No pseudocounts. Report raw point agreement
separately. Require positive sums for both directions of both pairs,
a resolved turnover below, mean N and O elemental kinetic temperatures
each within 10% of target, at most 5% of atom tokens outside the five
species on average, and stability. For stability split the late window
in half and require the absolute difference of each of the five mean
counts to be ≤10% of max(1, its whole late mean). Failure of these
screens makes equilibrium inference INCONCLUSIVE regardless of point
scores. A qualified miss rejects the transfer prediction. Support needs
two qualified passes. No precision or independent-sample claim from
one trajectory per temperature. An audit failure means incomplete.

## Horizon and resources

Use RM-26c replica 0 in each arm. Same geometry, species, V = 64³ Å³,
seeds 31274500 and 31275000, initial full draw only, dynamics, clock,
buffered graph and exact accounts. No seed replacement. One bin is
32768 fine phases, about 0.325776 ps. Forecast V/(512 k7) from the
RM-26c isolated rates gives 34.5 and 22.5 ps, or 51.8 and 19.6 ps
using measured net rates. These are initial N-consumption scales.
Exchange loss and N association may turn NO earlier. A constant
positive initial slope alone gives no finite peak time.

At 32 bins then every 16 through 160 (10.4 to 52.1 ps), stop at the
first resolved turnover, independently per T. Require the highest
bin mean NO to be positive and strictly before the final quarter,
with every final-quarter bin mean ≤90% of that maximum. Also report
the maximum individual phase count and first occurrence. This defines
a sustained decline within the observation window. A finite trace
cannot certify a global maximum or asymptotic stationarity. This
adaptive endpoint is for feasibility, not a confirmatory test.

Four CPU-hours total. Allocate at most 6600 process seconds per arm
and reserve 1200 s for other work. Historical upper planning rate
8 × 1279 / (20 × 32768) ≈ 15.6 ms/phase includes shared-host wait.
At that rate even 32 bins each would cost ~32742 CPU s, over budget.
At 2 ms/phase expect ~4194 CPU s for 32 each, ~12583 for 96 each.
Time the required first prefix in place. Poll process CPU within bins
and leave a safety margin. On resource cutoff report the longest
completed scheduled look (or multiple of eight bins below 32 as
diagnostic only), any unused tail and censoring. No extrapolated
turnover, equilibrium pass or substitution of a rate model.

## Audit and references

Use the unchanged 8-phase native step with neighbor reads only.
Check every row including block boundaries against the fixed post-draw
origin, zero subsequent exchange, exact momentum and |energy defect|
≤0.1 eV at nitrogen.DEN. Check start, draw, original first-bin chain
and observations against RM-26c. Bind the new registration, seed,
temperature and initial state to a fresh chain. Retain commitments,
signed defects and exact species accounting for every block. Count
isolated pairs, singles and remaining N and O separately. Require
N + 2 N2 + NO + N_other = 384 and O + 2 O2 + NO + O_other = 1024.
Keep large raw traces out of git. Publish hashes and summary tables.

Compute full ideal-gas, fixed-T,V mass-action references at the two
targets, including association derived from the same classical
translation, rotor, harmonic vibration, electronic states and De as
RM-30, and separately from JANAF formation Gibbs energies at 1 bar.
Cross-check both exchange constants. Also show the exchange-only
constraint N + O = 384, since two exchange ratios and two element
balances alone cannot specify five amounts. Continuous reference
amounts are off-ledger. Law 21 needs its own validated engine and
fresh registration before a real test. Never label a law-16 trajectory
as law 21.
