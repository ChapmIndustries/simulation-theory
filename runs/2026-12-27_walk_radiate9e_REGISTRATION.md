# XB-9e | Can a local detector follow outward energy from a rotating charge?

JA, 2026-12-27 ET. Experimental base dcdc5b89a18b5e38effe625de4e72bef66aa5851.
Freeze this file by SHA-256 before any new calculation, test or mutation.
Check the pin at launch. One attempt, sequentially on one CPU, no parameter
search, no fitted delay, no restarts or exclusions. Report PASS only if
every condition below holds. Any missed forecast or integrity check means
FAIL. If an integrity check aborts, report FAIL to qualify and identify the
incomplete evidence. Never promote a partial result.

## What changes and why

XB-9c failed its projected work limit. IB and Gemini TO identified the
nonlocal current subtraction. Even the physical walking packet has tails.
To ask a strictly source-free question, prescribe a compact rotating charge
wave with an exact 20-tick period close to XB-7's 19.74 ticks. Retain the
XB-9 Yee equations. This changes the source and detector together. It
cannot rescue XB-9c, isolate the effect of the detector change alone or
validate a Grover trajectory. XB-9d remains invalid.

Use a periodic 576 square with integer coordinates [-288,288), x east,
y north, x and y links at their tails, faces at their southwest vertices.
Time zero is before the first crossing. Each of q=2,3,4 in this order has
its own field evolution. Last run the stationary q=4 control. Use t=1..240
for each. All spatial evolution and static removal use at most immediate
neighbours. Use integers with common denominator D_t=20000*4^t for fields,
exact rationals for comparisons and decimal displays only after scoring.
No Poisson solve, Fourier split, spatial mean subtraction or feedback.

## A moving density with a static comparison

Use the 20-site counterclockwise ring v_i. Start with the five vertices
(3,0), (3,1), (3,2), (2,2), (2,3). Append their successive quarter turns
(x,y) -> (1-y,x), three more groups of five. Indices wrap modulo 20.
Set c to (1000,951,809,588,309,0,-309,-588,-809,-951) followed by its
negative. At slice t put q*(1000+c[i-t])/20000 on v_i. Every tick move
each old portion across the single edge to v_(i+1), recording signed
physical current on the positive link. This moves the maximum round once
per period. The load is nonnegative, totals q and includes circulation.
This externally driven pattern makes no assumption of subluminal
individual carriers relative to the long-wave speed. The control retains
the complete initial distribution with J=0 on all links.

To give the control a real electrostatic field even on the detectors, set
phi=q*[20*(x+2y)*1_(max(|x|,|y|)<=41) + 1000*1_(x=y=0)]/20000,
P=-forward_grad(phi), beta=div P - rho_0. Fixed charges include a local
compensation for the launch, a central static stencil and outer electrodes.
They carry no current. At t=0 set physical E=P, b=0. On and between all
cuts P is a constant nonzero vector and div P=0. Subtract the known
stationary solution at the same link, e=E-P. Since C P=0, the physical
and subtracted fields obey identical updates with the same physical J.
Both sets of balances must hold. This removes the launch equilibrium only,
without assuming every remaining near field is radiative.

## Exact dynamics, guard and energy

C E = forward_x E_y - forward_y E_x, C* b = (backward_y b,-backward_x b).
Use backward divergence. For the new transition t write

    b' = b - C E/4                E' = E + C* b' - J
    M = (u+u')/2                 u = E or e
    h_p(u,b) = sum_edges(u²)/4 + 2 b_p² - b_p (C u)_p/2
    w_p = sum_edges(M J)/2.

Each face uses its four edges. Outgoing east flux at p is M_y(p+x)
times [b'(p)+b'(p+x)]/2. North is -M_x(p+y) times [b'(p)+b'(p+y)]/2.
West and south negate the corresponding incoming neighbour fluxes.
The magnetic and stagger terms in delta h give -b' C M. Sharing the
electric change equally between incident faces leaves the four outgoing
fluxes and -w_p. Require delta h + div F + w_p = 0 exactly on every
annular face every transition for both choices of u. The change in
the sum H over the torus plus total work sum M J must also be zero
at every step for each field. The external support account increases by
this signed work. The physical ledger is open to an external drive.

The largest coordinate extent at launch including P and beta is at most
42 for all four cases. Each full tick grows the Chebyshev support by at
most one (forward curl followed by backward dual includes diagonals).
42+240+2=284 < 288. Even the two-cell collars of the three cuts are
interior. Require exact zero in the two outer layers at every slice
including both controls' initial and final fields and sources (moving
and stationary). A centred working box with half-size 42+t+3 and zero
extension is equivalent. Check its two layers too if used. The speed
1/2 estimate below is never used to exclude images.

