# CONTRACT_LatticeEM v0.2 | DRAFT | 2026-12-25

A displaced sheet of electrons accelerates toward equilibrium. Momentum can
carry it through equilibrium even when the electric field has fallen to zero.
This draft models that effect with a cold electron fluid and fixed positive
ions. Charge still moves only by integer token crossings.

The reference is `src/simtheory/contracts/lattice_em.py`. The worked examples
are in `tests/test_lattice_em.py`. The release experiment and its limits are in
`experiments/lattice_em_plasma.py` and `runs/2026-12-25_lattice_em_plasma.md`.

## 1. State and rulesets

`EMState.vacuum(W, H)` selects the v0.1 drift law, EM ruleset 2, as specified
in `docs/contracts/CONTRACT_LatticeEM_v0.1.md`. It keeps the five original
grids, threshold 2, tie order and root bytes. Select v0.2 explicitly with
`EMState.vacuum(W, H, ruleset=RULESET_PLASMA)`. Its draft EM identifier is
`0x454D0002`. This proposal makes no change to the core ledger registry.
Do not reinterpret a drift checkpoint as a cold fluid.

Use a periodic square lattice of W by H nodes, both dimensions at least 3.
Arrays are indexed [j][i], with index i increasing along +x and j along +y.
A state at tick n stores the following grids.

| Grid | Location | Time | Meaning |
|---|---|---|---|
| ex, ey | links from (i,j) to the +x, +y neighbours | n | signed electric field E |
| bz | plaquette with lower left corner (i,j) | n-1/2 | magnetic field B |
| pos | node | n | fixed positive ion count |
| neg | node | n | mobile electron count |
| px, py | same links as ex, ey | n-1/2 | signed electron momentum p per equilibrium carrier |

The charge unit and tick length are one. The electron mass parameter is
M = 2^32. Require 0 <= pos <= M and neg >= 0. The link density N is the
smaller of the two endpoint ion counts. These weights are constant in time.
A link touching an ion-free site has N = 0, must have p = 0, and conducts
no electrons. Fields still propagate there. The minimum gives a symmetric
interface rule and a sharp insulating edge for a finite slab. Charge is
q = pos - neg at each node, including at its surfaces.

This is the linearized cold-fluid approximation. To first order the flux
is equilibrium density times velocity p/M. Using instantaneous density in
that product would retain a second-order term while omitting momentum
advection. Staggering p on E links lets the same field that does work drive
the carrier flux without spatial interpolation. A token counts an electron.
The momentum describes the local flow, with no individual particle labels.

All stored grid entries are signed 64-bit integers. Use mathematical integers
for intermediate arithmetic, products, reductions and audits. Reject invalid
headers, layouts, counts, inactive momenta or unencodable outputs. Never
wrap into the representable range. The scalar codec uses Python integers.
The NumPy API selects the law by tuple length, five or seven int64 matrices
in the order of section 3. The caller tracks the tick. The seven-grid engine
widens before arithmetic and checks conversion back to int64.

## 2. One synchronous tick

Read the old state throughout, except for explicitly staged results. Primes
denote the following stored state. Write L, D, R, U for one site left, down,
right, up, with periodic wrapping. Define C and its periodic transpose by

    C E   = ey_R - ey - ex_U + ex
    C^T B = (B - B_D, B_L - B)
    div V = vx - vx_L + vy - vy_D.

For a positive denominator d, set (a,r) = divmod(x,d) with 0 <= r < d.
Round(x/d) returns a+1 when 2r > d or when 2r = d and a is odd, and a
otherwise. This implements nearest integer, ties to even, for either sign.

1. **Faraday.** Set B' = B - Round(C E / 4).
2. **Kick.** On each conducting link set p' = p - E. The minus sign is the
   electron charge. Set p' = 0 on all other links.
