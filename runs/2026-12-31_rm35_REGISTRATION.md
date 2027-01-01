# RM-35 | Prospective thermal exchange test on carried law 22

HA, 2026-12-31. Local SHA-256 before any new numerical screen, launches,
bath draws, or test results. No external timestamp. Base
ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c. RM-30 through RM-34 known.

## Scope and prediction

Predict that both starts converge, the final pooled NO passes the factor
two test, and both directional totals and all five temperatures pass.
Use one fresh local, well-mixed collision cell per replica. Law 22 is
defined only on one incoming atom and one ordered dimer. Use actual
integer trajectories in a dilute binary collision operator, with full
RA02 thermal contacts between encounters. Do not extrapolate a surface
through overlapping triads. Do not populate a transition matrix with
RM-34 rates. They determine exposure only. No forced balance, reuse
of reactive trajectories, or post-selection of replicas.

Start 16 N2 + 4 O2 + O versus 12 N2 + 8 NO + O. Each has 32 N and
9 O, near air, with a single monomer, the smallest radical inventory
that permits both exchanges. Eight replicas per start, a=0,1 and
i=0..7. A 14 Å reference cube gives a density of the order of RM-33.
The cell is a single local reservoir, with no spatial neighbors read.
Positions inside one encounter are prepared anew in the law-22
scattering frame. The collision clock assigns no bulk MD interpretation
to these coordinates. Particle IDs persist through partner changes.
Only exchange is open. Do not infer dissociation equilibrium, overlapping
collision dynamics or real air relaxation times from this test.

## Temperature and work rule

Use the first passing row of 2500, 3000, 3500, 4000, 4500, 5000, 5500,
6000 K. This covers the common RM-34 forward and reverse grid then
500 K steps up to the JANAF limit. Use the two signed rates at 2500
and 3000 K for each direction from runs/2026-12-31_rm34_rates.tsv,
SHA-256 a6bae05f9bb043a5fae0d69ea232a6da04a20ea21d6e69085684566a108db5dd.
Extrapolate log k linearly in 1/T without imposing a reverse ratio.
Report model and 1 bar JANAF constants by RM-32 absolute partition
formulas at V=14^3 Å³, using NIST N-002, O-001 and N-005 tabulated
formation Gibbs energies. Keep the continuous five-species model NO
as primary. Also report exact-inventory means conditional on one
monomer. Enumerate NO=x=0..9 with n=x mod 2 free N, 1-n free O,
y=(32-n-x)/2 N2, z=20-y-x O2, weight proportional to
Bnn^y Boo^z Bno^x / (y! z! x!). Do not fit to any outcome.

Use RM-34 3 Å disk. Let C be the rate ceiling π 3² 10^-9 times
2^30/(16 Q × 8 DT) in Å/fs, Q=2^32 and DT the fine step in fs.
One trial is one uniformly sampled dimer and the sole atom, with
expected exchange probability sum(k_c E[pairs_c]) / (20 C) under
the conditional model. Pairs are O·N2, N·O2, N·NO, O·NO for +6,
+7, -6, -7. Forecast the whole four-quarter campaign cost per trial
as 8 μs plus 350 μs per connected proposal, plus 20 ms per projected
integration. RM-34 measured about 15 ms per integration including
sampling. The added margins allow the fresh bath and endpoint audit.
Use mean relative speed / ceiling, exact connected fraction, and
a planning-only Gamma(shape 4, scale kT) tail for available energy
(translation flux, rotational and harmonic vibrational energy).
For the two uphill paths use the tail above ΔDe minus 0.10 eV,
inflated by 1.5 and capped at one, and one for downhill paths.
This cost estimate is uncertain. No gamma approximations in dynamics.

Allow 12000 projected CPU s for production. Round affordable trials
per replica DOWN to multiples of 8192. Take the lowest T projecting
at least 200 final-quarter events pooled over both channels, at least
20 each, with the two starts bracketing both model means. At that T
take the smaller of this length and the multiple of 8192 rounded UP
for 280 expected late exchanges. Report the chosen length and actual
exposure. Stop each replica before starting another trial block of
256 when its process CPU reaches 805 s. An incomplete run or failed
audit is INCONCLUSIVE. No shortening, topping up or changing T. Leave
time for checks within 14400 CPU s overall. If no row qualifies report
infeasibility. No other production runs.

