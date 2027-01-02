# RM-36f | Where the NO goes

Local SHA-256 freeze before any new dynamics, scoring or measurement.
MB, 2027-01-01. Base b6c2c1d, brief d13d6e3. Law 25 only, unchanged.
Prior information includes the published RM-36d paths, RM-36e scores,
extents and exposure diagnostics. Neither panel is a fresh discovery set.

## Forecast and score

I predict that the largest negative term in the two panels combined
will be missing N + OH births, followed by missing atomic N/O captures
or N + O2 births. I expect fewer net losses to N + NO than the reference,
with H and O reverse exchanges together costing fewer than four NO.
I expect reduced free-N availability to matter. Report each arm and the
signed gaps even if this ranking is wrong. Rank by forward episode
counts minus reference forward extents, and separately sign all sinks
negative. Also report the effect of replacing modeled exposure by
within-box observed pair-time, including the part due to nonbinding N
marks. No post hoc change to RM-36e or to the law.

| Incident | Separated product | Forecast k / literature | Reason |
|---|---|---:|---|
| N + NO | N2 + O | 5 | Saturating N–N attraction has no triplet entrance weight in mixed.evaluate |
| H + NO | OH + N | 0.5 | The isolated NO well is deep relative to OH and the exchange is endothermic |
| O + NO | O2 + N | 8 | Only binding marks can supply NO, with no reverse orbital dilution |

At 2000 K in cm³ molecule⁻¹ s⁻¹ use Baulch et al. (2005),
DOI 10.1063/1.1748524 Table 4.1, pp. 785–786. N + NO uses 3.5e-11.
For H and O use the opposite rates 1.8e-10 T^(-0.2) and
9.7e-15 T^1.01 exp(-3120/T) times exp(-ΔG°consumption/RT).
Use R = 8.31446261815324 J mol⁻¹ K⁻¹. NIST-JANAF SRD 13,
DOI 10.18434/T42S31, 2000 K ΔfG° in kJ/mol for N, NO, H, OH, O, O2
are 346.339, 65.060, 106.760, 9.197, 121.552, 0. Thus ΔG° is
183716 and 159727 J/mol. Equal numbers of particles cancel standard
state factors. These are binary exchanges. Stabilization of HNO, NO2
or N2O by M and dissociation by a specified M require different
experiments. A free graph is no proof of stabilization or its reverse.

The registered point gate is inclusive [1/3,3] per channel, all required.
Wilson 95% sampling limits on hits, scaled by the same flux and mass.
Flag robust high only if the lower limit exceeds 3, low only if even
the upper limit crediting every unresolved outcome is below 1/3.
Display zero-hit limits, any unresolved cases and sensitivity. An
imprecise point failure cannot establish a defective channel.

## Replays

Recompute draws 0–7 with mixed_box replicate 25, preserving addresses
and pre-refresh timing. Check five streams per draw against RM-36e
receipts (SHA-256 9fc7b432d91e8d26946068a2302023d9504a10c12dc61afa1e228877c763a95c).
Use mixed_sources.spells on full graph histories. Keep every exact NO
entry, exit, first ID, episode and recrossing. Keep the existing 5 fs
contiguous precursor within 50 fs and its strict companion test. Split
otherwise unassigned episode starts into free N/O (5 fs together) and
other. Within-episode returns inherit the start. Retain immediate graph
neighbours even when assigning more distant precursors or outcomes.

Pair each within-episode exit with the next return of the same IDs,
counting neither as a net reaction. For an episode-ending exit look
forward at most 50 fs, stopping before re-entry and at the record end.
Require 5 fs of a fixed isolated outgoing partition. Match N2 + O,
OH + N, O2 + N by the original NO IDs and one specified additional
atom. Record if that atom was free immediately before loss, and whether
an outside bond intervened. Named pair outcomes have priority over a
free pair. Separate free N/O, partner changes involving another NO,
other products, and censored or unassigned cases. Keep competing
evidence visible. A graph match need not be an elementary reaction.
Report all entries minus exits and independently balance episode
starts minus ends against NO occupancy. At each vote account for any
temporary gap between spells. Compare with integrated rm36e_rates
extents (four identical volumes per arm), marking absent routes, and
recompute exposures using actual graph intervals. No use of future
graphs to change a vote. Examine free N destinations as a diagnostic.

## Isolated launches

Order atoms X,N,O. Use independent Random streams at addresses
360600000000000000 + j*100000000 + i, i zero based. j = 0,1,2 for
ordinary N,H,O and 3,4 for tail H,O. Use frame seed 256*(address
mod 2^55)+a, a first 0..255 giving the target N mark 2 or 4. Mark 6
cannot bind NO. Never condition the projectile N. Preserve law 25
marks, no electronic post-weight. Inner canonical NO r < 1.50 Å with
law radial energy, isotropic orientation and internal Maxwell velocity.
Uniform b² on disk radius 3.6 Å, uniform azimuth. Flux Maxwell incident
energy. Single initial stagger correction, zero total momentum,
26 Å cube, no initial cross force, no bath. Use mixed_box.advance with
vacuum guard, segment endpoint Python checks and integer work audit.
Stop at first tested separated two-fragment exit beyond the disk radius
with outward motion and no cross forces, image guard or 5000 fs rounded
up to a block. Inspect at most every 2048 phases. A new NO with a
different N or O counts as exchange of identity, not destruction. Record
alternative NH + O and any unresolved cases separately. Peak absolute
correction ≤ 0.1 eV. Check a tighter 0.01 eV for the tail approximation.

Run 8192 ordinary N and 2048 ordinary H and O each. N uses this
ordinary estimate. For H and O the primary estimates use separate
conditional sampling, aiming for 32768 H and 81920 O launches. Keep
ordinary H,O as independent resolution controls. Use probability
P(A ≥ L) with A = incident + internal kinetic + NO potential above
its well bottom, L = 2.18 eV for H and 1.47 for O. The isolated
well deficits are 6.624661 − 4.411 and 6.624661 − 5.117 eV.
The omitted region cannot reach these products under ordinary
energy conservation. This assumes numerical errors below the gap
margin in the unsampled region. If an ordinary subthreshold shot
reacts or the 0.01 eV check fails for H/O, use the ordinary estimate
for that channel, report the conflict and retain the conditional data.

Specifically E/kT and K/kT have independent Gamma shapes 2 and 3/2.
At radial gap V sample r² exp(-V/kT) times survival of Gamma(7/2)
above max(0,(L−V)/kT). Normalize by numerical quadrature relative to
the unrestricted radial integral, check convergence by mesh doubling.
Sample the truncated sum and split with independent Beta(2,3/2).
No change of temperature. Multiply the conditional fraction by that
tail probability and π R² sqrt(8 kT/(π AMU μ)) × 10⁻⁹ with lengths in
Å, time in fs and reduced mass in u. Only sampling floats off-ledger.
Retain per-stream hashes, counts, uncertainty and energy checks.

Budget 14400 CPU seconds aggregate. Complete ordinary launches first,
then interleave tail batches of at most 2048, H:O about 2:5. Stop tails
by cumulative worker CPU 8800 s or earlier if needed to reserve 600 s
for checks and reporting. No outcome-dependent extension. Report any
budget truncation. No law edits. Proposals only.
