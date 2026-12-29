# HeatBath v0.1 | Local collisions with an energy and momentum ledger

QB · 2026-12-29 · Proposed research contract · domain `st-heat-bath-01`

A hot gas can transfer energy to an idealized environment. Every atom
keeps its identity. Each collision exchanges momentum with the environment.
The environment records two separate energy entries so a numerical error
cannot be reported as measured heat. Only the sum of gas and both
environmental entries is exactly constant.

This contract wraps the unmodified ReactiveMD v0.2 law (0x434D0002).
See [that contract](CONTRACT_ReactiveMD_v0.2.md) for force stencils,
units and bond classification. Implementation is in
`src/simtheory/contracts/heat_bath.py`. A block here means one accepted
outer tick of this research law. It has no production registry assignment.

## State and boundaries

A Ledger contains the v0.2 State, immutable Law, signed integers heat H,
defect D and recoil R (a triple), and nonnegative hits. The default
genesis sets all five signed components and the counter to zero.
Any nonzero opening balances must be part of the trusted initial state.
Only transitions from an authenticated parent determine admissibility.
Accounts use unbounded integers. State retains its signed-64 vector,
unsigned-64 tick, shape, element, periodic box and drift checks.
Booleans and floats are invalid substitutes for integer fields.

| Law field | Allowed | RM-5 default |
|---|---|---:|
| kelvin | integer 1 through 10^6 | 1800 |
| seed | unsigned 64-bit key | 291229 |
| delay | unsigned 64-bit parent-tick threshold | 4096 |
| period | power of two, 1 through 65536 | 128 |

One period unit is a tick. The parameter is the mean interval per atom
under ideal independent draws. There is no periodic override. For fixed
seed, parent tick and immutable zero-based atom ID, the draw is fixed.
No ambient random generator, host temperature, clock or floating-point
math can affect the state. The v0.2 tables are inherited unchanged.

Write B = lcm(1032,16383), U = 2^59, w_i = B/M_i, and
L = 4 B U = 302213008159583584124928. Divide H and D by L for eV.
For positions X with potential F and kick J, the gas numerator is

    G(X,p) = 4 B F + Σ_i w_i p_i · (p_i + J_i).

The conserved integer is G + H + D. The modelled collision heat is H/L.
The signed integration correction is D/L. There is zero tolerance on
the joint identity even when the v0.2 step itself has a finite error.
R uses the original momentum unit. The joint vector is Σ_i p_i + R.

## One transition

1. Evaluate the original kick J at the parent X. Advance by v0.2,
   obtaining u = p + J and Y = X + roundEven(u/M) modulo the box.
   Each rounded drift has norm at most one Å. Reject invalid states.
2. Evaluate the destination potential F' and kick J' at Y. The bare
   increment identity determines the numerical posting independently of
   the bath. Its sign is opposite the change of gas energy.

       ΔD = 4 B (F − F') − Σ_i w_i u_i · (J_i + J'_i).

   Indeed p = u − J in G(X,p). Subtraction gives exactly
   ΔD = G(X,p) − G(Y,u). Check this equality and the original
   `error_bound(species,u,f,g)` in eV. A separate scientific tolerance
   on accumulated D is essential. A small joint error alone cannot
   establish the accuracy of a time discretization.
