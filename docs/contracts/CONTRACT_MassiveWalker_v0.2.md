# CONTRACT_MassiveWalker_v0.2 | XB-15 | A freely recoiling centre

Ruleset **XB15-CIC24-R4096-M16-DRIFT-1** · PD · 2026-12-28

[Registration](../../runs/2026-12-28_free_recoil_REGISTRATION.md) ·
[Law](../../src/simtheory/contracts/free_recoil.py) ·
[Run](../../runs/2026-12-28_free_recoil.md) ·
[Tests](../../tests/test_free_recoil.py)

## Scope and state

A finite neutral assembly carries the [XB-13](CONTRACT_MassiveWalker_v0.1.md)
two-bond packet and its countercharge together. Its centre of inertia
can move. The internal Born displacement measures polarization relative
to the assembly. The two internal channels and their balancing frame
have zero total **internal** momentum by definition. The mechanical
momentum is that of the whole assembly. The old packet receipt plus
the old mount receipt together received the Lorentz impulse. Here this
same impulse accelerates the centre. Also keeping a separate absolute
momentum for the moving leaf weights would count internal movement twice.

This is a new state space and a separate experiment alongside the
fixed-pivot benchmarks. Keep the old path for their reproduction.
There is no support transaction. Neither a fitted recoil velocity nor
a measured whole-field momentum enters the update. Momentum changes
kinetic energy, hence the next turn, and position changes the actual
source stencil. Only the conditional internal rotation is unitary.
The mass, energy coupling, nonrelativistic dispersion and transport
order are constitutive choices.

Use [XB-14](CONTRACT_NearFar.md) Q=4 or 8, g=1/256 and q=g/Q.
Charge, currents and fields below use q units. Energy, mass and
**ordinary** momentum use q² units with lattice spacing and tick one.
In particular the physical launch energy is g² and the physical mass
is 16g² in either case. The former doubled momentum of the field
must be divided by two. Array order is [y,x], positive east and north.
Prepared initial conditions only, no untrusted state importer.

* Q, mode and tick specify the experiment. M=16Q². Initially X=P=0,
  T=P·P/(2M)=0, internal balance k=Q² and all fields and receipts zero.
  X is the location of the centre relative to the launch site.
* (a,b,c,d)=(2,0,1,-1), D=a²+b²+2c²+2d²=8 initially. The amplitudes
  are (a,b,(1+i)c,(1+i)d)/sqrt(D). Two orthogonal pivot channels
  couple to their east and north leaves. The exact leaf probabilities
  are p=(b²,2d²)/D. The initial distribution is subtracted **in the
  moving frame**. At pivot, east, north the resulting charges are
  (-u-v,u,v) with (u,v)=p-(0,1/4).
* Fields B on faces at the preceding half time, E on forward links,
  J on the current transition and site charges use Python integers
  with field denominator F, initially 8 S² for S=2^24. X, P, T, k,
  H, signed last work, outside energy and field momentum use reduced
  rational numbers. Read-only grids and a new child per step preserve
  the parent on rejection. The exposure of an array as read-only is
  an implementation discipline, not a serialization guarantee.

## One clock tick

1. Drift first using the incoming momentum, X'=X+P/M. Keep every
   fraction of a cell. The local chart accepts |X_i|<=1 including
   its endpoints. Reject a step leaving the chart, never reflect,
   pin, clip or silently wrap the centre. The finite experiment does
   not specify chart changes for arbitrarily long flights.
