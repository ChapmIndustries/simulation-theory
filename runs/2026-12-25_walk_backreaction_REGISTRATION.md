# WA-1 | Can a walk change its own interference? | 2026-12-25

Combined test 3. Freeze these UTF-8 LF bytes by SHA-256 in the conversation
before executing any WA dynamics. Snapshot 6b8edc21069a8dce43251e01bc271424b273ec96
has the physics of 58210bbbba24b0642fa096569dd662855e5d57fe. Run from the root
with PYTHONPATH=src python experiments/walk_backreaction.py. No fitting, random
draws, floating point or hardware. All tolerances are zero.

## Common rules

Use the periodic LatticeEM v0.2 plasma codec with all fields, momenta and
spatial exponents initially zero in the base gauge. Fixed ions and electrons
start equal at every site. Take q as the phase charge. K is signed integer EM
charge per initial squared-amplitude unit. After m global mixes the charge
per raw unit is exactly K/2^m. Pin an opposite immobile charge at each
injection site to cancel the initial walk density. Never re-center it.

Advance A by -E_old/4 modulo four, using the v0.1 temporal transport rule.
Hop with the new links. Each post-coin channel carries its squared norm
times the new charge per unit across its hop. J is positive-direction
transport minus reverse transport on each positive edge. Use the same old
E for the usual Faraday and electron kick. With F the granted electron
flux, update E by C^T B_new + F - J. C E = Ey_east - Ey - Ex_north + Ex.
The control sets K=0 only. Also run the unchanged one-way CoupledBlock v0.1
on every control input and demand identical EM and walk snapshots at all ticks.

Run each history in two gauges. Use T=0 in the base gauge. In the other
use chi_t(x,y) = x*y + (t+1)*x + t*t*y + 1 modulo four, rotate initial
amplitudes by i^(q chi_0), add grad chi_0 to initial links, and take
T = chi_(t+1) - chi_t mod 4. At every tick require the full walk to be
the base walk transformed by chi_t and require identical EM states.
Amplitude targets below are in the base gauge. Use (x,y), arrays [y][x].

## A. Two strips crossing a seam

5 by 5. Test both vacuum and uniform full density M=2^32, each with
q in {+1,-1}, K in {8q,0}. Inject W=2 everywhere on x=0 and S=1 everywhere
on y=0, including both at their intersection. Other channels vanish.
Block 1 streams. Block 2 reverses all directions at every site with output
sources (2,3,0,1) in E,N,W,S order. Block 3 mixes E,N and W,S by sums
and differences. Block 4 streams. No other mixing or routing.

Write R=(4K [x=4], K [y=4]), d=0 for vacuum, 1 for full density.
These strips drive no curl during the first two blocks. J1=-R, J2=R,
E1=R, p1=0. At block 2, p2=F2=-d R, so E2=-d R. At block 3 p3=F3=0.
The grants are small compared to stock. Thus B1=B2=B3=0 everywhere.
The return hops across the seams see exponents -K and -K/4. At tick 2
the origin has (E,N)=(2,-1) with feedback and (2,1) without. The mix
therefore exchanges the bright and dim ports. No other source can reach
either detector at tick 3. The denominator changes from 25 to 50.

| source | east site (1,0) | north site (0,1) | Ex3(0,0) | Ey3(0,0) | B4(0,0) |
|---|---|---|---|---|---|
| K=8q | 1 | 9 | -4q | -36q | -11q |
| K=0 | 9 | 1 | 0 | 0 | 0 |

For K=8q, Ex3(0,1)=-16q and Ey3(1,0)=-4q from the single arms.
Hence the origin curl at tick 3 is 44q, giving the fourth-step target.
Require those two adjacent values too (both zero for control). The fourth
block ends observation even if the exact electric sector then ends.

## B. Field away from a moving packet

15 by 15 vacuum, q=1, K in {1024,0}, E channel 1 only at (4,6).
Stream east six times. At every t=0..6 only (4+t,6) has weight, equal
to one. At t=1..6 require Ex_t(4,6+t-1)=-K/4^(t-1). For t=2..6 also
require B_t(4,6+t-2)=K/4^(t-1). One row farther north in each case
must still be zero at the same x. The first east crossing writes -K.
At the outer row only that advancing Ex contributes to the next curl.
Faraday multiplies it by -1/4, then the southern face enters Ex with
a minus sign. Subsequent hops are farther east and cannot catch the
north front. No wrap reaches those probes. The feedback magnetic
sequence is 256,64,16,4,1. Both fields vanish throughout the control.
K=4^5 keeps the first six transitions integral.

## Checks and decision

In 2*M units define U = M (|E|² + 4|B|² - B dot C E)
+ sum_links N (p² - p E), where N is the fixed edge density.
Require on every block

    ΔU = (E_old + E_new) dot (M F - N p_new - M J).

This measures signed work on the field and plasma. For the moving packet
require U_t = t M K² since the new edge is previously untouched and
the field there becomes -K. For the two vacuum strips with feedback,
require U/M at t=0..3 to equal 0,5440,0,3488 from the squared fields.

A1 requires unchanged species totals, unchanged ions, nonnegative counts,
the scheduled norm and constant total mobile walk charge. A2 requires
zero joint Gauss residual at every site including genesis and zero local
walk continuity error on every transition. Check clocks and link curls.
A3 requires fresh replay from inputs with identical states and byte-exact
EM and joint roots at every tick including genesis, within each gauge.
Use distinct commitment domains for v0.1 and v0.2.

Require all targets, both controls, both gauges, 16 strip histories of
four blocks and four packet histories of six blocks. That is 88 transitions
and 108 snapshots before replay, excluding the additional v0.1 checks.
Any mismatch, rejection or missing case fails. Retain this file unchanged
and disclose any failed run or correction. Test actual edited source copies
separately. Require at least five kills and the unmodified EM and coupled
suites green before recommending acceptance.
