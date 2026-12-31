# RM-34 | GB | Two carried N + O₂ sheets

Local prospective registration, 2026-12-31. Base
0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c. RM-23 through RM-32,
including RM-31 rates, its 1.750 Å cut and slope failure against the
RM-28 criterion, are known. No law-22 scans, pilots, trajectory tests
or results before the hash. No independent timestamp. No adjustment of
parameters, weights, seeds, sample sizes or gates based on results.

## Joint claim

Predict PASS on all twelve kinetic gates and all 64 mechanical returns.
Use the exact RM-28 Baulch reference functions in experiments/zeldovich.py.
At 2000, 2500 and 3000 K require kf / reference in [1/3,3] for both
6 (O + N₂ → NO + N) and 7 (N + O₂ → NO + O). Require each unweighted
least-squares slope of ln kf against 1/T on these three temperatures to
be within 25% of the corresponding fitted reference slope in absolute
relative error. For both pairs at 2500 and 3000 K require
(kf/kr)/Kmodel in [0.5,2] using unchanged RM-30 equilibrium(). All
bounds inclusive. A missing, nonfinite or nonpositive required rate,
missing slope or rejected mirror fails the affected test. Point
decisions only, no SE exception, JANAF replacement or aggregate rescue.

## Law 22

ZELDOVICH_SURFACES, 0x434D0015, st-chem-v21. Isolated ordered local
triad, incoming site 0, initial diatom 1–2. Carry a nonnegative integer
electronic label, a local encounter nonce (u64) and preparation
temperature tag. Draw by domain-separated BLAKE2b-128 of that local
address including ordered species, rejecting the incomplete last
multiple of the integer bin denominator. No dependence on changing
geometry, momentum, kinetic energy, outcome or ambient RNG. Bind all
three fields in the frame root. Preserve through every tick and flip.
No label change when partners exchange. Use integer forces and positions
and exact rational audits.

For +7 use 2/12 doublet, 4/12 quartet, 6/12 repulsive sextet.
For −7 there are two NO orbital components times three O orbital
components, each permitting spin 1/2 and 3/2. One doublet and one
quartet connect. Thus 2/36, 4/36, 30/36 spectator at unresolved
fine structure. At finite T replace 36 by QO QNO for the connected
numerators and assign the remainder to spectators. Use the same
RM-30 rationalized QO and QNO (nearest 10^-12 each). Case 6 has
one connected triplet, 3/QO forward and 3/(4 QNO) reverse. For each
connected d, Z_in p_in = Z_out p_out = d exactly. Closed sheets keep
the starting diatom potential and the two switched cross repulsions
only, with no cross attraction or exchange channel.

For d = 2,4 use San Vicente Veliz et al., PCCP (2020),
doi:10.1039/C9CP06085E, Table 1, TS1 ΔE2 relative to N + O₂,
8.07 and 15.01 kcal/mol respectively. Use RM-24b units and
RM-31's compact H(r_NO) W(s_OO) and both derivatives on both arms.
Set the Q40 coefficient to the tabulated energy less the law-15
linear excess above separated O₂ at r = 7/4 Å and s = 2 times
the nearest Q32 half equilibrium O₂ length, rounded nearest-even.
This maps the two energies onto a prescribed cut. It does not
assert the published saddle geometries or full ab initio surfaces.
No kinetic entry threshold. Connected ±6 retain law-15 dynamics.
Report linear and bisector cuts as in RM-31 for both active sheets.

## Prospective sampling and scoring

Use qct.sample_air and the RM-31 native observer exactly. In order
(+6,+7,−6,−7), j = 0..3, prepare (240000,36000,12000,180000)
independent candidates at proposal temperatures (10500,2500,3000,9000) K.
Seed S = 34020261231 * 10000000 + 1000000*j + i, i zero-based.
One sample is shared across scoring temperatures only. For kinetics
condition the electronic draw on connected labels, using the first
nonce 256*S + a (a = 0,1,...) which draws an active sheet at
T = 0 (unresolved convention), reserving separate addresses if
needed beyond a = 255. The conditional +7 and −7 mix is 1:2 at
all T. Integrate the closed zero-exchange mass analytically. Do not
multiply individual samples by the sheet degeneracy a second time.

For economy use prospective probabilistic subsampling of +6 and −7
only. Let A = E + K + gap in eV on the continuous preparation.
For +6 take (L,H) = (3.24,5.00), for −7 (1.37,3.60).
Use inverse inclusion m = 32 if A < L, else 8 if b > 1.8 Å or A > H,
else 1. For +7 and −6 always m = 1. Integrate iff the low bits
of the little-endian BLAKE2b-64 of S (eight little-endian bytes,
person st-rm34-sample) give zero modulo m. Retain every candidate
in the normalization. No zero inclusion probabilities, trajectory
screening, early stopping or replacements. Report m and realized
counts. Unintegrated rows are distinct from measured nonreactions.

Only fate 1 (sole product within 300 fs plus 200 fs isolation)
scores. Reverse launches are independent. For h,g from weights()
at the candidate's gap and E + K, estimate

    k = π 3² 10^-9 sqrt(8 kB T/(π AMU μ)) Pactive
        × sum(h g m I[included and fate 1]) / sum(h)

using qct.air_mu in the sampled direction. Pactive in signed order
is 3/QO, 6/12, 3/(4 QNO), 6/(QO QNO). Include per-sheet
contributions. Track endpoint momentum, cross-energy differences,
effective reactive count, largest share and 30 equal group
delete-one jackknife SE (i modulo 30, paired across temperatures).
Use independent-direction quadrature for D. No full fine-step
energy audit claim for this kinetic stream. Check native against
Python. Hash the raw stream and keep it outside the repository.

## Separate mechanical gate

For each direction use 16 fresh unthinned launches with seed S + 500000,
i = 0..15, same proposals, tag 2500 K. Use the same nonce search
conditioned on sheets (3,0) cyclic for ±6 and (2,4,6) or (2,4,0)
cyclic for +7 or −7 respectively. This covers inactive trajectories.
Run 512 blocks of 8 ticks each way with the Python contract and
1/100 eV band. Use p → −p−2J(x), tick → 8192−tick. Integrate
forward again from the turn, no saved-state restore or undo.
Compare every reflected boundary and root including label and
policy, reversed fine-step energy vectors and exact genesis return.
Require 64/64. Report CPU cost for generation, scoring and return.
