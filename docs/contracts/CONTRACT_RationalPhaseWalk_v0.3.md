# RationalPhaseWalk v0.3 | Transverse light on the walk grid

BA · 2026-12-26 · Local research rule 0x52500003

[Python](../../src/simtheory/contracts/walk_light.py) ·
[Worked tests](../../tests/test_walk_light.py) ·
[Independent rational scatter](../../tests/test_walk_light_oracle.py) ·
[XB-5 registration](../../runs/2026-12-26_walk_light5_REGISTRATION.md) ·
[Run](../../runs/2026-12-26_walk_light5.md)

A passing electric wave changes the phase of a walker's next hop.
The phase changes later interference and hence the amount of charge
crossing each link. Those crossings enter the next electric update on
the very links that carried them. The magnetic field carries the effect
to adjacent links. A prescribed current can also feed or drain the wave.

The two curls and the walk feedback already exist in the general
[v0.2 law](CONTRACT_RationalPhaseWalk_v0.2.md). This version adds driven
transitions, a transverse symmetry reduction and separate cumulative
work accounts with a direct energy check. With no drive on the full
mesh the physical updates coincide. No change to v0.1, v0.2, block
admission or any of their encodings is implied.

## Domain and units

Call Light.start(cfg, stripe=0), then state.step(source) for each tick.
Use the frozen v0.2 Setup with a full Mesh(W,H), q=0. Dimensions are
multiples of four in 4..128, periodic in both axes, x fastest, y north.
A cell owns its east and north links and the plaquette immediately
northeast of it. Use plain integer scalars and immutable tuples. Reject
bool for integer data, invalid shapes, overflow or failed constraints
without committing a partial step. The horizon is 136 ticks. There is
no stochastic input, clipping, arithmetic wrap or global rescaling.

* p in 8..64, s in 1..3, modes FULL=0, FEEDBACK_OFF=1, PHASE_OFF=2.
  The pulse is a pair per site in units of 2^-p, each component at most
  one in magnitude in physical units. A frame g_i/F has Gaussian integer
  numerator of squared norm F², 1 <= F < 65536, fixed throughout.
* Initially the four E,N,W,S numerators are g_i i^(x-y)(1,-i,1,-i)
  with the imaginary unit in the exponent. L=F and t=0. Physical
  amplitudes have divisor L sqrt(2^t), implemented by integers only.
  Put B=2^(p+t) L². In the code B is a scale, b is magnetic.
  E=e/B lives at integer time, H=b/B is Bz at the previous half step.
  Initialize e=F² pulse, b=0. For both positive links the phase
  coordinate is theta=v/(904 B), initially zero.
* Let C=s² 2^(p-8), n=s²/64. With w_d the squared norm of channel
  numerator d, rhoN=C sum_d w_d is mobile charge in B units. The
  background beta=div(E_initial)-n is fixed. The current j below is
  measured even in the disconnected mode. rho, j, B and energy caches
  are derived from the physical slice.
* source is absent (all zero) or an array of positive-link integer
  pairs in pulse units at the transition's **arrival** tick. Require
  component magnitude <=2^p and div(source)=0 at every site. A closed
  transverse sheet or a collection of plaquette loops is allowed.
  A varying charge source would require a further density variable.
  Replay requires the sequence of source arrays as well as genesis.

## Local transition

Write R,U,Lf,Dn for east, north, west and south neighbors. For a pair
array a and plaquette array b use

    div a    = ax[i]-ax[Lf] + ay[i]-ay[Dn]
    curl a   = ay[R]-ay[i] - ax[U]+ax[i]
    curl* b  = (b[i]-b[Dn], b[Lf]-b[i]).

1. Use old fields everywhere. In temporal gauge set h=v-355 e for
   every link (h=v in phase-off). Keep both components of this
   integrated electric field. Its curl follows Faraday. Do not compute
   phases from a spatial average, an electrostatic solve or H alone.
2. Call the v0.2 ternary phase with q=0 on each h. The sole dynamical
   rounding is a=nearest_even(3^17 h/(1808 B)), with |a|<=265720.
   From j=17 down to 6 put d=(a+1) mod 3 - 1, a=floor((a+1)/3)
   using the old a for both. With r=3^j, multiply the Gaussian factors
   (r²+1-2d²)+2i r d to obtain Z, denominator D=product(r²+1)
   over all twelve positions. Require final a=0. Each nonzero digit
   represents (r+i d)/(r-i d), including its exact unit modulus.
   Rounding plus atan curvature bounds phase error in radians by
   3^-17 + (2/3) sum_j 3^(-3j). Keep h unrounded. The staircase has
   a dead zone, so take the smooth limit before linearization.
3. On positive tail i to head l use g_l Z conjugate(g_i) over
   M=D F². Use its conjugate for reverse transport. Mix the four
   numerators locally as E+N, E-N, W+S, W-S. Send each product
   to the corresponding neighbor's same channel. Update t'=t+1,
   L'=M L, f=2 M², B'=f B, v'=f h. This absorbs both the Hadamard
   normalization and all link factors. The fixed frames telescope
   on loops and implement static rational gauge changes exactly.