2. Read r=k in live, pulse and neutral mode. The frozen control reads
   a latch r=Q² initialized at launch. Its balance k still pays.
   Take h=floor(4096 r/Q²+1/2), z=gcd(4096·11,h),
   (U,V)=2(4096·11,h)/z. Rotate each pair (l,r0) to
   (U l−V r0,V l+U r0). Write m=U²+V², D'=mD, F'=mF.
   The normalized probabilities rotate in the density plane through
   2 atan(h/(4096·11)). This formula describes the turn. The rule
   uses integer multiplication, division and gcd alone.
   The angle spacing at bin h is the difference of this expression
   at h+1 and h. At full load one decrement is about 4.40e-5 rad.
   One balance bin is Q²/4096, exactly 16 times finer than XB-14.
   Half ties round up. At Q=8 a loss of 1/128 retains the top bin,
   and a loss of 1/64 selects 4095. Both are below 0.1064452839.
   Even this finer discrete law has a finite dead band.
3. On scheduled release replace that turn by the normalized inverse
   with numerator pair (a,−b). Since 2c=a+b and 2d=b−a, the output
   before cancelling its common factor is (D/4)(2,0,1,−1).
   Restore the primitive representation D'=8. After release retain
   this ray. Use F'=4F on each of these steps. The stored labels
   h=−1 on release and 0 during coasting identify these operations.
   Live releases at 217 after 216 ordinary turns and ends at 221.
   Pulse releases at 3 and ends at 16. Frozen and neutral stop at
   216 without release. This internal switching schedule changes
   the current. It never waives work or adds a momentum impulse.
4. Deposit the current below. With T_i the forward lattice shift,
   C E=(T_x−1)E_y−(T_y−1)E_x and
   C*B=((1−T_y^-1)B,(T_x^-1−1)B), advance

       B' = B − C E/4
       E' = E + C* B' − J.

   Here and below formulas use physical ratios in the stated units.
   In integers use B'=(m/4)(4B−CE), E'=mE+C*B'−J, m=F'/F.
   The halo has half-width max(12,t+5), with t the state height,
   or 12 in neutral vacuum. Support grows at most one cell per
   coordinate per complete tick from the source patch. Two checked
   zero rings prevent any periodic indexing across active cells.
   There is no surround that can take impulse.
5. Form the local work and impulse receipts below. Commit

       P' = P + I
       T' = P'·P'/(2M)
       k' = k + W − (T'−T).

   Reject overdraft. A negative W debits the mechanical system.
   A refund can recharge it. Both acceleration and deceleration enter.
   Frozen disconnects only the readback. Neutral zeros the two
   charges together and keeps the live update. The clock is a local
   state component. There is no global solve or forecast input.

## A moving source with exact continuity

Round only the **source sample** s=floor(S X+1/2) componentwise.
The sampling error is at most 1/(2S) cell per coordinate. Axis weights
at offsets −1,0,1 are (max(−s,0), S−|s|, max(s,0))/S.
Write A,B for old x,y weights and A',B' for new ones in this paragraph.
The site charge is the convolution of their product with the three
signed charges. Thus both constituents undergo the same translation.

First scatter the Born changes p'−p along the two pivot links of
each old weighted copy. Retain interference signs when computing
p'. Next, for each new reference charge w at offset d, translate
its cloud. On x links i=−1,0 send respectively
w (A[-1]−A'[-1]) B[j] and w (A'[1]−A[1]) B[j], shifted by d.
Then send the analogous y flows with A'[i] as transverse weight.
Sum coincident contributions. This fixed x-then-y path selects a
specific circulating part of the current. Other orders can radiate
differently even with the same final density.

The difference of the two adjacent flows has negative divergence
equal to the new minus the old axis weight. Each axis telescopes.
The three substeps therefore give rho'−rho=−div J site by site,
using backward divergence. F' is divisible by both D S² and D' S².
The old and new densities and every transport term are exact integers
at the new scale. Sampling never feeds a rounded X back into drift,
and translation is linear in the two sets of integer weights. This
avoids multiplying ever-larger denominators from P into the spinor.
The mesh check uses div E'=rho' independently. In particular the
identity div C*=0 propagates Gauss. The sum of B stays zero.

