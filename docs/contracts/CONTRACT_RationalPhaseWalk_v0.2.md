# RationalPhaseWalk v0.2 | Rational links on a periodic square lattice

AA · 2026-12-26 · Proposed stand-alone ruleset `0x52500002`

[Law](../../src/simtheory/contracts/walk_waves.py) ·
[Hand tests](../../tests/test_walk_waves.py) ·
[Independent scatter](../../tests/test_wave_oracle.py) ·
[XB-4 registration](../../runs/2026-12-26_walk_plasma4_REGISTRATION.md) ·
[Measurements](../../runs/2026-12-26_walk_plasma4.md)

## Purpose and state

Allow a different electric field and transport on every directed
positive link, and magnetic flux through each plaquette. The run
uses a longitudinal sector for dispersion and a separate 2D curl
case. The [v0.1 uniform law](CONTRACT_RationalPhaseWalk_v0.1.md)
stays frozen. The proposed identifier and root here apply only to
this research box. No ledger header or acceptance rule changes.

Use `Setup(mesh,p,s,mode,frames,F,pulse,q=0).start()`. The square
lattice has periodic width and height in {4,8,...,128}. The carrier
fixes this multiple of four. The dimensions may differ. Storage is
row-major, x fastest, y increasing northward. A cell owns the links
pointing east and north and the plaquette with lower-left corner there.
Use tuples and plain integers, including for the mode and geometry.
Reject bool, malformed shapes, out-of-range values or failed checks
atomically. No clipping or wraparound of arithmetic.

* Set 8 ≤ p ≤ 64, s in {1,2,3}, mode in {0 full, 1 feedback-off,
  2 phase-off}. Pulse is a pair of numerators per cell, each of
  absolute value at most 2^p. Initial E is pulse/2^p. Initial
  magnetic field and both link angles are zero.
* A static frame at u is G_u=g_u/F with a Gaussian integer g_u of
  norm squared F². Use 1 ≤ F < 65536 common to all sites. Initialize
  four complex numerators to g_u i^(x-y) (1,-i,1,-i) in E,N,W,S
  order. L starts at F. Divide amplitudes by L sqrt(2^t). Only the
  numerators, L and t are needed. Time equals mix count, 0..136.
* Use B=2^(p+t)L². The stored arrays e,b,v represent electric field
  E=e/B, magnetic field H=b/B at the preceding half step and physical
  phase coordinate theta=v/(904 B). B is a positive scale. H is the
  magnetic variable. Store the immutable setup with the slice.
* Put n=s²/64 and K=s²/256. Let w_d denote squared modulus of channel
  d's current integer pair. Mobile charge density is
  rho=K sum(w_d)/(2^t L²). In B units its numerator is
  C sum(w_d), C=s² 2^(p-8). Fixed signed background beta=div E0-n.
  It carries no flux. The torus has zero total sourced charge.
  All density, current and B caches are derived.
* `Mesh(W,W,1)` identifies simultaneous translation by (1,1) for
  **all** arrays, including frames. Store representatives (r,0)
  with r=x-y modulo W. Right and down map to r+1, up and left to
  r-1. All local operations commute with this translation. Each
  representative counts W times in extensive quantities. The default
  `Mesh(W,H,0)` stores every site. This flag is fixed at injection.

## Positive links and fixed denominator

Kick from the old field, h=v-355 e independently on each edge. Use h=v
in phase-off. The angle for the hop is h/(904 B). With integer
floor quotient and nonnegative remainder, round 3^17 h/(1808 B)
to nearest, increasing the quotient on a tie only when odd.
Reject |a|>265720. No feedback of rounding into h is permitted.

Expand a=sum d_j 3^(17-j), j=6..17, d_j in {-1,0,1}. Process
j=17 down to 6. Replace a by floor((a+1)/3) and take its old
(a+1) mod 3 minus one as the digit. The final quotient must vanish.
With r=3^j take the product of the following complex numerators.

    Z_j = (r²+1 - 2 d_j²) + 2i r d_j
    Z   = product Z_j                     D = product (r²+1)

Each squared norm is (r²+1)², including the zero digit. The common
positive denominator never needs a search or cancellation. The angle
is sum 2 atan(d_j/r). Its error from the target is bounded by
3^-17 + (2/3) sum 3^(-3j) radians by rounding and the cubic atan
bound. This resolution has a dead zone. Dispersion predictions use
the smooth tangent, whose order of limits matters.

For the positive link u→w transport with numerator
g_w Z conjugate(g_u) over M=D F². Reverse transport uses the complex
conjugate of the **same** positive link. A change to frames G'_u
multiplies the state at u by A_u=G'_u conjugate(G_u). The link changes
to A_w R_uw conjugate(A_u). Both coin inputs acquire the same A_u,
so each arriving amplitude acquires exactly A_w. Products round
plaquettes cancel the frame factors. E, H, the unrounded kick, charge
and currents are invariant. This is residual, time-independent rational
U(1) gauge covariance in temporal gauge. Any frames with an admissible
common denominator work. Quantizing the frame angle together with the
field kick would break covariance. A quantized loop need not equal
the exponential of the unrounded angle circulation.

## Tick, expressed in integers

For any positive-edge array a use indices i, right R, up U, left Lf,
down Dn. Define

    div a = ax[i]-ax[Lf] + ay[i]-ay[Dn]
    curl a = ay[R]-ay[i] - ax[U]+ax[i]
    curl* b = (b[i]-b[Dn], b[Lf]-b[i]).

The last operator is the periodic transpose of curl. Use the exact
staggering and signs of [LatticeEM](CONTRACT_LatticeEM_v0.1.md) with
no Faraday rounding. Keep the old inputs throughout the following
simultaneous calculation.

