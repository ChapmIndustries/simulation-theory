# WalkSlab v0.1 | Draft research law, XB-10

Can the current of a turning charge illuminate a slab and receive work
from the field it produces? This rule gives the charge a finite energy
budget. It travels only when it can pay for the next link. The cold
electrons respond to the same electric field as the charge.

Proposed local identifier `0x5250000A` in
`src/simtheory/contracts/walk_slab.py`. No codec, registry allocation,
block admission or change to existing rules. Base
dcdc5b89a18b5e38effe625de4e72bef66aa5851.
See [the plan](../../runs/2026-12-27_walk_slab_REGISTRATION.md)
and [the run](../../runs/2026-12-27_walk_slab.md).

## Relation to the earlier laws

* XB-9 supplies signed edge crossings, the Yee orientation and the
  staggered work identity. Here the four ports form a guided classical
  permutation walk with a charge on one port per row. A hop carries
  onboard energy K. The walk uses neither the Grover spinor nor a
  switching supply. K is an internal energy, not the XB-9 Floquet proxy.
  This construction does not test magnetic orbit formation.
* [LatticeEM v0.3](CONTRACT_LatticeEM_v0.3.md) gives the transverse
  cold fluid equation from v0.2. Use its rational unlimited flux,
  magnetic increment and kick. Nearest-even grants and Faraday rounding
  in the token codec would leave work defects. Using that codec without
  pricing those defects would defeat the three-component energy test.
  There is no prescribed SheetDrive input.
* This is an exact reduction by translation symmetry in y. All rows start
  identical, including one copy of the walker per row. Uniform streaming
  is a cyclic permutation of these rows. No transverse component is
  obtained by projecting a field. All values below are per row.

## State and locality

Use W periodic columns, height 32, x increasing east and y north. Column
i owns outgoing electric links X,Y at integer n, plaquette B and vertical
momentum p at n-1/2. Each plane and K is an immutable row of integers
(or one integer for K) divided by D=4^n. Genesis has zero fields and
momentum, integer K>=0, phase m=0, source column o and representative
y=0. One fixed charge -1 per row at o neutralizes the initial +1.
The slab is L consecutive sites beginning at a, with M=2^32, N=M/4
fixed ions and electrons per site, zero outside. Neither member of a
vertical pair has a different density. Their density ratio u=N/M is
therefore 1/4 on slab sites, zero elsewhere. There is no x plasma
current. The horizontal track link must have at least one vacuum end.
Outside it X remains zero. Thus Ex cannot excite a density-supported
horizontal plasma link. Uniform vertical flow has zero divergence.
The bound |p'|<=M inside implies |u p'|<=N so no donor runs short.
No material leaves a vertical column.

The phase labels P ports in the repeated word N^h E S^h W,
h=P/2-1, P even from 4 through 64. A walker occupies column o for
m<P/2, column o+1 thereafter. Its relative height is m on the first
half and P-1-m on the second. A positive crossing has sign +1 at the
departure tail. A negative crossing has sign -1 at the arrival tail.
For a southward hop this is the corresponding link of the preceding
row, identical by symmetry. The firmware is a local port counter.
It receives no function of global time, frequency, plasma density at
a distance or measurements.

1. Update B'=B-(Y_right-Y)/4. On an active y link p'=p-Y. Else p'=0.
2. Compute free X*=X, Y*=Y+B'_left-B'+u p'. On the proposed link only
   set E_c=E*-s for signed crossing s. Compute K_c=K+s(E+E_c).
3. If K_c>=0, install that field, move one link carrying K_c and
   advance m modulo P. Else leave the port and K in place and install
   the free field. All other links take the free field. Multiply
   the common divisor by four even on a refusal.

B' reads one neighbour. The free Y uses old fields at i-1,i,i+1.
The westward decision uses only the adjacent X and the vertical
decision uses only the local free Y. A y arrival may read diagonally
in the equivalent square grid. No arithmetic rounds a physical value.
The division by four of the successor momentum numerator is exact
because it was just multiplied by four. `step` accepts a trusted
prepared parent and calls the independent transition audit. Global
sums belong to verification only. No state deserializer is supplied.

## Proof and audit

Write CE=Y_right-Y, D*B=B_left-B and J for actual signed crossings.
Continuity follows by debiting the tail and crediting the head of the
hop. The y currents cancel between rows. The divergence of X changes
by minus the divergence of J, preserving Gauss. The magnetic increment
telescopes. Use doubled energies and define

    H = X²+Y²+4B²-B CE + u p(p-Y)
    F_i = B'_i (Y_{i+1}+Y'_{i+1})
    W_i = Jx_i(X_i+X'_i)+Jy_i(Y_i+Y'_i).

The magnetic increment in H is -B' (CE+CE'). The kinetic increment
is -u p'(Y+Y') by the kick. Expanding the two electric squares cancels
this last term. The remaining curl terms give the divergence of F,

    H'_i-H_i = F_{i-1}-F_i-W_i,       K'-K = W_edge.

The kinetic power includes the stagger -u pY. The run reports that
term separately from positive u p². Equivalently u p(p-Y) equals
u[(p-Y/2)²-Y²/4]. The magnetic term is
4(B-CE/8)²-(CE)²/16. The inequality sum(CE)²<=4 sum Y² gives a
positive global shadow even with the stagger. No drift counter is used.

To include motion in the local check, add K at the occupied column
and add a link flux +K' for an east hop or -K for a west hop. This
places work at the positive edge's tail in both directions. Vertical
transport has zero row divergence. The local residual must vanish
separately everywhere. All comparisons use integer numerators over
4(D')², multiplying the old energy numerator by 16. The row sum
must also equal its genesis value at every step. A guide and fixed
ions can exchange momentum with the medium. As in the fixed-background
sheet model, mechanical momentum of the dynamical variables alone
is outside the conservation claim. There is no guide energy injection.

## Worked checks

At K=4096 on the left track column in vacuum, a first north hop gives
Y=-1, B=0, K=4095. A second gives B_left=1/4, B=-1/4, Y=-3/2,
Y_left=Y_right=-1/4 and K=4092.5. With K=0 and a cold field the first
hop costs 1 and is refused. On a single plasma site overlapping the
northbound port, uniform Y=1 and K=p=B=0 give p'=-1, Y'=-1/4,
K'=3/4 and a funded hop instead. The last example is a local test
fixture with a nonzero initial field.

Run `python -m pytest -v tests/test_walk_slab.py` from the repository
root. Alongside these checks, an unscaled Fraction replay uses explicit
track letters and a second, completed-square energy formula. The
experiment's final fingerprints hash LF-terminated ASCII records with
space-separated decimal integers in this order: settings (period,
length, fuel, width, origin, start), header (tick, phase, x, y, K
numerator), X, Y, B and p in increasing column order. These are
reproducibility checksums only.