Require exact continuity, Gauss (div E=rho+beta), zero curl P, total
mobile charge q, neutrality, zero net b, integer state, the update law,
and no mobile charge, net charge or incident J on either annulus including
the cuts. Check through all steps. On every cut use all 8R edges of faces
[-R,R)^2 with outward signs E,N,W,S = +,-,-,+. The two disjoint annuli
are differences of nested squares at R=22,30,38. For every pair check

    I_inner - I_outer = H_ann(end)-H_ann(start) + W_ann

for raw and static-subtracted readings. Work must be exactly zero, a
construction check. Use independent endpoint storage and signed boundary
sums. Never subtract two large projected quantities to infer physical work.

## Forecasts and decision

Score transitions 161..240 inclusive, four complete periods with stored
energy endpoints 160 and 240. The outer corner distance is about 54
cells. This gives the main wave time to cross the cuts before scoring.
Use the same intervals at all radii. I is the integrated signed flux
using e and physical b'. Also print raw totals. No clipping. All tests
are conjunctive and inclusive except explicit strict inequalities.

1. At each moving load and radius each of four integrated e side sums
   must be strictly positive, I > q²/1000, and the raw total positive.
   Require both 40-tick half sums A (first) and B (last) positive, with
   |B-A| <= 0.025 energy units AND |B-A| <= 0.04 A. This challenges
   persistent output independently of an 80-tick total.
2. For every moving load and all three radius pairs, require
   |I_inner-I_outer| <= 0.025 energy units AND <= 0.025 I_inner.
   The latter allows two mean inner tick energies of storage drift in
   80 ticks. The absolute cap limits larger loads independently. Exact
   comparisons use neither a tolerance sum nor a denominator floor.
3. On every moving cut at each cardinal axis use the shared b' at the
   single crossing with tangential lower index 0 (y=0 east and west,
   x=0 north and south). Subtract that edge's own 80-sample mean from
   each time series. Require nonzero variance and >=0.90 of the squared
   norm in the span of repeated c and its five-tick shift, using the
   sum of squared dot products divided by template norm squared and
   data norm squared. The integer templates are orthogonal, of equal
   norm. This is a fixed near-sinusoidal shape test.
4. For each axis of both adjacent pairs and each moving load predict
   an outward delay of 16 ticks for eight cells. The free Yee mode has
   sin²(omega/2)=(sin²(kx/2)+sin²(ky/2))/4. Its long-wave speed is 1/2,
   and an axial period-20 mode has k=2 asin(2 sin(pi/20)). Compare outer
   t=161..240 to inner t=145..224, also to simultaneous inner 161..240.
   Centre each series by its own mean. For vectors x,y define agreement
   S=2 dot(x,y)/(dot(x,x)+dot(y,y)). Require nonzero norms, S_delayed
   >=0.85 AND S_simultaneous <=0.65. Allow attenuation and dispersion.
   This tests phase modulo the drive period, not unique first arrival.
5. Require the stationary q=4 charge to have nonzero initial electric
   energy, nonzero P on all detector edges, E=P, b=J=0 throughout and
   exactly zero raw and corrected outward flux on every side at each
   tick. Zero here has an exact reference. For homogeneity alone require
   I(q)/q² = I(4)/16 exactly for every moving q,R. No rescaled receptors.

The main physical claim is finite-distance outward transport with a
repeatable period and propagation phase. An energy or half-window miss
would indicate appreciable storage, startup contamination or weak output
on these scales. A template or phase miss would reject the proposed
coherent travelling signal at these probes even if energy moves out.
A null, identity, support or scaling miss undermines the measurement
itself. None of these outcomes settles radiation at infinity, uniquely
acceleration-induced power, a continuum law, feedback or damping.

Report every gate, the extremes and locations of any misses, and the
registration hash. Exercise miniature or synthetic tests separately,
including at least eight isolated behavioural changes with unified diffs
and actual failing tests. Those checks never substitute another full run.
