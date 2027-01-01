# RM-38 | Prospective lower-temperature NO exchange test

IA, 2026-12-31. Base 0f5706e345814574d52908c474a83f7cb6426ad9.
Hash locally before any new predictions, trials or test draws. No trusted
timestamp. RM-34 and RM-35 rates, screen, reference values and outcome
are known. Predict both lower temperatures pass the following gates,
including agreement of a separately seeded enhanced arm with the
archived RM-35 4500 K control. No model or measured rate drives a jump.

## Fixed population, time and split

Keep the RM-35 law-22 cell, reference cube 14 Å on a side, 32 N and
9 O nuclei, one monomer and 20 permanent dimer slots. Start each of
eight independent roots per side from 16 N2 + 4 O2 + O or 12 N2 +
8 NO + O. IDs, ordering, exchange and the integer reservoir checks
are those of _HACell. A trial is one uniform slot and the current
atom, including all nulls. Observe NO after each proposal. Run eight
equal eighths of L trials, score only the last two. Fix L as follows.

| K | L per root-to-leaf path | initial mass B per root | children m |
| --- | ---: | ---: | --- |
| 3000 | 50331648 | 3 | 4 if x=0, 2 otherwise |
| 3500 | 8388608 | 3 | 4 if x=0, 2 otherwise |
| 4500 | 2719744 | 2 | 3 if x=0, 2 otherwise |

Use weighted-ensemble splitting by reaction progress x = number of
NO bonds after eighth 6. Allocate more independent continuations to
the boundary that lacks a reverse O + NO channel. Clone all state,
including IDs, balances and past digest, then give each child weight
B/m exactly, independent future random streams, and two full eighths.
Each root represents B ordinary paths of unit mass. No pruning, weight
fitting, shared late flights, copied late outcomes or event stopping.
Conditional on the split state, the expectation of the weighted sum
of any future path functional equals B times the unsplit expectation.
The denominator for time averages is fixed even when m is random.
Use independent roots for uncertainty. Do not count a prefix m times
as independent evidence. Report actual products, weighted products
in ordinary path units, squared-weight sums and effective counts.
The RM-35 planning table suggests order 250-300 late exchanges at
each low T for three continuations per root. Planning is uncertain.
No top-ups. A 14400 CPU s total cap includes development checks.
Reserve at least 900 CPU s outside production. Stop incomplete work
before exceeding the cap and identify unscored arms.

## Draw and ledger contract

RM-35 active fractions via ha_active(T), rounded partitions and exact
integer thinning. Use the full RA02 contact distribution at T before
flux selection, one for O and eight for N with only the last driving
flux. Keep every pre-flux contact for COM thermometry. For throughput,
use independent seeded streams for the same RA02 integer measure,
not the particular RM-35 sequence. Draw uniform points under the exact
integer _axis threshold on its even lattice by rejection within a
cover of rectangles. Overdraw or errors must never silently clip the
law. Compare the distribution's integer boundaries to Python and check
thermometry. Use mt19937_64 for native proposals, Python Random for
off-ledger geometry or subkeys. Root key 380000000 + 100*T + r for
r=0..15. Distinct prefix/branch domains. Commit seeds, weights, exact
state and decisions for deterministic replay. Batching may discard
unused draws past a product. Only the used prefix enters the accounts.
Each connected proposal addresses its actual three local IDs. Book
old minus new synchronized kinetic energy and vector recoil, which
telescope per ID within a batch. Book new minus old depth in micro-eV.
Audit every product and bin. Read no neighboring cell.

Use the integer floor relative speed over 2^30, zero-COM projection,
independent 3 Å uniform-area disk and RM-35 thermal inner bond. Off-ledger
continuous geometry uses 53-bit uniforms. Same initial cross-energy
screen below product floor minus 0.10 eV. Drawing the bond first and
delaying independent disk and sheet draws past this screen is permitted.
Condition the law-22 tag-zero mark on connection by the first active
nonce of up to 256 at a distinct address for T, root, branch, trial.
Carry through the unchanged RM-34 observer (300 fs to isolate, 200 fs
hold). Only fate 1 with valid actual partners changes the cell. Do not
score unresolved, guard, identity swaps or escapes. Require exact
momentum, absolute endpoint defect <=0.01 eV for every integrated path,
and product floor minus 0.05 eV. Record raw trajectory hashes and bin
and product tables. This is a collision operator with thermal return.
No inference of continuous-box equilibration or dissociation.

## Scoring and independent benchmark

Use fully completed, audited arms. Require >=150 distinct late products
and >=150 weighted late products per T, >=20 actual per reversible pair
from >=2 roots and >=1000 pre-flux samples per species. Missing information
or a broken audit means INCONCLUSIVE. Otherwise any failed gate means
FAIL. For each low T require all four local gates and the shared control
gate. Also report the four local checks at 4500 K.

1. Both start means positive, larger/smaller <=1.5.
2. Equally pooled NO / continuous RM-35 model NO in [0.5,2].
3. Separately for cases 6 and 7, absolute weighted F minus R <=
   3 sqrt(sum of w² over that pair's late exchanges). Also report
   ordinary counts and bands. The net telescopes on each branch.
4. Each of N, O, N2, O2 and NO within 3% of T, by weighted total
   squared COM momentum over weighted number of observations as in
   ga_thermal. This checks the applied bath before the speed filter.
5. Compare enhanced pooled 4500 K NO against the frozen RM-35 score
   (SHA-256 6d55f471b55052130db761b65b9ca6817e995c69051df687957d575778d3bf0d).
   Require ratio in [2/3,1.5] AND absolute difference <=3 combined
   SE. For each arm take each root's child-averaged late mean first,
   then variance of eight root means divided by eight per start.
   Pooled variance is one quarter the sum of both start variances.
   Add independent pooled variances across arms. Agreement at 4500 K
   cannot replace either lower-temperature measurement.

Fit four separate rates from the pre-split training prefix only,
k_c = HA_C times actual products / uniform slot selections of c
before thinning. No equilibrium constraints or pseudocounts. Missing
directions prevent a complete comparison. Use these rates to predict
the stationary distribution on x=0..9 before using late observations
for comparison. At even x use up rate N2*k6 and down rate x*k-7.
At odd x use up rate O2*k7 and down rate x*k-6. Divide both by
20*HA_C for per-trial probabilities. Normalize successive up/down
ratios. Compare the mean and full distribution with each late group.
This is a stationary master-equation prediction, with training data
from the same roots. No independent validation claim or extra gate.
Report K6, K7 and K6 K7 against RM-35 model and ideal JANAF references,
full and one-radical NO. Use NIST-JANAF 1-bar formation Gibbs energies
from https://janaf.nist.gov/tables/ N-002, O-001 and N-005 with N2
and O2 as references. No fitting to JANAF.
