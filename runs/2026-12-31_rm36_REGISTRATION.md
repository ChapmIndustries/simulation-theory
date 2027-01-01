# RM-36 | A single heat-bathed H/O/C/N box

HC • 31 Dec 2026 • base ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c.
Freeze this file by SHA-256 before calculating any new reference, trial
or trajectory. The source tables and RM-33 observations are known.
One primary realization and an exact repeat from the same genesis.
No seed selection, fitting, outcome-based stopping or clock extension.

## Preparation

Use a periodic 18 Å cube, 5832 Å³, 2000 K. The 125 independent entities
are 22 H2, 24 O2, 24 CO, 8 N2, 23 OH, 16 N, 8 O in this order
(226 atoms, 125/5832 entities and 226/5832 atoms per Å³).
This dense, radical-seeded transient deliberately gives each family
incident partners. No H2O, CO2 or NO is preloaded. Interpret OH as a net
count. A closed-shell start would give a stationary zero-product ODE.

Use Python Random(361231) to shuffle a 5³ grid of cell centers in
lexicographic order, then draw each dimer axis from the integer Q32
ball by rejection. Center at the grid point, round half-vectors ties
to even using the floor integer radius. Use the carbon pair table
equilibrium length for each dimer. Reject a trial orientation if any
inter-entity distance is <= 2.52 Å plus one Q32 unit. No placement
feedback from velocities. Initialize with zero staggered momentum,
then the full synchronized Andersen branch of SpeciesRadialLaw
(synced_mass, seed 361232, permanent IDs, actual mass) at phase 0
and each multiple of 2048 strictly before the final phase. Hold x,J
fixed and replace R+J. No intermediate radial updates or rescaling.

## Law and accounting

Use MIXED_CHEMISTRY (law 23, 0x434D0016). Single system of atoms and
one continuous sum of local terms. Take HOCO_PATH (20), replace the
H/O-only subpotential by TRANSFER (9), and add law 22's N–O–O
barriers on open sheets. For each N, permanently carry law 22's
N + O2 mark drawn at 2000 K with nonce 361233 + zero-based atom ID.
Closed N–O edges are repulsive only, excluded from attraction norms.
This is an experimental embedding. It shares the H/O wells across
channels, retains the carbon rounding convention on cross edges,
and does not resample a separate O + N2 or reverse entrance ensemble.
No step changes surface at a distance-based cluster merge.

Use the usual Q32 periodic coordinates, integer staggered momenta,
eight fine phases per block, integer potentials and kicks. Neighbor
reads only (2 cells per axis of width 9 Å, full 26-neighbor halo with
periodic aliases removed, short force lists within this halo).
Use the Python dispatch as authority. Any accelerated evaluation must
match that dispatch in controlled mixed fixtures and at production
bath boundaries. Audit identity, element counts, total momentum plus
recoil and the exact cross energy at every block. In common units
D = 1024 × 2^59 × lcm(masses), track E_gas + heat + integration
defect exactly at the post-initialization value. Get heat from the
old minus new centered kinetic numerators and defect independently
from potential and kick work. Require |E_gas + heat − E0| <= 0.1 eV
throughout, never book numerical drift as bath exchange. Separately
record initialization. Commit frame, schedule, registration, audit
and accounts to a root. Require identical final roots on a fresh run.

## Reference and observations

One externally integrated well-mixed constant-volume mass-action
system with the identical starting counts and target T. Each event
rate per fs is k × 10^9 × n_A × n_B / 5832. Use only the measured k
column (cm³ molecule⁻¹ s⁻¹), no extra spin weights. Use 2000 K rows
from runs/2026-12-29_rm15_rates.tsv (law 9, channels 1–7 in RM-15
order, including zero point estimates), 2026-12-31_rm27e_outcomes.tsv
(law 20 CO + OH → CO2 + H), 2026-12-31_rm34_rates.tsv (cases 6 and
7, O + N2 → NO + N and N + O2 → NO + O). RM-15 channel 7 counts
200 fs HOO retention. Treat this as HO2 available for 4–6, a proxy.
No invented reverse rates or other unmeasured channels. Show separate
sensitivities omitting retention and substituting law 21's RM-31
2000 K cases 6,7. These do not affect the verdict.
Use classical RK4, step <= 32 fine phases (DT_FS / 8 per phase),
check by halving with absolute checkpoint tolerance 1e-6 molecule.

Observe isolated connected components of the instantaneous mixed
law bond graph (inner distance and majority attraction, closed N–O
omitted). Match exact stoichiometry and require both H–O edges for
water, both C–O edges for CO2. Report other atoms separately. These
are snapshot counts, not persistent reaction events. Export a short
series every 4096 phases including zero. Score pre-refresh snapshots
at phases 262144, 524288 and 786432 only. For H2O, OH, CO2 and NO
at each time require inclusive [mu/2, 2 mu] when reference mu >= 10,
otherwise inclusive discrete equal-tail Poisson quantiles 0.025
and 0.975 (first integer whose CDF reaches the probability, [0,0]
if mu=0). These are marginal prediction screens, not a joint 95%
test. Expect water to increase and OH to fall, with sparse CO2 and
NO. Dense multi-body contacts and the bath could invalidate transfer
of isolated rates. I predict at least one of the twelve gates misses.

PASS requires 12/12, converged reference, exact ledger checks,
energy band and replay. A completed miss is FAIL. A resource-limited
prefix or unverified implementation is INCONCLUSIVE. Cap both runs
together at 14400 CPU s including setup and checks. Limit each full
integration to 6300 process CPU s, checking at bath boundaries,
reserve the rest for other work. Keep all attained outcomes and
diagnostics. No inference of equilibrium, real-gas accuracy, or
validation of a particular channel solely from a low-count pass.
