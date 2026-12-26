# XB-1 | Does uniform walk charge have a plasma mode?

2026-12-25 · Prospective registration · CoupledBlock v0.2

Freeze the SHA-256 of this UTF-8 LF file before executing any XB trajectory,
including tests. Use dfe5e537db9f6ac7384b47ecdf3ab6af032477c1. Its predecessor
1eab575c5c71449316b01ec64369f6e5aab40d2a has the same code. Run from the
repository root with PYTHONPATH=src python experiments/walk_plasma.py.
No seeds, fits, data-dependent windows, hardware or changes to the contract.

## Question and units

Does a small, uniform polarization or current create a restoring oscillation
whose frequency rises with the density of **walk** charge? The positive
test requires a change in the walk relative to the same preparation with
the source turned off. A field integrating a free periodic current can have
a sharp line even if that field never changes the current.

Use BackreactingBlock.start and step. The periodic 4 by 4 box has the
RULESET_PLASMA codec but zero ordinary ions, electrons, momenta and magnetic
field. Begin with zero spatial links, temporal input zero. Pin the exact
negative injection charge at every site. Let W be initial raw weight per
site, K the integer units per initial weight and q the separate phase charge.
The density n here (often n0 in plasma formulas) is K W per site. The code's
walk.n0 is 16 W, and its normalized site probability is always 1/16.
The electron MASS does not enter. No extra coupling constant is adjustable.

Use the same unpermuted Hadamard on (E,N) and (W,S) each tick except in
the specified short control. Multiply both spinors at (x,y) by i^(x-y).
This wave fits the torus. Uniform refers to density and fields. A spatially
constant change of phase for each pair does not affect any crossing.
The two pairs each carry half the density. Positive and negative drift
along (1,1) cancel. Let e=(Ex-Ey)/2. The common field changes only pair
phases and is constant. In this sector Jy=-Jx. With no curl or other
current, e_t=e_(t-1)-Jx_t. Thus a uniform displacement increment is the
crossing per charge, v_t=Jx_t/n, and e changes by -n times the cumulative
displacement along x. A static translation of a uniform density is
invisible. Use a uniform initial field as a polarization offset -e_0/n
or launch the current directly. Never infer a mode from site density.

## Derivation before measurement

Write a plane wave as exp(i k.r) and its time factor as exp(-i epsilon t).
In the following calculation only, continue the link angles to real values.
In the positive pair, after the common phase is removed, one normalized
tick is U=diag(exp(-i p),exp(i p)) H, H=((1,1),(1,-1))/sqrt(2),
p=(kx-ky)/2 - q pi (Ax-Ay)/4 with A in quarter turns. The negative pair
sees -p. The link kick precedes the hop, so p_(t+1)=p_t+g e_t,
g=q pi/8. At p*=pi/2 the spinor (1,-i) has eigenvalues exp(-3i pi/4)
and exp(i pi/4) in the two pairs. Their relative phase is unobserved.

Trace and determinant give sin(epsilon)=sin(p)/sqrt(2) in the positive
pair. Choose epsilon=pi-asin(sin(p)/sqrt(2)) and epsilon-pi in the
negative pair as functions of p, omitting their opposite common drifts.
Their derivative is -cos(p)/sqrt(1+cos(p)^2). The curvature at rest is +1.
The group velocity along x after averaging the two pairs is half that
derivative. Equivalently the inverse mass along the **unit** diagonal
(1,-1)/sqrt(2) is 1/2. The static band estimate would give
4 sin^2(omega/2)=g n/2. It misses the finite response time of the coin.

