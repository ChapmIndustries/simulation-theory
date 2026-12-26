# BE-1 | How long does a standing wave take to repeat?

Explorer lesson 12 · local registration · 26 December 2026
Brief 8437c89ee19085b954f6c43b6bc7fe2aa03603f6
Base cf13eee70c63ff080d4a11c98630e65344330bac

Freeze the UTF-8 file with a final LF and record its SHA-256 before
running the model, generator, tests, browser or mutation checks.
The [published results](2026-12-26_walk_plasma4.md) are known. This
is a reproduction with additional density checks and a teaching
exercise. It cannot measure learning or establish a law of nature.

## What to predict

Keep the mean walk density at n=9/64. Select each fully connected
[XB-4](2026-12-26_walk_plasma4_REGISTRATION.md) history once, with
p=44, unit frames, m=0,1,2,3 and ticks 0 through 136 inclusive.
Compare each ripple to the flat start. For the flat start compare
to one ripple. The question always asks about the selected period.

1. Expect P₁ > P₀ > P₂ > P₃. The first ripple takes slightly longer.
   Predict 3,3,3,4 timed maxima and 37.50,37.80,35.93,28.96 ticks
   respectively to the nearest hundredth, half up. Require the XB-4
   restoration gates for all four full rows. The slow tangent has
   cos ω = (C + √(2−C²−A))/2, with C=cos(2πm/32), A=(355/904)n(1+C)/2.
   It motivates the ordering. It supplies no samples to either replay.
2. The uniform run changes field but keeps the walk density 9/64 at
   every site. All runs keep this density through tick 1. At tick 2
   each nonzero mode has both a surplus and a deficit in the plotted
   density. On every tick the unrounded mobile total is 32n. A flat
   density need not mean zero current.

## Reproduce the numbers

Use [RationalPhaseWalk v0.2](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.2.md)
in its periodic longitudinal sector r=(x−y) mod 32. The edge pulse
w[r] is the nearest integer to 2³⁰ cos(2πm(r+½)/32). Set X=w, V=0,
B=2⁴⁴ and ψ=iʳ(1,−i,1,−i). The other direction of each edge array
is the negative of the preceding x edge. The magnetic field stays zero.

Take H=V−355X, a=nearest-even(3¹⁷H/(1808B)). For the 12 balanced
ternary digits d, least significant first, multiply (R²+1−2d²,2Rd)
as complex numbers with R=3¹⁷ down through 3⁶. The common denominator
is D=∏(R²+1), f=2D². Mix channel pairs by sum and difference at
the sender and transport through the appropriate link or its conjugate.
In order E,N,W,S the senders are r−1,r+1,r+1,r−1. With arrival
weights u=|ψ′|² and g=9·2³⁶ use J[r]=g(u_E[r+1]−u_W[r]),
ρ[r]=g∑u[r], X′=fX−J, V′=fH, B′=fB. Require exact local continuity
ρ′[r]−fρ[r]+2(J[r]−J[r−1])=0, where J is the arrival current.
The law uses only adjacent sites. Global sums and filters are observers.

Use experiments/walk_plasma4.py measure outputs for field and current.
Revisit launch and step for the actual walk density. Check state roots
against the same run. Compare JS to Python on floor(2⁶² times each of
X/B, ρ/B−n and J/B), using incoming J only for ticks 1..136. Use
integers throughout the evolution and exact ratios for timing. Convert
only bounded display samples and drawing coordinates for the screen.

For field samples F form z[t]=∑w[r]F[t,r] and
y[t]=∑ⱼ binom(16,j)(z[t+j−7]−z[t+j−9]), j=0..16, t=9..127.
For consecutive a=y[t]>0 and b=y[t+1]≤0 use t+a/(a−b). With at least
two such times P=(last−first)/(count−1). Otherwise no period exists.
Use exact cross products to compare periods.

## Pass gates

- Pin this file and check the XB-4 registration. Regenerate identical
  fixture bytes in read-only mode. Require 17,536 field and 17,536
  density integers, 17,408 current integers and four reduced period
  fractions to agree exactly. Check explicit raw states at five sites
  at ticks 0,1,2,4 and whole-slice digests at 0,1,2,4,16,136.
- Require clean Node tests and at least 16 distinct single-edit JS
  mutants caught by named behavioral assertions. A load or runtime
  error, skip, timeout, checksum or stale embedding cannot count.
- Check the single offline HTML file in Chromium. Require a choice
  before reveal, correct and incorrect feedback, all four modes,
  field and density geometry against Python, stepping, seeking, play,
  pause on exit, reset, keyboard use, mobile fit and quiz navigation.
  Require lessons 8–11 and the quiz browser check too, with 39 items,
  all 156 choices and restart. Retain the existing question payloads.
  Require embedding --check, CI coverage and teacher guidance.
- Record misses as misses. This exercise covers four finite standing
  waves only. It does not measure propagation speed. No hardware use
  or changes to earlier registrations, transcripts or contracts.
