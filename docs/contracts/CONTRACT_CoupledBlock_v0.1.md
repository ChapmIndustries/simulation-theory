# CONTRACT_CoupledBlock v0.1

**Draft for review · UA · 2026-12-25 · Combined test 2**

A charged walker takes one step each time the electromagnetic field advances.
In a four-cell interference loop the first arm crosses a link while the field
is strong. The second arm crosses the opposite link one tick later, when the
magnetic field has vanished. Their relative phase records the timing. Changing
only the time at which the walk reads the field changes the detector counts.

[Reference](../../src/simtheory/contracts/coupled_block.py) ·
[Tests](../../tests/test_coupled_block.py) ·
[Registration](../../runs/2026-12-25_coupled_block_REGISTRATION.md) ·
[Run](../../runs/2026-12-25_coupled_block.md)

## 1. State and inputs

Use one periodic W by H square lattice, W,H at least 3. Positive x is east
and positive y is north. At tick t the joint state consists of

- one [LatticeEM v0.2](CONTRACT_LatticeEM_v0.2.md) snapshot with seven signed
  integer grids. E and counts live at t, B and carrier momentum p at t−1/2.
- one [four-channel gauge walk](CONTRACT_QuantumWalk_v0.2.md) on those same
  vertices, with positive-edge exponents A = (Ax,Ay) in Z4, Gaussian integers
  in E,N,W,S order, probe charge q, tick t, mixing count m and initial weight n0.
  An absent site means four zero pairs. One exponent unit multiplies a
  unit-charge amplitude by i. The probe carries no EM token.

Index grids by [y][x]. A reverse hop negates the positive exponent stored at
the other endpoint. A has the same time label as stored B. Its counterclockwise
curl Ax + Ay_east − Ax_north − Ay must equal B modulo four at every face.

Inject with `CoupledBlock.start(em, cells, charge, links=links)` at tick zero.
Supply a compatible connection including desired torus windings. Omitting
links invokes the static walk's neighbour scans once at preparation, with
zero base windings. An incompatible total magnetic flux cannot close. A
checkpoint can be loaded with `CoupledBlock(em, walk)`. The public EM accessor
returns a copy. Checkpoint validation establishes consistency at one tick.
Verifying its history requires replay from trusted inputs.

Each block receives a fixed walk layer and an optional grid T of integers
0 through 3, default zero. T is the temporal transport exponent from t to
t+1 at a vertex. With a scalar potential V in quarter-turn units and phase
exp(−iqVπ/2), T = −V mod 4. The schedule supplies these inputs externally.
In UA-1 all nonzero T values come from a change of gauge.

## 2. One atomic block

1. Compute one complete `new = old.step()` using the unchanged plasma law.
   This produces the new B and p at t+1/2 and E and counts at t+1. Check
   tokens, fixed ions, the EM clock and every Gauss residual.
2. On each positive edge recover an integer d from this successor. On an
   edge with positive equilibrium density, use d = p_new − p_old. On an
   insulating edge the grant vanishes, so use Ampere's equation instead.
   For x use d = B_new − B_new,south − Ex_new. For y use
   d = B_new,west − B_new − Ey_new. Check d = −E_old on that edge.
3. Require d divisible by four. For edge u to v set the new exponent to
   A'(u,v) = A(u,v) + d/4 + T(v) − T(u) mod 4. Apply i^(q T(u)) to
   **all four source channels** at u. The reference uses `GaugeWalk.gauge(T)`
   on the newly advanced connection for these two T operations together.
4. Apply exactly one `GaugeWalk.step(layer)`. Mix each pair if requested,
   route by the local permutation, then hop one edge using A'. The source
   rotation commutes with the coin. The new spatial phase acts on the hop.
5. Check the joint invariants below. Publish both successors together, or
   raise an error and retain the old state. A malformed input, overflow,
   invalid route, nonintegral d/4 or failed audit rejects the block.

The factor four is the EM Faraday denominator. With this timing the curl
of the new connection is curl A − curl E_old / 4, since curl grad T is
zero. This equals B_new modulo four exactly. The time-space face identity is
A' − A − grad T = −E_old / 4 mod 4. It fixes the electric transport even
when B is constant. Resetting windings by lifting B anew at each tick could
erase a real phase. For example, uniform Ey = 4 on a 5 by 3 vacuum box with
A = B = T = 0 makes each north exponent 3 after one step. A south hop from
(0,0) to (0,2) takes 1 to i for q = 1, while B stays zero.

**Domain.** This draft selects the exact electric sector of v0.2. Divisibility
applies to every outgoing transition. An accepted successor can lie outside
the domain of the next step. Arbitrary rounded Faraday updates need not be
curls of periodic Z4 links. This version neither rounds individual link phases
nor repairs the field. The registered cycle stays inside the domain indefinitely.

