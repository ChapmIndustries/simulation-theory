# CE-2 | Why some light cannot get in

Local registration, 26 December 2026. Base 8f21374b8721f297a7c716db4b16cdb37585a63c.
Freeze these UTF-8 LF bytes and record SHA-256 before running CE.
[XB-5](2026-12-26_walk_light5.md) is known. This is a reproduction
and a prediction exercise. No learning outcome is inferred.

## Predict before looking

Select density n = s²/64, s = 2 or 3. Choose a drive taking 80 or 18
ticks per cycle. Ask whether the long wave fades away from its source
or its crests travel toward increasing stripe number. Require a choice
before showing the result. At either density predict fading for 80 and
travel for 18. At 80 expect a smaller center/edge amplitude ratio for
the denser walk. A nonzero response in the middle is compatible with
decay. These drives also differ in source layout.

Use all four full driven cases of the [XB-5 plan](2026-12-26_walk_light5_REGISTRATION.md),
in its order. Preserve its digest and gates. With C = cos k, u = 2 cos ω,
solve (u−1−C)(u²−4+4C²)+(355n/904)Cu = 0. At C = 1 use the highest
temporal root for ωp. Expect π/40 < ωp < π/9 for both s. On the
long-wave branch C > 1 below, giving length 1/(√2 acosh C) in cells,
and C < 1 above, giving k = acos C in rad/stripe. Expect lengths
near 6.42 and 3.46 cells, ratios |A12|/|A6| near 0.815 and 0.541,
and fast k near 0.464 and 0.422. Score the unrounded XB-5 gates.
Require profile RMS ≤2%, length or k error ≤2%, decay |A6|>|A12|
on 6..18 or forward amplitude >4 times reverse and positive summed
Im(conj(A_r) A_(r+1)) on 10..18. Use the periodic cosh and free
two-direction fits, respectively. Do not infer packet speed or flux.

## What to reproduce

Take p=44, unit frames, zero initial fields, r=x+y mod 24. Use the
[transverse law](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.3.md).
Advance from rest for t=1..128 with the exact XB-5 sheets(t, upper)
in pulse units. Use the old field for the kick, balanced ternary
transport, a sign on both y hops, mix at the sender, and form the
walk current from arrivals. With X = x electric numerator, y = −X,
f=2D², B'=fB, b'=f b−f curl(E_numerators)/4, update
X'_r=fX_r+b'_r−b'_(r−1)−J'_r−(B'/2^44)source_x. Physics uses
integer arithmetic and neighboring sites only. Diagnostics never feed back.

For Q=2^80 and RN nearest-even, take Y=RN(Q·2^12 X/B), including
genesis. Require independent JS BigInt evolution from the integer sheets
and parity on all raw readings. Python extracts drive channels a,b
in Q units from Y at t=1..128 by XB-5's full model-assisted temporal
regression, inverse transform and five-point smoothing. Supply these
and the XB-5 Q-scaled cosine c and sine d at tω to JS. Reconstruct
both views independently at the display scale 2^24 per 2^-12 field unit.

    raw       = RN(Y / 2^56)
    drive     = RN((a c + b d) / 2^136)
    amplitude = floor(isqrt(a² + b²) / 2^56)

The fitted drive at zero is extrapolated. Do not call it genesis data.
Require exact agreement on 12,384 raw, 12,384 reconstructed and 96
amplitude integers, early state witnesses and final slice digests.
Require byte-identical fixture regeneration, embedding check, clean
Node tests and at least 16 different single-change JS mutants detected
by named behavioral assertions. Crashes, timeouts, skips, stale embeds
or hash differences alone do not count.

Check a single offline HTML file in Chromium across all four settings,
both choices, plotted geometry and cursor data, tick controls, keyboard,
narrow layout, reset, leaving during play, independent replay and quiz
navigation. Run lesson 8–12 browser regressions and all 168 choices on
42 questions, including restart. Preserve all earlier quiz payloads.
Require teacher guidance and CI wiring. A missing gate cannot pass.
Publish failures without changing the plan. No hardware submissions.
