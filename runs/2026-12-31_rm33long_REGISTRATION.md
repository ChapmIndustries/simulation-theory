# RM-33 long run | Proposed direct equilibration test, unrun

GA, 2026-12-31. Freeze by SHA-256 outside this file. No resource
authorization or new dynamics here. This follow-up is conditional on
RM-33 being inconclusive. It is sized from the registered ideal model
and the previously published RM-31 rates. It does not reuse transient
event rates as equilibrium observations.

## Scope

Same 28 Å periodic box, exact totals 158 N and 42 O, law 21 and full
RA02 contacts every 1024 fine phases including zero. Same 8-phase
accounting, buffered census, temperature estimators, case-7 ID rule,
end margins, and primary targets as [RM-33](2026-12-31_rm33_REGISTRATION.md)
SHA-256 `96cceaaebd651320b01903e165971399afbf7c35123c677410a29466f17e7b17`. All starts independent of RM-33.
Law 21 here means the bare saddle with no entry filtering. The weighted
RM-30 model remains the external target. Do not add degeneracy weights
to reaction counts or switch the primary target after observing them.

At each temperature run two groups of eight boxes, a=0,1. Start
a=0 with 79 N2 and 21 O2, a=1 with 73 N2, 15 O2 and 12 NO. No free
seeds. This brackets the predicted NO means from below and above.
Assign IDs by molecule in the order listed (N first in NO). Use
RM-33 center rejection, orientation, fixed tabulated lengths including
kind 4 for NO, stagger and initialization. For i=0..7 set draw seed
to 330000000 + 100*T + 10*a + i, geometry seed 10000 lower.

## Exposure fixed in advance

The canonical equilibrium pair calculation is
`lambda = 1e12 (k7 E[N O2] + k-7 E[NO O]) / 28^3` per ps per box.
It gives about 1.63e-10 and 8.34e-8 at 2500 and 3000 K. A total of
20 expected events calls for roughly 1.23e11 and 2.40e8 scored box-ps.
The registered production lengths below aim for more than 200 expected
events pooled over both groups per T. This is a planning margin, not a
power guarantee. The bath, other molecules, conservative event rule,
and absence of explicit electronic weights can change the rates.

| K | Bins per replica | Fine phases per replica | Aggregate final-quarter box-ps | Planned total events |
|---:|---:|---:|---:|---:|
| 2500 | 1,000,000,000,000 | 32,768,000,000,000,000 | 1.3031e12 | 213 |
| 3000 | 2,000,000,000 | 65,536,000,000,000 | 2.6062e9 | 217 |

A bin has 32768 phases as in RM-33. These are requirements for a
direct test, far beyond the original four CPU hours. Require storage,
funding and replay validation before starting. Stream sums in exact
integers, carry the sparse graph history and last 2176 phases of event
context across checkpoints, including degrees before the first retained
edit. Full chain and ledger must survive restart. Test an uninterrupted
prefix against two restarts, one cutting an exchange, before production.
Use signed unbounded ledger totals. Preserve the original global
energy band and report any failure with its first offending block.
A budget or audit stop is inconclusive and must not shorten the scored
window. No adaptive stops. Publish digests of raw streams and summaries.

## Decision

Discard three quarters. Screen each start group separately using
RM-33's thermal, inventory, exposure, NO plateau and information
rules (at least 20 events and two contributing replicas per group).
Also require the two group means of NO to differ by at most 20% of
their average and their difference to lie within three sampling SEs
using the independent replica means (sum the two sample variances
divided by eight, then take the square root). Report both group
profiles for N, O, NO and pair products, with raw directional counts.
Any missing prerequisite gives INCONCLUSIVE. Otherwise require, in
**each** group at **both** T, NO within a factor two of the RM-30
model prediction and |F-R| <= 3 sqrt(F+R). Any miss gives FAIL.
Report the dispersion of replica count differences alongside the
conditional SE. A pass is compatibility at these resolutions, not a
proof of equilibrium of every reaction channel. Accelerated sampling,
alternative thermostats or a changed surface need a separate experiment.
