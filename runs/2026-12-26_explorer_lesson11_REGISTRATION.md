# AE-1 | Can the walk make its own rhythm?

Explorer 11 · local registration · 2026-12-26
Brief b2d3432091a336c635bd5caf11f795d4aa252cc3
Base fb12df0a005284cd353db5a992cd7148b448b2d1

Freeze these UTF-8 bytes (LF, including the last line) with SHA-256
before executing the model, generators, tests, mutants or browser.
The published XB-3 results are known. This is a reproducibility and
teaching check. It makes no new claim about nature or learning outcomes.

## What should happen

Use the base row of [XB-3](2026-12-26_walk_plasma3_REGISTRATION.md)
and [RationalPhaseWalk v0.1](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.1.md).
Start nine fresh histories on the periodic 4 by 4 carrier i^(x−y).
Use Q=2^30, p=17, s=1,2,3 and density n=s²/64. For each s run
full coupling, feedback off and phase transport off through tick 1024.
Use the same first 256 steps in the interactive graph. Select a
different entire run when a switch changes, keeping the cursor tick.

At rest the origin has (1,−i,1,−i), L=U=1, V=W=I=0.
B=2^(p+t)L², E=U/B, E₀=2^−17. Set h=V−355U (h=V for phase
off). Round Qh/(904B) to nearest even a. Use b=4Q²−a², c=4Qa,
D=4Q²+a², f=2D², L′=DL, V′=fh, B′=fB. Mix the two channel pairs
by sum and difference. For E,N,W,S take the adjacent sender factors
−i,i,i,−i respectively and the numerators b+ic,b−ic,b−ic,b+ic.
From squared arriving weights let dx=east−west, m=their four-way sum,
v=dx/m and j=512s²dx. The applied source A is j except for feedback
off where A=0. Expect U′=fU−A, W′=f²W+(fU+U′)A, I′=−j.
Check norm m=B′/2^15, opposite currents, W′+U′²=(B′/2^17)²
and the support account exactly. Use no distant reads or float state.

1. Tick 1 has a=−3217 and v=0 with transport on. Tick 2 has
   v=−bc/D²>0 using the first link. E falls only in the full run.
   In both controls E=E₀ on every tick, with zero downward crossings
   and no period. Only phase off keeps the velocity identically zero.
2. For E(t)>0 and E(t+1)≤0 interpolate t+F/(F−U′), F=fU.
   Take T=(last−first)/(count−1), with no period for fewer than
   two crossings. Expect respectively 9,18,28 downward crossings
   and 113.3,56.5,37.5 ticks rounded to tenths (half up) over 1024
   steps. The 256-step graph should yield the same rounded tenths.
   The slow branch obeys 4 sin²(ω/2) cos(ω)=(355/904)n/2 in
   the smooth tangent. For small ω this suggests T proportional to
   1/√n. Require T₁>T₂>T₃ and |s Tₛ−T₁| ≤ T₁/100 in the full
   records. This three-point comparison cannot establish a limit.
3. Test the phase offset without assuming ideal sinusoids. In each
   connected run, take the first sample on or below zero after the
   first positive E. Its tick must be within two ticks of T/4, with
   positive v at least 80% of peak |v| in ticks 0..64. At the first
   return across zero from below, require negative v. Use exact
   rational comparisons. A field and velocity peaking together would
   fail the first of these velocity checks.

## Gates for a local pass

- Generate from production Python. Node starts independently, checks
  exact snapshots at 0,1,2,4,16 and matches the full ordered integer
  record by SHA-256 per history, including genesis. Include t,a,L,B,
  U,V,W,I and all eight amplitude components. Match the exact unreduced
  mean interval pair by digest where defined. Compare all 257 graph
  points per case as floor(10^6 E/E₀), floor(10^9 v). No tolerance
  on integers, fractions or digests. Read-only regeneration must pass.
- Clean Node tests pass. Kill at least 15 distinct single changes in
  the actual JS with named behavioral assertion failures. Exclude
  syntax errors, crashes, timeouts, skips and stale-embedding checks.
- Open a lone offline HTML file in Chromium. Require prediction before
  reveal, both outcomes, all nine histories, actual trace geometry and
  readouts, period and control labels, stepping, play, pause on exit,
  keyboard, reset, navigation and fit at 360 px. No network dependency
  or page errors. Require lessons 9 and 10, all four choices of each of
  36 quiz items, restart and embedding --check. Keep existing quiz
  sources and embedded data byte-identical. Add CI steps and a guide.
- Record local results, fixes and limitations. Leave prior records,
  contracts and registrations unchanged. No hardware work.