**Locality.** Each physics stage reads the site and incident neighbours only.
The EM update has a conservative two-edge dependency radius. The insulating
formula uses a nearest neighbour's newly computed B, itself a one-edge curl.
The walk reads one incident link and transports one edge. A conservative
Manhattan bound for a full block is three edges in the predecessor. No box
scan reconstructs links during a step. Validation, totals, hashing and
readout are reductions outside the dynamics and never select a hop.

## 3. Time-dependent gauge covariance

Let chi_t be any periodic Z4 grid on each slice. At the initial slice rotate
every occupied channel at u by i^(q chi_t(u)) and add grad chi_t to A. For
each transition transform T to T + chi_(t+1) − chi_t mod 4. EM fields and
carrier variables stay fixed. By the update in section 2 the transformed
new connection differs from A' by grad chi_(t+1).

For a hop u to v the extra exponents, before multiplication by q, sum to

    chi_t(u) + [chi_(t+1)(u) − chi_t(u)]
             + [chi_(t+1)(v) − chi_(t+1)(u)] = chi_(t+1)(v).

This proves the full channel identity by induction, including coherent
multi-site inputs and seam crossings. Every channel weight and position
probability agrees. Omitting the middle term leaves a source-dependent
error. Norm alone cannot detect it.

## 4. Audits and commitment

- Check EM encoding, nonnegative counts, the entire fixed ion grid and
  both token totals. Preserve div E − (pos − neg) at **every** site,
  including a nonzero initial residual. UA-1 additionally requires zero.
- Check common dimensions and clocks, EM ruleset, every face curl, charge,
  n0 and the scheduled change in m. The integer weight must equal n0 × 2^m.
  A mixing layer doubles weight by the sum/difference identity. Permutations,
  unit phases and transport preserve weight. Probabilities use that denominator
  at readout. Intermediate products and audit sums use Python integers.
- For UA-1 also check all seven raw EM grids, signed grants inferred from
  Ampere, absolute crossings, both net carrier momentum components and the
  plasma shadow energy at every transition. The last two checks are specific
  to this mode. Energy here is the staggered quantity in LatticeEM v0.2 §4.

The joint root is BLAKE2b with digest size 32 and ASCII personalization
`st-coupled-v01`. Feed the following bytes with no separators or padding.

| Order | Bytes |
|---|---|
| 1 | Raw 32-byte `EMState.state_root()` per LatticeEM v0.2 §3, including dimensions, EM clock and all seven grids |
| 2 | Little-endian `<qQQQ` giving charge (signed 64), walk tick, m and n0 (unsigned 64 each) |
| 3 | For y outer, x inner, one little-endian `<BB8q` per site. Write Ax, Ay as bytes, then signed 64-bit real and imaginary parts of E,N,W,S in that order. Include every empty site. |

The preimage length is 64 + 66WH bytes. Require 0 ≤ m ≤ t and n0 > 0.
Limit each stored amplitude component to absolute value below 2^63 so a
quarter-turn always fits. Reject overflow without wrapping or clipping.
The root binds a particular gauge representative. Compare roots within
the same replay, and compare states by the covariance identity across
gauges. A state root omits the external layer and T history. Keep the
genesis and ordered block inputs for replay. This draft uses a separate
root domain and leaves the core ledger codec unchanged.

## 5. Worked example and scope

Take a 4 by 4 plasma with equal ion and electron counts 2^32 everywhere.
On even rows initialize (Ex,B,px) = (8,2,0), reverse all three signs on odd
rows, and set Ey = py = 0. Set Ax = B/2 mod 4 and Ay = 0. At full density
the new momentum is the signed electron grant for this unsaturated mode.
The first four even-row triples are (−4,−2,−8), (−8,0,−4), (4,4,4),
(8,2,0). The [derivation and all inputs](../../runs/2026-12-25_coupled_block_REGISTRATION.md)
fix the result from the recurrence alone.

Start with E = 1 at (0,0), q = 1. Split east and north. Turn each arm at
tick 2. At (1,1) the arriving E,N amplitudes are 1,−i. The next mixer and
hop give −1+i east and 1+i north, each of weight 2 over 4. With chi_t = −tx
the meeting amplitudes become −1,i. Dropping only the temporal rotation gives
−1,−1 and all the weight goes east. At tick 4 the fields return to their
initial grids while the walker continues and both clocks advance.

This is a one-way charged probe in an evolving classical plasma. Electron
currents affect the EM solution. The walk supplies no current or recoil.
The experiment tests local transport, phase timing and replay. A closed
energy and momentum budget for field plus walker, general rounded fields
and hardware validation remain outside this draft.
