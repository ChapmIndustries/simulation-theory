# XB-3 | Does a dilute walk restore its own field?

ZA · 2026-12-26 · Prospective registration · RationalPhaseWalk v0.1

Freeze these UTF-8 bytes (LF including the last newline) and record the
SHA-256 before any trajectory, including tests. The runner must verify
it. Base cc755983685a16f9915fa4a287f4bc52e915da79. This separate pilot
implements the [XB-2 proposal](2026-12-26_walk_plasma2.md). XB-1 and
XB-2 retain their verdicts. No fits, seeds, data-selected intervals,
ordinary particles, routing, external kicks or hardware.

## Fixed matrix of histories

Use the periodic 4 by 4 uniform sector. At every (x,y) inject
i^(x-y) (1,-i,1,-i) in E,N,W,S order. Fix charge per initial
weight K=s²/256, mobile density n=4K=s²/64, pinned density -n,
zero magnetic field, zero link angles, Ex=-Ey=e0=2^(-p). Run in
the following nesting order, first index slowest.

- Settings (Q,p) are base (2^30,17), fine (2^31,17), half (2^30,18).
- Densities s=1,2,3 in that order.
- Modes are full, feedback-off, phase-off in that order.

Advance all 27 histories for 1024 ticks, with an independent fresh
replay from genesis, comparing state and root at t=0 through 1024.
Hash one raw 32-byte BLAKE2b state root per matched pair, time fastest,
with SHA-256. No pooling the replays as independent measurements.

## Transition being tested

One Hadamard sum/difference on each of EN and WS per tick. Transport
one edge on the updated links. For x use g=355/904, theta' = theta-g e,
a=nearest_even(Q theta'), D=4Q²+a², R=(4Q²-a²+4Qai)/D. Use -theta
on y, conjugate on reverse edges. Reject |a|>Q/256. Keep unrounded
theta between ticks. With L0=1, L'=D L, B=2^(p+t) L², e=U/B,
theta=V/(904B), f=2D², use

    U0=1, V0=0, h=V-355 U, V'=f h, B'=f B
    dw=arriving east weight at head minus west weight at tail
    U'=f U - 2^(p-8) s² dw.

Here dw is a difference of squared integer numerators. Use the same
rule for north minus south. Require opposite currents and fields.
Feedback-off omits the current subtraction in both axes while keeping
the phase and probe. Phase-off omits the 355 U kick while retaining
the source. Read v=dw/(4·2^t L²) on the arriving slice in all modes
so Jx=n v before the feedback switch. This tests a change in walk
motion as well as a change in field.

## Prediction independent of the measured record

In the smooth small-pulse tangent, the momentum offset delta=-theta
has increment g e. For EN the two transverse coordinates are X
(normalized twice real coherence) and Z (normalized imbalance).
WS reverses the imbalance, so v=Z/2. Use **both** modes of

    delta' = delta + g e       X' = -Z + 2 delta'
    Z' = X                     e' = e - n Z'/2.

Start delta=X=Z=0 and e=e0. The coin gives Z(t+1)+Z(t-1)=2 delta(t)
while the second difference of delta is -g n Z(t)/2. Thus at angular
frequency omega, 4 sin²(omega/2) cos(omega)=g n/2, or
cos(omega)=(1 ± sqrt(1-g n))/2. The plus sign is the slow branch.
Use the following fixed XB-2 brackets for P=2 pi/omega, in ticks.

| s | n | P lower | P upper |
|---|---|---:|---:|
| 1 | 1/64 | 113.335 | 113.336 |
| 2 | 4/64 | 56.514 | 56.515 |
| 3 | 9/64 | 37.502 | 37.503 |

Expect the first x bins -3217, -6434, -1608 by setting for full and
feedback-off. The first current vanishes. With b=4Q²-a², c=4Qa,
expect v2=-bc/D²>0 in those modes. Feedback-off keeps e=e0 exactly,
even while the current responds. Phase-off keeps a=0, v=0 and e=e0.
Predict PASS on all integrity, restoration, control and stability gates.

## Decisions fixed before execution

1. Integrity is mandatory. Check parameters, clocks, carrier symmetry,
   norm and charge with the fixed background, oriented crossings, local
   continuity, Gauss, both field updates, signed midpoint field work and
   deterministic replay. Require the first-bin and first two current
   predictions above. A rejected step, mismatch or missing row invalidates
   the result. No clipping, restarted window or replacement run.
2. Restoration requires both following tests. For each of e and v,
   use all samples t=1..1024 and require sum((observed-reference)²)
   <= sum(reference²)/400 with positive reference power. Compare to
   the full tangent even for controls. Also count all downward
   crossings with e_t>0>=e_(t+1) on t=0..1023. Interpolate exactly at
   t + e_t/(e_t-e_(t+1)). Require at least seven and mean successive
   interval (last-first)/(count-1) within 1% of **both** endpoints of
   the appropriate bracket. Report no period with fewer than two.
3. At each setting all three full rows must restore, with strictly
   decreasing mean periods as s rises. Both matched controls must have
   constant e=e0 and zero crossings, hence fail restoration. Require
   phase-off zero current throughout. The full v trace must differ at
   least once from each control at each density and setting.
4. Require finite-resolution agreement. At fixed s compare every pair
   of full settings, separately in e and v, after dividing each trace
   by its own e0. Require squared difference sum <= 1/10000 of the
   corresponding unit-pulse tangent power over all 1024 samples.
   This tests stability, without assuming monotonic improvement when
   halving the pulse at fixed Q.
5. Use exact integer arithmetic. For all power tests divide by e0
   first, evolve the reference rationally and floor each normalized
   value times 2^80 by integer division. If d is a difference of
   floors, bound each squared difference above by (abs(d)+1)²
   and each squared reference below by max(abs(floor_ref)-1,0)²
   in these units. Only a certified inequality passes. A different
   floor proves distinct traces. Crossing decisions use exact ratios,
   never these floors or rounded printed periods.
6. Report growth of L, including zero-angle steps. For a declared
   8193-byte unsigned magnitude budget on L alone, predict 62 bits per
   tick through 1057 ticks at base Q and 64 through 1024 at fine Q,
   starting with one bit. Check every measured length. This is a
   storage bound. The independent link-angle guard can stop a row sooner.

Overall PASS requires every gate. Report any miss, including an invalid
run. Print deterministic LF stdout with registration and ordered roots
digests. Record its raw SHA-256 in the run note. This finite test of a
uniform rational walk cannot establish a continuum limit, an asymptotic
square-root law, or a general gauge-covariant plasma model.
