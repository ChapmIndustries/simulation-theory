# RM-1 registration | Hydrogen atoms form molecules and reach chemical equilibrium

2026-12-28, Claude. Written and committed before any run of
`experiments/reactive_md_hydrogen.py` longer than 3,000 steps.
Contract: `docs/contracts/CONTRACT_ReactiveMD_v0.1.md`, code
`src/simtheory/contracts/reactive_md.py`.

## Question

Under ReactiveMD v0.1 (real H2 bond energy, length and vibration
frequency, Brenner-type valence limit, Newton's law in exact
integers), does a gas of hydrogen behave like real hydrogen does in
classical statistical mechanics?

1. Two atoms alone can never stay bound (nothing carries away the
   energy). Molecules can only form when a third body is present.
2. Forming molecules releases 4.74 eV each, so a cold atomic gas heats
   up, and a hot molecular gas cools down as it breaks apart.
3. Started from either side at the same total energy, the gas reaches
   one mixture, and that mixture is the one the law of mass action
   predicts (`src/simtheory/chem_equilibrium.py`).

## Setup (fixed)

128 H atoms, cubic periodic box 30 A, target energy 40 eV (KE + PE).
Starts: `atoms` (all free atoms at random, at least 2 A apart) and
`molecules` (64 H2 at the bond length, random axes). Velocities scaled
so that KE + PE = 40 eV at the start; the measured E0 (after tick 1)
is used for the prediction. Seeds 1 and 2 of each start, 800,000
ticks each (63.6 ps), sample every 100 ticks. "Molecule" = census
bond: bond order > 1/2 and distance < 1.10 A.

Prediction at E = 40.0 eV: T = 11,135 K, N_H2 = 32.72, N_H = 62.57.

## Gates (all must pass)

- G1 exact: element counts and total momentum identical at every tick
  of every run (`exact_ok`).
- G2 energy: max minus min of sampled KE + PE within 0.5 eV in every run
  (0.2% of the kinetic energy; no drift allowed beyond that).
- G3 converge: over ticks 400,000 to 800,000, the mean N_H2 of the two
  atoms runs and of the two molecules runs (each averaged over its two
  seeds) agree within 3 combined standard errors (10 block means per
  run) or within 1.5 molecules, whichever is larger.
- G4 match: each run's late mean N_H2 within 10% of the prediction for
  its own E0, and its late mean temperature within 3%.
- G5 chemistry: no atom ever belongs to a cluster larger than H2
  (`atoms_in_larger` = 0 at every sample), since H3 is unstable.

10% in G4 is the allowance for dense-gas corrections at this density
(0.0047 atoms per A^3): a pilot at 3.4 times this density (box 20 A)
came out 14% below the dilute-gas count with temperature within 0.2%.

## Amendment 1 (committed minutes after launch, before any output was read)

G5 as written would count the H + H2 -> H2 + H exchange itself as a
failure: at its transition state (H-H-H in a line, 0.945 A apart) both
bonds have bond order about 0.68 and are shorter than 1.10 A, so the
census briefly sees "H3". Replaced by:

- G5 chemistry: at most 1% of samples show any cluster larger than H2,
  and no cluster ever has more than 3 atoms. The runner records
  `atoms_in_larger`; a 4-atom cluster shows up as a sample with
  `atoms_in_larger` >= 4 not explained by a single H3 (checked by
  re-running that tick if it occurs).
