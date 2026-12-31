# RM-33 | Does heat-bathed air on law 21 approach equilibrium?

GA, 2026-12-31. Base 0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c.
Local preregistration before computing any new reference or trajectory.
The published RM-30, RM-31 and RM-32 results are known. Freeze this
text by SHA-256. Publish the digest with the run, outside this file.

## Preparation and law

* T = 2500, 3000 K. Four independent periodic 28 Å cubes per T, replicas
  i = 0..3. RA02 seeds 31272000 + T + i, position seeds 10000 lower
  (RM-26c streams, i=0 reused from RM-32). Start each with 75 N2, 8 N,
  19 O2, 4 O, zero NO. Splitting four N2 and two O2 from a 79/21 dry
  mixture preserves exactly 158 N and 42 O. These excess radicals make
  both channels accessible without first waiting for rare thermal splits.
  They can sustain a transient NO plateau. Never infer equilibrium just
  from its height. Keep the two published isolated law-16 RM-32 series
  and late scores intact as heating controls. Their initial inventories
  and volumes differ, so they cannot isolate a causal bath effect.
* In that species order, Python Random integer Q32 uniform periodic
  centers, reject minimum-image separation <= 3.625 Å for two dimers,
  <= 3 Å for atom-dimer and <= 2 Å for two atoms. Isotropic orientations
  by the RM-26 integer-ball rule at tabulated equilibrium lengths. Initialize
  R=0 then synchronized full bath. No recentering or reaction weights.
* Law 21, 0x434D0014, every O-centered N-O-O path. No admission gate.
  Use the local periodic RM-26 native stencil extended to this potential.
  Check against the Python law on active, switched and overlapping paths
  and at production boundaries. No lookup outside neighboring cells.
  Eight fine phases per ledger block. Every phase check total momentum
  including recoil and |E + bath heat - E0| <= 0.1 eV using RM-26 cross
  units. Record signed integration residual separately. Fail closed on
  a discrepancy. No floating point enters the dynamics or accounts.
* Use the existing heat_bath.SpeciesRadialLaw full Andersen operator
  via synced_mass on permanent IDs at tick 0 and each positive multiple
  of 1024 before the next drift (about 10.18 fs per contact). No intermediate
  radial contacts. This samples just the full-contact branch, allowing
  ballistic motion between refreshes. U = R + J. Record old minus new
  kinetic numerator and vector momentum by element at fixed x,J,
  including initialization separately. Exact integer exchange, no feedback.
  No thermostat at the final observation. Frequent collisions may perturb
  kinetics. The kernel alone does not prove configurational equilibrium.

## Frozen predictions

Use the five-species full isothermal model, **not** exchange-only.
For each source use RM-32 fe_constants at T, scaling its three association
coefficients by (64/28)^3. These include the RM-30 electronic partitions
and classical rotor/oscillator normalization for model, 1 bar formation
free energies for JANAF. Check B_NO/B_NN = K6 and B_NO/B_OO = K7 from
2026-12-31_rm30_thermo.tsv (SHA-256
2e94b858d4e46188b86047a8182d966b0ed41418ee756892c82b88d631d958ec).
The two exchange ratios alone leave dissociation undetermined.

For x=NO solve u + 2 B_NN u² = 158-x, v + 2 B_OO v² = 42-x
and x=B_NO u v by monotone bisection. Predict N=u and O=v. Use the
continuous **model** x for the primary factor-of-two test. Expect about
2.3 and 4.7 NO and far below one N per box. Tabulate all solutions before
running trajectories. Also report RM-32 finite canonical moments, including
pair exposures. JANAF, finite counts and the bare surface without electronic
factors are diagnostics only. The bare dynamics does not propagate RM-31
electronic degeneracies. Expect sensitivity to this distinction.

## Observation and decision

* Target 192 bins of 32768 fine phases each per box. Stop each worker
  before starting another block if its process CPU has reached 1480 s.
  Reserve the remainder of 14400 CPU s for setup, checks and analysis.
  No outcome-based stops, replacements or extension. Use the common
  completed prefix rounded down to a multiple of eight bins across all
  boxes. Report each attained length, all full bins, discarded tails and
  CPU. Fewer than eight common bins is inconclusive. Final quarter of
  common prefix for all scores. Also show the approach and its last two
  eighths. Pool equal-length replicas within T, never across T.
* Positive fine phases only for census means and elemental kinetics.
  RM-32 buffered links, 33-phase formation, release at 2 Å, prepared
  dimers saturated at zero. Count isolated singles and isolated pairs.
  Record residual atoms in larger components. At each positive multiple
  of 1024 sample pre-contact kinetic temperature separately for each
  of N, O, N2, O2, NO via pooled centered COM energy divided by 3 kB/2
  per particle observation. No internal modes or post-draw selection.
  Also require each elemental temperature (all atoms, centered kinetic
  energy) within 3%. Missing species, out-of-band T or >5% residual
  atoms invalidate a qualified equilibrium result. Report raw scores.
* Case 7 events are reciprocal committed replacements on the same IDs,
  counted once. In buffered edge history pair a loss with a gain sharing
  one O, OO ↔ NO, in either temporal order, at most 2048 phases apart.
  At the shared O the edits must be adjacent (simultaneous allowed).
  Over the interval including 128 phases of quiet on both sides, no
  other edit may involve any of the three IDs. Just before the earlier
  edit and just after the later one require the exact isolated dimer
  plus free atom on those IDs. Require both quiet margins inside the
  window being counted. This rejects unresolved complexes, recrossings
  and fourth-body ambiguity symmetrically. No attribution from net NO.
* Test 0.5 <= mean NO / x <= 2 inclusive at each T AND
  |F-R| <= 3 sqrt(F+R) on the raw forward and reverse event counts.
  The latter is the conditional fair-direction sampling SE of the
  difference for independent exchanges. Report counts per replica, the
  signed z and a between-replica dispersion check. No events gives no z.
  Raw agreement with fewer than 20 total events or fewer than two
  contributing replicas cannot qualify as a pass. Require the mean NO
  drift between late eighths <= 20% of their pooled mean and positive
  N·O2 and NO·O exposure to treat the window as a candidate plateau.
  Show N and O drift too. These screens are necessary, not sufficient.
  If feasibility fails, call equilibrium INCONCLUSIVE with literal gate
  outcomes separately. Otherwise any failed gate gives FAIL, both
  temperatures passing all gates gives PASS. No evidence of balance
  from a pair of zeros. Sparse counts and correlated events limit power.
* Compute ideal rate planning scales from RM-31 k and finite pair
  moments divided by volume. If underpowered, register a separate longer
  run with opposed starts, planned event exposure and thermal checks.
  No follow-up run under this registration. Publish block tables if small,
  otherwise hashes plus bin summaries. No new frozen-law edits.
