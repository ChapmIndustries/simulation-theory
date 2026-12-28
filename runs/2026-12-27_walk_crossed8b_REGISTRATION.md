# XB-8b | How fast does the crossed-field drift approach −1/8?

GD, 2026-12-27. Base f86e8c2043e01327e27598da114368f10250e0ab.
Write, hash and locally commit this plan before preparing any packet or
executing any trial, test, mutant or replay. Pin it in the runner. No pilot,
fit to new data, dropping a coarse row, or second attempt at the forecast.
The XB-8 note and Gemini TI review are known in advance. Prior art includes
Arnault and Debbasch, Phys. Rev. A 93, 052301 (2016), arXiv:1508.00038.
The question here is quantitative error in a particular integer walk.

## Design

Use the unchanged Crossed rule 0x52500007 with 256 counts per turn,
Ex=4e, Bz=b, beta=2 pi b/256, epsilon=beta/8, r=e/b=1/8,
and fixed background, no feedback. Only L=4,8,16,32 are admitted.
Use centred integer coordinates. The diagonal b=256/L is a finite
weakening of the flux, not a fixed physical volume limit. It gives
beta=2 pi/L and l_B=1/sqrt(beta) in cells. Even at L=32 the field is
finite. L=4 is a deliberately severe test, retained throughout.

| b | e | L (first is diagonal for powers of two) | matched w | scale s |
|---:|---:|---|---:|---|
|64|8|4,8,16,32|10|1|
|32|4|8,16,32|14|1|
|24|3|32|16|1|
|16|2|16,32|20|1|
|8|1|32|28|1|
|16|2|16|20|4/5,5/4|

Use every listed L and s. Run each s=1 history through tick 168.
Read both matched w and common w=28 on it (once if equal). At L=b=16
also read w=16 and 24 on the s=1 history. Run the two different widths
through tick 120, read w=20. No optimizing the window. The matched w
approximate 2 pi / [(sqrt(3)-1) sqrt(beta/2)], rounded to even ticks.
This gives two four-point series, diagonal and fixed L=32, each with
two window policies. Use b=24 as an extra interior check outside the
doubling slopes. At fixed b compare the different boxes with identical
packet coordinates and w. At L=b=16 vary only s or only w relative to
s=1,w=20. Print signed changes of both velocities, also for box pairs
relative to the smallest box (matched w). All controls are paired
sensitivities, not independent replications.

For rho=X²+Y² set a=floor(2^20 exp(−beta rho/(4 s²))) inside
b² rho < 128² and zero elsewhere. Use the same open disk at every
box for that b, so widening the box adds zero padding to the scalar
seed. The stream can still wrap on the smallest box. This is a nominal
Gaussian amplitude width s l_B in the convention exp(−rho/(4 sigma²)).
Report actual scalar RMS radius sqrt(sum rho a² / sum a²). Coarse
sampling, the disk, level mixing and integer truncation matter.

Use f=a z^(bXY/2), z=exp(2 pi i/256), M=10^6, h0=M f,
h1=m (X−iY) f, i=z^64. For j=0,1 let u_j=(2j+1) beta/2,
c_j=sum_{k=0..10} (−u_j)^k/(2k)!, d_j=sqrt(1−c_j²).
These approximate low-field phases sqrt(u_j). Round M c_j, M d_j
separately to nearest integers to form complex l_j. Round
M sqrt(beta/2) d_0/d_1 likewise for m. Use ties to even, Decimal
precision 60 and pi=3.14159265358979323846264338327950288419716939937510.
These integers define the launch, not an eigenstate claim. In gauge A
prepare sum_j [M V h_j − l_j S_0 V h_j], V copies to four slots and
S_0 is the production reversing stream. B starts from the exact frame
image. Propagate both with Crossed.step independently.

## Readout and prediction

Use the XB-8 integrated arrival currents (W−E,S−N) from tick 1 and the
same two-box centres of cumulative displacement P starting at zero.
M_j averages P(2wj+u+v) over u,v=0..w−1. Use V=(M_2−M_0)/(4w).
Apply identical linear weights to every term. These weights on the
hop currents are nonnegative and sum to one. No wrapped position fit.

