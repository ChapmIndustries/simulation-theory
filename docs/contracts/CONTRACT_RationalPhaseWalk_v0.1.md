# RationalPhaseWalk v0.1 | A uniform walk that drives its own field

ZA · 2026-12-26 · Draft box ruleset `0x52500001` · Fixed temporal gauge

[Reservation](../SPEC_CORE_LEDGER.md#9-open-points) ·
[Law](../../src/simtheory/contracts/rational_phase_walk.py) ·
[Tests](../../tests/test_rational_phase_walk.py) ·
[Explicit grid](../../tests/test_rational_phase_oracle.py) ·
[Registration](../../runs/2026-12-26_walk_plasma3_REGISTRATION.md) ·
[Run](../../runs/2026-12-26_walk_plasma3.md)

## What the experiment changes

The [XB-2 obstruction](../../runs/2026-12-26_walk_plasma2.md) had two parts.
An interfering pair cost at least four integer charge units, and the first
nontrivial relative phase was a quarter turn. Here charge per raw weight
is rational and so are the real and imaginary parts of the transport.
All stored values are integers. The exact carrier below makes one shared
denominator possible without a global search for common factors.

This is a new, restricted law. It leaves all CoupledBlock versions,
frozen results and chain validators alone. It has no spatially varying
fields, freely chosen gauge, ordinary matter, routing, delayed mixes,
time-dependent switches or general checkpoint authentication.

## 1. Admissible slices

Use `RationalPhaseWalk.start(s, Q, p, mode)` on a 4 by 4 periodic square.
Axes are east and north. All positive edges begin at the named cell.
Use s in {1,2,3}, (Q,p) in {(2^30,17),(2^31,17),(2^30,18)} and
mode in {0 full, 1 feedback-off, 2 phase-off}. These are fixed per
history. Tick t and mix count are equal. At any slice store four
Gaussian integer numerator pairs in E,N,W,S order at the origin.
The value at (x,y) is that tuple times i^(x-y), componentwise. The
physical amplitude divisor is L sqrt(2^t), with L positive. The factor
sqrt(2^t) is implicit and cancels from all charges.

At injection use (1,-i,1,-i), L=1 and t=0. Weight means squared modulus
of an integer numerator. Initial raw weight is 4 per site and 64 across
the torus. Each raw weight unit at time t carries K/(2^t L²), where
K=s²/256. The pinned negative charge per site is always -s²/64.
It carries no flux. The mobile density is n=s²/64. There are no ions
or tokens. The magnetic field, spatial curls and temporal input vanish.
Here B denotes a **denominator**, never a magnetic field.

    B = 2^(p+t) L²      Ex = -Ey = e = U/B
    theta_x = -theta_y = V/(904 B)
    field work credit = W/B²      x support impulse = I/B

Initially (U,V,W,I)=(1,0,0,0). Only x quantities need storage. The
y support impulse is -I/B. The credit covers both positive edges per
site. Neither account enters the dynamics. Denominator B and channel
weights are derived, never supplied by the caller.

## 2. Atomic tick

1. Kick the unrounded link variable using the old field. Set
   h=V-355 U, except h=V in phase-off. This implements
   theta'=theta-(355/904)e when connected. Take

       a = nearest_even(Q h / (904 B))
       b = 4Q² - a²       c = 4Qa       D = 4Q² + a²
       f = 2D²            V' = f h      L' = D L       B' = f B.

   Divide by a positive integer with floor quotient and nonnegative
   remainder. Increment on greater than half, or on exactly half with
   odd quotient. Reject |a|>Q/256 before transport. Never reduce D or
   write the rounded bin back into theta. The positive x multiplier is
   R=(b+ic)/D. The positive y multiplier is its conjugate. Reverse
   directions conjugate the corresponding positive multiplier.

2. Mix each of EN and WS at the sender by its sum and difference.
   For an arrival at (x,y) compute the following numerator, with each
   row reading exactly one neighbour. L' absorbs D and the added mix
   count absorbs sqrt(2).

   | Channel | Sender | Numerator |
   |---|---|---|
   | E | (x-1,y) | (E+N)(b+ic) |
   | N | (x,y-1) | (E-N)(b-ic) |
   | W | (x+1,y) | (W+S)(b-ic) |
   | S | (x,y+1) | (W-S)(b+ic) |

3. At the positive edge from u to its neighbour, subtract the weight
   of the reverse arrival at u from the forward arrival at the head.

       dx = weight(E' at right) - weight(W' at u)
       dy = weight(N' at up)    - weight(S' at u)
       C  = 2^(p-8) s²          (jx,jy) = C (dx,dy).

   These are integer current numerators in units of 1/B'. Let (ax,ay)
   be (jx,jy) in modes 0 and 2 and (0,0) in mode 1. Mode 1 retains
   the walk, its pinned background and its measurable crossings.
   It disconnects only the field source. Mode 2 has a=0 at every hop.

4. With F=f U, set U'=F-ax and require -F-ay=-U'. Record

       W' = f² W + (F+U') ax
       I' = f I + f jx_old - jx,

   where jx_old is the previous arriving numerator in units of 1/B
   (zero initially). Advance both clocks once, validate and return a
   new immutable slice. No partial update, clipping or saturation.

## 3. Why the reduction is local

