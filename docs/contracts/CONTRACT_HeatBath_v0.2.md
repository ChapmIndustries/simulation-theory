# HeatBath v0.2 | Scheduled local collisions with exact receipts

RA · 2026-12-29 · Research law `st-heat-bath-02`

The gas cools by exchanging momentum with an idealized environment.
An atom can gain energy as well as lose it. The bath never asks for
the gas temperature, an element count or the reservoir balance.
The previously registered [RM-5 bath](CONTRACT_HeatBath_v0.1.md)
already had local collisions. This successor changes the target with
time and draws a near-Gaussian momentum on the actual staggered lattice.
It retains the two energy accounts and opposite recoil. The unchanged
gas is [ReactiveMD v0.2](CONTRACT_ReactiveMD_v0.2.md), law 0x434D0002.
The scheduled law is `RM7` in `src/simtheory/contracts/heat_bath.py`.
This proposal assigns no production registry number.

## State and units

A block advances one gas tick. The immutable ledger contains the gas,
law, signed integers heat H and defect D, signed momentum triple R and
nonnegative collision count hits. The environmental energy account
is H + D. Genesis normally has all postings zero. Nonzero opening
balances require a trusted initial ledger. Accounts use unbounded
integers. Reject booleans, floats and mutable vectors. Gas state
validation, drift limit, tick range and periodic coordinates follow
the gas contract. Immutable array indices are atom IDs. Element and
ID stay together for the entire run.

| Law field in serialization order | Domain | Default |
|---|---|---:|
| seed | unsigned 64-bit | 291207 |
| delay | nonnegative parent tick | 4096 |
| period | power of two from 1 through 65536 | 256 |
| hot | integer kelvin, cold through 1000000 | 7500 |
| cold | integer kelvin, 1 through hot | 1500 |
| ramp | positive ticks with delay + ramp < 2^64 | 24576 |

Write B = lcm(1032,16383), U = 2^59, wᵢ = B/Mᵢ and
L = 4 B U = 302213008159583584124928. For gas positions X, incoming
half-step momenta p, potential numerator F and edge-difference kick J
evaluated there, the cross energy numerator is

    G(X,p) = 4 B F + Σᵢ wᵢ pᵢ · (pᵢ + Jᵢ).

Divide G, H and D by L for eV. Positive H is net energy absorbed by the
bath through collisions. D is the numerical correction to the bare step.
The total energy numerator G + H + D and momentum Σp + R must remain
exactly constant at every accepted block. A separate scientific limit
on D tests integration error. Exact bookkeeping alone says nothing
about the size of that error.

## Transition

1. Given parent tick t, advance the original gas by one bare step.
   Compute u = p + J and Y = X + roundEven(u/M) modulo the box.
   Evaluate F′, J′ at Y. Use the gas contract's signed nearest rounding,
   with exact ties to the even integer. Reject drift above 1 Å.
2. For the numerical account compute

       ΔD = 4 B (F − F′) − Σᵢ wᵢ uᵢ · (Jᵢ + J′ᵢ).

   Substituting p = u − J gives ΔD = G(X,p) − G(Y,u).
   Check that equality and |ΔD|/L ≤ error_bound(species,u,f,g)
   from the gas contract. The bare-step error exists even while the
   bath is off. No collision changes this posting.
3. Before t = delay, take v = u. Otherwise use

       T(t) = cold + roundEven((hot−cold) max(0,delay+ramp−t) / ramp).

   The first bath transition uses the hot endpoint. At t ≥ delay+ramp
   it uses cold. The returned zero before delay is an off flag.
   For atom i pack (seed,t,i) as three unsigned little-endian 64-bit
   words. Hash these 24 bytes with BLAKE2b personalized by ASCII
   `RA02-hit`, digest size 8. Interpret the digest as a little-endian
   unsigned integer. A zero remainder modulo period selects one hit
   for this atom. Misses keep uᵢ. Each hit replaces all three components
   using the sampler below and increments hits by one.
4. At fixed Y, calculate environmental postings from hit atoms alone.

       ΔH = Σᵢ wᵢ (uᵢ − vᵢ) · (uᵢ + vᵢ + J′ᵢ)
       ΔR = Σᵢ (uᵢ − vᵢ).

   The first is G(Y,u) − G(Y,v) by direct expansion. It equals the
   loss of synchronized kinetic energy since the J′² terms cancel.
   Pair kicks are equal and opposite, so adding ΔR cancels the exact
   momentum change. The gas and reservoir can each carry net momentum.
5. Return the original box and ordered species with (Y,v,t+1),
   fixed law and accumulated accounts. Audit the domain, tokens, work,
   correction and both totals. Any error rejects the block with the
   parent unchanged. Authenticate a proposed child by exact replay
   from the trusted parent using `verify`, including all fields.
   Matching totals cannot validate a schedule, random stream or split
   between heat and integration correction. A yielded trajectory
   exposes each accepted prefix. To validate a longer segment, consume
   it fully. A restart needs the full ledger, including tick and law.

## Integer collision sampler

