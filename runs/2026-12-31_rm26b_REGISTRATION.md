# RM-26b | DD | Seeded thermal NO in compressed gas

Prospective local freeze, 2026-12-31, base 8ca7460f88b832d4475a3c7854bc6b3858e4d163.
Known inputs are RM-26, RM-22 and the published RM-24b entry table
SHA-256 bb2f890151e9fba5ef79e36db70807f5f6a1699d729aacb799c0b924bb3a1b0e.
Only prior files, environment checks and exposure arithmetic before this
hash. No preparation, draws or trajectories. No external timestamp.

## One arm, one decision

At 3000 K run eight independently seeded 64 Å periodic cubes, each
containing 94 N2, 256 N, 288 O2 and 2 O in that ID order (1022 atoms).
No NO, no H. Entity mole fractions are 14.6875%, 40%, 45% and 0.3125%.
V = 2.62144e-19 cm³, 2.44140625e21 entities/cm³, ideal 101.12 MPa.
This is a deliberately super-equilibrium, oxygen-enriched compressed
mixture. It is not a model of atmospheric air or an equilibrium flame.
The sparse O seed limits direct atom capture. Use 65536 fine phases at
0.00994190010816349 fs per phase, h = 6.515523654886025e-13 s (shown
rounded). No burn-in, censoring, selection, replacement or extension.

Use model=entry, k (already sheet-weighted) in cm³ molecule⁻¹ s⁻¹.
Case 6, O + N2 -> NO + N, k6 = 4.686961745963031e-16.
Case 7, N + O2 -> NO + O, k7 = 2.2753656344289802e-11.
There is no law-16 N + OH entrance, and OH is absent. Reverse terms
vanish at entry. The predicted initial rate density is
S = (k6*2*94 + k7*256*288)/V² = 2.4412026149609e31 molecules cm⁻³ s⁻¹.
Box contributions are 336131.59494 and 6399465846831.51 molecules/s.
Use the linear initial approximation, SVh = 4.16958732937 per box,
mu = 8SVh = 33.35669863499 total, about 1.63% of starting N.
No steady-state doubling or finite-time correction. No k drives a kick.

Let C be the sum of the eight terminal net buffered isolated NO counts
(initial zero). Score C/(8Vh) against S. PASS iff 1/2 <= C/mu <= 2,
i.e. 17 to 66 inclusive, with exact decimal inputs as fractions.
Otherwise FAIL. No confidence-bound gate. Report the equal-tail exact
Poisson (Garwood) interval, tail probability erfc(sqrt(2))/2 on each
side, divided by 8Vh, including a zero lower limit for C=0. Treat this
as conditional counting uncertainty. Retention, dependence, startup,
competition and the model-rate uncertainty are outside this interval.
Report the eight counts and variance, time series, strict counts,
temperatures, entries, admissions, final radical inventory and whether
each terminal NO ID pair occurred on a previously admitted entrance
(diagnostic only, no causal inference). This is a net initial-window
proxy. It does not require 200 fs post-separation survival.

## Preparation and mechanics

Replica i=0..7 uses Python Random(31260000+i) for centers and axes
and seed 31261000+i for both domain-separated bath and entrance draws.
Follow RM-26 sequential uniform Q32 periodic rejection and isotropic
integer-ball dimer axes at nominal lengths. Reject center distances
<=3.5 Å for two dimers, <=3 Å for a dimer and atom, <=2 Å for two
atoms, to avoid initial interactions and allow entry without the old
half-angstrom empty shell. Keep original ordering inside each dimer.
No pre-aimed collisions or statistical trajectory weights.

Keep RM-26's embedded law 16, adjacent-cell reads, 3 Å live crossings,
integer moving-entry saddles and marks with closed-edge masking. Keep
the same RM-22 mass-specific RA02 bath at 3000 K for both elements,
full contacts at phase 0 and multiples of 4096, radial otherwise every
16 phases before the end. Keep the same buffered observer (33 inner
samples, release at 2 Å) and strict diagnostic. Global reductions only
audit or observe. No change to native forces, reactions or clock.

Eight phases per block. Require all nine rows to have exact momentum
including both reservoir recoils and absolute corrected energy defect
<=0.1 eV at nitrogen.DEN from the single post-initialization reference.
Record integer signed defects, heat and recoil, never reset or absorb
drift. Check each exchange and continuous boundaries. Fixed identities,
no insertion or deletion. Bind registration, initial state, seeds, block
rows, events, accounts and boundary wires in the chain. Regenerate the
raw receipts and summary tables and demand byte equality, no second
exposure. Keep raw data outside the repo with full hashes. Incomplete
on audit, execution or replay failure. Disclose implementation repairs
and rerun unchanged specifications. No tuning after registration.
