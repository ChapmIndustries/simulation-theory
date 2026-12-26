# YE-1 | The walker that changes its own odds

Local pre-run plan for Explorer lesson 9, 2026-12-26 relay.
Base 656009b4ee4cd12c35842ea6a2c74425df415f97. Record the SHA-256
of these UTF-8 bytes including final LF before building fixtures or
running trials. Prior results are known. This is an implementation
check of CoupledBlock v0.2 and v0.3, with no new physics inference.

## Fixed schedules and predictions

Use periodic x-fastest grids, zero temporal gauge, the plasma ruleset
and zero unspecified data. E, N, W, S denote the four walk channels.
At a site w is the sum of their squared Gaussian magnitudes. Use
k = K / 2^m for m mixes, with the sign of each species in v0.3.
Each layer advances one tick. Reject nonintegral k and any old electric
component not divisible by four. Use A' = A − E/4 mod 4 and B' = B − CE/4,
where CE = Ey_R − Ey − Ex_U + Ex. Rotate a hop by i^(q A') with the
opposite exponent on reverse edges. From arrivals gather
Jx = k (w_E(R) − w_W), Jy = k (w_N(U) − w_S) for each walk and sum.
Using actual electron grants F, set E' = E + (B' − B'_D, B'_L − B') + F − J.

1. **Two detectors.** WA-1 strips on 5 × 5 at equal initial ion and
   electron densities 0 and 2^32, each with q=+1 and K=0 or 8. Start W=2
   along x=0 and S=1 along y=0, with fixed compensator −K w₀. Stream,
   reverse all directions and stream, mix then stream, stream. After one
   tick Ex=4K at x=4 and Ey=K at y=4, zero elsewhere. At the origin on
   tick 2 expect (E,N)=(2,b), b=+1 if K=0 and −1 otherwise. The third
   tick gives ((2+b)^2,(2−b)^2) / (2·25) at (1,0) and (0,1). Require
   (9,1)/50 one-way and (1,9)/50 two-way, 40/50 elsewhere in each.
   On tick 4 require B(0,0)=0 and −11 respectively.
2. **Turning packets.** Use the original XA-1 33 × 33 vacuum, K=4^12.
   Both signs start with unit east channels at (13,16). On every layer
   swap E and W only at (16,16) for sign s = −1, +1, or neither (s=0).
   Both sources stay active. The turn begins at τ=3. Expect Ex=sK at
   (15,16) and (16,16) on tick 4. For d=0..11 in both columns, require
   B at y=16+d and 15−d zero before t=5+d, then respectively
   −s K/4^(d+1) and +s K/4^(d+1). Require Ex one row north of the
   north sample to equal its negative at arrival. The minus turn thus
   gives +256, +64, +16, +4, +1 on rows 23..27 at ticks 12..16.
   Require zero E and B throughout the straight control. Stop at 16.
3. **Precision witness.** On 3 × 4 vacuum use v0.2 with q=+1, K=4,
   constant Ax=1, Ay=3, W=a=2^27+1 and S=i at (0,0). Stream once.
   Expect W=−ai at (2,0), S=−1 at (0,3), Ex=4a² on the west seam
   and Ey=4 on the south seam. This exposes Number rounding and wrong
   reverse phases even when a detector probability would be unchanged.

## Gates

- Require all eight histories, 65 transitions and 73 snapshots including
  starts. Zero tolerance. Compare JS from its own genesis through its
  own successors with fixtures from the pinned Python contracts at every
  tick. Check the seven EM planes and canonical EM root, clock, links,
  all complex channels, weights, charge scales and fixed background where
  applicable. Check joint Gauss and norms. Python validates its own
  accounts. The JS scope is the local dynamics for these schedules,
  excluding the v0.3 bookkeeping accounts and joint-root codec.
- Require byte-identical fixture regeneration in read-only check mode
  and byte equality of embedded modules with tested source. A clean
  Node run must pass. Require at least eight distinct real source edits,
  each rejected by an identified Node assertion. No load or syntax error,
  timeout, missing test or skip counts. Report survivors and corrections.
- Open an isolated copy of the HTML offline in a browser. Withhold the
  outcome until a guess. Check both modes, return and detector values,
  changing field shading, front samples, reset and navigation to the light
  lab, quiz and gas. Require no lost gas history, external request, script
  error or horizontal overflow at 360 px. Keep the quiz data unchanged.
- Report failures and repairs without changing this plan. Technical
  checks do not measure what a learner retains or establish real QED.
