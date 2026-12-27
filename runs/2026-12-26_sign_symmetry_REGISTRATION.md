# CE-1 | Which edges are partners?

Local preregistration, 26 December 2026. Base 8f21374b8721f297a7c716db4b16cdb37585a63c.
The brief and BC plan disclose the qualitative outcome, time and site.
I have not consulted the BC result table. Freeze and hash this file
before evaluating the formula, then record the exact predictions and
their hash before opening that table or evolving any histories. This
orders the work locally. It does not establish a public timestamp.

Use all 12 [XB-4](2026-12-26_walk_plasma4_REGISTRATION.md) cases, both
signs from separate starts, full 0..136 histories, x and y on r=x−y
mod 32. Use unit frames, p=44, n=9/64, and initial (w_r,−w_(r−1))
or its negative, w_r=round(2^30 cos((2r+1)mπ/32)). Recompute the
fixed background for each. Write u=J/n for velocity, distinct from
the stored phase numerator. Δ always means plus-run + minus-run
on the same oriented edge, using physical units.

## Exact predictions from the law

Let R(k) be the v0.2 complex Gaussian product at bin k divided by
D=∏(3^(2j)+1), j=6..17. Set z(l,r)=R(nearest_even(
−3^17·355·l·w_r/(1808·2^44))) for l=1,2, or 1 with phase off.
Use a_r=z(1,r), b_r=z(2,r), and * for conjugation below.

    F_r = Re[b_(r−1) b_r (a_(r−2) a_r* − a_(r−1)* a_(r+1))]
    Δu_x(3,r) = −(F_r + F_(r+1))/4
    ΔE_x(3,r) = −n Δu_x(3,r)   full, zero in either control
    Δy(3,r) = −Δx(3,r−1)        for each quantity

This is a finite exact rational prediction, denominator dividing 4D^4
for velocity. Specifically F_0=0 by reflection and
F_1=Re[b_0 b_1 (a_0 a_1* − a_0* a_2)]. At edge x0 expect strictly
positive velocity sums for m=1,2,3 in full and feedback-off, identical
across those two modes. Expect negative full field sums. All other
x0 sums at tick 3 are zero. Require both sums zero through tick 2.
No fitted constants, decimal tolerances or measured fields enter.

## Gates

Use the production v0.2 transition for comparison and an independent
integer product for the predictions. Require every exact tick-3 sum
on all 64 edges in every case. Check the BC entries at their printed
precision and distinguish rounded data from integer checks. For every
tick require oddness of E, phase coordinate and probe across partners
x(r)↔x(−1−r), y(r)↔y(1−r), and zero sums projected on each original
pulse component. Require reflected density and carrier-normalized
pair exchange. For m=1,2,3 check the alternative translations by
16,8,16. Expect same-edge E and u odd throughout m=0 and phase-off,
and E odd throughout feedback-off. Require the 12 positive root
streams concatenated in XB-4 order to have the BC digest
94d0eb348bddcc305d2491ecdb70dc2fc081f2f7c57fad15ccb8c1be3e076506.
Report any miss. A match explains the existing strict failure and
cannot reclassify it. No new XB-3 measurement or P1 decision.