All source passes have a nearest-neighbour implementation. Scatter
the pivot data to its copies by offsets in {-1,0,1}², then to their
leaves. A link tail assembles adjacent copy contributions locally.
Equivalently enumerate these paths sparsely as in _source. The
old and new nonzero charge sites, and every current tail, fit within
two Chebyshev steps. Each site reads only incident edges, each
current tail only its link and adjacent faces. Pass these receipts
one step toward the origin on each axis twice. No pivot stencil
samples a distant field. Faraday and Ampere are separate passes.
The common integer rescaling has no physical effect and could be
implemented with separate local fractions. Global validations and
passive sums can reject a proposal but cannot set its motion.

## Why both accounts close

Let R_i=1+T_i. The staggered shadow and field momentum are

    H   = sum (E·E/2 + 2 B² − B C E/2)
    P_F = 2 sum B (R_x E_y, −R_y E_x).

The electric difference of squares gives the induction term
<(E+E')/2,C*B'> minus W, where W=sum J·(E+E')/2. The magnetic
and mixed difference is −<B',C(E+E')/2>. These cancel by adjointness
except for −W. Thus H'+k'+T'=H+k+T=Q². The implementation uses the
XB-13 signed boundary flux at R=4 plus the independently measured
interior shadow. All deposited links are strictly interior. It checks
the work difference every tick and the direct sum at specified heights.

For impulse, the old charge samples both incident old links per axis.
A y current contributes 2 J_y (B'+T_x^-1 B') to I_x, and an x current
contributes −2 J_x (B'+T_y^-1 B') to I_y. Together these amount to

    2 I = sum (E_x R_x rho + 4 B' R_x J_y,
               E_y R_y rho − 4 B' R_y J_x).

Inserting the field updates in P_F, the terms B' R_i (C*B') vanish
by antisymmetry of opposite shifts. The remaining curl products use
sum (CE) R_x E_y = sum E_x R_x div E and the corresponding y
identity with opposite sign. Hence ΔP_F=−I. The moving frame gathers
site and link receipts. A separate observer uses old div E and
groups products by link and face. Direct whole-field sums bypass
both histories. The exterior field momentum at R=8 is the full
sum less the sum over faces [-8,8)², assigning the whole face product
to its anchor. The dressed momentum P+P_inside is minus P_outside.
There is no bare far-only equality during driving in general.

After closure the net charge vanishes sitewise. There are no more
currents, so the remaining field evolves as a free wave. It includes
the wave emitted in the final return stroke. Then P is exactly minus
the entire free-field momentum and X advances by the same P/M every
tick. This definition does not require that all waves already crossed
a distant cut. It makes no claim of an asymptotic point-charge law.

## Worked cold and released examples

With n=11 and N=122, J1=(x,y)=(1,−11)/244. B1=0, E1=−J1,
W1=−1/976, I1=0. Both launch balances remain within half a bin.
Write J2=(a,b)=(181,−649)/14884. The old electric receipt in doubled
units is (xy,xy) and the magnetic one (xb,ya). Hence

    P2 = (x(y+b), y(x+a))/2 = −(660,1331)/3631696.

At tick 3 the sampled displacement is (−12,−24) at Q=4 and (−3,−6)
at Q=8 in 1/S cells. The ongoing packet advects nonzero charge.
The short pulse instead has J3=−J1−J2 because its new charge is zero.
Now B2=C J1/4, B3=(2−CC*/4)B2+C J2/4 and E3=C*(B2+B3).
In P_F the B3 self-term vanishes. In the remaining product
2 <B3,(T_i^-1−T_i)B2> the symmetric part commuting with the shift
also vanishes. Evaluating C J1 and C J2 at origin, west and south gives

    P3 = (xb−ya)(1,−1)/8 = 11(1,−1)/(16·122²).

For t>=3 through 16, X(t)=(P2+(t−3)P3)/M and T=P3·P3/(2M).
This is an exact nonzero prediction independent of the mechanical
impulse code. The long-window prediction uses a different approximation
described in the [run](../../runs/2026-12-28_free_recoil.md).