3. **Request.** Compute signed electron crossings r = Round(N p' / M) on
   each oriented link. A negative value asks the head to send to the tail.
   The kick survives rounding, a refused request and a zero-field tick.
4. **Grant.** Each node starts with its old neg. Visit requests
   (rx, ry, -rx_L, -ry_D), in that order (+x, +y, -x, -y). For each
   positive request grant the lesser of it and the remaining count, then
   subtract that grant from the remaining count. Ignore nonpositive requests.
   Incoming tokens become available next tick. On each link F is the signed
   grant in the original orientation, zero when nothing crossed. There is
   at most one requesting donor on any link. Conventional current is J = -F.
5. **Ampere and arrival.** Apply the very same F to the two updates below.
   No rounding, filtering, charge repair or field projection is allowed.

       ex'  = ex + B' - B'_D + Fx
       ey'  = ey + B'_L - B' + Fy
       neg' = neg - div F
       pos' = pos

6. Increment n by one. Check the encoding domain before accepting the block.

Only immediate neighbour data enter each stage. Each donor can form all
four incident requests from its own and adjacent old data. Each receiver
then reads neighbouring grants. The curl update likewise has two stages.
Use a conservative Manhattan radius of two per tick for a causal cone.
An electron crosses at most one link per tick. Neither box totals nor
the experiment's geometry or clock feed back into the dynamics.

## 3. Exact audits on every block

* **A1.** Both token totals must be unchanged and each count nonnegative.
  In v0.2 the entire pos grid must also be unchanged. Each grant spends
  available old electrons once and credits the same number at the other
  endpoint. Equivalently, the periodic sum of div F vanishes.
* **A2.** Compare the full integer grid G = div E - (pos - neg) with its
  previous value, even for nonzero initial G. Since div C^T is identically
  zero, div E and q both change by +div F. This cancellation uses the
  granted flux, including any donor cap. A zero residual remains zero.
* **A3.** Replay must reproduce the state root byte for byte. Hash with
  BLAKE2b, digest size 32 bytes and personalization `st-em-root` in ASCII.
  Concatenate ruleset, W, H and n as four unsigned little-endian 64-bit
  integers. Then append each complete grid, in order ex, ey, bz, pos, neg,
  px, py, each row-major (j outer, i inner), signed little-endian int64,
  with no separators. Omit px and py entirely for ruleset 2. Include even
  zero momenta in v0.2. Reject any other ruleset.

A1 and A2 require integer equality. Energy and frequency tolerances never
enter these decisions. The tests also compare decoded states directly.

## 4. Energy and oscillation

### 4.1 Integer shadow energy

For a consecutive pair of states let a dot mean a sum over all corresponding
links or plaquettes. Use the v0.1 field shadow at the same half tick as p'.

    S[n] = 4 B' dot B' + E dot E'
    K[n] = sum_links N (p')^2
    H[n] = M S[n] + K[n].

These units multiply physical energy by 2M, so the kinetic term represents
N p^2/(2M) with no division in the diagnostic. Use `total_shadow_energy`
on consecutive states. `shadow_energy` on arrays gives S only. `energy2`
is the instantaneous field sum and does not test this invariant.

A local accounting identity explains drift. Let F_old be the grant that
produced the current state and F the grant producing the next one. Define

    b = C E + 4 (B' - B)
    d_old = M F_old - N p
    d_new = M F     - N p'
    H[n] - H[n-1] = M (B' + B) dot b + E dot (d_old + d_new).

To see this, write the field cross-term difference as E dot (E' - E_prev).
Substitute C^T (B' + B) + F + F_old, transpose the curl, and use
N ((p')^2 - p^2) = -N E (p' + p) on each conducting link. Inactive links
contribute zero. This gives exact conservation without either rounding or
limiting. Otherwise |b| <= 2 and each uncut |d| <= M/2. Clipping can exceed
the latter bound. The identity still holds. Tests reconstruct each grant
from the fields and verify this equality on nonuniform 2D states.

The ideal linear update has a positive shadow. Write u = (2B, sqrt(N/M) p)
and A E = (C E / 2, sqrt(N/M) E). Then u' = u - A E, E' = E + A^T u'.
Completing the square gives H/M = ||u' + A E / 2||^2 + ||E||^2 - ||A E||^2/4.
The two first differences in C each have norm at most 2, so ||C||^2 <= 8
and ||A||^2 <= 2 + max(N/M) <= 3. This explains the density bound.
The square roots are analytical tools only.

### 4.2 Longitudinal plasma mode

Use a neutral slab with uniform ion density N in its interior and equal
opposite surface charges, a longitudinal field between them, identical
rows, and B = 0. There is no curl. Until limiting, neglecting only the
integer flux error, each interior link obeys

    p' = p - E,   E' = E + (N/M) p'
    E[n+1] - 2 E[n] + E[n-1] = -(N/M) E[n]
    w = 2 asin(sqrt(N/M)/2) radians per tick.

A displacement released from rest has p[-1/2] = E[0]/2 for even initial
field, hence zero centered momentum. The small-step limit is sqrt(N/M).
In vacuum the field law remains the v0.1 Yee law with long-wave speed
one half cell per tick. The slab oscillation is longitudinal and can occur
with B identically zero.

## 5. Limits and scope

Ions are immobile. There is no pressure, advection, magnetic force on
carriers, ion recoil or conserved total particle momentum. The background
can absorb momentum. This model addresses small displacements about a
prescribed equilibrium. It does not describe two free sheets flying across
an empty gap. In particular, isolated tokens outside the ion support are
immobile. A depleted donor can keep accumulating fluid momentum while its
flux is capped. Direction priority then breaks rotational symmetry. Track
such events and treat a clipped slab as outside the frequency test.
Weak signals can also be dominated by integer rounding. A measured drift
bound is specific to its amplitude, duration and initial state.

## 6. Worked examples

* **Inertia and wrap.** Set pos = neg = M/2 everywhere on a 5 by 3 box
  with zero fields. Let px on the link from (4,1) to (0,1) be 3. The
  request is Round(3/2) = 2. Two electrons cross and ex becomes +2.
  Momentum remains 3. Initial p values 1, -1, -3, 5, -5 instead give
  grants 0, 0, -2, 2, -2. The tests also check the y orientation.
* **Contention.** With N = M and E = 0, give a site five electrons and
  four outward requests of two. Grants in order are 2, 2, 1, 0. The
  corresponding oriented field increments are +2, +2, -1, 0. A neighbour
  initially holding none cannot send its new arrivals onward that tick.
* **Exact cycle.** Use a 5 by 3 box with every row identical. Put M ions
  and M electrons in columns 1, 2, 3, transfer four electrons from 1 to 3
  in the initial data and set ex = 4, px = 2 on x links 1 and 2. Set all
  other entries to zero. Now w = pi/3. On either link the next six (ex,px)
  pairs are (2,-2), (-2,-4), (-4,-2), (-2,2), (2,4), (4,2). All six links
  together have H = 72 M every step. The grids return, the tick advances
  and the root changes. The tick-0 and tick-6 roots respectively are
  `d77cacf057b553ea5f47f35452342665332b8538f546b33113331b0681f9b355`
  and `4dc026051a39f12be2eb456e2191d40458f9e606171261d9e124e9f4368919fe`.