For a normalized pair (a,b) use Bloch coordinates
(X,Y,Z)=(2 Re(a* b),2 Im(a* b),|a|^2-|b|^2), where * is conjugation.
The exact positive pair update is

    X' = cos(2p') Z + sin(2p') Y
    Y' = sin(2p') Z - cos(2p') Y
    Z' = X.

For the mixed symmetric runs the other pair has (-X,Y,-Z) by reflection, so v_t=Z_t/2, read after
transport. Near (0,-1,0), write delta=p-p*. To first order,

    X_(t+1) = -Z_t + 2 delta_(t+1)
    Z_(t+1) + Z_(t-1) = 2 delta_t
    delta_(t+1) - 2 delta_t + delta_(t-1) = -g n Z_t/2.

Yee uses B'=B-C E/4 and E'=E+C^T B'-J. Its transverse vacuum symbol is
4 sin^2(omega/2)=4 c^2 sum_j sin^2(k_j/2) with c=1/2. Here the modulation
wavevector is zero, distinct from the carrier, so the curl term vanishes.
For completeness, a transverse modulation exp(i k(x+y)-i omega t) has
opposite pair advection. With r=x+y define h+_t(r)=Z_EN,t(r+1) and
h-_t(r)=-Z_WS,t(r) at the two ends of the positive edge. The same
linearization with transport gives h^s_(t+1)(r+s)+h^s_(t-1)(r-s)=2 delta_t(r)
for s=+1,-1, Jx=n(h+ + h-)/4. Away from poles the field branch obeys

    4 sin^2(omega/2) - 2 sin^2(k/2)
        = g n [sec(omega-k)+sec(omega+k)]/4.

Only the uniform mode is tested. The exact discrete-time dispersion of the
**smooth linearization** there is

    4 sin^2(omega/2) cos(omega) = g n/2
    cos(omega) = (1 +/- sqrt(1-g n))/2.

The plus root gives omega ~ sqrt(pi n/16) for q=1 and g n much less
than one. The minus root tends to the free coin beat pi/2. Small phase
and spin deflections are required. Roots coalesce at n=8/pi. Above it
neither is a real oscillatory solution. Example formal low-branch values
in rad/tick at n=1/4,1,2 are 0.224873171, 0.474223513, 0.750092686.
They are theory checks only. No fractional-density runs will be reported.

## What the integer model actually permits

The continuation is a specified comparison. There is no infinitesimal phase on
Z4. For q=1 the smallest pure differential field (4,-4) kicks p by pi/2.
Even a single-component (4,0) kicks by pi/4. The minimal symmetric rest
spinors already have W=4. For T consecutive mixes the source must satisfy
2^T divides K, including when the amplitudes have common factors. A
positive-density T=32 series requires n at least 4 times 2^32 in this
rest family. No legal nonzero row here accesses the smooth stable band.

There is a stronger obstruction for the homogeneous uninterrupted schedule.
At mix r the difference Jx-Jy is (4K/2^r) Re(E* N-W* S) from the pre-mix
raw channels. A current at r can first change a link on hop r+1 and an
intensity at r+2. For r<=T-2 its difference is divisible by 16, so it adds
zero relative link phase modulo four through the last observable mixer.
The common phase cannot mix the pairs. Thus these normalized intensities
must agree with K=0 throughout a legal T-tick window. The claim assumes
homogeneity, no other matter, no routing and mixing on every tick.

## Registered rows and predictions

Set M=128, Q=M^2+1=16385. Multiply the following pairs by s i^(x-y)
at every site, s=1,2,3. The rest pair R=(M+i,1-iM) is proportional
to (1,-i). Every long preparation has W=4 Q s^2.

| Arm | EN | WS | (Ex,Ey) at injection | Purpose |
|---|---|---|---|---|
| O | R | R | (0,0) | unperturbed |
| D | R | R | (4,-4) | minimal pure polarization |
| T | (M+i,-1-iM) | (M-i,1-iM) | (0,0) | small current tilt |
| A | R | R | (4,0) | minimal projected kick, large phase response |

For every s and arm run 32 mixes for each (K,q) in (2^32,1), (0,1),
(2^32,0). The source-off K=0 keeps the probe. The phase-off q=0 retains
the source and carrier. Both break the feedback loop. All 36 series
start at tick zero. Measure t=1..32 inclusive. The density predictions
below give **fundamental angular frequencies** of v and Ex in rad/tick
for the full (2^32,1) cases. DC means constant, no oscillation.

| s | n | O and D | T | A | smooth plasma branch |
|---:|---:|---|---|---|---|
| 1 | 281492156579840 | DC | pi/2 | pi/4 | no real root |
| 2 | 1125968626319360 | DC | pi/2 | pi/4 | no real root |
| 3 | 2533429409218560 | DC | pi/2 | pi/4 | no real root |

Predict these exact repeated v words, starting with tick 1. At K=0
measure v directly as the arrived E minus W weights divided by the total
site weight, the same definition used at K>0.

- O,D give zero. In D each p is a multiple of pi/2, so the Y-axis states
  stay on that axis even as their signs may flip.
- T gives (-M/Q,0,M/Q,0) for all controls and densities. Initially
  X=-2M/Q, Z=0. At the fixed carrier modulo pi the map is X'=-Z, Z'=X.
  The largest cumulative shift is M/Q of a cell. This is an interband beat.
- A with q=1 gives (0,1/2,0,0,0,-1/2,0,0), including K=0. The initial
  field advances p by pi/4 per tick modulo pi. The spin visits +X,+Z,+Y,+Y
  then their negatives. The fundamental has a third harmonic. With q=0
  the word is zero. Treat A as a diagnostic outside small-signal theory.

For all arms reconstruct both predicted fields by subtracting n times
the running sum of v from Ex_0 and adding it to Ey_0. Thus both fields
are DC for K=0. At q=0 only T has an AC field, period four. At full
coupling the nonconstant fields have the same periods as v.

### Feedback sensitivity check F

Use the same box and carrier, with no s multiplier. Zero fields.
EN=(129,-128i), WS=(128,-129i). W=66050. Stream once without mixing,
then mix twice, all routes identity. Run (K,q)=(4,1),(0,1),(4,0).
Predict W v=(257,0,257) for (4,1) and (257,0,-257) for both controls.
The first source gives Ex=-1028, Ey=1028. At the second transport
the effective p shifts by -257 pi/2 when both couplings are on.
The initial X vanishes. The shift changes the sign of cos(2p) multiplying
Z, so the third hop reverses its interference relative to source-off.
Use the same field rule as above. No frequency inference from three hops.

## Locked decisions

1. **Integrity.** Require every scheduled step to complete, the prescribed
   clocks, mixes, q, K, initial and current norm, constant weight per site
   after accounting for 2^mixes, fixed background, joint Gauss zero,
   no ordinary particles, momentum or B, and spatially uniform E and
   crossings. Check oriented currents on every edge from arrivals, the
   field increments in both directions and A'=A-E_old/4 mod 4. Use the
   contract's exact continuity and work audits. Require identical snapshots
   and joint roots on a fresh replay of every series. A violation or error
   invalidates the experiment. Never truncate, rescale or round a step.
2. **Readout.** For each 32-sample v and Ex word separately, report DC if
   constant, else the smallest integer P from 2 to 10 such that every
   sample equals the one P later wherever both exist. This requires at
   least three cycles. Report unresolved if none matches. Use omega=2 pi/P
   exactly. No trimming, smoothing, tolerance or search for other peaks.
3. **Controls and predictions.** Require every specified sample of v, Ex
   and Ey and every long period, including DC, to match exactly. Require
   the F sign reversal. Report mismatches. If the sensitivity check or
   source-off/phase-off controls fail, do not interpret a null as evidence.
4. **Plasma signature.** Score D and T individually. To pass in an arm,
   all three full rows need a resolved nonconstant common P for v and Ex,
   v different from its matched K=0 AND q=0 traces at every density
   (at least one differing sample per comparison), and P1>P2>P3.
   Additionally require |P1-s P_s| <= s P_s/10 for s=2,3, i.e. the
   frequency ratio is within 10% of s. At least one arm must pass.
   This is a search for a density-dependent signature on these records.
   It cannot validate the inaccessible dilute limit. Predict **FAIL**.
   Report this decision separately from prediction agreement. O, A and F
   cannot rescue a failed plasma signature.

Print deterministic text including the registration digest, per-row
density and observed periods, comparisons, a digest of ordered joint
roots, control outcomes and verdicts. Record the raw LF stdout SHA-256
in the run note. Integer state and exact rational readouts only.
