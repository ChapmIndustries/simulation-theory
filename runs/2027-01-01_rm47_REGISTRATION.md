# RM-47 | NA | Prospective methane abstraction and transfer test

2027-01-01. Base 7f1ba65 plus MA–ME mail patch from 8016899. Local SHA-256
freeze before any new surface scan, fit, panel or launch. No external timestamp.
RM-41, RM-44 and RM-46 are known, the latter two replayed on this checkout.
This is a test of new kinetics, not a blind forecast of the controls.

## Predictions and decisions

Evaluate unchanged BOND_ORDER_VALENCE (28, 0x434D001B) first. If any
absolute constrained CH4 peak error exceeds 3 kcal/mol, also evaluate
ABSTRACTION (29, 0x434D001C). Report separate decisions. Require every
channel, OH, H, O(3P), to satisfy BOTH inclusive point gates below.

* k(1500 K)/Baulch in [1/3,3].
* Absolute relative error in apparent Ea <= 0.30. Fit ln k vs 1/T by
  unweighted OLS with intercept over 1000, 1500 and 2000 K for BOTH sets.
  Ea = -0.00831446261815324 times slope in kJ/mol. A missing, zero or
  negative rate fails any test using it, including the slope. No pseudocount,
  censoring, alternate spin factor, intercept adjustment or interval rescue.

Baulch et al., JPCRD 34 (2005), 10.1063/1.1748524, Table 4.1 and preferred
values. k = A T^n exp(-C/T) in cm^3 molecule^-1 s^-1, T in K.
OH (2.27e-18, 2.18, 1350), H (1.02e-18, 2.50, 4825), O (7.3e-19, 2.50, 3310).
Use the RM-41 product channels H2O, H2, OH plus CH3 respectively.

For law 29 also require the RM-44 frozen eight-species panel (same descent,
five starts, graph, residual and cuts, winner, exact scores, controls excluded):
8/8, MAPE <= 10%, worst <= 25%. Require BOTH out-of-fit C2H6 + X -> C2H5
+ HX constrained barriers within 3 kcal/mol absolute error, inclusive.
Use OH 3.69 (10.1039/D0CP02560G, Table 2) and H 11.83
(10.3390/molecules27123773, Table 2 CC-F12/TZ). Reference values seen
in advance, excluded from calibration. Unverified endpoints fail. Overall
success requires every applicable gate on the candidate law. Report control
kinetics even if the replacement passes. Missing tests cannot support success.

## Surfaces

Use RM-46 constrained methane search on each law, including r minimization,
two four-neighbour minimax meshes, joined and densified path, detached
endpoints, Q32 coordinates, Q59 potential, no thermal or zero-point
correction. Use its classical electronic references (kcal/mol):
OH 6.30 (10.1039/D0CP02560G), H 14.82 (10.1007/s00894-026-06930-1),
O 14.081282 (4925 cm^-1, 10.1073/pnas.1202307109). Diagnose the exact
fragment split and fixed-geometry changes from H competition, centre
fullness/bonus and excess penalty. Peak proxies are not free saddles.

If triggered, fit at most three signed energy amplitudes only to those
three CH4 heights. Use compact C-H-X terms using inherited contact radii.
Exclude X bound to the same C. Use other O-H coordination for continuous
interpolation between O and OH. Include all gradients. Allow numerical
calibration on methane paths only. Freeze the candidate before law-29
QCT, RM-44 or ethane. No refitting after any validation. Use the same
collinear coordinate convention for staggered ethane, tetrahedral spectator
directions, optimize isolated lengths, hold spectators fixed while scanning
r,s at 0.02 and 0.01 Å with the same minimax method from reactants to
products. Densify the fine route to <=0.001 Å, check endpoints and score
the highest point including joins above separated constrained reactants.
Only local neighbour reads and integer or exact rational ledger values.

## Scattering and budget

Use RM-41 launch, flux, disjoint reactants, inner Boltzmann sampling,
boxes, time step, impact disks, inspection every 1024 fine ticks, exact
two-inspection exit and span/deadline rules. Same initial draws for both laws,
using fresh within-cell i beginning at 50000 in the RM-41 address formula.
Isolated inner CH4 must have the same potential and forces as in RM-41.
Verify accelerated steps against Python outside the sample, check every
segment endpoint, total momentum and the full work wire. Stop on parity
failure, repair implementation and replay affected data before scoring.
No selection by outcome. Report counts, Wilson 95% rate intervals, exact
one-sided zero-count upper limits, impact tail, unresolved sensitivity,
drift >0.01 eV and raw digests. Unresolved stays in the denominator with
zero credit. No thermal bath or ZPE.

Four CPU-hours total (14400 s) including baseline replays. Aim for 5
RM-41 waves per law (OH and O each 128/320/128, H 256/768/256 per
wave in ascending T). Process in matched waves or balanced subwaves
of 1/4 wave. Use only the largest common complete prefix. Budget may
truncate sample size, never inspect hits to decide when to stop.
Stop before the next paired subwave if cumulative production plus 1.3
times the cost of the slowest paired subwave would exceed 11200 CPU s,
or sooner to protect the overall cap. Reserve remaining CPU for baseline,
calibration, validation, tests and reporting. Raw trajectories outside
the repository, publish SHA-256 and summaries.