4. In B' units measure actual crossings from the arrivals

       jx[i]=C (w'_E[R]-w'_W[i])
       jy[i]=C (w'_N[U]-w'_S[i]).

   The positive contribution came solely from i, the reverse from
   its head. Set a=j except in feedback-off, where a=0. The latter
   includes compensating charge n-rho and current -J in physical units.
   Phase-off retains feedback, the initial carrier and gauge frames.
5. Let S=(B'/2^p) source. Apply

       b'=f b - f curl(e)/4
       e'=f e + curl* b' - a - S.

   Division by four is exact since D is even. These are the staggered
   [Yee signs](CONTRACT_LatticeEM_v0.1.md), with speed 1/2. The
   plaquette reads R and U. Using neighboring plaquettes in Ampere
   adds only adjacent cells and diagonals. No new-state spinor or
   field from farther away can affect a local update. Whole-slice
   scans for validation, work totals and hashing do not steer a hop.

## Exact checks and work

Each pair's mix doubles its total numerator weight and transport
multiplies it by M². Thus total mobile charge is nWH. Every departure
arrives on one of the links of its source. Check on every transition

    rhoN' - f rhoN + div j = 0
    div e = rhoN + B beta                (feedback connected)
    div e = B div(E_initial)             (feedback off).

The compensator obeys the negative continuity equation. Both curl*
and the applied current have zero divergence. Check the kick, Ampere
and Faraday directly, zero summed magnetic flux, and curl v=1420 b
when the kick is connected (v=0 in phase-off). This relation concerns
the unrounded coordinate, not the product of rounded link phases.

The following three numerators share denominator 2 B². Sum over the
whole physical box. Set work=external=0 initially.

    energy = sum[e dot e + b (4 b - curl e)]
    work' = f² work + sum[(e'+f e) dot a]
    external' = f² external + sum[(e'+f e) dot S].

Independently recompute energy from each slice. Require
energy+work+external = sum(pulse dot pulse) (B/2^p)². To see why,
in physical units set H+=H-curl(E)/4. Twice the field energy is
sum(E²+4 H H+). Its difference between consecutive slices is
sum((E'+E) dot (E'-E) - H+ curl(E'+E)). Adjointness cancels both
curl terms after Ampere, leaving the negative work. Negative work
means an input to the field. Equal-time squared fields alone would
miss a stagger term. The split records sourced field work, not a
Hamiltonian for the walker.

The sum of j equals C times the summed arriving weight differences
(E-W,N-S), checked by reindexing. In physical units the support
impulse balancing mobile momentum is P(0)-P(t), with P=sum(j)/B.
The prescribed coin, background and generator can exchange momentum.
There is no closed field-plus-matter momentum or recoil claim.

## Exact stripe implementation, bounds and encoding

With stripe=1 require W=H and identical pulse and frame at fixed
r=x+y mod W in the full input. Store only (r,0). Each subsequent
source supplies W pairs indexed by r. E,H,v,rho,j and frames lift
unchanged. The spinor lifts with (-1)^y because i^(x-y)=(-1)^y i^r.
All linear mixing commutes with that sign. Both east and north access
r+1, west and south r-1. Negate the y transport numerator for the
representation change on both y hops, including the seam. This sign
is separate from physical link circulation. Squared weights are
unaffected. Each representative counts W times for energy and work.
The law still uses all four directions and independent complex channels.

D has 438 bits. L=F(D F²)^t has at most 16+470t bits. For l bits of L,
B has at most p+t+2l bits. Total norm bounds each amplitude component
by 2^(l+ceil(t/2)+8) in magnitude. Work and fields use Python integers.
Fixed growth and the storage cost limit this pilot to short histories.

A snapshot root is BLAKE2b-256 with personalization st-walk-light03.
For each integer use v0.1 encode (one negative flag byte, four-byte
little-endian magnitude length, minimal unsigned little-endian magnitude,
empty for zero). Concatenate

    RULE,W,H,stripe,p,s,mode,F,t,L,work,external
    for each stored site in order:
        frame,pulse,e,v,E-channel,N-channel,W-channel,S-channel,b

Pairs are x then y, or real then imaginary. Derived caches are omitted.
This binds a representation and its accumulated work. It does not
authenticate a source history or prove reachability without replay.

## Hand checks

On a 4 by 4 identity-frame grid with p=14, s=3 and one unit of x
pulse at (0,0), first walk current is zero. In units 2^-16 the first
magnetic values are -1 there, +1 at (0,3), zero elsewhere. E'(0,0)
is (2,1). The phase numerator there is (-355,0) before rescaling.
On an 8 by 8 grid at p=14, a uniform source (3,-2) in pulse units from zero fields gives
E'=(-3,2) in those units, H'=0 and external'=-64*13*(B'/2^14)².
Both checks, a causal cone, and a driven lift with nontrivial frames
are exercised in the worked tests. A separate scatter sums oriented
loops and rational pair products on an asymmetric 8 by 4 mesh.