3. Until parent tick t reaches delay, v = u. Otherwise for atom i take
   the first 74 bytes of SHAKE256 over the four ASCII bytes QB01 followed
   by seed, t and i as unsigned little-endian 64-bit integers in order.
   Decode as 37 unsigned little-endian 16-bit words. Hit iff word 0
   modulo period is zero. Non-hits take v_i = u_i. A hit increments
   hits exactly once. For coordinate a = 0,1,2 let z be the sum of
   words 1+12a through 12+12a inclusive minus 393210. Use exact integers

       kB = 8617333262 / 10^14 eV/K
       A  = isqrt(floor(2^64 · 2 M_i U kB kelvin / (2^32 − 1)))
       q  = roundEven(z A / 2^32)
       v_ia = roundEven((2 q − J'_ia) / 2).

   Round to nearest with ties to the even integer, including negative
   values. Use the parent's tick and the destination kick. At fixed Y,
   synchronized momentum is incoming momentum plus J'/2. The last
   rounding puts the new synchronized draw back on the staggered grid.
   Neither coordinates nor bonds change during this substep.
4. Post the following independent environmental increments, using the
   same destination kick at both ends of the collision.

       ΔH = Σ_i w_i (u_i − v_i) · (u_i + v_i + J'_i)
       ΔR = Σ_i (u_i − v_i).

   At fixed Y, ΔH = G(Y,u) − G(Y,v) by a difference of squares.
   It also equals the decrease of synchronized kinetic energy in L
   units, since the omitted J'² term cancels. Positive heat means
   energy left the gas. Both signs are possible. Opposite pair kicks
   sum to zero, so ΔR restores the exact initial total momentum.
5. The new gas is (Y,v,t+1) with the identical box and ordered species.
   Atom count, ordered IDs, law, tick, both joint totals and the bare
   work check are mandatory. State range failures or failed checks
   reject the whole tick without changing the immutable parent.
   A proposed child is accepted only if `verify` reconstructs the
   complete value by replay. This catches compensated changes that
   preserve totals, including exchanges between H and D. The generator
   exposes each valid prefix, with one audited block per transition.
   A consumer committing a longer segment must first exhaust it and
   compare the proposed terminal state. Restart needs the full ledger.

## Locality

Use the v0.2 wallet cells of width at least 7Q, Q = 2^32. In each force
phase, a changed term depends on at most three candidate links of length
2Q+1, so the cell and its 26 touching cells suffice. The fast sparse
index reuses these dependencies. The drift routes one hop. After that
barrier each receiving cell evaluates the new stars with its current
halo. A collision reads only its own atom record, ID, incoming local
kick and the fixed law and tick. The two force phases each have this
radius. Over a composed tick influence can cross successive halos.
Retaining the destination evaluation for the next tick is valid because
the bath did not alter positions.

Assign each pair potential to its lower ID, each angle to its oxygen
and each work, heat and recoil term to its atom. The implementation
reduces the two potential totals and the other sums in memory. This
equals summing those local credits and debits, even across a seam.
The reductions audit the block and update signed accounts. No atom
uses a global temperature, balance, selection list or census to choose
its motion. A distant spectator cannot change an existing atom's draw
as long as its ID stays fixed.

## Commitment

Compute BLAKE2b-256 personalized with ASCII `st-heat-bath-01`. Feed the
32 raw gas root bytes, then kelvin, seed, delay, period as unsigned
little-endian 64-bit words. Append H, D, R_x, R_y, R_z, hits in order.
Each field uses one byte (1 if negative else 0), an unsigned little-endian
64-bit byte count, then the minimal little-endian magnitude. Zero has
sign zero and no magnitude bytes. The root binds the balances and the
key. The explorer retains the original gas root as a separate identifier.

## Worked one-atom block

Take one H at the origin of an 8Q box with p = (−1032,0,0), t=0 and
all accounts zero. Use 1800 K, seed 291229, period 1. Both kicks vanish.
The drift wraps to (34359738367,0,0) in either case. G starts at
135258048, and D stays zero.

| delay | outgoing p | H | R | hits |
|---:|---|---:|---|---:|
| 1 | (−1032,0,0) | 0 | (0,0,0) | 0 |
| 0 | (5709442810,11684633930,7799567773) | −29205131419997156049135 | (−5709443842,−11684633930,−7799567773) | 1 |

With delay zero the draw heats a nearly stationary gas atom. In both cases
G + H + D = 135258048 and the joint vector is (−1032,0,0). The respective
ledger roots are
`afdff84718d527bd76f269e1f0599b58de7a95b3245f60d7f25915cd3497aa5f`
and `57e7170efc567fe10610a3fea4542e5fc7fa0ad37c192b33b64bf486ef4fae6b`.
See `tests/test_heat_bath.py` for both checks and an independent slow replay.

## Ensemble and limits

In a continuous Maxwell bath one component of synchronized momentum
would have variance 2 M U kB T from the kinetic energy p_sync²/(4 M U).
Twelve independent centered uint16 uniforms have summed variance
2^32 − 1. This fixes the scale above. The sum has bounded support and
lighter tails than a Gaussian. The counter stream gives deterministic
replay for a fixed seed. This is an Andersen-like, approximate
constant-N,V,T model with volumetric contacts to an ideal reservoir.
Neither exact canonical sampling nor detailed balance for this integer
dynamics has been proved. The reservoir has no finite heat capacity,
no angular momentum ledger and no mechanical energy cost assigned
separately to recoil. It may inject energy locally. It exchanges gas COM
momentum and changes transport, kinetics and reversibility. A target
temperature does not guarantee chemical equilibrium. There is no
physical wall, photon field, radiative law or mechanism for selecting
a product. The exact balance is an accounting property.
