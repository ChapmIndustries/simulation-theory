# RM-17 | XA | 2026-12-30a | before v0.10 evaluation

Base 0cdfbb2adf578732ce10f5bca0122b088dcb7d5a. The old RM-15 data,
references, prior precision study, angle and fate diagnostics are known.
An independent old-code replay is in progress for regression. No v0.10
potential, trajectory or RM-17 score has been evaluated. Freeze before
implementation. Do not fit rates after seeing hits. Report misses.

## Primary decision

At 1500 K on all allocated starts, PASS iff at least six of the seven
TRANSFER_SADDLE point ratios lie in [1/3,3] AND at least four of seven
positive rates have their two-sided 95% Wilson endpoints both within
30% of that point (z = 1.959963984540054). These are two counts on
law 10. No reference substitution. No exclusion of inconclusive or zero
cells. Report the same scores for law 9, also wholly inside and overlapping
intervals, paired discordance, fates, close and annulus checks. Wilson
is conditional on the observer and reference. Channels are correlated.
Secondary directional prediction: 1500 K channel 4 has more retained
events on law 10 and a greater 4:5 ratio. Predict a pass with 4 or 3
the likeliest miss, a reduction on 1 and no effect on 3 or 7. H+O2
has one H so neither new interaction can act. Do not claim precision
for 3 in advance. In RM-15 it had one hit in 3000, so 56 events at
that empirical frequency cost about 168000 draws for that case alone.

Use the complete RM-15 protocol and seven equations as frozen in
2026-12-29_rm15_REGISTRATION.md, SHA-256
238d4351822739e9e787a998705ced50617279bc1541627b1751b2a11ce1b0a4.
Codes 1 HH+OH to water+H, 2 O+HH to OH+H, 3 H+OO to OH+O,
4 H+HOO to two OH, 5 H+HOO to HH+OO, 6 OH+HOO to water+OO and
7 H+OO residence. At 1500 K 4 and 5 extrapolate, 7 compares a
finite residence proxy with k_inf. NIST alternatives are secondary.
Same conditioned classical draws, Gamma(2,1) flux, uniform b² disks
of radii 4, 2.7, 2.9, 4.5, 5.6 Å, same seed formula and index starts,
N=8 isolated integer evolution, unchanged 300 fs deadline, partner
identities, 2.2 Å start, 2 Å reset and >=200 fs clocks. Count every
launch. Report any b >= 0.9R successes as a cutoff concern, do not
adjust the primary. No bath or postselection.

The 89 rows of 2026-12-29_rm15_plan.tsv (SHA-256
854f543e1d1ce44f287ca7802c4462a25ac6a1c64db17cf87c56af3afb2cf2df)
become 910. Retain 1000 and 2000 K. Extend every 1500 K cell from
index zero to n = 12000, 18000, 6000, 3300, 1450 respectively per
law. Prioritize enough events on 1,2,4,5,6 over resolving 3. Target
roughly four CPU hours. File 2026-12-30_rm17_plan.tsv SHA-256
9d373878e0a2d40a3eb0e933ffbf067509849f4e276a9b7b763baf4814ae4733.
No optional stopping. The control must be rerun. One numerical path may
serve both labels only with a proof the additional stencil is absent
throughout, including launch and final frame. The old RM-15 primary
regression includes all three original laws. Compare sorted lines with
header. Starts overlapping the old study are a regression comparison,
not an independent validation sample.

## Force specification and geometric checks

New law 0x434D000A, receipt domain st-chem-v10. Keep v0.9 away from
local changes. Use a compact smooth interpolation of the H-H-O transfer
energy with an index-one saddle in HH length x and forming OH length y
(Å). With u=x-x*, v=y-y*, use h + 8(u+g v)^2 - L v^2 in eV. For
O+H2 take (x*,y*,h,g,L)=(0.890076,1.217637,0.591,0.60,6), linear.
For OH+H2 take (0.829,1.329,0.243706,0.48,4), spectator OH 0.968,
HOH 97.1°, OHH 162.8°, cis. Positive quadratic alignment terms in
unit vectors, plus spectator stretch and bend when present. Do not
apply in the interior of an OO coordination arm on the acceptor.
Check the full internal gradient, Hessian index and a continuous
entrance/exit path sampled through each target, including the old
boundary. Target 1 meV and 0.001 Å, angles within 0.1°. These are
local model constraints, not a global minimum-energy-path guarantee.
Sources: Kraka, Gauss and Cremer, JCP 99 (1993), Tables I and III,
Fig. 1, basis A geometry and basis B electronic barrier. Zanchet et al.
arXiv:1906.01497 Table II ab initio column, not the fitted curves.

For a distinct H on each end of OO, halve the conditional peroxide
angular cost and couple compression/stretch of either OH to OO extension.
Add 2.5 eV times the union q1+q2-q1*q2, switched off over OO
1.15–1.65 Å inside that configuration. Each q is a falling quintic over
0.74–0.96 Å plus 0.35 times a rising quintic over 1.01–1.30 Å.
Preserve isolated minima and endpoints. Hypothesis: broader capture
and vibrational pressure on OO can increase fission. The existing
six fixed approach cuts are barrierless, yet 30 target graphs from
224 inner contacts give only 23 retained splits in 1150 starts.
This is a combined intervention. The test cannot separate the two
effects or establish spin branching. No extra stochastic step.
