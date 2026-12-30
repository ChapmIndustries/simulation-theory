# RM-13 | Can matching seven forward crests move the Ignited box?
VA / 2026-12-29 / f3c79cc. Local SHA-256 commitment, no external clock.
Publish this hash before results. Keep the original registration unchanged.
This is a predeclared calibration procedure plus a single paired prediction.
The v0.8 historical box and v0.8 isolated results are known.

## Before trajectories

Use TA's v0.8 ATCT and a TRANSFER correction to the H-centred mixed
H–H–O star. Use integer fixed point times the two v0.8 occupations,
with a smooth polynomial coefficient in their occupations or deficits.
Allow coefficients to be fitted ONLY to training crests. No path labels,
clock or census in the force. No retuning against trajectories. Freeze
and report source hashes before the v0.9 trajectory. No change to the
census, scheduler, clock, draws, or well parameters. Fit on a reduced
analytic or coarse mesh (>=0.02 Å equivalent or 0.01 in occupancy);
score once at 0.01 Å distance spacing or finer with <=0.001 Å
interpolation along the selected paths. Also report 0.02 Å sensitivity.
This is calibration, not independent validation.

P: positive forward crest above fully separated reactants including both
ends. Pass if EACH absolute error <=0.050 eV. Independent coordinates
are monotone breaking/forming lengths, horizontal/vertical/diagonal steps,
minimize peak then integrated energy (RM-11). Use TA centres, far 2.4 Å.
Keep TA capture, addition via peroxide then cleavage and oxygen-to-oxygen
H transfer patches. H+O2 to O+OH follows the capture minimum then
stretches O–O to far with its OH and angle fixed. The comparison is to
the ground threshold consistent with 0 K wells, not the lower electronic
asymptote. Use collinear H transfer for HH/OH swaps. Fix spectator
OH at 0.96966 Å, bend 104.5 degrees. For H+HOO put incoming H on
the outward OH extension, relax OO by TA's smooth OH occupancy proxy
(1.331 to 1.20752 Å) at 104.5 degrees. Check isolated fragment endpoints
within 1 micro-eV. These are constrained bottlenecks, not unconstrained
transition states. Targets in eV:
- H2+OH to H2O+H 0.244 (Kraka et al., electronic)
- H+O2 to O+OH 0.714 (Pack et al., ground threshold)
- O(3P)+H2 to OH+H 0.590 (Menéndez et al., electronic)
- H+HO2 to 2OH 0 (singlet addition/fission, external)
- H+HO2 to H2+O2 0.157 (Walch & Jaffe, triplet electronic)
- OH+HO2 to H2O+O2 0 (submerged triplet saddle, external)
- H+O2(+M) to HO2 0 (capture only, no stabilization inferred).

M: each of six isolated ATcT atomizations within 3%, two-start, stable
and connected per RM-11. C: no cumulative drawdown above 1e-8 eV
on any of the same eight 0.001 Å outward stretches through 2.6 Å.
The two OH-relaxed OO cuts are diagnostics. R: reproduce TA's whole
isolated and path JSON streams, 256 posting prefix and 2048 final
state, posting and sample digests. Report any serialization differences.

## Paired test, no reselection

Rebuild RM-10 3072-block Ignited checkpoint (384 atoms, 256 H and 128 O,
24 Å cube), SHA-256 43b87b3d5f19e7a257b282bace6cef1dd48180486a0b3ea84761911519e80765.
Use the RM-11 control also as the RM-13 v0.8 run. For both laws reset
clock and use centered 1500 K redraws, key 291231 at 0,64,...,1984,
with the current stagger. Audit 2048 eight-tick blocks each. No restart
from a rejected boundary. B: exact mass, identity, corrected momentum
and cross-work, all corrected errors <=0.1 eV, common centered start,
mean of 128 pre-redraw temperatures in [1350,1650] K for each.
Sample strict whole components every 16 blocks pre-redraw. Late = final
64 samples, 1040..2048. Include failures, no dropping hot frames.

An exposed pair is a strict isolated H2 at entry or any sample. Count
a distinct unordered ID pair consumed once if after a strict observation
it is absent for TWO consecutive samples, with no mutual H-H census
edge and at least one member bonded to O at BOTH. Report the ID list
and entry-only subset. Later reformation does not undo an event.
This misses fast events and does not identify the reaction channel.

Point forecasts (H2O late, HO2 late, distinct consumed): v0.8
(6.75,15.75,1), v0.9 (8,15,2). First two controls are replay targets.
D requires strictly higher water, strictly lower HO2, and strictly more
consumed pairs for v0.9 versus v0.8. Report point errors separately.
Overall = R and M and C and P and B and D. No significance test or
population claim. Stop before 10800 combined CPU seconds, accounting
for both trajectories, preparation and calibration. Score incomplete
runs as inconclusive, never as a pass.
