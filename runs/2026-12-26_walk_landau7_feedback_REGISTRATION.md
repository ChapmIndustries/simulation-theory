# XB-7B | Does the walk see the field it has changed?

DA, 26 December 2026, base d8746ace1a3065a5291d0021350246760a7f8993.
Separate from all static results. Freeze and hash these LF bytes before
running this stage or its tests. Require the exact digest on entry.

## Prediction

Two neighbouring launches let the first wake affect the second hop.
From the origin the paths north-east and east-north meet at (1,1).
Their relative phase is i in the static control. With feedback only
the second path sees the first electric change on the northbound
link out of (1,0). Its arrival gets the extra factor Z/D from
phase(0,355,8192) in walk_waves. The next eastward weight there
is proportional to |1+i Z/D|². The other arrival at (2,1) comes from
(2,0), with only one populated input. Thus the first changed **site**
probabilities must occur at t=3. Require, at (2,1),

    P_static(3) = 3/32
    P_static(3) - P_full(3) = Im(Z)/(16 D) in (2e-6,4e-6).

Check by integer cross multiplication. Here D is the common product
of twelve denominators, Z its Gaussian numerator, and site P is the
sum of channel weights divided by the whole-box weight.

## Local experimental rule 0x52500006

This separate pilot changes the initial state and magnetic sector
of the walk-light family. Use a periodic 8 by 8 EMState vacuum
with Bz=1 everywhere, one quarter quantum per plaquette. Verify the
five grids are steady on one source-free step. Use the static part
i^A on positive links, A=(0,x) or (-y,0), from this bias, with the
second gauge obtained by the site phase i^(-xy). Require plaquette
exponent 1 modulo 4 in either gauge. Launch unit east amplitudes at
(0,0),(1,0) and unit west amplitudes at (6,6),(5,6), zero elsewhere,
transformed with the same gauge. Background charge cancels each
initial site charge. All perturbations start at zero.

Use full-mesh v0.3 integer units with p=12, one charge unit 1/4096
per initial weight, L=D^t, B=4096*2^t*L², f=2 D². Initialize b=B
on every plaquette. B is the common scale and b/B the total magnetic
field. The bias has exact quarter-turn calibration. For departures
from that bias keep v0.3's rational gain 355/904 and ternary
resolution. Hence 4 times the gain is 355/226 radians per magnetic
unit in the smooth approximation, close to pi/2. Do not quantize
the static flux or claim exact equality of these two calibrations.

At each tick compute h=v-355 e and v'=f h. Multiply the static links
by the exact Cayley product phase(0,h,B) with denominator D. Use
walk_waves.transport (Hadamard EN and WS pairs, conjugate reverse
hops), then flux with weight multiplier 1. Write rho for each site's
integer weight sum and j for the arrived current. In new units set

    B'=f B, b'=f b - f curl(e)/4
    e'=f e + curl* b' - a
    work'=f² work + sum[(e'+f e) dot a].

Use the v0.3 curls and staggered positions. Each hop and stencil
reads only local neighbours. Global sums are audits. Run FULL (a=j),
FEEDBACK_OFF (a=0, cancel charge displacement and current), and
PHASE_OFF (a=j but h=0, disabling only the induced phase, keeping
the static magnetic links). Run all three in both gauges for six
arrivals. No external drive. No fitting or reranking.

## Gates, all required

For every transition require exact Faraday division, both field
updates, the potential update, in-range phases, total norm,
rho'-f rho+div j=0, div e'=rho'-B' rho_initial/4096 when connected
(zero when disconnected), total magnetic flux and
curl v'=1420(b'-B') when enabled (v'=0 otherwise). Also require
summed j equals the two net streaming weight differences, and

    sum[e'² + b'(4 b' - curl e')] + work' = 4*64*B'².

This is a signed field-work balance with a support for the coin,
not conservation of bare field energy or a closed recoil model.
Check gauge covariance of every channel, equality of site weights,
fields, induced potentials, currents and work, at all seven slices.
FEEDBACK_OFF retains the static field and zero work. PHASE_OFF
must have identical spinors to FEEDBACK_OFF but generate fields.
In both connected modes at (0,0), E(1)=(-1,-1)/8192 and
H(2)=1+1/32768. Require nonzero work at tick one, the probability
prediction above and different FULL versus PHASE_OFF electric
fields at least once after t=2. Report the first differences and
probability loss in parts per trillion, rounded to nearest even.
This tests a causal loop at quarter flux over six ticks only. It
makes no orbit or band claim in a time-dependent field.
