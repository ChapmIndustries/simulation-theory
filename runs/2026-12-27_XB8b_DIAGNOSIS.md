# XB-8b | Why a smaller field did not give a single error law

**FAIL stands.** All eight matched misses failed the same test. The
loss of coherence and the difference of north and south gradients did
not cancel to within β²/4. At seven of those points the net drift also
missed its limit. At the finest field, a different effect sets most of
the observed error. The endpoint of the averaging window contributes
1.505 of the 2.145 percentage points. The original rate argument
treated the surviving terms as if their sizes followed from one
magnetic length and one orbital period. Neither assumption suffices.

This analysis uses the [plan](2026-12-27_walk_crossed8b_REGISTRATION.md),
the unchanged [rule](../src/simtheory/contracts/walk_crossed.py) at
4ea780eb4521ae047cc98f67e29d63a30f29d300, and the published 9,251 bytes
of GD stdout, SHA-256
069035a44153d88a6e63d5fd1ddd153301c8affdc891c6af01fb51581dc238a5.
New calculations below are diagnostic. The [separate prospective
test](2026-12-27_walk_crossed8c_REGISTRATION.md) was frozen and its
numerical predictions recorded before making any of them.

## What actually missed

Let β=2πb/256, ε=2πe/256, r=ε/β=1/8. A positive δ=1+8Vy is a
shortfall relative to southward drift at 1/8 of a cell per tick.
A value above one means motion north. All entries in the next two
tables have L=32, nominal width s=1 and the matched window w. The
first table uses published readings in units of the target speed.

| b | w | δ | loss | H/r | A | β²/4 | D | S+T+B |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|64|10|1.121589|1.382668|+0.205938|1.588606|0.616850|−0.002512|−0.464505|
|32|14|0.363893|0.583901|−0.178345|0.405556|0.154213|−0.015292|−0.026372|
|24|16|0.083573|0.414344|−0.311047|0.103297|0.086745|−0.010743|−0.008981|
|16|20|0.028828|0.279707|−0.264917|0.014790|0.038553|+0.014882|−0.000844|
|8|28|0.021447|0.146085|−0.141977|0.004108|0.009638|+0.015054|+0.002286|

The 4 boxes at b=64 gave A=1.164 to 1.639 and the 3 at b=32 gave
0.406 to 0.453. All seven exceeded the 1/3 net cap as well. At b=24
the failed component was hidden by the sum. The three b=16,8 rows
passed their matched bounds. D, T and B passed their own limits in all
eleven. At b=16 on L=32 the signed A and D are nearly equal and S and B
nearly cancel. At b=8 the magnitude of B exceeds that of A, but S
removes most of B. Subtracting D would leave δ=0.006394. None of
these subtractions changes a registered score.

## The missing condition is a directional correlation

Fourier transform x in gauge A using exp(i k X). At departure time t
put p=k+εt reduced to [−π,π), and write d=0,+1,0,−1 for E,N,W,S
just after the normalized coin. A north link multiplies by exp(iβX),
so the vertical stream shifts k by βd. Horizontal phases preserve k.
The reversal assigns a distinct arrival slot to each departure.
The one-step distribution of p' is therefore the pushforward under

    p' = p + β(r+d) − 2π n,    n = floor((p + β(r+d) + π)/(2π)).

