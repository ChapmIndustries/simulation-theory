# RM-26 | CA | Thermal NO in a periodic box

Local prospective freeze, 30 December 2026. Base f429d0f95e4fa380fa213f0b8a350442af391db9.
Known inputs are RM-22, RM-23 and RM-24b (entry rates table SHA-256
bb2f890151e9fba5ef79e36db70807f5f6a1699d729aacb799c0b924bb3a1b0e).
No box preparation, dynamics, surface draws or outcome tests before this hash.
The algebra below uses the existing table and qct.DT. No external timestamp.

## Prediction and decision

One 64 Å periodic cube, V = 2.62144e-19 cm³, initially 790 N2, 210 O2,
240 O and zero N, NO. Use 8192 fine phases of 0.00994190010816349 fs
each at each of 2500 and 3000 K. Duration h = 8.144404568607532e-14 s.
All counts are physical particles, no trajectory weights. Neglect reverse
reactions and depletion for the early prediction. In counts, A=k6*240*790/V,
lambda=k7*210/V, dN/dt=A-lambda*N, dNO/dt=A+lambda*N. Hence NO'(0)=A,
N(t)=A*(1-exp(-lambda*t))/lambda, NO(t)=2*A*t-N(t), Nss=A/lambda.
Divide counts and slopes by V for number densities and their rates. The
factor 2 is the steady-state limit, inappropriate at entry. Model entries
and the separate Baulch point references give these predictions.

T K   source  A /s           A/V cm^-3 s^-1    NO(h)         N(h)         Nss          1/lambda ps
2500  model   22938569.1941  8.7503697182e25  1.8691141e-6  1.8673057e-6 0.0019293943 84.111360
3000  model   338992289.366  1.2931529593e27  2.7629387e-5  2.7588420e-5 0.0185977006 54.861722
2500  ref     46308042.5571  1.7665116332e26  3.7724404e-6  3.7705883e-6 0.0076786597 165.816979
3000  ref     599032378.759  2.2851271773e27  4.8805351e-5  4.8769890e-5 0.0671077973 112.026995

Use the initial-window net buffered NO change divided by h and V.
PASS iff ratio to A/V from the model is in [1/2,2] inclusive at BOTH
temperatures. No rounding to particles, pseudocounts, alternative gate,
seed search or extension. Compare separately to the evaluated rates and
finite-time mean. Report mean buffered isolated N over the last half vs
Nss and its transient expectation. Do not claim a plateau from a short
window. Forecast literal FAIL with zero NO. Even one NO overshoots both
intervals. This is a resolution failure by construction at this budget.
Report no-initiation probabilities under a Poisson model, exposure needed
for 95% chance of at least one, and zero-count upper limits conditional
on persistence. Never interpret a miss here as disproving RM-24b.
If a run or conservation check fails, report incomplete, no retuning.
Allow disclosed implementation repairs with identical specification.

## Dynamics

Use common initial geometry (placement seed 30261230), permanent indices
in N2, O2, O order. Uniform periodic centers, random isotropic axes to
integer precision, bond lengths at nominal minima. Exclude centers within
3.5 Å of an earlier center. This initialization is not thermal equilibrium.
Each temperature uses RM-22 species radial control extended to the actual
N mass, seed 30260000+T. Full redraw at 0 and every 4096 phases, radial
otherwise at multiples of 16, never at the terminal frame. Target T for
both elements. Compute all-phase pre-contact kinetic temperatures, 3N_s
degrees, no COM subtraction. Report temperatures and departures, no
temperature-based selection.

Law 16 defines isolated entries only. Embed its entrance operator at
the first inward crossing from outside to at or inside 3 Å of the
midpoint of an opposite homonuclear diatom by a free atom (previous
buffered graph). Use actual discrete geometry, nearest images, incoming
staggered momenta with COM removed exactly. Use law 16 saddle tests and
its unmodified law 15 propagation on the admitted graph. No replacing
live trajectories with rate constants. Use the same classification in
the presence of spectators. No extra gate on other reactant classes.
Select one label using BLAKE2b counter words keyed by run seed, crossing
tick and ordered atom IDs, reject the incomplete last residue period.
O+N2 selects triplet with probability 3/Q_oxygen from RM-24 (Q rounded
to 12 decimal places), remainder inactive. N+O2 selects doublet 2/12,
quartet 4/12, otherwise inactive. Keep the admission and label until
midpoint separation exceeds 3.125 Å and both cross edges are outside
support, or the target splits and both are outside. Mask both incoming
edges throughout a rejection, free passage for the rejected interaction.
Change masks only at zero interaction. No reroll while engaged. Record
entries and exits in the block. This is an explicit box extension, not
isolated re-preparation or a new force fit.

Local integer updates only, 8 phases per block. Audit all fine phases
against the initialization with cumulative species heat and recoil.
Use nitrogen.DEN, exact momentum including reservoir, fixed 0.1 eV
cross-energy band, no re-zeroing. Record signed defects separately.
Require unchanged atoms. Observer and sums never control local physics.
Seed links at entry. New links require 33 consecutive phases strictly
inside the kind's inner radius with a permitted edge. Release at or above
2 Å. Count only isolated connected NO pairs and single N atoms. Report
also instantaneous strict components, encounter counts and time series.
This causal detector is not RM-23's 200 fs survival test, infeasible in
the observation window. Preserve only summaries and raw trace digests.
Tests with synthetic encounters are separate from both primary runs.