At a hit use kB = 8617333262 / 10^14 eV/K, A = Mᵢ U kB T(t)
and radius r = floor(sqrt(200 A)). For axis a = 0,1,2 take k = J′ᵢₐ.
Let d = 2vᵢₐ + k. Its parity is fixed, even for a negative kick.
Set o = k mod 2 in {0,1} and n = 2r+1−o. This yields a symmetric
support of r lattice units around zero for d/2 on the integer grid,
or r−1/2 on the shifted grid.

For attempts m = 0 through 4095, append unsigned little-endian
32-bit a and m to the 24-byte prefix. Use BLAKE2b personalized by
ASCII `RA02-normal`, digest size 32. Decode first and second halves
as little-endian unsigned 128-bit integers u₀ and v₀.

- Reject u₀ ≥ 2^128 − (2^128 mod n) to avoid modulo bias.
- Form d = 2((u₀ mod n) − r) + o, x = d²/(16 A).
- Initialize w = 2^224 − floor(2^144 x). Repeat w = floor(w²/2^224)
  exactly 80 times. Accept if v₀ < floor(w/2^96). Return (d−k)/2
  as the new stored component. Otherwise try the next m.

Exhaustion rejects the entire block. Never fall back to a previous
draw. Cache only pure functions. All arithmetic in the schedule,
sampler, ledger and receipts is integer or exact rational. The original
gas tables and evaluation remain unchanged.

## Ensemble and approximation

For the gas model the synchronized component p + J/2 has kinetic
energy (p+J/2)²/(4 M U). Its continuous thermal variance is 2 A.
Thus the target discrete weight for d is exp(−d²/(16 A)), at fixed
positions and parity. The radius is about ten standard deviations.
With independent uniform counters the actual conditional mass is
proportional to the integer acceptance threshold over this finite
support, given success. For x ≤ 50 and N = 2^80, the log series bounds
the absolute gap between exp(−x) and (1−x/N)^N by
x² / [2 N (1−x/N)]. The initialization and 80 floors add less than
2 N / 2^224 by the factor-two Lipschitz bound for squaring on [0,1].
The last cutoff adds under 2^−128. Combined absolute acceptance error
is below 1.04×10^−21 per proposal, excluding truncation and the attempt
cap. A fixed seed selects one deterministic path.

During the ramp the gas is driven. The hold targets approximate
classical canonical NVT at fixed box and inventory, without a constraint
on gas center-of-mass momentum. The collision kernel alone refreshes
conditional momenta. The discrete bare step does not preserve the
continuous canonical density exactly. There is no exact Gibbs sampling,
detailed-balance or chemical relaxation claim for the composed law.
This is an ideal reservoir with signed accounts, no finite heat capacity,
no pressure control and no spatial wall. Refreshing individual atoms
changes transport. The total ledger is exactly balanced while gas-only
energy, momentum and reversibility generally are not.

## Locality and replay

Use the gas contract's cells of width at least 7Q with Q = 2^32.
Each force phase reads the home cell and its 26 neighbours. The
largest dependency chain contains at most three links of length
2Q+1. The sparse index enumerates the same edges. A drift travels
at most one hop. After routing, the destination phase reads the
new halo. Each refresh uses only the local kick and species, immutable
ID, tick and law. The collision leaves positions fixed, so J′ also
serves as the next gas kick. Multiple phases may propagate information
through successive halos. Per-owner potential changes and per-atom
work, heat and recoil reduce additively. Global totals, census,
temperature and roots are audit or observation outputs. None is fed
back into a collision or force calculation.

The ledger root uses BLAKE2b-256 personalized by ASCII
`st-heat-bath-02`. Append the raw gas root, the six law fields as
unsigned little-endian 64-bit words in table order, then H,D,Rx,Ry,Rz,
hits in that order. Each signed entry uses a sign byte (1 for negative,
0 otherwise), a little-endian uint64 magnitude byte length, and minimal
little-endian magnitude. Zero has length zero. The gas root binds the
tick. Attempt counters need no stored mutable state.

## Worked seam and collision

One H at the origin of an 8Q box has incoming p = (−1032,0,0), tick 2
and zero accounts. Use seed 17, period 1, hot 7500, cold 1500, ramp 4.
Both cases below end at tick 3 at (34359738367,0,0) with D = 0,
joint numerator 135258048 and joint momentum (−1032,0,0).

- With delay 3 the step is closed. Momentum and all accounts stay
  unchanged. Ledger root
  `dfac4abe7b2acf62101bf723024c5ca53dbbdc23157a5e543e5750e58f160b15`.
- With delay 1 the target is 6000 K. Radius 248028615034 gives
  accepted attempt indices (4,3,1), v = (9945150232,−27630925288,18383420548),
  H = −152441172949494816690096, R = (−9945151264,27630925288,−18383420548)
  and hits = 1. Ledger root
  `5ee8e421c69b739794b53c586077aa3a727868c96ab0ae062b19507e8ab44622`.

Both examples, including the seam, are tested in `tests/test_heat_bath.py`.