The coin preserves total mass at each k. This argument uses successive
marginals of the coherent state and makes no assumption of classical
particle paths. E below integrates post-coin channel probabilities
and the prescribed hop weights. Write Δf = E[f(p')−f(p)].

With g(p)=1−cos p and R=sin ε/(r sin β), the translation eigenvalue is
exp(−i p). Half the squared difference of a channel from its translate
is its g moment. The exact five-term decomposition becomes

    S = 1−R
    A = R E g(p') + E[d g(p)]/r
    D = Δsin(p) / (r sin β)
    T = −(1−cos ε) E sin(p') / (r sin β)
    B = (1−cos β) E[d² sin(p)] / (r sin β).

In particular B samples both vertical channels with the same sign.
Expanding the sine of p' or using the translation identity gives
δ=S+A+D+T+B. Since E d = r(δ−1), the cancellation demanded of A is

    A = (δ−S) E g + Cov(d,g)/r + R Δg.

Even a small net drift defect places no general bound of order β² on
the covariance. It matters how broad the north and south distributions
are individually. The following new Fourier measurements include the
time variation in the covariance. Tail is the weighted mass at
|p| ≥ π/2. The subscript 0 denotes the prepared spinor before hopping.

| b | magnetic length in cells | g₀ mean | E g | Tail | Cov(d,g)/r | Δg |
|---:|---:|---:|---:|---:|---:|---:|
|64|0.798|0.82995|0.88566|46.25%|+0.09825|+0.000257|
|32|1.128|0.46708|0.52586|19.66%|+0.15616|+0.000677|
|24|1.303|0.35603|0.39080|9.15%|+0.04710|+0.000344|
|16|1.596|0.24515|0.27262|2.68%|−0.00015|+0.000060|
|8|2.257|0.12674|0.14512|0.27%|+0.00003|+0.000039|

At b=64, coherence is already poor at launch. The large factor
(δ−S)E g contributes about 1.490, and the gradient actually reinforces
the loss. At b=32 the covariance supplies about 0.156 of A=0.406.
At b=24 it supplies 0.047 of 0.103, enough to take A past the cap.
At b=8 the covariance contribution is just +0.000034.
This is an accounting of dependent moments. The following balance
checks the interpretation without treating A as an independent force.

## A second balance separates phase crossings and finite endpoints

Average the increment of p itself. For the same velocities and filters,

    δ = W + P,    W = (2π/ε) E n,    P = Δp/ε
    δ−D = W + Δ[p−(β/sin β) sin p]/ε.

W is **signed** net transport through the chosen phase cut, scaled
by 2π/ε. P is the change in mean principal phase over the filtered
endpoints, divided by ε. Moving the cut redistributes these two
quantities. Their sum is invariant. W can exceed one and is distinct
from a probability, a real-space boundary crossing or a second force.
The diagnostic obtains W from outgoing bin counts and P independently
from the old and new marginals.

| L | b | w | W | P | δ |
|---:|---:|---:|---:|---:|---:|
|4|64|10|0.724147|+0.010820|0.734966|
|8|64|10|1.176817|−0.000667|1.176150|
|16|64|10|1.114506|−0.006336|1.108169|
|32|64|10|1.125850|−0.004261|1.121589|
|8|32|14|0.469392|−0.014665|0.454726|
|16|32|14|0.418875|−0.022714|0.396161|
|32|32|14|0.385979|−0.022086|0.363893|
|32|24|16|0.098474|−0.014901|0.083573|
|16|16|20|0.010995|+0.018172|0.029166|
|32|16|20|0.011185|+0.017643|0.028828|
|32|8|28|0.006692|+0.014755|0.021447|

On this natural low-momentum branch W accounts for almost the entire
coarse defect. A continuum calculation on an unbounded momentum axis
would omit it. At b=8, P supplies 69% of δ, close to the 70% carried
by the sine endpoint D. The old component and branch balances describe
the same data and must not be added to each other.

## Why the exponent argument does not follow

First consider the assumptions that would make a small-angle argument
reasonable. Suppose no phase cut is crossed, r stays fixed and the
weighted absolute moments through order four scale as β to half the
moment order. The exact cubic increment and a Taylor expansion yield

    A = E[(1+d/r)p²]/2 + β E[(r+d)p] + O(β²)
      = Δ(p³)/(6rβ) + β E[(r²−d²)p]/(2r) + O(β²)
    T+B = −β E[(r²−d²)p]/(2r) + O(β²)
    D = Δp/(rβ) − Δ(p³)/(6rβ) + O(β²).

For the second line substitute p'−p=β(r+d) in the cubic. The sine
remainder in D uses an increment of length O(β) times an O(p⁴+β⁴)
derivative remainder. S begins at −(1−r²)β²/6. Thus the apparent
β^(3/2) terms of T+B also appear with opposite sign in A, and
the cubic endpoint in A cancels one in D. A cubic moment of order
β^(3/2) changing over O(β^(−1/2)) ticks permits an O(β) term in A.
Getting A down to O(β²) needs extra cancellation. On the coarse
points the small-angle and negligible-crossing hypotheses themselves
already fail. Even where those hypotheses work, adding separate
orders does not derive a leading power for the sum.

Now consider time. For any state statistic f let Mj(f) average the
values at 2wj+u+v over u,v=0,...,w−1. Telescoping gives

    Δf = [M2(f)−M0(f)]/(4w)
    D = [M2(sin p)−M0(sin p)]/(4wr sin β).

Matched w√β is about 12.3–12.5. Endpoints differing by O(√β) permit
D of order one. The proposed D=O(β^(3/2)) would require their
difference to fall to O(β²). At fixed L=32 the observed sine differences
for b=16 and 8 are +0.05695 and +0.04112, far closer to a factor
of 1/√2 than 1/4 in this one contrast. The registered finite D limits
passed. Their success over four points supplies no scaling theorem.

For departure harmonic exp(iωt) the filter is exactly

    H = B_w² B_4w
    B_m = exp(i(m−1)ω/2) sin(mω/2) / [m sin(ω/2)].

The two short boxes come from the centres and the long box comes
from differencing the integrated current. The design aims for
ω₀=(√3−1)√(β/2), wω₀≈2π. All three factors vanish at ω=2π/w. For a
single line at ω₀+O(β^(3/2)) with O(1) tick rounding, the detuning in
wω is O(√β) and the triple zero really can yield O(β^(3/2)) transfer.
But a line c√β with a different scaled frequency generally has a
finite sinc-product limit. A fixed number of nominal orbits cannot
remove a whole spectrum.

There is direct evidence for such lines. As a retrospective diagnostic
I decomposed the original diagonal using the eight-tick moving frame
derived in the [XB-8c plan](2026-12-27_walk_crossed8c_REGISTRATION.md).
For retained |ω| < 2π/w I summed signed contributions to D by frequency
relative to ω₀. The final column subtracts the retained contributions
from the published D. Bins describe frequencies and do not assign a
particular Landau level. These are descriptive cuts.

| L | w | abs(ω)/ω₀ below 0.5 | 0.5 to below 0.85 | at least 0.85 | remainder |
|---:|---:|---:|---:|---:|---:|
|4|10|+0.002428|+0.008222|−0.000102|−0.000278|
|8|14|+0.000219|−0.008848|−0.000217|+0.000138|
|16|20|−0.000819|+0.015668|−0.000048|+0.000407|
|32|28|−0.001238|+0.015756|−0.000036|+0.000571|

The nominal-line transfer magnitudes at the last two matched points
are about 0.000031 and 0.000010. The mid-frequency band survives and
carries nearly the same signed D on both. The diagonal b=16, w=28
control also shows a limitation of truncation. Its omitted remainder
in D is −0.005044, larger in magnitude than the observed D. This old
control was outside the new experiment. There is no claim of uniform
accuracy over all windows.

## Why the two four-point slopes differ

At successive doublings the raw absolute-error slopes were

| Series | 4→8 | 8→16 | 16→32 | fitted p |
|---|---:|---:|---:|---:|
| L=256/b | 0.692681 | 3.962621 | 0.443499 | 1.925902 |
| L=32 | 1.623959 | 3.657955 | 0.426681 | 2.078374 |

The least-squares exponent is a weighted average of the three local
slopes, with weights 0.3, 0.4 and 0.3. The sharp middle change is the collapse
of the coarse branch contribution (on L=32, 0.386 to 0.011), with a
change of endpoint sign. The last interval compares two similar
endpoints. The difference of fitted slopes, +0.152472, can be
allocated exactly by applying the log weights (3,1,−1,−3)/10 to
the fixed/diagonal error ratios. The four contributions are +0.182938,
−0.032148, +0.001682 and zero. The changed coarsest box alone pushes
the estimate across two. The upper miss is therefore quite compatible
with a very shallow last interval. A larger global exponent here
does not establish faster asymptotic convergence.

## What changes with the launch, box and window

* **Box.** The scalar disk at each b is fixed across L. The shifted
  spinor can already wrap at preparation and later evolution samples
  a different set of momentum bins. At b=64 the 4→8 comparison changes
  W by +0.45267, P by −0.01149 and reverses Vy. At b=16 on 16→32,
  Vy changes by only −0.00004226. Position wrap and phase wrap are
  distinct. These paired histories do not isolate every volume effect.
* **Disk.** As a new one-factor diagnostic I omitted the open disk,
  retaining the Gaussian floor over the whole centred L=32 torus.
  For b=64,32,24,16,8 the signed matched errors became 1.120821,
  0.340188, 0.081598, 0.028689 and 0.021447. At b=32 the cutoff
  matters by 0.02370, but removing it still leaves A=0.380323 versus
  0.154213 allowed. At b=64 and 24 unmasked A remains 1.577738 and
  0.101201. All three misses survive. This control changes only the
  mask and keeps the finite torus.
* **Width.** At L=b=16, w=20 the original s=0.8,1,1.25 runs give
  δ=0.039501, 0.029166, 0.051798. W=0.023874, 0.010995,
  0.031408 while P=0.015626, 0.018172, 0.020390. Broadening or
  narrowing changes the branch term appreciably. The scalar RMS
  alone does not specify the momentum distribution after the two
  levels and reversing shift have been combined.
* **Window.** Holding that launch at s=1 and moving w from 16 to
  20 changes P from −0.022712 to +0.018172, while W moves only
  from 0.012088 to 0.010995. This explains the crossing of the target.
  On L=8, b=32 the same explanation would be incomplete. Moving
  w from 14 to 28 changes W from 0.469392 to 0.748852. The window
  also changes the average of time-dependent transport through the
  phase cut. At common w=28 the L=32 error rises from 0.005824 to
  0.021447 on the last halving of b. No alternate window rescues GD.

The asymmetric b=0 check tested phase winding and the electric current
of a plane wave. It passed in the published record. There is no
vertical magnetic bin shift there, and dividing by sin β would be
singular. It cannot validate the crossed-field cancellation or rate.

## Scope and reproducibility

The [diagnostic](../experiments/walk_crossed8c_diagnosis.py) evolves
gauge A independently in mixed (y,k) coordinates using complex128,
integer phase bins for the branch, and the same Decimal launch design.
It checks both balances on each hop. Across 25 windows and 275 published
magnetic entries, its reported maximum discrepancy is 4.9870e−9,
within the eight-decimal rounding interval. The separate frequency analysis uses
the B-frame predictor. Commands and complete outputs are in the
[run note](2026-12-27_walk_crossed8c.md) and HC handoff.

At the specified ratio, e=1 is already the smallest positive electric
count. The admitted grids end at 32. Neither a fifth doubling nor an
infinite-volume, late-time or continuum conclusion follows from this
experiment. The useful prediction here is the signed finite-window
error for a specified launch, field and box.
