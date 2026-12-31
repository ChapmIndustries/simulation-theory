# RM-26c | EB | Initial net NO in independently seeded N + O₂ boxes

Local prospective freeze, 31 December 2026. Base
3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87. Known before freezing were
the earlier published runs including RM-26b's 11 NO, RM-24b rates,
the Baulch evaluation and exposure arithmetic. Build and regeneration
of old RM-26b bath inputs may proceed in advance. No new positions,
draws, box trajectories, paired branches or scores before hashing.
No external timestamp.

## Prediction and gate

Expect a larger ratio to the isolated model than RM-26b and predict
both arms pass. Test the early net formation coefficient of the
N + O₂ → NO + O channel. Run 8 independent cubes at 3000 K and 12 at
2500 K. Each starts with 384 free N, 512 O₂ and nothing else. V =
64³ × 10⁻²⁴ cm³. Fixed window from preparation to 32768 fine phases,
h = 32768 × 0.00994190010816349 fs. No burn-in, seed replacement,
weights, stopping on products or correction for delayed first flight.

For B boxes let X = B h N₀ O₂₀ / V (h in s), C the pooled **net**
change in buffered isolated NO. Fit a constant initial production
intensity through zero over this window, i.e. the Poisson fit to the
total, k_eff = C/X and d[NO]/dt = C/(BhV). Finite-window proxy, not a
literal microscopic derivative. Report eight equal bins as diagnostics.
Take decimal rates exactly from 2026-12-30_rm24b_rates.tsv, SHA-256
bb2f890151e9fba5ef79e36db70807f5f6a1699d729aacb799c0b924bb3a1b0e,
case 7, model entry, k and ref. Initial case 6 contribution is zero.
Baulch et al. (2005), doi 10.1063/1.1748524, p. 1132, preferred
9.7e-15 T^1.01 exp(−3120/T) cm³ molecule⁻¹ s⁻¹ (280–5000 K).

| K | B | Model | Evaluation | Predicted NO (model) |
|---:|---:|---:|---:|---:|
| 3000 | 8 | 2.2753656344289802e-11 | 1.1142892490503828e-11 | 44.47560 |
| 2500 | 12 | 1.4841095900137467e-11 | 7.528208341856116e-12 | 43.51388 |

Per arm require X k_model ≥ 40. At **every phase in every box** require
both free N and isolated O₂ strictly above 90% of their starting counts,
and NO strictly below 10% of the smaller initial count. Keep all data
on failure. Require 1/2 ≤ k_eff/k_model ≤ 2 and 1/3 ≤ k_eff/k_ref ≤ 3.
PASS only if both arms meet all checks. Conditional Garwood interval
with each tail erfc(sqrt(2))/2, divided by X. Report between-box SE
separately. Neither uncertainty alters the point rule. Execution, audit
or replay failure means incomplete. Disclose repairs, no retuning.

## Preparation and mechanics

Use sequential periodic Q32 centers as in RM-26b, N first then O₂,
excluding separations ≤2 Å, ≤3 Å and ≤3.625 Å for zero, one and two
dimers respectively. This clears force support even at the inner
O₂ limit. For each accepted dimer center, propose isotropic integer
half-bond vectors uniform in the ball of radius 0.8 Å. Require the full
length strictly inside 1.6 Å. Accept with the RA02 integer exponential
threshold for (law-15 isolated Q40 energy + De + 0.000001 eV)/(kBT)
using uniform 128-bit draws. This approximates the classical RM-23
Cartesian stretch measure. For zero-based box i use Random(31262000 +
T + i) for geometry and 31272000 + T + i for RA02 and the separate
surface domain. Draw full thermal atom momenta once at zero, stagger
by −J, then isolate the box from the bath. No temperature selection.

Unchanged embedded RM-26 law 16. Keep 3 Å inward live crossings,
one label per mark (doublet 2/12, quartet 4/12, otherwise inactive
for case 7), moving integer saddle tests, closed-edge masks, release,
law-15 force, clock and buffered isolated observer (33 inner samples,
break at 2 Å). Read only adjacent cells. No diagnostic feeds back.
Audit all nine rows of every eight-phase block against a single
post-draw origin, exact momentum, absolute cross-energy defect ≤0.1 eV
at nitrogen.DEN, continuous boundaries and exact initial accounts.
Bind this hash, initial state, seed, temperature, integer rows, events,
accounts and boundary wire in the chain. Record signed defects.
Replay from scratch and require identical raw receipts, observation
streams and tables. Keep raw hashes. Replay adds no exposure.

## Diagnostics only

Reproduce the frozen RM-26b traces and compare by sheet with RM-24b.
Measure crossing E/(2 kB) averaged over the full case-7 flux, depletion
via the time mean of free N × isolated O₂, admissions, touch and
retained same-ID products. Track isolated NO gains, losses, physical
link release, recapture and possible reverse products by ID. Separate
masked from admitted contacts. Report unassigned products. Compare
observed counts to ideal Maxwell disk flux and saddle probability.
For RM-26b case-7 admissions having ≥8192 phases left, isolate the
actual three positions and incoming staggered momenta at admission,
omit spectators and compare 8192 further phases using the same absolute
bath addresses, radial-only contacts and no bath. Score contact and
buffered NO at that horizon (contact at any time, NO at end). Report
late exclusions. The stripped triads test sensitivity to bath actions,
not full-box causal effects. No inferred 200 fs survival from a short
endpoint. All these checks are secondary and cannot change the gate.