## Local collision rule

Use permanent IDs in listed order (N first in NO), dimer slots in order.
Replica r=8a+i, key 350000000 + 100*T + r. Use independently seeded
integer streams for dimer/connection, flux and geometry and the key
as RA02 seed. Use trial t=1..L. Keep the molecule count fixed in
each cell. Select the incident atom and one dimer locally. Ignore
inert channels. Thin analytically by the RM-34 active probability
(3/QO, 6/12, 3/(4 QNO), 6/(QO QNO) in signed order above).
Use QO=5+3 exp(-227.8/T)+exp(-326.6/T) and QNO=2+2 exp(-177.1/T)
rounded separately to 12 decimal places. Conditional active marks
use law 22 tag zero with first connected nonce 256*(r*2^36+t)+j,
j=0..255. Abort on exhaustion. The conditional ratio is exactly
1:2 on either ±7 entrance. Retain the mark to the endpoint.

Full Andersen contact on all three selected atoms of every connected
proposal, using SpeciesRadialLaw.synced_mass with permanent IDs,
period 16 and tick 16*t. No intervening contact in an isolated flight.
Measure all proposed atom and dimer COM temperatures before flux
selection, using the actual synchronized draws. To resolve rare free
N, give N-projectile proposals 8 consecutive full contacts at distinct
ticks (reserve 8 ticks per trial, so use tick 16*(8*t+j) for ALL
contacts, j=0..7 for N projectiles and j=0 otherwise). Use the last
for flux. Count each contact once. Avoid conditioning temperatures
on success or speed. Carry synchronized momenta with the tokens,
book old minus new kinetic energy and recoil exactly. The coarse
cell uses rest wells -De per dimer and free kinetic energy. Account
separately for return to the thermal reservoir after an encounter,
including changes in binding. Audit the joint ledger and inventory.
The isolated path has its own exact momentum and ≤0.01 eV endpoint
cross-energy defect requirement, including null outcomes.

Use the integer floor of the atom vs dimer relative speed in units
of centered momentum divided by ledger mass, accept with probability
speed/2^30 and abort on overflow. Project to zero COM by nearest
mass shares and exact remainder. Orient the 3 Å launch sphere into
the relative velocity, uniform disk area and azimuth. Draw the dimer
position independently from the RM-34 inner canonical law at T.
Floating geometry is off-ledger, round positions to Q32. Convert U
to R=U-J. For efficiency exclude initial cross energies below minus
the product depth minus 0.10 eV. A scored product must itself lie
above minus its depth minus 0.05 eV at the endpoint. Thus this screen
cannot remove a qualifier within the audit band. Report skips.
Use the unchanged RM-34 native observer and law-22 active kernel.
Only fate 1 qualifies, with the actual retained pair, and update
the freed ID. Retain identities for failed attempts. No direction
weights, counts from speed rejections or reuse of samples.
Commit to proposals and endpoints by deterministic stream hashes.

## Decision

Use equal trial time, bins by eighth. Score only (3L/4,L]. Count NO
after each trial. No event stopping. Require complete audited data,
finite positive temperatures with >=1000 observations per species,
and >=20 actual events from >=2 replicas per channel or call
INCONCLUSIVE. The 200 threshold is a forecast requirement. Report
the observed total even on a miss. All four tests must pass, else FAIL.

1. Difference of independent group means in absolute value <=
   3 sqrt(s_low²/8 + s_high²/8), sample variances of replica late means.
2. Pooled late mean between 0.5 and 2 times continuous model NO inclusive.
3. For each pair separately |F-R| <= 3 sqrt(F+R), pooled raw events
   as in RM-33. Give replica dispersion and split ±7 by sheet as
   diagnostics. In this restricted chemistry the net counts telescope
   to dimer changes. Passing this test alone has little diagnostic power.
4. Each pooled N, O, N2, O2 and NO COM kinetic temperature within
   3 percent of target, RM-33 units and bath kB.

Report both groups, approach, full and conditional references,
actual CPU, raw pins and limitations. Test scoring and trace checks
without native libraries. No frozen law, registration or control edits.
