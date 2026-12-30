# RM-18 | Does the short-bath HO2 persistence advantage survive temperature matching?

XB, 2026-12-30. Base 0cdfbb2adf578732ce10f5bca0122b088dcb7d5a.
Local prospective SHA-256 before preparation, calibration, trials and tests.
No external timestamp. RM-14 and RM-15 results known. Do not change this file.
No saddle law, new force or kinetics table participates in this experiment.

## Fixed design

Rebuild the RM-10 Ignited checkpoint with its 3072-block preparation.
Require both pins from rm14_core.start. Keep its positions, reset time.
Use the same PEROXIDE law, eight fine phases per block, exact audited
receipts, local forces, full 384-atom synchronized redraws R = 16p - J,
elapsed block key, recoil and heat accounting, and 0.1 eV corrected
cross-energy band as RM-14. Sample the centered 3N kinetic temperature
every 128 fine phases before any coincident redraw (first sample 128).
Record every strict graph change in permanent IDs, including one-phase edits.

Use P = 256, 1024, 4096 fine phases and seeds 301801, 301802, 301803
paired across P, all entering at 1500 K. Keep 4096 as reference, target
1500 K throughout. Also run two calibration-only trajectories with seed
301800, one for each shorter interval. For post-entry redraws before
t=4096 and from t=4096 onward their targets in K are respectively
(3000,2350) for P256 and (2650,1950) for P1024. Never score their survival.

For each shorter P and redraw t=P,2P,... before the endpoint, let A equal
the 4096-arm kinetic temperature averaged over all three seeds and all
samples in (t,t+P]. Let B equal the same interval mean from that P's
calibration trajectory. Set the new target for that redraw for all three
scored seeds to round-half-even(pilot target + A - B) in whole K, clipped
to [500,5000]. Entry is unchanged. Only temperatures determine the external
schedule, with no live feedback, outcome matching, seed removal or second
calibration. The reference is shared, so these are dependent contrasts.
Expect higher short-period targets to compensate less inter-draw heating.

Target 8192 phases per cell. Check a 900 process CPU-second cap per cell
every 256 phases. Use the largest complete common prefix in {8192,6144,4096}
over all 11 cells. Use only complete target intervals for schedule construction.
If pilot or reference cells stop early, limit the other runs accordingly.
Report tails. Any admission failure or shorter prefix means unevaluated.
Budget approximately 10800 CPU seconds including preparation and analysis.
Report implementation repairs. Never alter a physics rule or endpoint.

## Match gate and prediction

Compare all three pairs of scored arms. Pool equally across seeds within
each period. Require the larger full mean divided by the smaller <=1.075,
the larger second-half mean divided by the smaller <=1.10, and RMS difference
between corresponding 1024-phase bin means <=10% of the two arms' average
full mean. Bins are (0,1024], (1024,2048], etc. Report finer 128-phase RMS,
worst bin, individual seed means and redraw targets as diagnostics. This
tests coarse bulk histories, not identical instantaneous or mode temperatures.
If any gate fails, report descriptive outcomes only and mark INCONCLUSIVE.

Primary prediction, conditional on matching, is that P256 retains at least
a 10% advantage over P4096 in restricted mean strict HO2 persistence.
Frequent velocity replacement may interrupt dissociation even at comparable
bulk temperatures. Use RM-14 B exactly. An ordered (H, central O, terminal O)
triple must be a complete strict component. Every absence or centre change
ends its spell. Include returns as new spells. Exclude spells present at
zero. For end T use 1 <= start <= T-2047 and min(stop-start,2048) where
stop is first absence or T+1. Average within each cell then equally over
seeds. Any empty eligible cell makes the prediction INCONCLUSIVE. Otherwise
PASS if mean256 / mean4096 >= 1.10, FAIL below. Report the three individual
paired differences, cap counts, losses, and late strict count averaged over
all phases T/2 < t <= T. Check whether 1024 lies between endpoints and
whether all three survival contrasts are positive, separately from the gate.
Also report persistence of the six initial identities and a descriptive
first-incident-per-identity sensitivity. No independence of spells, rate,
causal isolation, equivalence or other-geometry inference.