All four incoming amplitudes inherit the same plane wave at the
destination, times one of the fixed carrier factors -i,i,i,-i.
After removing that wave, let S(a,b)=(i b,-i a) on the EN pair.
At t=0 the WS pair is S EN. The sum/difference matrix anticommutes
with S. The EN transport is diag(-i R,i conjugate(R)), while WS
interchanges those entries. Therefore WS=(-1)^t S EN on every slice.
The implementation calculates all four arrivals, then checks this
identity. It gives equal and opposite x and y currents. With uniform
opposite fields the kicks stay opposite, nearest-even is odd, and
every direction has the same D. This closes the induction.

Thus each cell could compute the same scale locally. Rotating by the
known carrier exactly reconstructs its neighbours. The origin stands
for a translation class of 16 sites. No remote amplitude, global
normalization, fitted frequency or reference trajectory selects an
update. The [independent test](../../tests/test_rational_phase_oracle.py)
materializes all 16 sites and separately scatters and gathers on all
32 positive edges. Reusing one orbit outside this sector would be invalid.

## 4. Checks and scope of conservation

The identity b²+c²=D² holds even at zero and the two limiting bins.
The coin doubles raw weight, so the total per-site weight is
4·2^t L². In units of 1/B this gives rho=C sum(weights) and
beta=-s² B/64. With div j=jx-jx_left+jy-jy_down require

    rho' - f rho + div j = 0
    div(U,-U) - rho - beta = 0.

Here rho, beta and j are integer numerators. Both divergences vanish
by translation. The separate edge updates still test circulation.
Velocity is dx divided by the arriving total site weight, so the
unswitched physical x current is n v. The raw integer density and
current scales change each step even when their physical values do not.

Field energy per site is (Ex²+Ey²)/2=e². Its loss is
(E_old+E_new) dot (ax,ay)/(2B'), including the sign. This is exactly
the W increment above divided by B'². Require W+U²=(B/2^p)²,
including when energy returns to the field. For momentum bookkeeping
assign streaming channel weights the corresponding unit directions
in charge units. The external support records the opposite change,
so I+jx=0 on each slice, with the y sign reversed. In feedback-off
this still counts the probe flux. Field momentum vanishes at zero
magnetic field. All residual tolerances are zero. These passive accounts
balance the stated model. They supply no walker Hamiltonian or physical
recoil law for the prescribed coin and pinned support.

Construction checks plain integers (including rejection of bool),
immutable shapes, settings, clocks, injection, reflection, norm, charge,
Gauss, accounts and control restrictions. Require |U|<=B/2^p+t rho and
|Q V/(904 B)|<=Q/256+1/2, since the last allowed bin is even.
The denominator envelope below bounds the width of the operands.
The component guard is 65544+532 magnitude bits, sufficient by the norm
and t<=1057. Local checks on imported slices are necessary. Establishing
a particular history still requires replay from trusted genesis.

## 5. State root and storage

Use unkeyed BLAKE2b-256, ASCII personalization `st-rphase-v01`, all
other parameters default. Encode every integer as one sign byte (1
for negative, 0 otherwise), four little-endian bytes of unsigned
magnitude length, then that many little-endian bytes of absolute value
in minimal length. Zero is five zero bytes. There is no padding or
separator. Concatenate in the following order.

    0x52500001, 4, 4, 355, 904, 256, 65544,
    s, Q, p, mode, s², 256, -s², 64,
    4, 64, t, t, L, U, V, W, I,
    E.real, E.imag, N.real, N.imag, W_channel.real, W_channel.imag,
    S.real, S.imag

The first 256 sets the bin bound. The next two rational pairs are K
and beta in fixed unreduced units. The two weights before the clocks
are the initial per-site and total raw normalizations. The last eight
integers are the origin numerators. The ruleset fixes the carrier,
gauge, pulse convention, mixer and no-routing schedule. Derived data
have no separate encoding. This root has no core or EM header meaning.

Let b0=2 log2 Q + 2, either 62 or 64. Each D is 2^b0 times a factor
between 1 and 1+2^-18. By the binomial expansion, for t<2^18,

    1 <= L/2^(b0 t) <= (1+2^-18)^t <= 1/(1-t/2^18).

The final bound is below 2 throughout the pilot. Hence the bit length
is exactly 1+b0 t, including phase-off. For 8193 bytes of unsigned L
magnitude, enforce t<=floor((65544-1)/b0). That allows 1057 base or
half ticks and 1024 fine ticks. An 8192-byte budget would miss fine
tick 1024 by one bit. This chosen limit covers L alone. Other integers,
work accounts, root framing, scratch memory and replay cost extra.

## 6. Worked vectors and limits

For the base full preparation the first bin is -3217. Use b,c,D above.
At the origin the first four pairs are (c-b,-b-c), (c-b,b+c),
(b+c,b-c), (b+c,c-b). U'=2D², V'=-710D², L'=D. There is no first
current. At tick two v=-bc/D²>0, because the second mixer converts
the previous phase difference into a weight difference. For s=3 the
base full genesis root is
`df42fc81645b9648019a8cda9939577a61b6896c5f69cb8612d8b6c8fa009a85`.
Nearest-even sends -5/2 to -2 and -7/2 to -4. At Q=2^30 the bins
±4194304 are legal and ±4194305 are rejected.

The realized angle is 2 atan(a/(2Q)). Its absolute error from theta'
is bounded by 1/(2Q)+|a/Q|³/12 from nearest rounding and the cubic
remainder of atan. A finite Q still has a dead zone. A smooth limit
needs Q to grow first or sufficiently fast compared with the inverse
pulse. The registered finite histories probe only this carrier and
the specified rational coupling.