Use C_t=<psi_t,T_t psi_t>, T_t f=z^(−et) f(X−1,Y) in A, C'=C_{t+1}.
Kp is the sum of corresponding N and S overlaps just after the coin,
H half the difference N minus S of squared (1−T_t) gradients. Angle
brackets below mean the centre weights. The XB-8 translation identity
gives a signed relative error split in five pieces, with R=sin(epsilon)/
(r sin(beta)) and delta=(Vy+r)/r.

    delta = S + A + D + T + B
    S = 1−R
    A = R(1−<Re C'>) + <H>/r
    D = −<Im C'−Im C_t>/(r sin beta)
    T = (1−cos epsilon)<Im C'>/(r sin beta)
    B = −(1−cos beta)<Im Kp>/(r sin beta)

Record coherence loss and H/r separately. D is the finite endpoint
contribution. Print it even if dominant. A small sum is insufficient
evidence for the separate terms. No measured quantity sets a pass band.

**Prospective finite-range model.** S=−(1−r²) beta²/6+O(beta^4).
A covariant difference on this packet has scale 1/l_B=sqrt(beta).
Test |<Im C'>| <= sqrt(beta)/2 and |<Im Kp>| <= r sqrt(beta)/2.
The latter assumes a small mean vertical imbalance after averaging.
The respective prefactors tend to r beta/2 and beta/(2r), giving
order beta^(3/2) for T and B. Coherence loss and H can each be
first order in beta. Test their leading cancellation with |A| <= beta²/4.
Assume the filter keeps |D| <= beta^(3/2)/5. This last assumption is
especially risky. A finite number of nominal orbits could leave a
nonvanishing boundary contribution. These dimensionless constants are
hypotheses informed by XB-8, not rigorous operator bounds. For example
its two r=1/8 rows had |D| near 0.015 and |A| below 0.03.

At **each** matched s=1 point predict |delta| inside the following
envelope, also requiring each of |A|, |D|, |T| and |B| inside its own
summand. Report the numerical limits. This uses exact trigonometric
prefactors even on the coarsest grid.

    a=beta²/4, d=beta^(3/2)/5
    t=(1−cos epsilon) sqrt(beta)/(2r sin beta)
    v=(1−cos beta) sqrt(beta)/(2 sin beta)
    E=|1−R| + a+d+t+v
    |delta| <= min(E, 1/3, beta^(3/2)/2)

The last two caps require a useful net prediction even where the triangle
bound is vacuous. This test concerns transverse drift. Report Vx without
a parallel-velocity gate. Other windows and widths are diagnostics.

**Rate test.** Predict |delta| proportional to beta^(3/2), hence L^(-3/2)
on the diagonal, if the imaginary terms or D lead without further
cancellation. Require strict decrease at all three doublings and a
log-log least squares slope p in [1,2] on each matched series. Order
by q=256/b=4,8,16,32, use x=log2(q/4), y=log2(|delta|), p=−slope.
Equivalently 2^(10p)=err4³ err8 / (err16 err32³). Print adjacent
log2 ratios too. A zero or unresolved error fails the rate gate.
Repeat this analysis descriptively at common w and for |delta−D| in
both policies. Neither can rescue a failed raw rate. These are finite
deterministic contrasts, not a continuum proof or a statistical fit.

## No magnetic field, direct electric acceleration

Use L=8, b=0, e=+1,−1,0, 512 hops each. Set kx=pi/4, ky=pi/2.
At launch use f=z^(32X+64Y), V as above. Prepare
2^30 V f − l S_0 V f with l obtained by separately rounding
2^30 times (1+i sqrt(7))/sqrt(8). This plane wave breaks reflection
symmetry. For a fixed instantaneous k, V f and S V f span a two-mode
sector with cos omega=(cos k+cos ky)/2. The launch approximates the
positive eigenphase. Under the drive k_t=kx+epsilon t where here
epsilon=2 pi e/256. Translation invariance conserves canonical kx.
Thus the measured covariant C_t must be z^(−32−et), with first return
T_B=256/gcd(256,|e|)=256 for either drive. Check real and imaginary
parts on **all** slices, including two returns and no earlier one.
The undriven signal stays fixed. A phase check alone reads the clock.

Independently measure Jx(t+1) from actual arrival probabilities.
Adiabatic transport predicts −d omega/dk = −sin k_t/sqrt(4−cos² k_t).
Test the entire trace against this curve within 0.05 cell/tick
(about two drive increments for a gap of at least pi/3) and the static
case within 2^−25. Predict opposite initial changes after 32 ticks,
Jx(33)−Jx(1) < −0.08 for +1 and > 0.25 for −1. Estimate a current
period without the clock by minimizing sum_{i=1..192}(Jx(i+h)−Jx(i))²
over integer h=128..320, smallest h on ties. Require 254..258 and
maximum |Jx(i+256)−Jx(i)| <= 0.06 for i=1..256 in both driven runs.
Print samples, extrema and lag results. Band mixing need not produce
exact current or state periodicity. No period fit for the static case.

## Integrity and decision

Use integer coefficients, raw divisor 2 per step, XB-8 integer root
enclosures and fixed-point units F=2^100. Check link loops, exact
gauge conversion, coefficient trace times 4 per hop, launch conditioning
as in XB-8, physical norm and magnetic five-term residual at every
applicable slice (<=2^−60). For b=0 the gauges coincide, so use A alone.
Require each component of the Bloch overlap within 2^−60. Allow inward
guard 2^−70 for measured bounds, including comparisons of first returns.
Use the same guard for errors entering slope bounds, testing the product
inequalities conservatively. Fixed-precision logs are for display only.
Require a resolved lag minimum against every competitor outside the pass
interval. Use a 2^−57 guard for sums of 192 squared differences.

Overall scientific PASS requires integrity, matched component and net
envelopes, both matched raw rates and all electric gates. Show every
failed condition. No replacement by a corrected curve. Complete the
runner with exit zero if all records were produced, even for scientific
FAIL. Structural faults abort. Separately require focused tests and
at least 12 behavioural mutants with passing clean probes and no
exception-only kills. Use one core, under 1800 seconds for the new
experiment. Preserve all old files and audit frozen outputs separately.
No external hardware, remote change or old record rewrite.
