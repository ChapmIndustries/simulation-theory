# XB-16 | Frozen predictions for the XB-15 momentum balance

QD, 2026-12-29. Base 5c8f0ea85220430b4f74cada02fbdcf71232685d,
XB15-CIC24-R4096-M16-DRIFT-1. Hash this LF file before any trajectories,
numerical probes, tests or mutant runs. Preserve misses. No tuning.
I have read the published contract, code and XB-15 run. In particular
the cold impulse, pulse, live R=8 endpoint, release and eight transcript
hashes are public reproduction targets. Boundary histories, local stress
and the longitudinal checks below are new here.

Use the unmodified start and step for both Q=4,8 in live (221), frozen
(216), pulse (16) and neutral (216). Check every transition. Use original
hex scalar/current hashes and direct mesh audits at least at final states,
live 216 and 217 and pulse 2 and 3. No estimated exterior used as stress.
Store only integers and rational numbers for the physics. Each impulse and
momentum is in ordinary q² units, q=1/(256 Q). Signs x east and y north.
Use fixed face-anchor squares [-R,R)², R=4,6,8,10, around launch. Positive
flux means momentum added inside. Time t labels the transition ending at t.

For component i with transverse j, s=+1 for x and -1 for y, A and C
forward i and j shifts, X=old E_i, Y=old E_j, b=new B, use
p_i=2s B (1+A)E_j at each state. Use backward divergence of
S_ii=(X AX - A(Y²))/2 - 2 b Ab and S_ij=(CX)(Y+AY)/2.
The anchored source is X(1+A)div E/2 + 2s b(1+A)J_j.
Compare independently with the centre kick. The local gather minus
the anchored source should be a spatial difference. The longitudinal
witness is p integrated for the orthogonal electric projection on the
single gradient grad(delta_origin). It only measures one direction.

Predictions and scoring (all bounds inclusive, infinity norm for sizes)

1. All eight transcripts match. For all 1,338 ticks and all four boxes
   the true kick less summed source, change in enclosed field momentum
   plus source less signed surface stress, and resulting combined remainder
   vanish exactly in both components. No lattice loss. Exact zero also
   pointwise on a nontrivial wrapping periodic fixture with Gauss satisfied.
   All neutral terms zero. The full-cut integral of the gather correction
   vanishes, though the two densities can differ at individual sites.
2. For all charged rows the first nonzero net boundary impulse should be
   at t=R+2 at each cut (first arrival from B2, including one edge
   product). Predict 0.0001 <= 16^R ||flux(R+2)|| <= 0.1 in each case.
   The leading front uses the same first two strokes for both Q. This
   size band estimates two products of front fields of order 0.045/4^R
   times a path multiplicity of order R. The pulse has a different
   third stroke. Test its timing and band too.
3. At t=2 in charged rows enclosed momentum is (660,1331)/3631696.
   Predict witness (539,-5929)/7263392 and full periodic longitudinal
   x+y component 1991/3631696 by square symmetry. Test the latter also
   on a small square torus by independent exact projection. For pulse
   t=3..16 predict P=11(1,-1)/(16*122²), witness zero. For live and
   pulse, exact zero charge and gradient sector from release inclusive,
   zero kick on later steps, nonzero field and P. Never count this
   witness on top of full field momentum.
4. Live t=216, both Q, each R: enclosed momentum and cumulative net
   input each have size 0.0003 to 0.02. Instantaneous electric and
   magnetic boundary contributions each nonzero, size 0.000001 to 0.01.
   Expect nonzero witness of size 0.00001 to 0.02 at this height.
   R=8 reproduction within 0.00000001 per component (inside, cumulative)
   Q=4 (0.0055446924,0.0034909443), (0.0033173486,-0.0033951235)
   Q=8 (0.0057632938,0.0033186849), (0.0033507306,-0.0034202812).
   At live 221 expect nonzero enclosed and exterior terms at all cuts,
   with ||P|| between 0.0050 and 0.0055. A wave can still be inside.

Score each numbered group separately. A miss on a size, sign or arrival
is a failed prediction even with a perfect identity. A nonzero exact
remainder on a valid update challenges the implementation or derivation.
Check at least ten independent code mutations against focused tests.
Keep under about 5,400 CPU seconds. No fitted parameters or smoothing.
