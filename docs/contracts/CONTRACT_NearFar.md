# XB-14 | Weak charge and local boundaries for the massive walker

[Registration](../../runs/2026-12-28_near_far_REGISTRATION.md) ·
[Rule](../../src/simtheory/contracts/near_far.py) ·
[Run](../../runs/2026-12-28_near_far.md)

This extension leaves [XB-13](CONTRACT_MassiveWalker_v0.1.md) unchanged.
It varies physical charge at fixed launch energy, adds a magnetic wall and
accounts for energy and impulse transferred to a local absorber. The
packet remains confined to the same three sites. The observer never
sets the current, the internal energy or the boundary coefficients.

## Units and state

Set g=1/256, Q=4 or 8, q=g/Q. Use q units for E, B, charge and current,
and q² units for energies and doubled momenta. The exact array denominator
is the squared spinor norm D. The energy denominator is 4D² and the
impulse denominator D². The magnetic source register has denominator D.
There is no floating-point state in the rule. An integer change of common
scale is only a representation choice. All physically relevant ratios
can be calculated from local rational values.

Start with XB-13's (2,0,1,-1), D=8, cold fields and fixed neutralizing
background. The initial mechanical balance is k=Q². Powered starts with
a separate Q² supply. All other accounts start at zero. For prepared
states at t<216 apply the following local passes.

1. Round 256 k/Q² to nearest integer h, halves up. Use the XB-13 two-port
   rotation with n=11 and this h on both pairs. Deposit J=p'-p at the
   pivot, p=(b²,2d²)/D. Neutral sets both charges and J to zero. Packet
   momentum still uses the actual transfer. Let m=D'/D. In an absorbing
   box multiply all four new amplitudes by 8 and m by 64, so m is divisible
   by 256. The new probabilities and their transfers are unchanged.
2. On every face compute CE from the surrounding links using XB-13
   orientation. Set z=B-CE/8 and delta=(a-1)z. Apply B*=B+delta.
   On this face deposit heat 2(1-a²)z² and doubled impulse
   -4 delta (R_x E_y,-R_y E_x) in the immobile boundary, R_i=I+T_i.
   Record delta in the magnetic source register. These are local
   exchanges. Global sums only audit them.
3. Advance B'=B*-CE/4, then E'=E+C*B'-J. The pivot takes
   W=J·(E+E')/2. Add W to k in live mode or to supply in powered mode.
   Reject any overdraw before commit. Other sites need no pivot read.
4. Apply the XB-13 Lorentz receipt using old E and rho, new B' and J.
   Packet momentum is 2 Q² (p'-p) including in neutral mode. The guide
   takes the signed Lorentz impulse minus the packet momentum change.
   No guide displacement or guide work occurs. Freeze both arrays.

The supports of the charged links and background coincide initially.
At step one J=(1,-11)/244, B'=0, E'=-J there and H'=1/976. The
live balance is Q²-1/976. After any prior live debit h first leaves
256 only when the cumulative signed loss is **strictly greater**
than Q²/512. Equality rounds back up. Consequently smaller charge
can produce positive emission with no bin change during a finite test.

## Local wall and absorber

Use a square of faces [-W,W)² with W=128 (primary, powered) or 36
(mirror, taper and neutral). For lower-left index (x,y), write
d=max(|x+1/2|,|y+1/2|)-1/2. The face coefficient is one inside
except in the absorbing case for 16<=d<36. There use
a=1-ceil((d-15)²/25)/32. At d=W set a=-1. Then B'=-B, so a cold
wall stays at zero even with a nonzero tangential electric field.
No magnetic field reaches the next face. Retain the shared electric
links and two blank exterior guard rings. The stored side is 2W+7.
The outer periodic array indexing touches only zeros across its seam.
The wall is a magnetic reflector with no work. The absorber dissipates
energy before the same wall. Neither boundary is an infinite-domain
radiation condition.

For example a single tangential E_y=16 on the left edge of a face at
d=28 has CE=-16 there. Starting at B=0 gives z=2, a=25/32, and
B'=57/16. At the mirror the same isolated input instead gives B'=0.
The electric update remains a curl plus the two source transfers, so
neither damping nor reflection injects electric charge.

## Audits

At fixed E the magnetic and mixed part of the shadow is
2(B-CE/8)²-(CE)²/32. Multiplying z by a transfers precisely the
nonnegative heat booked above. The prepass change of field impulse
follows by linearity in B. The following vacuum step changes H by -W
and field impulse by minus the sum of the Lorentz receipts. Therefore
k+supply+H+heat stays at its launch value. Packet, field, guide and
boundary doubled impulses sum to zero. The sum of B equals the cumulative
sum of delta. In vacuum the latter vanishes. The absorbing prepass is
an explicit model of magnetic loss and can change that sum.

All cuts lie inside the undamped region. Use the signed XB-13 boundary
product and split each shared electric link in half. At every tick,
H_inside(R)+fluence_from_cold(R)=H+heat. The difference of cumulative
signed fluxes through nested cuts equals the energy between them.
This identity allows flux of either sign. Every 36 ticks recompute the
whole-grid staggered shadow and field impulse directly. The remaining
checks, including per-cut balance, run each tick. No heat or current
is inferred from a global conservation deficit.

At unit maximum stencil speed a signal from the source must cover at
least 2W-R-4 indices to visit the wall and affect a primary cut. At the
largest cut this bound is 228 ticks, beyond the 216-step run. Exact
causal isolation here is stronger than an estimate using group velocity.
The smaller boxes deliberately allow returns. Use the large live case
as a reference when judging their late-time distortion.