1. Kick as above. Set f=2 M², L'=M L, B'=f B and v'=f h.
2. At each sender mix EN and WS separately by sum and difference.
   Send E+N east, E-N north, W+S west and W-S south, multiplying
   by the respective directed link numerator. Each destination
   receives exactly one of each channel. L' absorbs M and the
   incremented clock absorbs the Hadamard divisor sqrt(2).
3. In B' units form signed currents from the new squared moduli.

       jx[i] = C (w'_E[R] - w'_W[i])
       jy[i] = C (w'_N[U] - w'_S[i])

   Use a=j unless feedback is off, in which case a=0. Keep measuring
   j. This switch adds a compensator with charge n-rho and current
   -J at every step, leaving only div E0 as the field source density.
   Phase-off keeps the true current connected and the gauge factors
   intact.
4. Set b'=f b - f curl(e)/4 and e'=f e + curl* b' - a.
   Require exact division. D is even. In the separate uniform
   encoding the curl is zero. Advance t once and audit.

The flux at the head used by a tail comes solely from that tail's
forward hop. The reverse contribution comes from its adjacent head.
A plaquette uses its right and upper neighbours. The transpose also
uses the left and lower plaquettes. Expanding both curls requires
at most the surrounding eight cells. Scans for validation, diagnostics
and hashing do not select a local transition. No histogram of the
active phases or global normalization enters the physics.

## Exact checks and their limits

The Hadamard numerators double each pair's squared weight. Each hop
multiplies it by M². Thus total probability in these units is 4WH
and mobile charge nWH is constant. At every cell, with rhoN the
mobile numerator, enforce

    rhoN' - f rhoN + div j = 0
    div e = B (rho + beta + compensating charge).

Outgoing weighted sums prove the first identity locally. The
compensator obeys the negative of that continuity equation. Since
div curl* vanishes by cancellation, the field update propagates
Gauss exactly. The total magnetic flux is unchanged by telescoping.
When phase is connected, curl v=1420 b follows from the common kick
and Faraday law from zero initial data.

In physical units let H+ = H - curl E/4. Define the staggered
field energy S = sum (E·E + 4 H H+)/2. Then

    S' - S = -sum (E'+E)·J_source/2.

Indeed twice the energy change plus twice this signed work equals
the sum of (E'+E)·(E'-E+J_source) - H+ curl(E'+E).
Ampere and the transpose identity give zero. The code evaluates
this factored residual over B'². The independent scatter test also
forms the two energies and accumulates work directly. Work is an
external signed balance, recoverable from the history. It can be
negative. At k=0 it agrees with v0.1's work per site.

Streaming momentum in charge units is C/B times the sum of
(w_E-w_W,w_N-w_S). Its equality to integrated oriented flux follows
by reindexing and is checked. The prescribed coin and support can
exchange that momentum. Assigning the support impulse P0-Pt balances
this bookkeeping exactly. This does not provide a field momentum
law, free recoil, a conserved walker Hamiltonian or conservation of
the ordinary equal-time E²+4H². Neither momentum of the mobile
component nor bare field energy is required to stay constant.
The construction is a driven research model, outside admission as
a closed ledger block.

## Growth, compatibility and roots

In the general encoding D has 438 bits. The **exact** unsigned
length of L at tick t is bit_length(F (D F²)^t), bounded above by
16+470t ≤ 63936. At F=1 and t=136 it is 59494. For l bits of L,
B has either p+t+2l-1 or p+t+2l bits. Each amplitude component has
at most l+ceil(t/2)+8 magnitude bits by the norm and WH≤2^14.
These are per-integer bounds. Frame growth, weight caches and
serialization make large histories expensive even at zero phase.

The sole compatibility option q≠0 accepts exactly the three (q,p)
settings of v0.1 on a full 4 by 4 grid with identity frames and
pulse=(1,-1) everywhere. Replace the digit product by that law's
single Cayley factor using nearest_even(q h/(904 B)). Every edge
computes its own denominator 4q²+a². The uniform carrier proof in
v0.1 makes them equal, which is checked. Use this denominator for M
and the same 2D stencil. Then L has exactly 1+2t bit_length(q) bits
by the v0.1 bound. No automatic change of encoding is allowed.
Projection uses the origin spinor, x components and accumulated
work and support impulse. Its v0.1 serialization is checked separately.

The v0.2 root is BLAKE2b-256 with personalization `st-rphase-wave02`.
For each integer concatenate one negative flag byte, a four-byte
little-endian magnitude length, and that many minimal unsigned
little-endian magnitude bytes. Zero has length zero. Encode in order

    0x52500002, width, height, diagonal, p, s, mode, q, F, t, L
    for each stored site in order:
        frame, pulse, e, v, E-channel, N-channel, W-channel, S-channel, b

Pairs are x then y or real then imaginary. Do not encode caches.
Roots bind the representation, including gauge and quotient. Local
slice checks alone cannot establish reachable history. Replay from a
trusted preparation is required.

## Worked checks

At angle numerator -355 and B=16384 the ternary bin is -1548.
For a single trit a=3^(17-j), Z=(r²-1+2ir)D/(r²+1).
At a phase-off link from frame (3+4i)/5 to (4-3i)/5 the multiplier
is -i. With s=3 and a single x pulse 2^-14 at (0,0) on 4 by 4,
first current is zero, H' is -2^-16 there and +2^-16 at (0,3).
E'(0,0)=(2,1) times 2^-16. The tests exercise these numbers, box
seams, both switches, the quotient and nontrivial gauge changes.
