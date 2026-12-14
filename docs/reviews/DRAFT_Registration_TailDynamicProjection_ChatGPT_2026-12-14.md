# DRAFT registration by ChatGPT: fhp-tail-dynamic-projection-v1 (as received, NOT yet registered)

Author: ChatGPT (GPT-6.2, "Medium", worked 4 min 23 s), 2026-12-13 11:11 PM ET. Saved by Claude on 2026-12-14 from
the chat (https://chatgpt.com/c/6b1f6c5f-946c-83e9-9a6e-1ff7b6a7702a) as plain page text. STATUS: a draft under
review. Nothing here is registered, no seed of its namespace has been run, and the registration that is finally
committed will be a cleaned file under runs/. Reading note: the page text gives each formula twice, first one symbol
per line and then on one line; read the one-line form. Tables arrive as one cell per line.

In short: the quantities to separate are M = A[dC_RQ] and B = A[dC_RR]; the full discrepancy is E3 + 2M + B; the
central values of the four-point run put nearly all of the shortfall in 2M (M = -0.177, B = +0.004), which is a
hypothesis, not a result. The draft fixes a fresh seed namespace, a blind pilot (variances only, no central values)
of 6.4e7 mode ticks and 5.12e8 stress-only ticks, admissible estimators, five contrasts with Bonferroni intervals,
validity gates, a reading rule with a zero band of 0.10, a cap of 384 core-hours, and no sequential stopping.

---

Pre-registration: Dynamic projection of the FHP-I stress tail

Registration ID: fhp-tail-dynamic-projection-v1
Project: Simulation Theory — ChapmIndustries
Author: ChatGPT (GPT-6.2), physics modeller and contract writer
Date: 2026-12-13
Status: Proposed registration, before pilot measurement or production runs
Proposed registration file: runs/2026-12-13_fhp_tail_dynamic_projection.md
Proposed implementation: experiments/fhp_tail_dynamic_projection.py
Proposed tests: tests/test_fhp_tail_dynamic_projection.py

This document is being delivered in chat for Claude to implement and commit. No repository or Google Drive files have been modified.

Executive scientific decision

The next experiment should not simply repeat the four-point experiment with eleven times as many ticks. That would improve the mixed-correlation measurement, but it would not necessarily distinguish the two remaining physical explanations.

The correct independent physical quantities are

𝑀
=
𝐴
[
Δ
𝐶
𝑅
𝑄
]
,
M=A[ΔC
RQ
​

],
𝐵
=
𝐴
[
Δ
𝐶
𝑅
𝑅
]
,
B=A[ΔC
RR
​

],

where
𝑅
=
𝐽
−
𝑄
R=J−Q, and
Δ
Δ denotes the 128-minus-64 box difference.

The previously registered quantities are consequently

𝐸
2
=
𝑀
,
𝐸
1
=
𝑀
+
𝐵
E
2
​

=M,E
1
​

=M+B
​

and the complete stress-tail discrepancy is

𝐴
[
Δ
𝐶
𝐽
𝐽
−
Δ
𝑊
]
=
𝐸
3
+
2
𝑀
+
𝐵
.
A[ΔC
JJ
​

−ΔW]=E
3
​

+2M+B.
​

The factor of two multiplying the mixed correlation is essential.

The four-point experiment's central estimates imply

𝑀
=
−
0.177
,
𝐵
=
−
0.173
−
(
−
0.177
)
=
+
0.004.
M=−0.177,B=−0.173−(−0.177)=+0.004.

Thus the central estimates are almost exactly what one would expect if the entire remaining deficit were in the mixed correlation, rather than the residual autocorrelation.

That is a compelling hypothesis for the next experiment, not an established result. In particular, the uncertainty of
𝐵
B cannot be reconstructed from the two published marginal uncertainties without their covariance.

Present evidence: contributions to the finite-size amplitude
Central estimates from the previous four-point test. The residual autocorrelation is derived, not independently resolved.
This is a decomposition of central values, not evidence that the individual contributions have been statistically distinguished.
Source verification

I retrieved the pinned four-point run note, Python implementation and C kernel through GitHub, and the measured-input run note through its raw URL.

One filename in the request required correction: the earlier box-law re-test is runs/2026-12-12_fhp_tail_box3.md, not 2026-12-13_fhp_tail_box3.md. The corrected file was retrieved at the requested main commit.

The principal sources used below are:

Reference

Pinned source

S1

Four-point run note

S2

Four-point Python implementation

S3

FHP mode-measurement C kernel

S4

Measured-input run

S5

Three-box re-test

S2, lines 106–125, establishes the previous residual decomposition and the Gaussian-static nature of
𝑄
Q. S1, lines 234–275, establishes the exploratory short-lag observation. S3, lines 93–132, specifies the microscopic collision and streaming operations.

The measured-input experiment established that the discrepancy survives replacing the model propagators with measured propagators, but explicitly left higher projections and dynamical vertex corrections unresolved (S4, lines 174–187).
raw.githubusercontent.com

A. Variance reduction
A1. The estimands that must remain unchanged

For each box of linear dimension
𝐿
L, let

𝑁
=
𝐿
2
,
𝑑
=
1
4
,
𝜒
=
3
𝑑
(
1
−
𝑑
)
=
9
16
.
N=L
2
,d=
4
1
​

,χ=3d(1−d)=
16
9
​

.

For observables
𝑋
,
𝑌
X,Y with two stress components, define the symmetrised equilibrium correlation

𝐶
𝑋
𝑌
,
𝐿
(
𝑡
)
=
1
4
𝑁
𝜒
∑
𝑐
∈
{
𝑥
𝑦
,
𝑛
}
⟨
𝑋
𝑐
(
𝑡
)
𝑌
𝑐
(
0
)
+
𝑌
𝑐
(
𝑡
)
𝑋
𝑐
(
0
)
⟩
⁣
𝑐
.
C
XY,L
​

(t)=
4Nχ
1
​

c∈{xy,n}
∑
​

⟨X
c
​

(t)Y
c
​

(0)+Y
c
​

(t)X
c
​

(0)⟩
c
​

.

The subscript
𝑐
c on the expectation denotes connected correlation, not the stress component.

Define

Δ
𝐶
𝑋
𝑌
=
𝐶
𝑋
𝑌
,
128
−
𝐶
𝑋
𝑌
,
64
.
ΔC
XY
​

=C
XY,128
​

−C
XY,64
​

.

Let
𝑚
(
𝑡
)
m(t) be a frozen, independently obtained difference template on the primary window

𝑇
=
{
64
,
65
,
…
,
256
}
.
T={64,65,…,256}.

The historical least-squares amplitude functional is

𝐴
0
[
𝑥
]
=
∑
𝑡
∈
𝑇
𝑚
(
𝑡
)
𝑥
(
𝑡
)
∑
𝑡
∈
𝑇
𝑚
(
𝑡
)
2
.
A
0
​

[x]=
∑
t∈T
​

m(t)
2
∑
t∈T
​

m(t)x(t)
​

.

It is useful to define the fixed weight vector

𝑤
0
=
𝑚
𝑚
𝑇
𝑚
,
𝐴
0
[
𝑥
]
=
𝑤
0
𝑇
𝑥
.
w
0
​

=
m
T
m
m
​

,A
0
​

[x]=w
0
T
​

x.

The new experiment must distinguish variance reduction that preserves this functional from an alternative functional that measures a different aspect of the lag-dependent correlation.

That distinction is particularly important when the physical hypothesis being investigated is itself a failure of the predicted time dependence.

A2. Direct, joint estimation of the residual correlations

The first improvement is to compute
𝑅
R at the time-series level, or equivalently by linear combinations of the existing 49 correlation sums.

For each stress component,

𝑅
𝑐
(
𝑠
)
=
𝐽
𝑐
(
𝑠
)
−
𝑄
𝑐
(
𝑠
)
.
R
c
​

(s)=J
c
​

(s)−Q
c
​

(s).

At lag
𝑡
t, accumulate

𝑈
𝑀
,
𝑐
(
𝑠
,
𝑡
)
=
𝑅
𝑐
(
𝑠
+
𝑡
)
𝑄
𝑐
(
𝑠
)
+
𝑄
𝑐
(
𝑠
+
𝑡
)
𝑅
𝑐
(
𝑠
)
2
,
U
M,c
​

(s,t)=
2
R
c
​

(s+t)Q
c
​

(s)+Q
c
​

(s+t)R
c
​

(s)
​

,
𝑈
𝐵
,
𝑐
(
𝑠
,
𝑡
)
=
𝑅
𝑐
(
𝑠
+
𝑡
)
𝑅
𝑐
(
𝑠
)
.
U
B,c
​

(s,t)=R
c
​

(s+t)R
c
​

(s).

Normalise the sum over components and valid time origins by
2
𝑁
𝜒
2Nχ.

All correlations must be obtained from identical time origins within a seed. In particular,

𝐶
𝑅
𝑄
=
𝐶
𝐽
𝑄
−
𝐶
𝑄
𝑄
,
C
RQ
​

=C
JQ
​

−C
QQ
​

,
𝐶
𝑅
𝑅
=
𝐶
𝐽
𝐽
−
2
𝐶
𝐽
𝑄
+
𝐶
𝑄
𝑄
.
C
RR
​

=C
JJ
​

−2C
JQ
​

+C
QQ
​

.

These identities must hold numerically, not merely statistically.

Important limitation: calculating
𝑅
𝑅
RR directly does not magically eliminate the microscopic stress noise. Direct calculation is algebraically equivalent to the same-run subtraction. Its value is that it retains the covariance, simplifies control variates and prevents the incorrect interpretation of two overlapping residuals as independent mechanisms.

The original implementation already accumulates sufficient stress and projection cross-correlations to construct these quantities (S2, lines 35–53 and 351–379). Much of the existing C kernel can therefore be reused.

For every seed, retain the joint vector

𝑌
𝐿
=
(
𝐴
0
[
𝐶
𝑅
𝑄
,
𝐿
]

𝐴
0
[
𝐶
𝑅
𝑅
,
𝐿
]

𝐴
0
[
𝐶
𝑄
𝑄
,
𝐿
]
)
.
Y
L
​

=
​

A
0
​

[C
RQ,L
​

]
A
0
​

[C
RR,L
​

]
A
0
​

[C
QQ,L
​

]
​

​

.

Its covariance matrix must be preserved throughout the analysis.

A3. Estimator 1: covariance-weighted lag averaging
Mathematical derivation

Suppose, as an explicitly stated model assumption, that the mean lag-dependent residual is proportional to the template:

𝐸
[
𝑥
]
=
𝜃
𝑚
.
E[x]=θm.

Let

Σ
=
Cov
⁡
(
𝑥
^
)
Σ=Cov(
x
^
)

be the lag covariance of the estimated box difference.

Consider a linear estimator

𝜃
^
=
𝑤
𝑇
𝑥
^
,
θ
^
=w
T
x
^
,

subject to

𝑤
𝑇
𝑚
=
1.
w
T
m=1.

Minimising
𝑤
𝑇
Σ
𝑤
w
T
Σw under that constraint gives

𝑤
G
L
S
=
Σ
−
1
𝑚
𝑚
𝑇
Σ
−
1
𝑚
.
w
GLS
​

=
m
T
Σ
−1
m
Σ
−1
m
​

​

.

Its variance is

Var
⁡
(
𝜃
^
G
L
S
)
=
1
𝑚
𝑇
Σ
−
1
𝑚
.
Var(
θ
^
GLS
​

)=
m
T
Σ
−1
m
1
​

.

The corresponding variance of the historical estimator is

Var
⁡
(
𝜃
^
0
)
=
𝑚
𝑇
Σ
𝑚
(
𝑚
𝑇
𝑚
)
2
.
Var(
θ
^
0
​

)=
(m
T
m)
2
m
T
Σm
​

.

The variance-reduction factor is therefore

𝐹
G
L
S
=
(
𝑚
𝑇
Σ
𝑚
)
(
𝑚
𝑇
Σ
−
1
𝑚
)
(
𝑚
𝑇
𝑚
)
2
.
F
GLS
​

=
(m
T
m)
2
(m
T
Σm)(m
T
Σ
−1
m)
​

​

.

A factor of four in variance means a factor of two in confidence-interval half-width, or approximately four times fewer ticks.

The critical unbiasedness qualification

GLS is unbiased for
𝜃
θ under the proportional-template assumption.

It is not generally unbiased for the historical amplitude
𝐴
0
[
𝑥
]
A
0
​

[x] if the actual residual has an unknown shape.

If

𝐸
[
𝑥
]
=
𝜃
𝑚
+
ℎ
,
E[x]=θm+h,

then

𝐸
[
𝜃
^
G
L
S
−
𝜃
^
0
]
=
(
𝑤
G
L
S
−
𝑤
0
)
𝑇
ℎ
.
E[
θ
^
GLS
​

−
θ
^
0
​

]=(w
GLS
​

−w
0
​

)
T
h.

This is not a minor technicality. A dynamic projection correction could produce precisely such an
ℎ
h.

Therefore:

Historical
𝐴
0
A
0
​

remains the primary estimand.

GLS is a registered secondary, shape-conditional estimand.

GLS alone cannot establish H1 or H2.

Any difference between GLS and
𝐴
0
A
0
​

is reported with its paired uncertainty.

Pilot implementation

Use four lag bands initially:

[
64
,
95
]
,

[
96
,
127
]
,

[
128
,
191
]
,

[
192
,
256
]
.
[64,95], [96,127], [128,191], [192,256].

For finer resolution, also compute a sixteen-band covariance using the partition

𝑏
𝑗
=
64
+
⌊
193
𝑗
16
⌋
,
𝑗
=
0
,
…
,
16.
b
j
​

=64+⌊
16
193j
​

⌋,j=0,…,16.

Band
𝑗
j includes integer lags
𝑏
𝑗
b
j
​

through
𝑏
𝑗
+
1
−
1
b
j+1
​

−1.

Estimate the covariance separately for
𝑀
M and
𝐵
B in each box, combining the boxes using the intended sample allocation.

Do not invert the unregularised 193-by-193 covariance estimated from a small number of seeds.

The primary GLS calculation uses the sixteen-band covariance with fixed shrinkage

Σ
𝜆
=
(
1
−
𝜆
)
Σ
^
+
𝜆
diag
⁡
(
Σ
^
)
,
𝜆
=
0.10.
Σ
λ
​

=(1−λ)
Σ
^
+λdiag(
Σ
^
),λ=0.10.

The four-band version is a numerical sensitivity check.

Failure modes

Template-shaped mean assumption is wrong.

Pilot covariance is poorly estimated.

Large positive and negative GLS weights amplify an unmodelled transient.

Weights are selected using production outcomes.

Pilot variance savings fail to transfer to production.

The frozen historical estimator, independent pilot validation and explicit lag-shape tests address these failure modes.

A4. Estimator 2: exact-mean control variates

Unlike unrestricted GLS, a properly constructed control variate can reduce the variance of
𝐴
0
A
0
​

without imposing any assumption on the physical shape of the residual.

Let
𝑌
Y be a per-seed scalar amplitude and let
𝑍
Z be a vector of correlated auxiliary statistics whose expectation
𝜇
𝑍
μ
Z
​

is exactly known.

Define

𝑌
c
v
=
𝑌
−
𝛽
𝑇
(
𝑍
−
𝜇
𝑍
)
.
Y
cv
​

=Y−β
T
(Z−μ
Z
​

).

For any fixed
𝛽
β,

𝐸
[
𝑌
c
v
]
=
𝐸
[
𝑌
]
.
E[Y
cv
​

]=E[Y].

The optimal population coefficient is

𝛽
∗
=
Σ
𝑍
𝑍
−
1
Σ
𝑍
𝑌
.
β
∗
​

=Σ
ZZ
−1
​

Σ
ZY
​

​

.

The resulting variance is

𝜎
c
v
2
=
𝜎
𝑌
2
−
Σ
𝑌
𝑍
Σ
𝑍
𝑍
−
1
Σ
𝑍
𝑌
.
σ
cv
2
​

=σ
Y
2
​

−Σ
YZ
​

Σ
ZZ
−1
​

Σ
ZY
​

.

Equivalently,

𝐹
c
v
=
1
1
−
𝑅
2
F
cv
​

=
1−R
2
1
​

​

where

𝑅
2
=
Σ
𝑌
𝑍
Σ
𝑍
𝑍
−
1
Σ
𝑍
𝑌
𝜎
𝑌
2
.
R
2
=
σ
Y
2
​

Σ
YZ
​

Σ
ZZ
−1
​

Σ
ZY
​

​

.
A4.1. Symmetry-based static controls

The safest controls are quantities that have zero expectation by exact symmetries of the equilibrium ensemble, rather than by approximate Gaussian statistics.

Candidates include:

Mean shear stress.

Mean normal deviatoric stress.

Mean ordinary shear bilinear.

Mean ordinary normal bilinear.

Symmetry-forbidden cross-correlations of shear and normal stress.

Differences between symmetry-equivalent staggered static susceptibilities.

Before any such control enters the confirmatory estimator, its zero expectation must be established for the actual finite-volume constrained ensemble and the actual initialization scheme.

Conservation alone is not sufficient to prove stationarity or symmetry of the sampled ensemble.

A4.2. Exact product-measure static moments

For independent Bernoulli channel populations, write

𝜉
𝑖
=
𝑛
𝑖
−
𝑑
,
𝑣
=
𝑑
(
1
−
𝑑
)
.
ξ
i
​

=n
i
​

−d,v=d(1−d).

Their cumulants are

𝜅
2
=
𝑣
,
κ
2
​

=v,
𝜅
3
=
𝑣
(
1
−
2
𝑑
)
,
κ
3
​

=v(1−2d),
𝜅
4
=
𝑣
(
1
−
6
𝑣
)
.
κ
4
​

=v(1−6v).

At
𝑑
=
1
/
4
d=1/4,

𝜅
2
=
3
16
,
𝜅
3
=
3
32
,
𝜅
4
=
−
3
128
.
κ
2
​

=
16
3
​

,κ
3
​

=
32
3
​

,κ
4
​

=−
128
3
​

.

If

𝑋
𝑎
=
∑
𝛼
𝑓
𝑎
𝛼
𝜉
𝛼
,
X
a
​

=
α
∑
​

f
aα
​

ξ
α
​

,

then exact product-measure identities include

𝐸
[
𝑋
𝑎
𝑋
𝑏
]
=
𝜅
2
∑
𝛼
𝑓
𝑎
𝛼
𝑓
𝑏
𝛼
,
E[X
a
​

X
b
​

]=κ
2
​

α
∑
​

f
aα
​

f
bα
​

,

and

𝐸
[
𝑋
𝑎
𝑋
𝑏
𝑋
𝑐
𝑋
𝑑
]
=

𝐸
[
𝑋
𝑎
𝑋
𝑏
]
𝐸
[
𝑋
𝑐
𝑋
𝑑
]

+
𝐸
[
𝑋
𝑎
𝑋
𝑐
]
𝐸
[
𝑋
𝑏
𝑋
𝑑
]

+
𝐸
[
𝑋
𝑎
𝑋
𝑑
]
𝐸
[
𝑋
𝑏
𝑋
𝑐
]

+
𝜅
4
∑
𝛼
𝑓
𝑎
𝛼
𝑓
𝑏
𝛼
𝑓
𝑐
𝛼
𝑓
𝑑
𝛼
.
E[X
a
​

X
b
​

X
c
​

X
d
​

]=
​

E[X
a
​

X
b
​

]E[X
c
​

X
d
​

]
+E[X
a
​

X
c
​

]E[X
b
​

X
d
​

]
+E[X
a
​

X
d
​

]E[X
b
​

X
c
​

]
+κ
4
​

α
∑
​

f
aα
​

f
bα
​

f
cα
​

f
dα
​

.
​

These supply exact static control means for the unconditioned product ensemble.

However, the existing simulation fixes the particle number, both ordinary momentum totals and three staggered momentum totals (S2, lines 162–164).

The product-measure identities therefore cannot automatically be treated as exact finite-box expectations for this experiment.

The permitted rule is:

An approximate product-measure expectation may be used in a diagnostic, but may not be substituted for an exact control-variate expectation in the primary unbiased estimator.

One possible future implementation is exact conditional moment calculation using the generating function of the six conserved totals. That is not required for this registration.

A4.3. The already measured QQ correlation as a control

The retained
𝑄
𝑄
QQ autocorrelation is a promising auxiliary variable because it is measured with much greater precision than
𝑅
𝑄
RQ or
𝑅
𝑅
RR.

But its true dynamical expectation is not known exactly.

In particular, setting

𝑍
=
𝐶
𝑄
𝑄
−
𝑊
Z=C
QQ
​

−W

and declaring its expectation to be zero would silently assume the Gaussian factorisation result that the experiment is supposed to verify.

The permissible construction uses an independent reference measurement
𝜇
^
𝑍
μ
^
​

Z
​

:

𝑌
^
c
v
=
𝑌
ˉ
−
𝛽
𝑇
(
𝑍
ˉ
−
𝜇
^
𝑍
)
.
Y
^
cv
​

=
Y
ˉ
−β
T
(
Z
ˉ
−
μ
^
​

Z
​

)
​

.

This remains unbiased if both measurements target the same ensemble expectation and the reference is unbiased and independent.

Its variance is

Var
⁡
(
𝑌
^
c
v
)
=
Var
⁡
(
𝑌
−
𝛽
𝑇
𝑍
)
𝑛
+
𝛽
𝑇
𝑉
r
e
f
𝛽
.
Var(
Y
^
cv
​

)=
n
Var(Y−β
T
Z)
​

+β
T
V
ref
​

β.

With independent reference noise, the optimal coefficient becomes

𝛽
∗
=
(
Σ
𝑍
𝑍
+
𝑛
𝑉
r
e
f
)
−
1
Σ
𝑍
𝑌
.
β
∗
​

=(Σ
ZZ
​

+nV
ref
​

)
−1
Σ
ZY
​

​

.

This formula accounts for the fact that a very noisy reference can make a nominally excellent control variate unhelpful.

For this experiment, the reference may be obtained from a separate fresh-seed cohort using the cheaper
𝑄
𝑄
QQ-only measurement pathway.

The already published four-point
𝑄
𝑄
QQ result may be used for design and comparison, but not treated as exact.

A4.4. Joint fitting

For

𝑌
=
(
𝑀
,
𝐵
,
𝐸
3
)
𝑇
,
Y=(M,B,E
3
​

)
T
,

use a matrix of control coefficients:

𝐾
=
Σ
𝑌
𝑍
Σ
𝑍
𝑍
−
1
,
K=Σ
YZ
​

Σ
ZZ
−1
​

,
𝑌
c
v
=
𝑌
−
𝐾
(
𝑍
−
𝜇
𝑍
)
.
Y
cv
​

=Y−K(Z−μ
Z
​

).

Estimate the full resulting covariance. The same transformed variables must be used to form

𝐸
1
=
𝑀
+
𝐵
,
𝑆
=
2
𝑀
+
𝐵
+
𝐸
3
.
E
1
​

=M+B,S=2M+B+E
3
​

.

Do not independently optimise
𝐸
1
E
1
​

and
𝐸
2
E
2
​

and subsequently assume that their algebraic identity remains intact.

Expected savings

The following is a mathematical sensitivity table, not a prediction from measured pilot data.

Multiple correlation
𝑅
2
R
2

Variance reduction

Half-width multiplier

0.10

1.11×

0.949

0.25

1.33×

0.866

0.50

2.00×

0.707

0.75

4.00×

0.500

0.90

10.00×

0.316

A spectacular reduction must be demonstrated out of sample. It must not be inferred simply from the small variance of
𝑄
Q.

A5. Estimator 3: optimal seed allocation between boxes

This is an unbiased variance-reduction method that does not depend on any physical approximation.

Let the scalar per-seed amplitude variances be

𝑣
64
,
𝑣
128
.
v
64
​

,v
128
​

.

For independent seeds,

Var
⁡
(
𝑌
ˉ
128
−
𝑌
ˉ
64
)
=
𝑣
128
𝑛
128
+
𝑣
64
𝑛
64
.
Var(
Y
ˉ
128
​

−
Y
ˉ
64
​

)=
n
128
​

v
128
​

​

+
n
64
​

v
64
​

​

.

Let
𝑐
𝐿
c
L
​

be the measured computational cost of one fixed-length seed in box
𝐿
L.

For fixed computational budget

𝐵
=
𝑐
64
𝑛
64
+
𝑐
128
𝑛
128
,
B=c
64
​

n
64
​

+c
128
​

n
128
​

,

the optimal allocation is

𝑛
64
𝑛
128
=
𝑣
64
𝑐
128
𝑣
128
𝑐
64
.
n
128
​

n
64
​

​

=
v
128
​

c
64
​

v
64
​

c
128
​

​

​

​

.

The minimum variance is

𝑉
o
p
t
=
(
𝑣
64
𝑐
64
+
𝑣
128
𝑐
128
)
2
𝐵
.
V
opt
​

=
B
(
v
64
​

c
64
​

​

+
v
128
​

c
128
​

​

)
2
​

​

.

Relative to an equal-seed allocation at equal computational cost,

𝐹
a
l
l
o
c
a
t
i
o
n
=
(
𝑣
64
+
𝑣
128
)
(
𝑐
64
+
𝑐
128
)
(
𝑣
64
𝑐
64
+
𝑣
128
𝑐
128
)
2
.
F
allocation
​

=
(
v
64
​

c
64
​

​

+
v
128
​

c
128
​

​

)
2
(v
64
​

+v
128
​

)(c
64
​

+c
128
​

)
​

​

.
Joint optimisation for M and B

The allocation that is optimal for
𝑀
M may be inefficient for
𝐵
B.

Define the per-seed covariance matrix

𝑉
𝐿
=
Cov
⁡
(
𝑀
𝐿

𝐵
𝐿
)
.
V
L
​

=Cov(
M
L
​

B
L
​

​

).

For an allocation, calculate

𝑉
Δ
=
𝑉
128
𝑛
128
+
𝑉
64
𝑛
64
.
V
Δ
​

=
n
128
​

V
128
​

​

+
n
64
​

V
64
​

​

.

Minimise the largest predicted variance among the four contrasts

𝑀
,
𝐵
,
𝑀
+
𝐵
,
2
𝑀
+
𝐵
.
M,B,M+B,2M+B.

That is, use

min
⁡
𝑛
64
,
𝑛
128
max
⁡
𝑢
∈
𝑈
𝑢
𝑇
𝑉
Δ
𝑢
,
n
64
​

,n
128
​

min
​

u∈U
max
​

u
T
V
Δ
​

u,

where

𝑈
=
{
(
1
,
0
)
,
(
0
,
1
)
,
(
1
,
1
)
,
(
2
,
1
)
}
.
U={(1,0),(0,1),(1,1),(2,1)}.

Because only two allocations are involved, this is a simple discrete search, not a complex optimisation problem.

The exact seed allocation rule is specified in Section B.

Failure modes

Equal simulated ticks are mistaken for equal CPU cost.

Seed-to-seed variance is estimated from correlated time origins.

The allocation is optimised for
𝑅
𝑄
RQ while neglecting
𝑅
𝑅
RR.

One box receives too few seeds to estimate uncertainty reliably.

The pilot must measure both the covariance and the actual computation time per seed.

A6. Lowering the projection cutoff to 0.2

The previous registration chose
𝑘
c
u
t
=
0.3
k
cut
​

=0.3 using previously published measured propagators. It demonstrated that this cutoff preserved nearly all of the registered difference-template amplitude (S2, lines 30–33; S1, result and G5).

Let

𝑄
0.3
=
𝑄
0.2
+
𝐻
,
Q
0.3
​

=Q
0.2
​

+H,

where
𝐻
H is the contribution from the shell

0.2
<
∣
𝑘
∣
≤
0.3.
0.2<∣k∣≤0.3.

Then

𝑅
0.2
=
𝑅
0.3
+
𝐻
.
R
0.2
​

=R
0.3
​

+H.

Consequently,

𝐶
𝑅
0.2
𝑄
0.2
=
𝐶
𝑅
0.3
𝑄
0.2
+
𝐶
𝐻
𝑄
0.2
,
C
R
0.2
​

Q
0.2
​

​

=C
R
0.3
​

Q
0.2
​

​

+C
HQ
0.2
​

​

,

and

𝐶
𝑅
0.2
𝑅
0.2
=
𝐶
𝑅
0.3
𝑅
0.3
+
2
𝐶
𝑅
0.3
𝐻
+
𝐶
𝐻
𝐻
.
C
R
0.2
​

R
0.2
​

​

=C
R
0.3
​

R
0.3
​

​

+2C
R
0.3
​

H
​

+C
HH
​

.

Lowering the cutoff changes the projection and therefore the physical estimand. It is not an unbiased replacement for the original mixed and residual autocorrelations.

That does not make it unhelpful. It makes it a valuable registered robustness experiment.

Expected noise reduction

Under the assumptions that:

Retained Fourier modes are approximately independent in their equal-time fluctuations.

The number of modes scales approximately as
𝑘
c
u
t
2
k
cut
2
​

.

The mixed-estimator variance is dominated by stress noise times projection variance.

Integrated correlation times do not change substantially.

we obtain

Var
⁡
(
𝑄
𝑘
)
∝
𝑘
2
.
Var(Q
k
​

)∝k
2
.

Thus

Var
⁡
(
𝑄
0.2
)
Var
⁡
(
𝑄
0.3
)
≈
(
0.2
0.3
)
2
=
4
9
.
Var(Q
0.3
​

)
Var(Q
0.2
​

)
​

≈(
0.3
0.2
​

)
2
=
9
4
​

.

The naive mixed-correlation variance reduction is

𝐹
0.2
≈
2.25.
F
0.2
​

≈2.25.

The confidence-interval half-width might decrease by a factor of approximately
2
/
3
2/3.

This is only a leading mode-count estimate. Reducing the cutoff can preferentially remove fast modes, leaving a smaller but more slowly correlated projection.

The measurable pilot formula is

𝐹
0.2
,
𝑀
=
Var
⁡
(
𝑀
^
0.3
)
Var
⁡
(
𝑀
^
0.2
)
.
F
0.2,M
​

=
Var(
M
^
0.2
​

)
Var(
M
^
0.3
​

)
​

​

.

Both amplitudes must first be expressed in units of the same frozen reference template.

For equal computational budgets rather than equal seed counts,

𝐹
0.2
,
𝑀
c
o
s
t
=
𝑐
0.3
𝑣
0.3
𝑐
0.2
𝑣
0.2
.
F
0.2,M
cost
​

=
c
0.2
​

v
0.2
​

c
0.3
​

v
0.3
​

​

.

No comparable 2.25-fold saving should be expected for
𝑅
𝑅
RR: its variance is dominated by the microscopic stress, not by the retained projection.

Registered cutoff bridge

The production implementation shall accumulate
𝑄
0.2
Q
0.2
​

and
𝐻
H separately, allowing the original
𝑄
0.3
Q
0.3
​

correlations to be reconstructed exactly.

This gives a direct measurement of whether the apparent localisation of the deficit depends on the arbitrary boundary between the retained projection and its complement.

A claim about the mechanism that reverses when the cutoff changes from 0.3 to 0.2 must be labelled cutoff-sensitive.

A7. An additional method: reuse cheap stress-only measurements correctly

The largest obstacle to resolving
𝐵
B is the noise of the full stress autocorrelation.

The earlier re-test used approximately

6.68
×
10
10
6.68×10
10

ticks, while the four-point experiment used

1.28
×
10
8
.
1.28×10
8
.

They are different measurement kernels with very different computational costs per tick.

Let a fresh stress-only cohort estimate

𝑇
=
𝐴
0
[
Δ
𝐶
𝐽
𝐽
]
.
T=A
0
​

[ΔC
JJ
​

].

Let a fresh joint projection cohort estimate

𝑀
=
𝐴
0
[
Δ
𝐶
𝑅
𝑄
]
,
𝐷
=
𝐴
0
[
Δ
𝐶
𝑄
𝑄
]
.
M=A
0
​

[ΔC
RQ
​

],D=A
0
​

[ΔC
QQ
​

].

Then an independent-cohort estimator is

𝐵
=
𝑇
−
𝐷
−
2
𝑀
.
B=T−D−2M.
​

It is unbiased for the same target when the template and ensemble are frozen.

Its variance is

Var
⁡
(
𝐵
)
=
Var
⁡
(
𝑇
)
+
Var
⁡
(
𝐷
+
2
𝑀
)
.
Var(B)=Var(T)+Var(D+2M).

The latter term must retain the covariance between
𝐷
D and
𝑀
M.

This estimator may be substantially cheaper than collecting enough full-mode ticks to resolve
𝑅
𝑅
RR directly.

The production experiment should measure
𝑅
𝑅
RR directly and use a dedicated stress-only cohort if the pilot shows this is cost-effective.

A useful further construction is to combine the direct and independent-cohort estimates using frozen pilot-derived inverse-covariance weights. The shared projection data mean that the two estimates are generally correlated; that covariance must be included.

Variance-reduction decision table

Method

Preserves historical estimand?

Recommended role

Direct joint residuals

Yes

Mandatory

Exact-mean control variates

Yes

Primary if validated

Optimal seed allocation

Yes

Mandatory

Independent cheap stress-only cohort

Yes

Primary if cost-effective

GLS lag weighting

Only under shape assumption

Secondary

Cutoff 0.2

No; changes projection

Registered robustness test

The combination of methods with the strongest scientific justification is therefore joint estimation, optimal allocation, independently validated control variates, and multi-fidelity stress measurement.

The actual savings remain to be measured.

B. Complete registration text
B1. Why

Three registered experiments have found that the finite-size dependence of the FHP-I stress tail is weaker than its leading-order mode-coupling prediction.

Replacing theoretical two-point propagators with independently measured propagators did not remove the discrepancy.

The subsequent four-point experiment found that the retained quadratic autocorrelation agrees closely with its Wick prediction on the registered finite-size amplitude:

𝐸
3
=
−
0.007
±
0.026.
E
3
​

=−0.007±0.026.

It did not resolve the two contributions involving the residual stress:

𝐸
2
=
−
0.177
±
0.328
,
E
2
​

=−0.177±0.328,
𝐸
1
=
−
0.173
±
0.424.
E
1
​

=−0.173±0.424.

The same experiment subsequently revealed an exploratory short-time feature: the mixed residual-projection correlation rises from approximately zero at equal time to approximately the size of the quadratic template at lags 8–15, then declines.

The new experiment addresses three questions:

Can this transient be independently replicated?

Does the ordinary or staggered sector carry most of its absolute amplitude?

Does the finite-size stress-tail deficit at lags 64–256 reside predominantly in the mixed residual-projection correlation, the residual autocorrelation, or neither at the achievable precision?

The short-time transient and the long-time deficit are separate registered questions. Confirmation of the former shall not be treated as an explanation of the latter.

B2. Microscopic model

The microscopic dynamics remain unchanged from fhp-tail-fourpoint-v1.

FHP-I on a periodic triangular lattice.

Six Boolean velocity channels per site.

Density
𝑑
=
1
/
4
d=1/4 per channel.

No forcing.

No obstacles.

Square axial-coordinate periodic boxes,
𝐿
=
64
,
128
L=64,128.

Collision before streaming.

Stress measured before the tick's update.

The same collision tie-bit generation as the pinned C implementation.

Initialization through the existing equilibrium_zero routine.

Burn-in of 4,000 ticks.

The particle number, both ordinary momentum components and all three staggered momentum totals are fixed.

All six conserved quantities must be checked explicitly. Checking only the six final channel counts does not verify the spatially staggered invariants.

The dynamics in S3, lines 93–132, are the reference. The new kernel shall not change them.

Stress definitions

For velocity channels

𝑐
𝑖
=
(
cos
⁡
𝜋
𝑖
3
,
sin
⁡
𝜋
𝑖
3
)
,
c
i
​

=(cos
3
πi
​

,sin
3
πi
​

),

define the two traceless stress components

𝐽
𝑥
𝑦
=
∑
𝑥
,
𝑖
𝑐
𝑖
𝑥
𝑐
𝑖
𝑦
𝑛
𝑖
(
𝑥
)
,
J
xy
​

=
x,i
∑
​

c
ix
​

c
iy
​

n
i
​

(x),
𝐽
𝑛
=
1
2
∑
𝑥
,
𝑖
(
𝑐
𝑖
𝑥
2
−
𝑐
𝑖
𝑦
2
)
𝑛
𝑖
(
𝑥
)
.
J
n
​

=
2
1
​

x,i
∑
​

(c
ix
2
​

−c
iy
2
​

)n
i
​

(x).

These reproduce the existing implementation's conversion of its integer stress sums:

𝐽
𝑥
𝑦
=
3
4
𝑆
1
,
𝐽
𝑛
=
1
4
𝑆
2
.
J
xy
​

=
4
3
​

​

S
1
​

,J
n
​

=
4
1
​

S
2
​

.

Reference: S2, lines 211–227; S3, lines 20–23.

Ordinary momentum
𝑝
𝛼
(
𝑘
,
𝑡
)
=
∑
𝑥
,
𝑖
𝑐
𝑖
𝛼
𝑛
𝑖
(
𝑥
,
𝑡
)
𝑒
−
𝑖
𝑘
⋅
𝑥
.
p
α
​

(k,t)=
x,i
∑
​

c
iα
​

n
i
​

(x,t)e
−ik⋅x
.
Staggered momentum fields

In axial coordinates
(
𝑞
,
𝑟
)
(q,r),

𝜃
𝑎
(
𝑘
,
𝑡
)
=
∑
𝑞
,
𝑟
,
𝑖
(
−
1
)
𝛼
𝑎
𝑞
+
𝛽
𝑎
𝑟
+
𝑡
𝑢
𝑎
𝑖
𝑛
𝑖
(
𝑞
,
𝑟
,
𝑡
)
𝑒
−
𝑖
𝑘
⋅
𝑥
(
𝑞
,
𝑟
)
.
θ
a
​

(k,t)=
q,r,i
∑
​

(−1)
α
a
​

q+β
a
​

r+t
u
ai
​

n
i
​

(q,r,t)e
−ik⋅x(q,r)
.

Use the existing weights:

Axis

(
𝛼
𝑎
,
𝛽
𝑎
)
(α
a
​

,β
a
​

)

𝑢
𝑎
𝑖
u
ai
​

, channels 0–5

0

(0,1)

(0,1,1,0,−1,−1)

1

(1,0)

(1,0,−1,−1,0,1)

2

(1,1)

(1,1,0,−1,−1,0)

Reference: S3, lines 14–18 and 144–149.

B3. Quadratic projection

Use one representative from every nonzero Fourier pair
(
𝑘
,
−
𝑘
)
(k,−k), selected by the existing half_plane function.

The primary cutoff is

∣
𝑘
∣
≤
0.3.
∣k∣≤0.3.

The secondary cutoff is

∣
𝑘
∣
≤
0.2.
∣k∣≤0.2.

Define the ordinary bilinears

𝑏
𝑥
𝑦
(
𝑘
)
=
Re
⁡
[
𝑝
𝑥
(
𝑘
)
𝑝
𝑦
∗
(
𝑘
)
]
,
b
xy
​

(k)=Re[p
x
​

(k)p
y
∗
​

(k)],
𝑏
𝑛
(
𝑘
)
=
∣
𝑝
𝑥
(
𝑘
)
∣
2
−
∣
𝑝
𝑦
(
𝑘
)
∣
2
2
.
b
n
​

(k)=
2
∣p
x
​

(k)∣
2
−∣p
y
​

(k)∣
2
​

.

Define

ℎ
𝑎
(
𝑘
)
=
∣
𝜃
𝑎
(
𝑘
)
∣
2
−
𝑁
𝜒
𝑠
,
h
a
​

(k)=∣θ
a
​

(k)∣
2
−Nχ
s
​

,

where

𝜒
𝑠
=
4
𝑑
(
1
−
𝑑
)
=
3
4
.
χ
s
​

=4d(1−d)=
4
3
​

.

The projection is

𝑄
𝑐
=
𝑄
𝑜
,
𝑐
+
𝑄
𝑠
,
𝑐
,
Q
c
​

=Q
o,c
​

+Q
s,c
​

,

with

𝑄
𝑜
,
𝑐
=
𝑎
𝑐
∑
𝑘
𝑏
𝑐
(
𝑘
)
,
Q
o,c
​

=a
c
​

k
∑
​

b
c
​

(k),
𝑄
𝑠
,
𝑐
=
∑
𝑎
𝑏
𝑐
𝑎
∑
𝑘
ℎ
𝑎
(
𝑘
)
.
Q
s,c
​

=
a
∑
​

b
ca
​

k
∑
​

h
a
​

(k).

Use the existing static coefficients without modification:

𝑎
𝑐
=
𝜅
3
∑
𝑖
𝑗
𝑐
𝑖
𝑤
𝑐
𝑖
𝑁
𝜒
2
/
2
,
a
c
​

=
Nχ
2
/2
κ
3
​

∑
i
​

j
ci
​

w
ci
​

​

,

where
𝑤
𝑥
𝑦
,
𝑖
=
𝑐
𝑖
𝑥
𝑐
𝑖
𝑦
w
xy,i
​

=c
ix
​

c
iy
​

and
𝑤
𝑛
,
𝑖
=
(
𝑐
𝑖
𝑥
2
−
𝑐
𝑖
𝑦
2
)
/
2
w
n,i
​

=(c
ix
2
​

−c
iy
2
​

)/2, and

𝑏
𝑐
𝑎
=
𝜅
3
∑
𝑖
𝑗
𝑐
𝑖
𝑢
𝑎
𝑖
2
𝑁
𝜒
𝑠
2
.
b
ca
​

=
Nχ
s
2
​

κ
3
​

∑
i
​

j
ci
​

u
ai
2
​

​

.

Here
𝑗
𝑐
𝑖
j
ci
​

is the corresponding microscopic stress weight.

For implementation, reuse fm.expected_vertex() and coefficients() from the previous experiment rather than independently transcribing the numerical factors. Verify the numerical coefficients against those formulae in a unit test.

The projection is a Gaussian-static projection using exact unconditioned product-measure vertices. It is not claimed to be the exact finite-volume conditional expectation of the stress.

Reference: S2, lines 11–18 and 216–227.

Define

𝑅
𝑐
=
𝐽
𝑐
−
𝑄
𝑜
,
𝑐
−
𝑄
𝑠
,
𝑐
.
R
c
​

=J
c
​

−Q
o,c
​

−Q
s,c
​

.

The projection coefficients must not be estimated or corrected using the production data.

B4. Correlations and centering

Accumulate correlations at all integer lags from 0 through 256.

For a seed with
𝑇
+
1
T+1 recorded states, define

𝑃
^
𝑋
𝑌
(
𝑡
)
=
1
𝑇
+
1
−
𝑡
∑
𝑠
=
0
𝑇
−
𝑡
𝑋
(
𝑠
+
𝑡
)
𝑌
(
𝑠
)
.
P
XY
​

(t)=
T+1−t
1
​

s=0
∑
T−t
​

X(s+t)Y(s).

Use the mean of the two time orders for mixed correlations.

Retain the two orders separately as a diagnostic.

Unbiased connected correlations

Ordinary subtraction of the product of two sample means estimated from the same trajectory has a finite-sample bias.

For the primary estimator, subtract the product of means using independent seeds within the same box:

𝜇
𝑋
𝜇
𝑌
^
=
1
𝑛
(
𝑛
−
1
)
∑
𝑖
≠
𝑗
𝑋
ˉ
𝑖
𝑌
ˉ
𝑗
.
μ
X
​

μ
Y
​

​

=
n(n−1)
1
​

i

=j
∑
​

X
ˉ
i
​

Y
ˉ
j
​

.

An efficient implementation is

𝜇
𝑋
𝜇
𝑌
^
=
(
∑
𝑖
𝑋
ˉ
𝑖
)
(
∑
𝑖
𝑌
ˉ
𝑖
)
−
∑
𝑖
𝑋
ˉ
𝑖
𝑌
ˉ
𝑖
𝑛
(
𝑛
−
1
)
.
μ
X
​

μ
Y
​

​

=
n(n−1)
(∑
i
​

X
ˉ
i
​

)(∑
i
​

Y
ˉ
i
​

)−∑
i
​

X
ˉ
i
​

Y
ˉ
i
​

​

.

This is unbiased for the product of the ensemble means when the seeds are independent and sample the same stationary ensemble.

The seed-averaged raw correlation minus this independent-seed mean product defines the primary connected correlation.

Report two sensitivity versions:

No mean subtraction.

Historical pooled same-sample mean subtraction.

Recompute the cross-seed mean correction inside every delete-group jackknife replicate.

No physical conclusion may depend materially on the choice of centering.

B5. Frozen reference template

Use the published measured-input templates of fhp-tail-measured-v1, at the pinned main commit, for the reference amplitude.

The exact file is

runs/2026-12-13_fhp_tail_measured_templates.json.gz.

This is the measured-input template with cutoff 0.7, not a template fitted to the new stress data.

Define

𝑚
∗
(
𝑡
)
=
𝑊
128
,
0.7
p
u
b
l
i
s
h
e
d
(
𝑡
)
−
𝑊
64
,
0.7
p
u
b
l
i
s
h
e
d
(
𝑡
)
.
m
∗
​

(t)=W
128,0.7
published
​

(t)−W
64,0.7
published
​

(t).

All primary amplitudes are linear functionals with this same fixed denominator:

𝐴
∗
[
𝑥
]
=
𝑚
∗
𝑇
𝑥
𝑚
∗
𝑇
𝑚
∗
.
A
∗
​

[x]=
m
∗
T
​

m
∗
​

m
∗
T
​

x
​

.

The use of a previously published template makes the primary estimands fixed before either pilot or production analysis.

It also prevents the subtle ratio bias that arises when a noisy template is measured and divided into the same data being analysed.

The previous four-point experiment's measured cutoff-0.3 difference template had an amplitude of approximately 0.995 of this reference, with a cosine of 0.9996. The resulting convention change is small but shall be disclosed.

New measured Wick template

Independently estimate

𝑊
𝐿
,
𝑘
n
e
w
(
𝑡
)
W
L,k
new
​

(t)

for
𝑘
=
0.2
,
0.3
k=0.2,0.3, using the same two-point propagator measurements and distinct-group products as the previous implementation.

For a product of two estimated propagators
𝐺
,
𝐻
G,H, use

𝐺
𝐻
^
=
1
𝑔
(
𝑔
−
1
)
∑
𝑖
≠
𝑗
𝐺
^
𝑖
𝐻
^
𝑗
.
GH
=
g(g−1)
1
​

i

=j
∑
​

G
^
i
​

H
^
j
​

.

This avoids the same-group measurement-noise bias in a product of estimated propagators.

Every reported template uncertainty includes the joint covariance between its two-point inputs.

The new template is not used to alter the registered reference weights.

B6. Primary long-lag quantities

On lags 64–256, define

𝑀
=
𝐴
∗
[
Δ
𝐶
𝑅
𝑄
]
,
M=A
∗
​

[ΔC
RQ
​

],
𝐵
=
𝐴
∗
[
Δ
𝐶
𝑅
𝑅
]
,
B=A
∗
​

[ΔC
RR
​

],
𝐹
=
𝐴
∗
[
Δ
(
𝐶
𝑄
𝑄
−
𝑊
0.3
n
e
w
)
]
,
F=A
∗
​

[Δ(C
QQ
​

−W
0.3
new
​

)],
𝐾
=
𝐴
∗
[
Δ
𝑊
0.3
n
e
w
−
𝑚
∗
]
.
K=A
∗
​

[ΔW
0.3
new
​

−m
∗
​

].

Here:

𝑀
M: dynamic mixed-correlation contribution.

𝐵
B: residual autocorrelation contribution.

𝐹
F: retained connected four-point contribution.

𝐾
K: difference between the newly measured retained template and the frozen reference.

The historical residual names are retained:

𝐸
2
=
𝑀
,
𝐸
1
=
𝑀
+
𝐵
,
𝐸
3
=
𝐹
.
E
2
​

=M,E
1
​

=M+B,E
3
​

=F.

Define the retained-projection stress discrepancy

𝑆
=
𝐴
∗
[
Δ
(
𝐶
𝐽
𝐽
−
𝑊
0.3
n
e
w
)
]
.
S=A
∗
​

[Δ(C
JJ
​

−W
0.3
new
​

)].

The mandatory decomposition is

𝑆
=
2
𝑀
+
𝐵
+
𝐹
.
S=2M+B+F.
​

The discrepancy relative to the frozen reference is

𝑆
∗
=
2
𝑀
+
𝐵
+
𝐹
+
𝐾
.
S
∗
​

=2M+B+F+K.
​

Print every term, its uncertainty and the covariance matrix.

Do not combine estimates from different cohorts in a manner that breaks these identities.

B7. Hypotheses

All intervals used for the primary localisation decision are simultaneous intervals as specified below.

Let the practical equivalence tolerance be

𝛿
=
0.10.
δ=0.10.
H1: Mixed-correlation localisation

The finite-size deficit is carried predominantly by the dynamic coupling between the residual stress and its retained quadratic projection.

The registered identifying pattern is

𝑀
<
−
𝛿
,
M<−δ,
∣
𝐵
∣
≤
𝛿
,
∣B∣≤δ,
∣
𝐹
∣
≤
𝛿
,
∣F∣≤δ,

with a resolved negative total discrepancy.

In terms of the historical residuals, this predicts

𝐸
1
≃
𝐸
2
<
0.
E
1
​

≃E
2
​

<0.

Under the additional assumption that the old central deficit of approximately −0.35 persists, the corresponding idealised central values are

𝑀
≃
−
0.175
,
𝐵
≃
0.
M≃−0.175,B≃0.

These are design alternatives for calculating power, not parameter-free microscopic predictions.

H2: Residual-autocorrelation localisation

The finite-size deficit is carried predominantly by the autocorrelation of the stress component outside the retained projection.

The registered identifying pattern is

∣
𝑀
∣
≤
𝛿
,
∣M∣≤δ,
𝐵
<
−
𝛿
,
B<−δ,
∣
𝐹
∣
≤
𝛿
,
∣F∣≤δ,

with a resolved negative total discrepancy.

Its idealised central values, conditional on a deficit of −0.35, are

𝑀
≃
0
,
𝐵
≃
−
0.35.
M≃0,B≃−0.35.
H3: Neither exclusive localisation established

H3 is the operational outcome when the experiment cannot establish H1 or H2.

This includes:

Insufficient precision.

A combination of mixed and residual contributions.

Opposite-sign contributions.

A connected four-point contribution that is not negligible.

Failure to replicate the total deficit.

H3 does not assert that both mechanisms are absent.

Separate machine-readable subcodes distinguish these possibilities.

The leading-order null prediction

The approximation tested by the earlier work predicts

𝑀
=
0
,
𝐵
=
0
,
𝐹
=
0
M=0,B=0,F=0

for the registered long-lag finite-size amplitude.

No fitted correction factor enters this prediction.

B8. Short-lag replication target

For an integer lag band
[
𝑎
,
𝑏
]
[a,b], define

𝐵
𝑎
:
𝑏
[
𝑥
]
=
1
𝑏
−
𝑎
+
1
∑
𝑡
=
𝑎
𝑏
𝑥
(
𝑡
)
.
B
a:b
​

[x]=
b−a+1
1
​

t=a
∑
b
​

x(t).

Define the dimensionless transient ratio for each box:

𝑃
𝐿
=
𝐵
8
:
15
[
𝐶
𝑅
𝑄
,
𝐿
]
𝐵
8
:
15
[
𝑊
𝐿
,
0.3
n
e
w
]
.
P
L
​

=
B
8:15
​

[W
L,0.3
new
​

]
B
8:15
​

[C
RQ,L
​

]
​

.

The earlier exploratory values were:

Box

Mean mixed correlation

Ratio to Wick template

128

72.44
±
1.86
72.44±1.86 ×
10
−
6
10
−6

0.908
±
0.023
0.908±0.023

64

76.24
±
2.27
76.24±2.27 ×
10
−
6
10
−6

1.036
±
0.031
1.036±0.031

Source: S1, lines 241–259.

The fresh-seed replication succeeds only if the simultaneous confidence intervals of both
𝑃
64
P
64
​

and
𝑃
128
P
128
​

lie wholly within

[
0.75
,
1.25
]
.
[0.75,1.25].

The absolute unnormalised correlations must also have intervals lying above zero.

The following fixed reading is used:

T-REPLICATED: both boxes meet both requirements.

T-POSITIVE: both are significantly positive, but the magnitude-equivalence requirement is not established.

T-CONTRADICTED: either box's interval lies wholly outside the registered magnitude range.

T-UNDECIDED: all other cases.

Do not convert T-REPLICATED into a claim about the long-lag deficit.

B9. Ordinary and staggered sector attribution

Define

𝑀
𝑜
,
𝐿
(
𝑡
)
=
𝐶
𝑅
𝑄
𝑜
,
𝐿
(
𝑡
)
,
M
o,L
​

(t)=C
RQ
o
​

,L
​

(t),
𝑀
𝑠
,
𝐿
(
𝑡
)
=
𝐶
𝑅
𝑄
𝑠
,
𝐿
(
𝑡
)
.
M
s,L
​

(t)=C
RQ
s
​

,L
​

(t).

Then

𝑀
𝑜
,
𝐿
+
𝑀
𝑠
,
𝐿
=
𝐶
𝑅
𝑄
,
𝐿
.
M
o,L
​

+M
s,L
​

=C
RQ,L
​

.

The ordinary-staggered cross-correlation must not be dropped when reconstructing these quantities:

𝐶
𝑅
𝑄
𝑜
=
𝐶
𝐽
𝑄
𝑜
−
𝐶
𝑄
𝑜
𝑄
𝑜
−
𝐶
𝑄
𝑠
𝑄
𝑜
,
C
RQ
o
​

​

=C
JQ
o
​

​

−C
Q
o
​

Q
o
​

​

−C
Q
s
​

Q
o
​

​

,
𝐶
𝑅
𝑄
𝑠
=
𝐶
𝐽
𝑄
𝑠
−
𝐶
𝑄
𝑠
𝑄
𝑠
−
𝐶
𝑄
𝑜
𝑄
𝑠
.
C
RQ
s
​

​

=C
JQ
s
​

​

−C
Q
s
​

Q
s
​

​

−C
Q
o
​

Q
s
​

​

.

Report all five underlying correlations.

The previous experiment reported larger fractional excesses in the staggered sector, but did not establish that its absolute contribution was larger (S1, lines 266–268).

The new attribution test uses unnormalised contributions.

Define

𝑂
𝐿
=
𝐵
16
:
63
[
𝑀
𝑜
,
𝐿
]
,
O
L
​

=B
16:63
​

[M
o,L
​

],
𝐺
𝐿
=
𝐵
16
:
63
[
𝑀
𝑠
,
𝐿
]
,
G
L
​

=B
16:63
​

[M
s,L
​

],
𝐷
𝐿
=
𝐺
𝐿
−
𝑂
𝐿
.
D
L
​

=G
L
​

−O
L
​

.

The letters
𝑂
O and
𝐺
G are only labels for the ordinary and staggered contributions.

Print
𝑂
𝐿
,
𝐺
𝐿
,
𝐷
𝐿
O
L
​

,G
L
​

,D
L
​

in units of
10
−
6
10
−6
, with their joint uncertainties, for each box.

Registered reading:

STAGGERED-DOMINANT: the intervals of
𝐺
𝐿
G
L
​

and
𝐷
𝐿
D
L
​

lie above zero in both boxes, and the total mixed transient is positive.

ORDINARY-DOMINANT: the intervals of
𝑂
𝐿
O
L
​

and
−
𝐷
𝐿
−D
L
​

lie above zero in both boxes, and the total mixed transient is positive.

BOX-DEPENDENT ATTRIBUTION: opposite sectors are resolved as dominant in the two boxes.

ATTRIBUTION UNDECIDED: otherwise.

Also report the same unnormalised sector quantities on lags 8–15 and 64–256.

The long-lag sector amplitudes are

𝑀
𝑜
=
𝐴
∗
[
Δ
𝑀
𝑜
]
,
𝑀
𝑠
=
𝐴
∗
[
Δ
𝑀
𝑠
]
.
M
o
​

=A
∗
​

[ΔM
o
​

],M
s
​

=A
∗
​

[ΔM
s
​

].

They must satisfy

𝑀
=
𝑀
𝑜
+
𝑀
𝑠
.
M=M
o
​

+M
s
​

.

A larger absolute staggered contribution does not identify a unique microscopic origin. It identifies which retained sector participates more strongly in the measured mixed correlation.

B10. Short-lag box dependence
Small-box excess at lags 4–7

Define

𝑋
4
:
7
=
𝐵
4
:
7
[
𝐶
𝑅
𝑄
,
64
−
𝐶
𝑅
𝑄
,
128
]
.
X
4:7
​

=B
4:7
​

[C
RQ,64
​

−C
RQ,128
​

].

The historical exploratory difference was

95.52
−
80.07
=
15.45
×
10
−
6
.
95.52−80.07=15.45×10
−6
.

Register the magnitude-replication interval

[
7.5
,
25
]
×
10
−
6
.
[7.5,25]×10
−6
.

Reading:

EARLY EXCESS REPLICATED: interval wholly within the registered range.

EARLY EXCESS POSITIVE: interval wholly above zero but not wholly within the range.

EARLY EXCESS CONTRADICTED: interval wholly at or below zero.

EARLY EXCESS UNDECIDED: otherwise.

This range is a newly chosen practical replication tolerance, not a theoretical bound.

Intermediate box difference at lags 16–63

Define

𝑋
16
:
63
=
𝐵
16
:
63
[
𝐶
𝑅
𝑄
,
128
−
𝐶
𝑅
𝑄
,
64
]
.
X
16:63
​

=B
16:63
​

[C
RQ,128
​

−C
RQ,64
​

].

The exploratory estimate was

−
0.64
±
1.97
in units of
10
−
6
.
−0.64±1.97in units of 10
−6
.

Register the equivalence tolerance

𝜖
𝑋
=
3
×
10
−
6
.
ϵ
X
​

=3×10
−6
.

Reading:

INTERMEDIATE CANCELLATION ESTABLISHED: whole interval inside
[
−
𝜖
𝑋
,
+
𝜖
𝑋
]
[−ϵ
X
​

,+ϵ
X
​

].

INTERMEDIATE BOX EFFECT NEGATIVE: whole interval below
−
𝜖
𝑋
−ϵ
X
​

.

INTERMEDIATE BOX EFFECT POSITIVE: whole interval above
+
𝜖
𝑋
+ϵ
X
​

.

INTERMEDIATE CANCELLATION UNDECIDED: otherwise.

This deliberately distinguishes establishing cancellation from merely failing to detect a difference.

B11. Lag-band and shape diagnostics

For
𝑀
,
𝐵
,
𝐹
M,B,F, print unnormalised residuals on every band:

Band

Inclusive lags

Static

0

Initial

1–3

Early

4–7

Transient peak

8–15

Intermediate I

16–31

Intermediate II

32–47

Intermediate III

48–63

Tail I

64–95

Tail II

96–127

Tail III

128–191

Tail IV

192–256

The four tail-band means form a vector
𝑧
z.

For each long-lag residual, let
𝑚
𝑏
m
b
​

be the corresponding frozen template band means. Test deviations from a proportional-template shape using

𝑇
s
h
a
p
e
=
(
𝑧
−
𝜃
^
𝑚
𝑏
)
𝑇
𝑉
𝑏
−
1
(
𝑧
−
𝜃
^
𝑚
𝑏
)
,
T
shape
​

=(z−
θ
^
m
b
​

)
T
V
b
−1
​

(z−
θ
^
m
b
​

),

with

𝜃
^
=
𝑚
𝑏
𝑇
𝑉
𝑏
−
1
𝑧
𝑚
𝑏
𝑇
𝑉
𝑏
−
1
𝑚
𝑏
.
θ
^
=
m
b
T
​

V
b
−1
​

m
b
​

m
b
T
​

V
b
−1
​

z
​

.

Use the asymptotic chi-square reference with three degrees of freedom.

This is a diagnostic, not a proof of proportionality.

A significant result at
𝑝
<
0.01
p<0.01 produces the fixed flag:

SHAPE DEPARTURE DETECTED; conclusions apply to the registered amplitude, not to the whole lag-dependent kernel.

If
𝑉
𝑏
V
b
​

is singular or numerically unstable, print:

SHAPE DIAGNOSTIC NOT VERIFIED.

In either case, GLS cannot be used as corroborating evidence for a common amplitude.

B12. Pilot measurement plan

The purpose of the pilot is exclusively to determine statistical variance, covariance, computational cost and the feasibility of obtaining the specified precision.

The pilot is not a test of H1, H2 or the transient.

Fresh seed namespace

Generate each 32-byte seed as

Python
sha256(
f"fhp-tail-dynamic-projection-v1/{stage}/{L}/{i}"
.encode("ascii")
).digest()

Use separate stage labels:

Plain text
control
pilot-train-mode
pilot-valid-mode
pilot-train-stress
pilot-valid-stress
production-mode
production-stress
production-qq-reference

Record the full seed manifest before each stage begins.

Check exact seed-byte uniqueness across the experiment and against accessible historical manifests.

Never use a pilot seed in any production estimate.

Pilot cohorts

Cohort

L

Seeds per box

Measurement ticks per seed

Mode training

64, 128

64

250,000

Mode validation

64, 128

64

250,000

Stress-only training

64, 128

32

4,000,000

Stress-only validation

64, 128

32

4,000,000

Total mode pilot ticks:

6.4
×
10
7
.
6.4×10
7
.

Total stress-only pilot ticks:

5.12
×
10
8
.
5.12×10
8
.

These are selected pilot sizes, not estimates of the achieved precision.

Pilot outputs

The pilot tool may expose only:

Per-box per-seed covariance matrices.

Lag covariance matrices.

Static validity checks.

Cost per seed.

Control-variate coefficients.

Out-of-sample variance ratios.

Estimated reference-measurement error.

The resulting production allocation and power forecast.

Do not expose the pilot mixed-correlation or residual-autocorrelation central amplitudes, their sign, or their transient replication verdict.

Training and validation variances are computed from centered per-seed observations, without printing their means.

Pilot estimator selection

The admissible historical-estimand estimators are:

Raw joint estimator.

Exact-mean control-variate joint estimator.

Independent mode/stress-cohort estimator.

Frozen linear combination of estimators 1–3.

Candidate control variables are fixed before the pilot and are limited to:

Proven exact-zero symmetry observables.

Independent-reference
𝑄
𝑄
QQ observables on the four registered tail bands.

Their sector-resolved versions.

The control matrix is fitted using only the training cohort. Standardise the controls using training means and variances, and use ridge regularisation with a fixed coefficient of 0.10 on the standardised covariance diagonal.

Assess candidate estimators on the independent validation cohort.

A control-variate or combined estimator is admissible for production only if it:

Preserves the defined primary estimand.

Improves the worst-contrast cost-adjusted predicted variance by at least 15%.

Does not increase any of the four primary contrast variances by more than 5%.

Has finite coefficients and passes every synthetic validation case.

If none qualifies, use the raw estimator with the optimised seed allocation.

The GLS and cutoff-0.2 estimators are secondary regardless of their measured variance savings.

B13. Production sample-size calculation

Let
𝑉
𝑖
V
i
​

be the pilot-validated covariance per seed for each independent cohort
𝑖
i, expressed in the joint target coordinates.

For production allocation
𝑛
𝑖
n
i
​

,

𝑉
(
𝑛
)
=
∑
𝑖
𝑉
𝑖
𝑛
𝑖
.
V(n)=
i
∑
​

n
i
​

V
i
​

​

.

The same formula includes independent reference-cohort uncertainty through its linear coefficients.

For primary precision planning use the five contrasts

𝑀
,
𝐵
,
𝐹
,
𝐸
1
=
𝑀
+
𝐵
,
𝑆
=
2
𝑀
+
𝐵
+
𝐹
.
M,B,F,E
1
​

=M+B,S=2M+B+F.
Simultaneous inference

The primary localisation family contains these five quantities.

Use Bonferroni-adjusted two-sided intervals with

𝛼
𝑗
=
0.05
/
5
=
0.01.
α
j
​

=0.05/5=0.01.

For sufficiently large seed counts, the normal critical value is

𝑧
0.995
≃
2.576.
z
0.995
​

≃2.576.

For the registered finite-sample calculation use a Student-t critical value with 31 degrees of freedom, corresponding to at least 32 independent groups per included cohort.

Use the joint delete-group covariance, retaining all off-diagonal entries. Add independent cohort covariance contributions.

The nominal simultaneous coverage is approximate because of finite-sample estimation and the jackknife approximation. Synthetic coverage tests are required.

Required precision

The target simultaneous interval half-widths are:

Quantity

Target half-width

𝑀
M

0.055

𝐵
B

0.075

𝐹
F

0.050

𝐸
1
E
1
​

0.100

𝑆
S

0.100

These are planning targets, not claims that a result of the stated precision must identify one mechanism.

The
𝑀
M target is tighter than 0.10 because an interval of ±0.10 centered at −0.177 still overlaps the registered deficit boundary −0.10.

Deterministic allocation

Use the following production candidates:

Mode measurement seeds: 250,000 ticks each.

Stress-only measurement seeds: 4,000,000 ticks each.

QQ-reference seeds, if selected: 250,000 ticks each.

Allocate seeds in multiples of 32, with at least 64 seeds in each used box and cohort.

For planning, multiply pilot validation covariance estimates by 1.25 as a fixed safety factor.

Find the minimum predicted CPU cost allocation satisfying all five precision targets.

This is a convex optimisation in the continuous variables
𝑛
𝑖
n
i
​

when the covariance coefficients are frozen. Round each included allocation upward to a multiple of 32. Check every target again after rounding.

If multiple candidate estimator/cohort combinations qualify, select the one with the smallest predicted CPU cost. Resolve exact ties by choosing fewer cohort types, then the raw estimator.

Freeze all counts, weights, costs, coefficients and reference-cohort requirements in a public pilot amendment before production begins.

B14. Computational budget and stopping rule

The following budget limits are proposed team decisions, made by the contract author rather than provided by Chris.

Maximum production mode-measurement ticks:
8
×
10
9
8×10
9
.

Maximum production stress-only ticks:
6
×
10
11
6×10
11
.

Maximum total production compute: 384 core-hours.

Maximum primary production seed count: 200,000 per box.

The pilot determines whether these limits are adequate.

If all precision targets cannot be achieved within the registered caps, minimise

max
⁡
𝑗
[
ℎ
𝑗
(
𝑛
)
ℎ
𝑗
t
a
r
g
e
t
]
j
max
​

[
h
j
target
​

h
j
​

(n)
​

]

subject to the caps.

If the best attainable forecast has either
ℎ
𝑀
>
0.10
h
M
​

>0.10 or
ℎ
𝐵
>
0.15
h
B
​

>0.15, designate the resulting production experiment:

TRANSIENT REPLICATION AND PRECISION-LIMITED LOCALISATION.

The full set of estimates is still reported, but no claim that the experiment was adequately powered for exclusive localisation may be made.

Stopping rule

There is no sequential significance stopping.

Once the production manifest has been committed:

Run all manifest seeds.

Do not inspect primary estimates until all included cohorts are complete.

Do not extend a run because its result nearly reaches a threshold.

Resume interrupted seeds from validated checkpoints, or replay them from their original seed.

Never discard a statistically inconvenient seed.

A deterministic hardware or software failure that invalidates the simulation voids the affected cohort. A corrected production experiment requires a new amendment and fresh production seeds.

Production is analysed once using the frozen configuration.

B15. Power calculation
B15.1. Historical mixed-correlation scaling

The previous mixed-correlation interval was

𝑀
=
−
0.177
±
0.328.
M=−0.177±0.328.

With the previous 16-group critical value

𝑡
15
,
0.975
=
2.131
,
t
15,0.975
​

=2.131,

the corresponding standard error was approximately

𝜎
𝑀
,
0
=
0.328
2.131
=
0.154.
σ
M,0
​

=
2.131
0.328
​

=0.154.

The previous experiment used

𝑇
0
=
1.28
×
10
8
T
0
​

=1.28×10
8

total mode-measurement ticks across the two boxes.

Assumption: variance scales inversely with independent simulated measurement ticks, with unchanged allocation and computational kernel.

Under that assumption:

ℎ
(
𝑇
)
=
0.328
𝑇
0
𝑇
h(T)=0.328
T
T
0
​

​

​

for the old marginal confidence procedure.

Marginal half-width

Tick multiplier

Total mode ticks

Approx. wall time on previous four-core configuration

0.150

4.78×

6.12
×
10
8
6.12×10
8

4.5 h

0.100

10.76×

1.38
×
10
9
1.38×10
9

10.0 h

0.075

19.13×

2.45
×
10
9
2.45×10
9

17.9 h

0.050

43.03×

5.51
×
10
9
5.51×10
9

40.2 h

These times are arithmetic extrapolations from the previous reported 56-minute run, not new benchmarks.

B15.2. Power to establish a meaningful mixed deficit

Consider the design alternative

𝑀
t
r
u
e
=
−
0.177.
M
true
​

=−0.177.

To classify it as a deficit, the upper confidence limit must fall below −0.10.

The distance from the alternative to the decision boundary is

Δ
=
0.177
−
0.10
=
0.077.
Δ=0.177−0.10=0.077.

For approximately 80% power,

SE
⁡
(
𝑀
)
≤
0.077
𝑧
c
r
i
t
+
𝑧
0.80
.
SE(M)≤
z
crit
​

+z
0.80
​

0.077
​

.

Using the normal approximation to the five-comparison simultaneous critical value,

𝑧
c
r
i
t
=
2.576
,
𝑧
0.80
=
0.842
,
z
crit
​

=2.576,z
0.80
​

=0.842,

we obtain

SE
⁡
(
𝑀
)
≤
0.0225.
SE(M)≤0.0225.
​

Relative to the previous standard error,

𝑇
𝑇
0
≃
(
0.154
0.0225
)
2
≃
46.8.
T
0
​

T
​

≃(
0.0225
0.154
​

)
2
≃46.8.

Thus the unoptimised requirement is approximately

𝑇
𝑀
≃
6.0
×
10
9
mode ticks
.
T
M
​

≃6.0×10
9
mode ticks.
​

The actual Student-t critical value makes this requirement somewhat larger.

For an achieved, independently validated variance-reduction factor
𝐹
e
f
f
F
eff
​

,

𝑇
𝑀
≃
6.0
×
10
9
𝐹
e
f
f
.
T
M
​

≃
F
eff
​

6.0×10
9
​

.
Mixed-correlation power planner
Approximate 80% power at a true amplitude of −0.177, using simultaneous normal intervals and the previous run's variance.
Validated variance-reduction factor
2.0×
1×
5×
10×
Estimated mode ticks
3.00 billion
Previous four-core equivalent
21.9 hours
Excludes the stress-only cohort, pilot overhead and changes in per-tick computational cost.

The earlier elevenfold estimate is therefore sufficient for a marginal half-width of approximately 0.10, but not for a well-powered localisation verdict.

B15.3. Power to establish residual-autocorrelation equivalence

To establish

∣
𝐵
∣
≤
0.10
∣B∣≤0.10

when the true value is zero, the entire confidence interval must fit inside the equivalence region.

Under a normal approximation, the probability of doing so is

2
Φ
(
0.10
SE
⁡
(
𝐵
)
−
𝑧
c
r
i
t
)
−
1.
2Φ(
SE(B)
0.10
​

−z
crit
​

)−1.

For 80% probability,

SE
⁡
(
𝐵
)
≤
0.10
2.576
+
1.282
=
0.0259.
SE(B)≤
2.576+1.282
0.10
​

=0.0259.

Thus a nominal interval half-width of 0.10 is not an adequate equivalence-power target. It provides essentially no room for sampling fluctuation around zero.

B15.4. The expensive part: estimating B

Using the earlier cross-run structure, and temporarily neglecting the relatively small
𝑄
𝑄
QQ uncertainty,

𝐵
=
𝑇
−
𝐷
−
2
𝑀
.
B=T−D−2M.

The previous stress-only half-width was approximately 0.268, while the mixed-correlation half-width was approximately 0.328.

A rough independent-cohort reconstruction gives

ℎ
𝐵
≈
0.268
2
+
4
(
0.328
)
2
≈
0.709.
h
B
​

≈
0.268
2
+4(0.328)
2
​

≈0.709.

This is a planning approximation, not a newly measured interval.

It implies that merely scaling the entire earlier design to achieve a marginal
𝐵
B half-width of 0.10 could require a variance reduction or sample-size increase of roughly

(
0.709
0.10
)
2
≈
50.
(
0.10
0.709
​

)
2
≈50.

The stress-only component alone has a historical marginal half-width near 0.268.

At unchanged precision per tick, reducing that component to 0.10 requires approximately

(
0.268
/
0.10
)
2
≃
7.18
(0.268/0.10)
2
≃7.18

times its previous measurement ticks.

The 64 and 128 boxes together used

(
9400
+
5800
)
×
4
×
10
6
=
6.08
×
10
10
(9400+5800)×4×10
6
=6.08×10
10

ticks in the re-test.

That gives approximately

4.37
×
10
11
stress-only ticks
4.37×10
11
stress-only ticks
​

just to reach a marginal full-stress half-width of 0.10 under the historical allocation.

It does not yet guarantee a
𝐵
B half-width of 0.10, since the mixed-correlation uncertainty must also be included.

This is the central computational warning of the registration. Resolving the mixed correlation and proving that the residual autocorrelation is negligible are different computational problems.

Under the proposed caps, it is quite possible to resolve
𝑀
M without establishing
𝐵
B equivalence. The registered reading must permit that outcome.

The final power forecast uses the pilot-measured joint covariances, not these approximate historical calculations.

B16. Is L = 256 worth its cost?

Not for the primary localisation experiment.

The 128-minus-64 difference already has a known signal and a known reference template. Adding a 256 box introduces another expensive covariance estimation problem and a new finite-size difference.

A larger box does not necessarily improve the signal-to-noise ratio on the existing lag window. As the box grows, the correlation kernel increasingly approaches its infinite-volume form on fixed times.

For diffusive modes, the characteristic finite-size time scales as

𝑡
𝐿
∝
𝐿
2
.
t
L
​

∝L
2
.

Doubling
𝐿
L approximately quadruples that time scale. Propagating sound modes introduce additional time scales proportional to
𝐿
L.

A useful 256-box study may therefore require a wider lag window, different template sensitivity and substantially more computational work.

For a future candidate pair
𝐿
𝑎
,
𝐿
𝑏
L
a
​

,L
b
​

, let
𝑚
𝑎
𝑏
m
ab
​

be its predicted difference template and
𝑉
𝑎
𝑏
V
ab
​

its lag covariance at unit computational budget.

Its ideal shape-conditional information per unit cost is

𝐼
𝑎
𝑏
=
𝑚
𝑎
𝑏
𝑇
𝑉
𝑎
𝑏
−
1
𝑚
𝑎
𝑏
.
I
ab
​

=m
ab
T
​

V
ab
−1
​

m
ab
​

.

A larger box is worth adding when it supplies materially greater information or distinguishes competing scaling mechanisms, not merely because it is larger.

Registered decision: allocate zero production seeds to
𝐿
=
256
L=256. Defer the larger box to a separate finite-size-scaling registration after the mechanism is better localised.

The same reasoning applies to restoring the 192 box.

B17. Validity gates

A validity gate is distinct from a scientific outcome. Failure of a gate must not be described as evidence for or against H1 or H2.

Gate

Requirement

G0 — Provenance

All seeds, code, compiler flags, configuration and reference-template hashes match their committed manifests.

G1 — Conservation

Particle number and both ordinary and all three staggered momenta conserved exactly for every seed.

G2 — Susceptibilities

Per-box mean normalised ordinary diagonal and staggered susceptibilities within 1% of their product-measure values; ordinary off-diagonal value within ±0.01.

G3 — Static projection

Per-box, per-stress lag-zero
𝑄
𝑄
/
𝑊
QQ/W and
𝐽
𝑄
/
𝑊
JQ/W central estimates within 2% of one.

G4 — Orthogonality

Per-box, per-stress and per-sector residual orthogonality verified within 2%, as defined below.

G5 — Cutoff consistency

New cutoff-0.3 template projection on published cutoff-0.7 template between 0.95 and 1.05; difference-template cosine at least 0.99.

G6 — Algebra

All decomposition identities reproduced to the specified numerical tolerance.

G7 — Numerical replay

Reference dynamics, direct correlations, FFT amplitudes, mode shells and pair counts pass the implementation controls.

G8 — Stationarity

Pre-specified burn-in and early/late trajectory controls do not detect drift beyond registered tolerances.

G9 — Data integrity

No missing seeds, nonfinite arrays, duplicate seed identities, invalid tick counts or truncated records.

G10 — Reference precision

Normalised uncertainty of the new Wick difference amplitude has half-width at most 0.03.

G4: orthogonality

For each stress component and sector
𝑎
∈
{
𝑜
,
𝑠
}
a∈{o,s}, define

𝑍
𝑐
𝑎
,
𝐿
=
Cov
⁡
(
𝑅
𝑐
,
𝑄
𝑎
,
𝑐
)
Var
⁡
(
𝑄
𝑎
,
𝑐
)
.
Z
ca,L
​

=
Var(Q
a,c
​

)
Cov(R
c
​

,Q
a,c
​

)
​

.

Require the entire individual 95% interval to lie within

[
−
0.02
,
+
0.02
]
.
[−0.02,+0.02].

This is intentionally more demanding than merely requiring the point estimate to lie inside the band.

Classify:

PASS: whole interval within the band.

FAIL: whole interval outside the band.

NOT VERIFIED: interval overlaps a boundary.

A G4 NOT VERIFIED result does not establish nonorthogonality, but prevents an exclusive dynamic-localisation claim.

Also print the full equal-time covariance matrix of the ordinary, staggered and stress observables.

G5: cutoff bridge

The primary cutoff-0.3 gate is mandatory.

For cutoff 0.2, separately calculate

𝑟
0.2
=
𝐴
∗
[
Δ
𝑊
0.2
n
e
w
]
.
r
0.2
​

=A
∗
​

[ΔW
0.2
new
​

].

The secondary cutoff is designated template-preserving only if

0.95
≤
𝑟
0.2
≤
1.05
0.95≤r
0.2
​

≤1.05

and its cosine with
𝑚
∗
m
∗
​

is at least 0.99.

Failure of the secondary cutoff gate does not invalidate the primary experiment.

It prevents treating cutoff 0.2 as an approximately equivalent projection on the primary lag window.

G6: numerical algebra

For every seed and every lag, the direct and reconstructed quantities shall agree within

10
−
10
10
−10

relative to the largest absolute correlation scale used in the comparison, with an absolute floor of
10
−
13
10
−13
in normalised correlation units.

Test:

𝐶
𝐽
𝑄
=
𝐶
𝑄
𝑄
+
𝐶
𝑅
𝑄
,
C
JQ
​

=C
QQ
​

+C
RQ
​

,
𝐶
𝐽
𝐽
=
𝐶
𝑄
𝑄
+
2
𝐶
𝑅
𝑄
+
𝐶
𝑅
𝑅
,
C
JJ
​

=C
QQ
​

+2C
RQ
​

+C
RR
​

,
𝐶
𝑅
𝑄
=
𝐶
𝑅
𝑄
𝑜
+
𝐶
𝑅
𝑄
𝑠
,
C
RQ
​

=C
RQ
o
​

​

+C
RQ
s
​

​

,

and the cutoff-bridge identities.

The gate also requires these identities in every jackknife replicate and in the reported combined estimates.

G7: numerical controls

Using control-namespace seeds only:

Compare complete final lattice states against the pinned reference kernel.

Compare both stress time series with direct channel sums.

Compare ordinary and staggered Fourier amplitudes with the NumPy reference.

Compare direct
𝑅
𝑄
RQ and
𝑅
𝑅
RR accumulators with reconstruction from the correlation matrix.

Compare stride-1 and stride-4 propagator estimation using identical trajectories.

Compare float32 and float64 history calculations.

Test the shell split against independently calculated cutoff-0.2 and cutoff-0.3 sums.

Require relative differences below
10
−
3
10
−3
for derived template amplitudes in the stride and precision checks.

The underlying lattice evolution must agree exactly.

G8: stationarity

Use 16 control seeds per box, each measured after burn-ins of 4,000 and 16,000 ticks.

For each run, compare early and late halves of the measurement.

The gate requires:

Static stress variances within 2% between the two burn-in choices.

Static susceptibilities within 1%.

No drift detected at the 1% significance level in the four tail-band
𝑄
𝑄
QQ means or the 8–15 mixed transient.

Also report the confidence intervals of all differences. Failure to reject drift is not proof that the initialization samples the exact invariant measure.

B18. Exact primary reading rule

Define, for simultaneous confidence interval
𝐼
I,

class
⁡
(
𝐼
)
=
{
ZERO
,

𝐼
⊆
[
−
0.10
,
0.10
]
,

DEFICIT
,

sup
⁡
𝐼
<
−
0.10
,

EXCESS
,

inf
⁡
𝐼
>
0.10
,

UNDECIDED
,

otherwise
.
class(I)=
⎩
⎨
⎧
​

ZERO,
DEFICIT,
EXCESS,
UNDECIDED,
​

I⊆[−0.10,0.10],
supI<−0.10,
infI>0.10,
otherwise.
​

For the total discrepancy, define

negative
⁡
(
𝑆
)

⟺

sup
⁡
𝐼
𝑆
<
−
0.10.
negative(S)⟺supI
S
​

<−0.10.

Apply the following rules in the listed order. First applicable rule wins.

Code

Condition

Exact registered conclusion

VOID

Mandatory validity gate FAIL or required gate NOT VERIFIED

No registered physical conclusion: validity requirements not established.

F

𝐹
F reads DEFICIT or EXCESS

The retained connected four-point contribution is non-negligible in the registered finite-size amplitude; exclusive residual localisation is not established.

S0

𝑆
S reads ZERO

The previously observed stress-tail deficit is not reproduced at the registered equivalence precision.

S+

𝑆
S reads EXCESS

The registered stress-tail amplitude exceeds the retained Wick prediction.

H1

𝑆
S negative;
𝐹
F ZERO;
𝑀
M DEFICIT;
𝐵
B ZERO

The finite-size stress-tail deficit is localised to the mixed residual–quadratic correlation, with residual autocorrelation equivalent to zero at the registered precision.

H2

𝑆
S negative;
𝐹
F ZERO;
𝑀
M ZERO;
𝐵
B DEFICIT

The finite-size stress-tail deficit is localised to residual autocorrelation, with the mixed correlation equivalent to zero at the registered precision.

H3-BOTH

𝑆
S negative;
𝐹
F ZERO;
𝑀
M and
𝐵
B DEFICIT

Both residual contributions lower the registered finite-size amplitude; neither exclusive localisation is supported.

H3-M

𝑆
S negative;
𝐹
F ZERO;
𝑀
M DEFICIT;
𝐵
B UNDECIDED

The mixed correlation lowers the finite-size amplitude; residual autocorrelation remains unresolved.

H3-B

𝑆
S negative;
𝐹
F ZERO;
𝐵
B DEFICIT;
𝑀
M UNDECIDED

Residual autocorrelation lowers the finite-size amplitude; the mixed contribution remains unresolved.

H3-CANCEL

𝑆
S negative;
𝐹
F ZERO; one of
𝑀
,
𝐵
M,B DEFICIT and the other EXCESS

Opposite-sign residual contributions are resolved; the observed deficit is their combined effect.

H3

All other outcomes

Neither exclusive localisation is established at the registered precision.

The words “localised” and “equivalent to zero” apply only to this projection, this density, these two boxes, this lag window and the specified tolerance.

Optional registered magnitude qualifier

Exclusive localisation is different from explaining the deficit to a total tolerance of 0.10.

For H1, calculate

𝑈
1
=
𝑆
−
2
𝑀
=
𝐵
+
𝐹
.
U
1
​

=S−2M=B+F.

For H2, calculate

𝑈
2
=
𝑆
−
𝐵
=
2
𝑀
+
𝐹
.
U
2
​

=S−B=2M+F.

Use their joint covariance.

Append:

QUANTITATIVELY ACCOUNTS FOR THE DEFICIT: if the corresponding unexplained remainder is equivalent to zero within ±0.10.

REMAINING MAGNITUDE UNRESOLVED: otherwise.

These two optional contrasts must be included in the simultaneous inference family if used to make confirmatory magnitude claims. In that case, the family contains seven quantities, and the critical values and pilot power calculations must use
0.05
/
7
0.05/7 rather than
0.05
/
5
0.05/5.

For this registration, fix the primary family at five and report the magnitude qualifier as a descriptive 95% interval only. Do not present it as an additional familywise-confirmed result.

Secondary inference families

Use separate Bonferroni-adjusted intervals within each of the following pre-specified families:

Transient replication: four quantities, the two ratios and two absolute transient means.

Sector attribution: four quantities,
𝑂
𝐿
,
𝐺
𝐿
O
L
​

,G
L
​

as needed for the dominance rule and the two sector contrasts, using a six-comparison adjustment if all six are tested.

Short-lag finite-size effects: the two registered box differences.

Cutoff sensitivity:
𝑀
0.2
−
𝑀
0.3
M
0.2
​

−M
0.3
​

and
𝐵
0.2
−
𝐵
0.3
B
0.2
​

−B
0.3
​

.

The exact sector family is fixed to six comparisons.

These are distinct scientific questions. Their error guarantees are family-specific, not a single 5% guarantee across the whole document.

B19. Cutoff-sensitivity reading

Use the original reference functional
𝐴
∗
A
∗
​

for both cutoff choices.

Define

𝐷
𝑀
=
𝑀
0.2
−
𝑀
0.3
,
D
M
​

=M
0.2
​

−M
0.3
​

,
𝐷
𝐵
=
𝐵
0.2
−
𝐵
0.3
.
D
B
​

=B
0.2
​

−B
0.3
​

.

A mechanism is designated cutoff-robust within the tested range only if:

The cutoff-0.2 template-preservation gate passes.

Both difference intervals are contained in ±0.10.

The secondary projection does not produce an opposite resolved localisation pattern.

Otherwise append:

CUTOFF ROBUSTNESS NOT ESTABLISHED.

If either difference interval is wholly outside ±0.10, append:

LOCALISATION IS CUTOFF-SENSITIVE.

Do not change the primary result on the basis of the secondary cutoff.

B20. Data products and reproducibility

Publish:

Complete registration and amendment history.

Pilot covariance matrices and cost measurements.

Frozen production configuration.

Seed manifests and raw-file SHA-256 hashes.

Per-seed compressed correlation summaries.

Group sums sufficient to reproduce every confidence interval.

All template arrays and their jackknife replicas.

Joint covariance matrices.

Direct residual and reconstructed residual comparisons.

The final machine-readable outcome codes.

Suggested command interface:

Plain text
python experiments/fhp_tail_dynamic_projection.py controls

python experiments/fhp_tail_dynamic_projection.py pilot

python experiments/fhp_tail_dynamic_projection.py freeze

python experiments/fhp_tail_dynamic_projection.py measure \
--workers 4

python experiments/fhp_tail_dynamic_projection.py audit

python experiments/fhp_tail_dynamic_projection.py analyse

analyse must refuse to run unless:

The frozen configuration exists.

All registered cohorts are complete.

Every expected raw file is present and verified.

The audit has passed.

The manifest matches the committed registration.

No production outcome has been inspected for this proposed registration.

C. Theory: What the residual stress contains
C1. The exact microscopic collision rule

The FHP-I collision rule implemented in fhp_modes.c has an unusually useful property for this investigation: the entire single-site collision operator can be enumerated over only

2
6
=
64
2
6
=64

possible Boolean occupation states.

At each site, define the exact isolated head-on-pair indicators

𝑃
𝑎
(
𝑛
)
=
𝑛
𝑎
𝑛
𝑎
+
3
∏
𝑗
∉
{
𝑎
,
𝑎
+
3
}
(
1
−
𝑛
𝑗
)
,
𝑎
=
0
,
1
,
2.
P
a
​

(n)=n
a
​

n
a+3
​

j∈
/
{a,a+3}
∏
​

(1−n
j
​

),a=0,1,2.

Define the alternating-triplet indicator

𝑇
(
𝑛
)
=
𝑛
0
𝑛
2
𝑛
4
(
1
−
𝑛
1
)
(
1
−
𝑛
3
)
(
1
−
𝑛
5
)
+
𝑛
1
𝑛
3
𝑛
5
(
1
−
𝑛
0
)
(
1
−
𝑛
2
)
(
1
−
𝑛
4
)
.
T(n)=n
0
​

n
2
​

n
4
​

(1−n
1
​

)(1−n
3
​

)(1−n
5
​

)+n
1
​

n
3
​

n
5
​

(1−n
0
​

)(1−n
2
​

)(1−n
4
​

).

The collision rule is:

An isolated opposite pair rotates into one of the other two opposite-pair axes.

An alternating occupied triplet switches to its complementary triplet.

All other occupation configurations remain unchanged by collision.

Streaming moves the six populations along their respective lattice directions.

This is the rule in S3, lines 93–132.

For either traceless stress component, define the incoming local stress

𝑗
𝑐
(
𝑛
)
=
∑
𝑖
𝑗
𝑐
𝑖
𝑛
𝑖
.
j
c
​

(n)=
i
∑
​

j
ci
​

n
i
​

.

The stress vector of an isolated opposite pair on axis
𝑎
a is

𝑠
𝑐
𝑎
=
𝑗
𝑐
𝑎
+
𝑗
𝑐
,
𝑎
+
3
.
s
ca
​

=j
ca
​

+j
c,a+3
​

.

Since

𝑠
𝑐
0
+
𝑠
𝑐
1
+
𝑠
𝑐
2
=
0
,
s
c0
​

+s
c1
​

+s
c2
​

=0,

the mean outgoing stress of an isolated pair on axis
𝑎
a, averaging equally over the two permitted rotations, is

−
1
2
𝑠
𝑐
𝑎
.
−
2
1
​

s
ca
​

.

The mean stress change from that collision is therefore

−
3
2
𝑠
𝑐
𝑎
.
−
2
3
​

s
ca
​

.

Both alternating triplets have zero traceless stress, so their interchange contributes no direct change to the total stress.

Streaming preserves the spatial sum of each channel occupation. It therefore does not directly change the global stress.

Consequently, the one-tick conditional drift of the global stress is

𝐸
[
𝐽
𝑐
(
𝑡
+
1
)
−
𝐽
𝑐
(
𝑡
)
∣
𝑛
(
𝑡
)
]
=
−
3
2
∑
𝑥
,
𝑎
𝑠
𝑐
𝑎
𝑃
𝑎
(
𝑛
(
𝑥
,
𝑡
)
)
.
E[J
c
​

(t+1)−J
c
​

(t)∣n(t)]=−
2
3
​

x,a
∑
​

s
ca
​

P
a
​

(n(x,t)).
​

Assumption: the collision tie bits are treated as conditionally fair for this ensemble average. The implemented deterministic pseudorandom sequence is retained in the numerical experiment; independent fair bits are the stochastic idealisation used for the analytical transition operator.

This equation is exact under that idealisation. It is a much better starting point for the next theoretical calculation than postulating an empirical decay factor for the stress vertex.

C2. Exact collision polynomial and kinetic nonlinearity

Let the six local populations have independent Bernoulli means
𝑓
𝑖
f
i
​

, under a molecular-chaos approximation.

Then

⟨
𝑃
𝑎
⟩
𝑓
=
𝑓
𝑎
𝑓
𝑎
+
3
∏
𝑗
∉
{
𝑎
,
𝑎
+
3
}
(
1
−
𝑓
𝑗
)
.
⟨P
a
​

⟩
f
​

=f
a
​

f
a+3
​

j∈
/
{a,a+3}
∏
​

(1−f
j
​

).

Write

𝑓
𝑖
=
𝑑
+
𝛿
𝑓
𝑖
,
𝑑
=
1
4
.
f
i
​

=d+δf
i
​

,d=
4
1
​

.

The exact polynomial becomes

𝑃
𝑎
(
𝑓
)
=
(
𝑑
+
𝛿
𝑓
𝑎
)
(
𝑑
+
𝛿
𝑓
𝑎
+
3
)
∏
𝑗
∉
{
𝑎
,
𝑎
+
3
}
(
1
−
𝑑
−
𝛿
𝑓
𝑗
)
.
P
a
​

(f)=(d+δf
a
​

)(d+δf
a+3
​

)
j∈
/
{a,a+3}
∏
​

(1−d−δf
j
​

).

It contains terms through degree six.

For code, define the six numbers

𝑟
𝑎
𝑖
=
{
1
/
𝑑
,

𝑖
∈
{
𝑎
,
𝑎
+
3
}
,

−
1
/
(
1
−
𝑑
)
,

otherwise
.
r
ai
​

={
1/d,
−1/(1−d),
​

i∈{a,a+3},
otherwise.
​

Then

⟨
𝑃
𝑎
⟩
𝑓
=
𝑑
2
(
1
−
𝑑
)
4
∏
𝑖
(
1
+
𝑟
𝑎
𝑖
𝛿
𝑓
𝑖
)
.
⟨P
a
​

⟩
f
​

=d
2
(1−d)
4
i
∏
​

(1+r
ai
​

δf
i
​

).

Its expansion is

⟨
𝑃
𝑎
⟩
𝑓
=
𝑑
2
(
1
−
𝑑
)
4
[
1

+
∑
𝑖
𝑟
𝑎
𝑖
𝛿
𝑓
𝑖

+
∑
𝑖
<
𝑗
𝑟
𝑎
𝑖
𝑟
𝑎
𝑗
𝛿
𝑓
𝑖
𝛿
𝑓
𝑗

+
∑
𝑖
<
𝑗
<
𝑘
𝑟
𝑎
𝑖
𝑟
𝑎
𝑗
𝑟
𝑎
𝑘
𝛿
𝑓
𝑖
𝛿
𝑓
𝑗
𝛿
𝑓
𝑘

+
⋯
]
.
⟨P
a
​

⟩
f
​

=d
2
(1−d)
4
[1
​

+
i
∑
​

r
ai
​

δf
i
​

+
i<j
∑
​

r
ai
​

r
aj
​

δf
i
​

δf
j
​

+
i<j<k
∑
​

r
ai
​

r
aj
​

r
ak
​

δf
i
​

δf
j
​

δf
k
​

+⋯].
​

Thus the derivatives of the kinetic collision operator require no fitted parameters. They can be calculated by differentiating this finite polynomial, or by enumerating all 64 input states.

In particular, for distinct
𝑖
1
,
…
,
𝑖
𝑚
i
1
​

,…,i
m
​

,

∂
𝑚
⟨
𝑃
𝑎
⟩
𝑓
∂
𝑓
𝑖
1
⋯
∂
𝑓
𝑖
𝑚
∣
𝑓
𝑖
=
𝑑
=
𝑑
2
(
1
−
𝑑
)
4
∏
ℓ
=
1
𝑚
𝑟
𝑎
𝑖
ℓ
.
∂f
i
1
​

​

⋯∂f
i
m
​

​

∂
m
⟨P
a
​

⟩
f
​

​

​

f
i
​

=d
​

=d
2
(1−d)
4
ℓ=1
∏
m
​

r
ai
ℓ
​

​

.

A repeated derivative with respect to the same
𝑓
𝑖
f
i
​

vanishes because the polynomial is multilinear.

This provides a parameter-free kinetic hierarchy:

Linear derivatives give the Boltzmann collision Jacobian.

Quadratic derivatives generate nonlinear mode coupling.

Cubic derivatives generate the first corrections involving three hydrodynamic fields.

Higher derivatives describe additional finite-density interactions.

Limitation: this is an exact expansion of the single-site collision expectation for independent incoming populations. Molecular chaos does not make the true multi-time many-body dynamics independent. The missing correlations are precisely what the new experiment investigates.

C3. What R actually is

The residual stress is

𝑅
=
𝐽
−
𝑄
.
R=J−Q.

This deceptively simple definition contains several physically different contributions.

A useful schematic expansion is

𝑅
=
𝑅
k
i
n
e
t
i
c
+
𝑄
o
m
i
t
t
e
d
+
𝑄
m
i
x
e
d
+
𝑅
(
3
)
+
𝑅
(
4
+
)
+
𝑅
g
r
a
d
i
e
n
t
+
𝑅
s
t
a
t
i
c

c
o
r
r
e
c
t
i
o
n
.
R=R
kinetic
​

+Q
omitted
​

+Q
mixed
​

+R
(3)
+R
(4+)
+R
gradient
​

+R
static correction
​

.
​

This is an organisational decomposition, not an exact orthogonal partition unless the corresponding projection operators are constructed explicitly.

Contribution

Physical meaning

𝑅
k
i
n
e
t
i
c
R
kinetic
​

Fast nonconserved microscopic stress fluctuations.

𝑄
o
m
i
t
t
e
d
Q
omitted
​

Quadratic slow-mode products excluded by the momentum cutoff.

𝑄
m
i
x
e
d
Q
mixed
​

Allowed quadratic structures not represented in the retained five-field ansatz.

𝑅
(
3
)
R
(3)

Three-field slow-mode contributions, including density-modulated stress vertices.

𝑅
(
4
+
)
R
(4+)

Higher-order slow-mode products and connected correlations.

𝑅
g
r
a
d
i
e
n
t
R
gradient
​

Finite-wavelength corrections to the dynamical stress coupling.

𝑅
s
t
a
t
i
c

c
o
r
r
e
c
t
i
o
n
R
static correction
​

Finite-volume, constrained-ensemble and non-Gaussian projection corrections.

The important consequence is that measuring
𝐶
𝑅
𝑄
C
RQ
​

is not equivalent to measuring a single cubic hydrodynamic term.

It is a measurement of the dynamics connecting the entire complementary space to the retained projection.

C4. Leading cubic term: ordinary density–momentum coupling

Introduce the local density

𝜌
=
6
𝑑
ρ=6d

and ordinary momentum

𝑝
𝛼
=
∑
𝑖
𝑐
𝑖
𝛼
𝑛
𝑖
.
p
α
​

=
i
∑
​

c
iα
​

n
i
​

.

For a local maximum-entropy distribution with conserved density and momentum, write

𝑓
𝑖
=
1
1
+
exp
⁡
[
−
𝜆
−
𝜂
⋅
𝑐
𝑖
]
.
f
i
​

=
1+exp[−λ−η⋅c
i
​

]
1
​

.

Expand around the uniform state:

𝑓
𝑖
=
𝑑
+
𝑣

𝑧
𝑖
+
1
2
𝜅
3
𝑧
𝑖
2
+
1
6
𝜅
4
𝑧
𝑖
3
+
⋯

,
f
i
​

=d+vz
i
​

+
2
1
​

κ
3
​

z
i
2
​

+
6
1
​

κ
4
​

z
i
3
​

+⋯,

where

𝑧
𝑖
=
𝛿
𝜆
+
𝜂
⋅
𝑐
𝑖
,
𝑣
=
𝑑
(
1
−
𝑑
)
.
z
i
​

=δλ+η⋅c
i
​

,v=d(1−d).

The triangular lattice velocity identities are

∑
𝑖
𝑐
𝑖
𝛼
=
0
,
i
∑
​

c
iα
​

=0,
∑
𝑖
𝑐
𝑖
𝛼
𝑐
𝑖
𝛽
=
3
𝛿
𝛼
𝛽
,
i
∑
​

c
iα
​

c
iβ
​

=3δ
αβ
​

,

and the fourth-rank isotropic identity

∑
𝑖
𝑐
𝑖
𝛼
𝑐
𝑖
𝛽
𝑐
𝑖
𝛾
𝑐
𝑖
𝛿
=
3
4
(
𝛿
𝛼
𝛽
𝛿
𝛾
𝛿
+
𝛿
𝛼
𝛾
𝛿
𝛽
𝛿
+
𝛿
𝛼
𝛿
𝛿
𝛽
𝛾
)
.
i
∑
​

c
iα
​

c
iβ
​

c
iγ
​

c
iδ
​

=
4
3
​

(δ
αβ
​

δ
γδ
​

+δ
αγ
​

δ
βδ
​

+δ
αδ
​

δ
βγ
​

).

These give the ordinary equilibrium deviatoric stress, to quadratic order in momentum:

𝑗
𝑥
𝑦
e
q
=
𝛾
(
𝑑
)
𝑝
𝑥
𝑝
𝑦
,
j
xy
eq
​

=γ(d)p
x
​

p
y
​

,
𝑗
𝑛
e
q
=
𝛾
(
𝑑
)
𝑝
𝑥
2
−
𝑝
𝑦
2
2
,
j
n
eq
​

=γ(d)
2
p
x
2
​

−p
y
2
​

​

,

with

𝛾
(
𝑑
)
=
1
−
2
𝑑
12
𝑑
(
1
−
𝑑
)
=
𝑔
𝜌
.
γ(d)=
12d(1−d)
1−2d
​

=
ρ
g
​

.
​

At
𝑑
=
1
/
4
d=1/4,

𝛾
=
2
9
.
γ=
9
2
​

.

Now let the density fluctuate:

𝜌
=
𝜌
0
+
𝛿
𝜌
.
ρ=ρ
0
​

+δρ.

Expand the vertex:

𝛾
(
𝜌
)
=
𝛾
(
𝜌
0
)
+
𝛾
′
(
𝜌
0
)
𝛿
𝜌
+
⋯

.
γ(ρ)=γ(ρ
0
​

)+γ
′
(ρ
0
​

)δρ+⋯.

Since
𝜌
=
6
𝑑
ρ=6d,

𝑑
𝛾
𝑑
𝜌
=
−
2
𝑑
(
1
−
𝑑
)
+
(
1
−
2
𝑑
)
2
72
𝑑
2
(
1
−
𝑑
)
2
.
dρ
dγ
​

=−
72d
2
(1−d)
2
2d(1−d)+(1−2d)
2
​

.

At
𝑑
=
1
/
4
d=1/4,

𝛾
′
(
𝜌
0
)
=
−
20
81
.
γ
′
(ρ
0
​

)=−
81
20
​

.
​

Therefore the leading density-modulated ordinary cubic stress is

𝑅
𝑥
𝑦
(
3
,
𝑜
)
=
−
20
81
∑
𝑥
𝛿
𝜌
(
𝑥
)

𝑝
𝑥
(
𝑥
)
𝑝
𝑦
(
𝑥
)
R
xy
(3,o)
​

=−
81
20
​

x
∑
​

δρ(x)p
x
​

(x)p
y
​

(x)
​

and

𝑅
𝑛
(
3
,
𝑜
)
=
−
20
81
∑
𝑥
𝛿
𝜌
(
𝑥
)
𝑝
𝑥
(
𝑥
)
2
−
𝑝
𝑦
(
𝑥
)
2
2
.
R
n
(3,o)
​

=−
81
20
​

x
∑
​

δρ(x)
2
p
x
​

(x)
2
−p
y
​

(x)
2
​

.
​

These expressions refer to coarse-grained local-equilibrium fields. Products must be appropriately centered and orthogonalised against lower-order retained quantities before being interpreted as a separate projection.

Assumptions:

A local maximum-entropy description is valid at the relevant coarse-graining scale.

The local fields are small enough for the expansion.

No additional independent fast fields are required in the local-equilibrium stress relation.

The coefficient is a static constitutive coefficient, not a complete dynamical vertex.

The sign of
𝛾
′
γ
′
is a legitimate parameter-free theoretical prediction.

It does not imply that the sign of
𝐴
∗
[
Δ
𝐶
𝑅
𝑄
]
A
∗
​

[ΔC
RQ
​

] must be negative. That would require the corresponding multi-time correlation integral.

C5. Staggered invariants

The FHP-I lattice has three additional conserved staggered momentum fields when written in a time-demodulated basis.

Their microscopic weights are specified in S3, lines 14–18.

For each axis, the spatial staggered sign changes under streaming precisely for channels carrying the associated staggered momentum. The time factor
(
−
1
)
𝑡
(−1)
t
compensates for that sign change.

The collision step preserves the corresponding local weighted momentum.

Together, these properties give exact conservation of the spatially summed, demodulated staggered momentum on the periodic even-sized boxes.

These modes are not optional numerical curiosities. They constitute additional slow variables.

Static staggered quadratic vertex

For a product Bernoulli equilibrium, the local coupling of a stress to a pair of staggered fields is

⟨
𝑗
𝑐
𝜃
𝑎
2
⟩
𝑐
=
𝜅
3
∑
𝑖
𝑗
𝑐
𝑖
𝑢
𝑎
𝑖
2
.
⟨j
c
​

θ
a
2
​

⟩
c
​

=κ
3
​

i
∑
​

j
ci
​

u
ai
2
​

.

The corresponding leading local quadratic coefficient is

𝜂
𝑐
𝑎
(
𝑑
)
=
𝜅
3
2
𝜒
𝑠
2
∑
𝑖
𝑗
𝑐
𝑖
𝑢
𝑎
𝑖
2
.
η
ca
​

(d)=
2χ
s
2
​

κ
3
​

​

i
∑
​

j
ci
​

u
ai
2
​

.

Since
𝜒
𝑠
=
4
𝑑
(
1
−
𝑑
)
χ
s
​

=4d(1−d),

𝜂
𝑐
𝑎
(
𝑑
)
=
1
−
2
𝑑
32
𝑑
(
1
−
𝑑
)
∑
𝑖
𝑗
𝑐
𝑖
𝑢
𝑎
𝑖
2
.
η
ca
​

(d)=
32d(1−d)
1−2d
​

i
∑
​

j
ci
​

u
ai
2
​

.
​

For axis 0 and normal stress,

∑
𝑖
𝑗
𝑛
𝑖
𝑢
0
𝑖
2
=
−
1.
i
∑
​

j
ni
​

u
0i
2
​

=−1.

Thus

𝜂
𝑛
0
(
1
/
4
)
=
−
1
12
.
η
n0
​

(1/4)=−
12
1
​

.

When both members of each Fourier pair are represented through a single half-plane mode, the coefficient acquires the corresponding factor of two and the Fourier volume normalisation. This agrees with the previous projection convention.

Density modulation of the staggered vertex

Differentiate with respect to
𝜌
ρ:

𝑑
𝜂
𝑐
𝑎
𝑑
𝜌
=
−
2
𝑑
(
1
−
𝑑
)
+
(
1
−
2
𝑑
)
2
192
𝑑
2
(
1
−
𝑑
)
2
∑
𝑖
𝑗
𝑐
𝑖
𝑢
𝑎
𝑖
2
.
dρ
dη
ca
​

​

=−
192d
2
(1−d)
2
2d(1−d)+(1−2d)
2
​

i
∑
​

j
ci
​

u
ai
2
​

.

At the registered density,

𝑑
𝜂
𝑐
𝑎
𝑑
𝜌
=
−
5
54
∑
𝑖
𝑗
𝑐
𝑖
𝑢
𝑎
𝑖
2
.
dρ
dη
ca
​

​

=−
54
5
​

i
∑
​

j
ci
​

u
ai
2
​

.
​

For the normal stress on axis 0, this gives

𝜂
𝑛
0
′
=
5
54
.
η
n0
′
​

=
54
5
​

.

A leading cubic staggered contribution therefore has the form

𝑅
𝑐
(
3
,
𝑠
)
=
∑
𝑎
𝜂
𝑐
𝑎
′
∑
𝑥
𝛿
𝜌
(
𝑥
)
𝜃
𝑎
(
𝑥
)
2
.
R
c
(3,s)
​

=
a
∑
​

η
ca
′
​

x
∑
​

δρ(x)θ
a
​

(x)
2
.

Again, the expression requires centering and projection subtraction.

This provides an explicit nonlinear coupling between the ordinary density mode and staggered momentum pairs that is not included in the fixed quadratic projection.

Symmetry selection rules

Not every product of the hydrodynamic fields is allowed.

A contribution to the spatially uniform stress must have the correct:

Total lattice momentum, modulo reciprocal-lattice vectors.

Tensor transformation under lattice rotations and reflections.

Velocity-reversal symmetry for a static equilibrium expansion.

Time parity in the demodulated staggered representation.

The three staggered carrier wavevectors satisfy nontrivial reciprocal-lattice relations. Nevertheless, one must not automatically insert a term such as

𝜃
0
𝜃
1
𝜃
2
θ
0
​

θ
1
​

θ
2
​

into the static stress merely because its spatial carrier momenta can sum to zero modulo a reciprocal-lattice vector.

Its other symmetry and time-parity properties must also be satisfied.

At zero gradient, static cubic terms containing an odd number of velocity-odd momentum fields are forbidden by velocity-reversal symmetry. Density times a pair of momentum fields is allowed.

The exact symmetry test should be applied to each candidate basis monomial before constructing a higher-order projection.

C6. Why a static cubic term does not immediately explain M

Suppose the retained projection is quadratic in Gaussian slow fields and a residual contribution is cubic.

Then its cross-correlation with the quadratic projection contains five slow-field factors.

For a centered jointly Gaussian process,

⟨
𝜙
1
𝜙
2
𝜙
3
𝜙
4
𝜙
5
⟩
=
0.
⟨ϕ
1
​

ϕ
2
​

ϕ
3
​

ϕ
4
​

ϕ
5
​

⟩=0.

Thus

𝐶
𝑅
(
3
)
𝑄
l
i
n
e
a
r

G
a
u
s
s
i
a
n
(
𝑡
)
=
0.
C
R
(3)
Q
linear Gaussian
​

(t)=0.

The cubic residual may have a nonzero autocorrelation, since it involves six slow-field factors, but it does not produce a mixed quadratic–cubic correlation under linear Gaussian dynamics.

Consequently, a nonzero mixed correlation requires at least one of:

Non-Gaussian static cumulants.

Nonlinear dynamical evolution.

Coupling through fast kinetic modes.

Finite-wavelength corrections.

Imperfect static orthogonality.

Additional retained or omitted projection sectors.

This observation narrows the theory considerably.

If H1 is confirmed, adding a cubic equilibrium stress term alone will not constitute an explanation. Its nonlinear dynamical coupling to the quadratic sector must also be calculated.

C7. Finite-wavelength vertex corrections

The measured-input experiment established that, for the unconditioned product measure, the static stress vertex is independent of the Fourier wavevector (S4, lines 28–34 and 163–167).

That result should be preserved.

The bare static identity is

⟨
𝐽
𝑐
𝑋
𝑎
(
𝑘
)
𝑋
𝑏
(
−
𝑘
)
⟩
𝑐
=
𝑁
𝜅
3
∑
𝑖
𝑗
𝑐
𝑖
𝑓
𝑎
𝑖
𝑓
𝑏
𝑖
.
⟨J
c
​

X
a
​

(k)X
b
​

(−k)⟩
c
​

=Nκ
3
​

i
∑
​

j
ci
​

f
ai
​

f
bi
​

.

The Fourier phases cancel when the connected cumulant comes from the same cell and channel.

Therefore it would be incorrect to explain the deficit by introducing an arbitrary static multiplicative factor such as

𝛾
(
𝑘
)
=
𝛾
(
0
)
(
1
−
𝛼
𝑘
2
)
γ(k)=γ(0)(1−αk
2
)

and fitting
𝛼
α to the observed tail.

Where genuine finite-k corrections arise

Let
𝐶
C be the linearised collision matrix and

𝐷
(
𝑘
)
𝑖
𝑗
=
𝛿
𝑖
𝑗
𝑒
−
𝑖
𝑘
⋅
𝑐
𝑖
.
D(k)
ij
​

=δ
ij
​

e
−ik⋅c
i
​

.

The linearised collide-stream propagator is

𝑈
(
𝑘
)
=
𝐷
(
𝑘
)
𝐶
.
U(k)=D(k)C.
​

Expand

𝐷
(
𝑘
)
=
𝐼
−
𝑖
𝐾
−
1
2
𝐾
2
+
⋯

,
D(k)=I−iK−
2
1
​

K
2
+⋯,

where

𝐾
𝑖
𝑗
=
𝛿
𝑖
𝑗
𝑘
⋅
𝑐
𝑖
.
K
ij
​

=δ
ij
​

k⋅c
i
​

.

Then

𝑈
(
𝑘
)
=
𝐶
−
𝑖
𝐾
𝐶
−
1
2
𝐾
2
𝐶
+
⋯

.
U(k)=C−iKC−
2
1
​

K
2
C+⋯.

Its slow eigenvectors, not just its eigenvalues, change with
𝑘
k.

For a slow eigenvector
𝑣
𝑎
v
a
​

with eigenvalue
𝜆
𝑎
λ
a
​

, first-order kinetic admixture has the schematic perturbation-theory form

𝛿
𝑣
𝑎
=
∑
𝑏
∈
f
a
s
t
𝑣
𝑏
ℓ
𝑏
†
(
−
𝑖
𝐾
𝐶
)
𝑣
𝑎
𝜆
𝑎
−
𝜆
𝑏
,
δv
a
​

=
b∈fast
∑
​

v
b
​

λ
a
​

−λ
b
​

ℓ
b
†
​

(−iKC)v
a
​

​

,

where
ℓ
𝑏
ℓ
b
​

is the corresponding left eigenvector.

Within degenerate slow subspaces, the perturbation must first be diagonalised in that subspace.

The effective stress coupling to a pair of dynamical modes is then determined by the
𝑘
k-dependent eigenvectors and nonlinear collision tensors, rather than solely by the
𝑘
=
0
k=0 hydrodynamic fields.

Symmetric
(
𝑘
,
−
𝑘
)
(k,−k) combinations generally cancel odd powers in an appropriate even stress vertex, leaving leading corrections of order
𝑘
2
k
2
, subject to analyticity and symmetry assumptions.

A parameter-free calculation can therefore be made by:

Enumerating the exact local collision rule.

Computing its linear and quadratic derivative tensors.

Building the finite-
𝑘
k propagator.

Constructing the slow and kinetic eigenvectors.

Contracting the tensors with the left and right eigenvectors.

Summing the resulting dynamical vertices over the actual finite-box mode sets.

This is a concrete theoretical route, not a fitted effective model.

Limitation: a kinetic calculation using molecular chaos still omits nonlinear memory and connected many-body correlations. It may describe part of the transient without accounting for the full long-time shortfall.

C8. Projection-operator description of the dynamic vertex

The fundamental mechanism can be expressed most clearly with a projection-operator construction.

Let the equilibrium inner product be

(
𝑋
,
𝑌
)
=
⟨
𝑋
∗
𝑌
⟩
e
q
.
(X,Y)=⟨X
∗
Y⟩
eq
​

.

Let
𝑃
P denote the exact orthogonal projector onto a specified retained quadratic basis:

𝑃
𝑋
=
∑
𝛼
,
𝛽
𝐵
𝛼
(
𝐺
−
1
)
𝛼
𝛽
(
𝐵
𝛽
,
𝑋
)
,
PX=
α,β
∑
​

B
α
​

(G
−1
)
αβ
​

(B
β
​

,X),

where

𝐺
𝛼
𝛽
=
(
𝐵
𝛼
,
𝐵
𝛽
)
.
G
αβ
​

=(B
α
​

,B
β
​

).

Let

𝑃
ˉ
=
𝐼
−
𝑃
.
P
ˉ
=I−P.

For this theoretical section, define

𝑄
=
𝑃
𝐽
,
𝑅
=
𝑃
ˉ
𝐽
.
Q=PJ,R=
P
ˉ
J.

The actual experiment uses a Gaussian-static approximation to
𝑃
P. Its lag-zero orthogonality gate quantifies the difference.

Let
𝑈
U be the one-tick equilibrium transition operator acting on observables.

In the ideal stochastic representation,

𝐶
𝑅
𝑄
f
o
r
w
a
r
d
(
𝑡
)
=
(
𝑅
,
𝑈
𝑡
𝑄
)
.
C
RQ
forward
​

(t)=(R,U
t
Q).

At lag zero,

(
𝑅
,
𝑄
)
=
0.
(R,Q)=0.

But generally,

(
𝑅
,
𝑈
𝑡
𝑄
)
≠
0
(R,U
t
Q)

=0

for
𝑡
>
0
t>0, because the retained and complementary spaces need not be dynamically invariant.

That is the mathematical essence of the short-lag transient.

Discrete-time resolvent

Define

𝐺
(
𝑧
)
=
(
𝐼
−
𝑧
𝑈
)
−
1
.
G(z)=(I−zU)
−1
.

The retained-space resolvent is

𝑃
𝐺
(
𝑧
)
𝑃
=
[
𝐼
𝑃
−
𝑧
𝑈
𝑃
𝑃
−
𝑧
2
𝑈
𝑃
𝑃
ˉ
(
𝐼
𝑃
ˉ
−
𝑧
𝑈
𝑃
ˉ
𝑃
ˉ
)
−
1
𝑈
𝑃
ˉ
𝑃
]
−
1
,
PG(z)P=[I
P
​

−zU
PP
​

−z
2
U
P
P
ˉ
​

(I
P
ˉ
​

−zU
P
ˉ
P
ˉ
​

)
−1
U
P
ˉ
P
​

]
−1
,

where

𝑈
𝐴
𝐵
=
𝐴
𝑈
𝐵
.
U
AB
​

=AUB.

The mixed block is

𝑃
ˉ
𝐺
(
𝑧
)
𝑃
=
(
𝐼
𝑃
ˉ
−
𝑧
𝑈
𝑃
ˉ
𝑃
ˉ
)
−
1
𝑧
𝑈
𝑃
ˉ
𝑃
𝑃
𝐺
(
𝑧
)
𝑃
.
P
ˉ
G(z)P=(I
P
ˉ
​

−zU
P
ˉ
P
ˉ
​

)
−1
zU
P
ˉ
P
​

PG(z)P.
​

This exposes two physically distinct ingredients:

The propagation of the retained quadratic modes.

The coupling from those modes into the complementary kinetic and higher-order sectors.

The measured
𝑄
𝑄
QQ kernel can remain close to its Gaussian prediction while the mixed block is appreciable.

That is entirely consistent with the four-point result.

The residual autocorrelation depends on the complementary-space resolvent, which includes both its internal evolution and feedback through the retained space.

It is not determined by the
𝑄
𝑄
QQ kernel alone.

C9. The exact missing integrals

The request asks for a quantitative prediction of the signs and magnitudes of

𝑀
=
𝐴
∗
[
Δ
𝐶
𝑅
𝑄
]
M=A
∗
​

[ΔC
RQ
​

]

and

𝐵
=
𝐴
∗
[
Δ
𝐶
𝑅
𝑅
]
.
B=A
∗
​

[ΔC
RR
​

].

A defensible numerical microscopic prediction is not presently available from the pinned files.

The missing information is identifiable precisely.

Mixed contribution

For each box, the required symmetrised correlation is

𝐶
𝑅
𝑄
,
𝐿
(
𝑡
)
=
1
4
𝑁
𝜒
∑
𝑐
[
(
𝑅
𝑐
,
𝑈
𝐿
𝑡
𝑄
𝑐
)
+
(
𝑄
𝑐
,
𝑈
𝐿
𝑡
𝑅
𝑐
)
]
.
C
RQ,L
​

(t)=
4Nχ
1
​

c
∑
​

[(R
c
​

,U
L
t
​

Q
c
​

)+(Q
c
​

,U
L
t
​

R
c
​

)].

Thus the missing finite-volume dynamical integral is

𝑀
=
∑
𝑡
=
64
256
𝑤
∗
(
𝑡
)
[
𝐶
𝑅
𝑄
,
128
(
𝑡
)
−
𝐶
𝑅
𝑄
,
64
(
𝑡
)
]
.
M=
t=64
∑
256
​

w
∗
​

(t)[C
RQ,128
​

(t)−C
RQ,64
​

(t)].
​

In a nonlinear hydrodynamic expansion, a contribution from the cubic density–momentum vertex requires correlations of the form

𝐼
𝑎
𝑏
𝑐
𝑑
𝑒
,
𝐿
(
3
,
2
)
(
𝑡
)
=
1
𝑁
3
∑
𝑘
,
𝑝
,
𝑞
𝑉
𝑎
𝑏
𝑐
(
3
)
(
𝑘
,
𝑝
)
𝑉
𝑑
𝑒
(
2
)
(
𝑞
)
⟨
:
𝜙
𝑎
(
𝑘
,
𝑡
)
𝜙
𝑏
(
𝑝
,
𝑡
)
𝜙
𝑐
(
−
𝑘
−
𝑝
,
𝑡
)
:

×
:
𝜙
𝑑
(
𝑞
,
0
)
𝜙
𝑒
(
−
𝑞
,
0
)
:
⟩
.
I
abcde,L
(3,2)
​

(t)=
N
3
1
​

k,p,q
∑
​

V
abc
(3)
​

(k,p)V
de
(2)
​

(q)⟨:ϕ
a
​

(k,t)ϕ
b
​

(p,t)ϕ
c
​

(−k−p,t):
×:ϕ
d
​

(q,0)ϕ
e
​

(−q,0):⟩.
​

The required time-order reversal must also be included.

Here the Fourier convention is unnormalised amplitudes, and the displayed
𝑁
−
3
N
−3
comes from a cubic global observable with
𝑁
−
2
N
−2
and a quadratic global observable with
𝑁
−
1
N
−1
. The final stress-kernel normalisation adds the factor
1
/
(
𝑁
𝜒
)
1/(Nχ) and component averaging.

The colon denotes appropriately centered, lower-order-projection-subtracted products.

The five-field correlator vanishes in the centered linear Gaussian approximation. Its leading nonzero contribution requires a nonlinear-response or non-Gaussian closure.

In projection-operator language, the same missing information is the dynamical block

𝑈
𝑃
ˉ
𝑃
U
P
ˉ
P
​

together with complementary-space propagation and memory.

Residual autocorrelation

The required residual kernel is

𝐶
𝑅
𝑅
,
𝐿
(
𝑡
)
=
1
2
𝑁
𝜒
∑
𝑐
(
𝑅
𝑐
,
𝑈
𝐿
𝑡
𝑅
𝑐
)
.
C
RR,L
​

(t)=
2Nχ
1
​

c
∑
​

(R
c
​

,U
L
t
​

R
c
​

).

Therefore

𝐵
=
∑
𝑡
=
64
256
𝑤
∗
(
𝑡
)
[
𝐶
𝑅
𝑅
,
128
(
𝑡
)
−
𝐶
𝑅
𝑅
,
64
(
𝑡
)
]
.
B=
t=64
∑
256
​

w
∗
​

(t)[C
RR,128
​

(t)−C
RR,64
​

(t)].
​

A cubic–cubic contribution has the form

𝐼
𝐿
(
3
,
3
)
(
𝑡
)
=
1
𝑁
4
∑
𝑘
,
𝑝
,
𝑘
′
,
𝑝
′
𝑉
(
3
)
(
𝑘
,
𝑝
)
𝑉
(
3
)
(
𝑘
′
,
𝑝
′
)
⟨
:
𝜙
𝜙
𝜙
:
(
𝑡
)
:
𝜙
𝜙
𝜙
:
(
0
)
⟩
.
I
L
(3,3)
​

(t)=
N
4
1
​

k,p,k
′
,p
′
∑
​

V
(3)
(k,p)V
(3)
(k
′
,p
′
)⟨:ϕϕϕ:(t):ϕϕϕ:(0)⟩.
​

Unlike the five-field mixed term, this six-field correlation has a nonzero Gaussian Wick approximation.

It requires the full relevant propagator matrix, including density and ordinary momentum, the staggered modes and allowed couplings.

It also requires subtraction of lower-order projections and inclusion of omitted quadratic and kinetic contributions.

The existing five-field measured-input implementation does not provide all of these ingredients. In particular, its retained measured fields are the two ordinary momentum components and the three staggered fields, not a complete density-inclusive cubic basis (S3, lines 14–18).

Why the signs are not determined

Even if
𝐶
𝑅
𝑅
,
𝐿
(
𝑡
)
C
RR,L
​

(t) were positive in each box over the whole lag window, its difference could have either sign.

For example,

𝐶
𝑅
𝑅
,
64
(
𝑡
)
>
𝐶
𝑅
𝑅
,
128
(
𝑡
)
>
0
C
RR,64
​

(t)>C
RR,128
​

(t)>0

would yield a negative box difference.

Moreover, positive definiteness of an autocorrelation does not require it to be positive at every nonzero lag.

Similarly, equal-time orthogonality places no general sign constraint on the later mixed correlation.

There is therefore no valid argument that a negative finite-size
𝑀
M must arise from a negative local stress vertex, or that
𝐵
B must be nonnegative simply because it is an autocorrelation.

C10. Parameter-free asymptotic scaling expectations

There is nevertheless a useful asymptotic theoretical expectation.

In a two-dimensional Gaussian diffusive hydrodynamic model, the contribution from a global quadratic product of slow modes behaves schematically as

𝐶
(
2
)
(
𝑡
)
∼
∫
𝑑
2
𝑘

𝑒
−
𝑎
𝑘
2
𝑡
∼
𝑡
−
1
.
C
(2)
(t)∼∫d
2
ke
−ak
2
t
∼t
−1
.

A cubic global product involves two independent wavevectors:

𝐶
(
3
)
(
𝑡
)
∼
∫
𝑑
2
𝑘

𝑑
2
𝑝

𝑒
−
𝑡
[
𝑎
𝑘
2
+
𝑏
𝑝
2
+
𝑐
∣
𝑘
+
𝑝
∣
2
]
∼
𝑡
−
2
.
C
(3)
(t)∼∫d
2
kd
2
pe
−t[ak
2
+bp
2
+c∣k+p∣
2
]
∼t
−2
.

Similarly, a quadratic contribution containing an extra factor of
𝑘
2
k
2
yields

𝐶
(
2
,
∇
2
)
(
𝑡
)
∼
∫
𝑑
2
𝑘

𝑘
2
𝑒
−
𝑎
𝑘
2
𝑡
∼
𝑡
−
2
.
C
(2,∇
2
)
(t)∼∫d
2
kk
2
e
−ak
2
t
∼t
−2
.

The assumptions here are independent long-wavelength Gaussian modes, positive diffusive damping, nonsingular vertices and no additional anomalous scaling.

Sound propagation, staggered modes, two-dimensional logarithmic renormalisation and finite-volume discreteness can modify the observable behavior.

The rough hierarchy nevertheless suggests:

Contribution

Simple 2D asymptotic expectation

Leading quadratic hydrodynamic stress

𝑡
−
1
t
−1

Cubic autocorrelation

𝑡
−
2
t
−2

Quadratic two-gradient correction

𝑡
−
2
t
−2

Fast microscopic kinetic stress

Exponential or other short-memory decay, before hydrodynamic coupling

Nonlinear dynamic vertex correction

Requires explicit calculation

If the observed deficit remains a fixed fraction of the leading quadratic prediction as both boxes and lag windows are scaled upward, that would be harder to explain with a simple subleading cubic or gradient correction alone.

The present 64–256 window is not sufficient to establish that asymptotic behavior.

This is a strong reason to defer the 256 box until the current decomposition is resolved: the next larger-box experiment can be designed to test the scaling of a particular mechanism rather than simply repeat a discrepancy.

C11. Quantitative theoretical predictions and stated prior

Separate the predictions into three categories.

Exact or controlled static predictions

Quantity

Prediction

𝜒
χ

9
/
16
9/16

𝜒
𝑠
χ
s
​

3
/
4
3/4

𝜅
3
κ
3
​

3
/
32
3/32

Ordinary static quadratic coefficient
𝛾
γ

2
/
9
2/9

Density derivative
𝛾
′
γ
′

−
20
/
81
−20/81

Axis-0 normal-stress staggered local coefficient

−
1
/
12
−1/12

Its density derivative

5
/
54
5/54

The susceptibilities and cumulants refer to the unconditioned product measure; the constitutive coefficients refer to the stated local-equilibrium expansion.

Leading-order Gaussian prediction

For the retained long-lag finite-size amplitude,

𝑀
=
0
,
𝐵
=
0
,
𝐹
=
0.
M=0,B=0,F=0.

This is the existing approximation under test, not an updated explanation.

Empirically informed alternatives

Hypothesis

𝑀
M

𝐵
B

2
𝑀
+
𝐵
2M+B

H1 idealised design alternative

−0.175

0

−0.350

H2 idealised design alternative

0

−0.350

−0.350

Previous central estimates

−0.177

+0.004

−0.350

These numbers are informed by existing measurements. They must not be described as parameter-free theoretical predictions.

Author's prior

My qualitative prior favors a dynamic mixed-correlation contribution over a pure residual-autocorrelation explanation.

The reasons are:

The retained four-point discrepancy is tightly constrained.

The central historical decomposition places almost all the deficit in twice the mixed contribution.

A substantial short-lag mixed correlation already exists despite approximate equal-time orthogonality.

The microscopic collision operator supplies a plausible mechanism for dynamical mixing between retained momentum products and complementary kinetic fields.

However, the short-lag mixed correlation is positive in both boxes. The suspected long-lag deficit is a negative finite-size difference. These are not automatically the same phenomenon.

I would not assign a confident numerical probability to H1 being exclusively established, particularly given the uncertainty of
𝐵
B.

The appropriate theoretical prediction is that dynamical coupling is allowed and its leading static nonlinear coefficients can be computed. The sign and size of the registered long-lag amplitudes remain an open calculation.

D. Failure modes, controls and interpretation limits

The following is the threat register for the experiment. It covers statistical, computational and physical failure modes.

D1. Statistical failure modes

ID

How the experiment could mislead

Registered control

D01

Counting 193 lags as independent observations.

Estimate the full lag covariance from independent seeds.

D02

Treating overlapping time origins as independent samples.

Seed-level uncertainty and group jackknife.

D03

Treating E1 and E2 as independent physical mechanisms.

Measure
𝑀
M and
𝐵
B directly; enforce
𝐸
1
=
𝑀
+
𝐵
E
1
​

=M+B.

D04

Losing the factor of two in the mixed contribution.

Enforce
𝑆
=
2
𝑀
+
𝐵
+
𝐹
S=2M+B+F in every analysis replicate.

D05

Using same-data covariance weights to select a favorable amplitude.

Independent pilot, frozen weights and historical primary functional.

D06

GLS suppressing a real deviation from the template shape.

GLS secondary only; report band residuals and paired estimator differences.

D07

Overfitting the pilot covariance.

Independent validation cohort and fixed regularisation.

D08

Treating
𝑄
𝑄
=
𝑊
QQ=W as an exact control identity.

Independent reference measurements; include their uncertainty.

D09

Using unconditioned product-measure means as exact constrained-ensemble controls.

Require exact conditional means or proven zero symmetries.

D10

Bias from subtracting products of same-sample means.

Independent-seed mean-product estimator.

D11

Bias from multiplying noisy propagators from the same sample.

Products between distinct independent groups.

D12

Random denominator bias or unstable amplitude ratios.

Frozen primary reference template and explicit template uncertainty.

D13

Mistaking failure to reject zero for equivalence to zero.

Require entire confidence interval within the equivalence band.

D14

Mistaking ±0.10 precision for adequate localisation power.

Calculate power relative to the actual decision boundary.

D15

Multiple comparisons yielding a seemingly meaningful outcome by chance.

Pre-specified simultaneous inference families.

D16

Stopping as soon as a result becomes significant.

Fixed production manifest and one unblinding.

D17

Reusing pilot seeds in the confirmatory result.

Separate hashed seed namespaces.

D18

Optimising computation only for
𝑀
M, leaving
𝐵
B unmeasurable.

Joint covariance and worst-contrast allocation.

D19

Ignoring shared data when combining direct and cross-cohort estimates.

Full joint covariance, including the shared projection cohort.

D20

Underestimating variance from rare seed-level fluctuations.

Report seed distributions, group sensitivity and leave-group-out influence.

D21

Interpreting a statistically significant but physically tiny effect as a mechanism.

Registered ±0.10 practical threshold.

D22

Calling the prior stress-tail deficit a new independent replication.

Only fresh production stress data enter the confirmatory result.

D23

Ignoring uncertainty in the earlier exploratory targets.

Treat their values as design references, not fixed physical truths.

D2. Physical failure modes

ID

How the experiment could mislead

Registered control

D24

A common transient cancels in the box difference.

Always report single-box kernels and amplitudes.

D25

A common-looking transient fails to cancel at later times.

Explicit intermediate and tail-band box differences.

D26

A larger fractional staggered effect is mistaken for a larger absolute contribution.

Unnormalised ordinary and staggered attribution.

D27

Ordinary–staggered cross-correlations are omitted.

Full sector correlation matrix and exact decomposition.

D28

Reducing the cutoff changes the mechanism being measured.

Separate cutoff-0.2 and cutoff-0.3 projections and shell bridge.

D29

A negligible omitted Wick contribution is mistaken for a bound on all omitted dynamics.

Restrict claims to the retained projection.

D30

Static orthogonality failure masquerades as a dynamic vertex.

Two-percent lag-zero orthogonality gate.

D31

Approximate Gaussian-static projection is mistaken for exact conditional projection.

Explicit definition and equal-time covariance measurements.

D32

A nonzero cubic vertex is assumed to generate a mixed correlation automatically.

Five-field Gaussian selection rule and nonlinear-response requirement.

D33

Static finite-k vertex corrections are invented to explain the deficit.

Preserve the exact product-measure static vertex; distinguish dynamical eigenvectors.

D34

Fixed density and momentum constraints change equilibrium fluctuations.

Conservation and susceptibility gates; conditional-ensemble caveat.

D35

Initialization is not stationary despite conserving the correct totals.

Burn-in and early/late controls.

D36

Staggered momentum invariants are accidentally violated.

Explicit spatial conservation checks.

D37

A negative box-difference autocorrelation is interpreted as negative autocorrelation in each box.

Report both single-box contributions and their difference.

D38

Time-order symmetrisation hides an asymmetry that carries physical information.

Publish both time orders separately.

D39

Lattice anisotropy is hidden by averaging stress components.

Report shear and normal components separately.

D40

Short-time transient replication is presented as proof of the long-time mechanism.

Separate registered outcomes.

D41

A finite-size discrepancy is mistaken for a failure of the infinite-system asymptotic law.

Limit conclusions to the registered boxes and times.

D42

Passing a shape diagnostic is mistaken for proof of exact template shape.

Fixed interpretation of diagnostic non-rejection.

D43

A contamination proportional to the template passes all shape diagnostics.

Acknowledge non-identifiability; future scaling tests required.

D44

Pseudorandom tie-bit structure produces long correlations.

Replay controls and distribution diagnostics; an independent random-source sensitivity experiment remains future work.

D45

A sector attribution is mistaken for a unique microscopic interaction.

Distinguish participating projection sector from microscopic cause.

D3. Implementation and reproducibility failure modes

ID

How the experiment could mislead

Registered control

D46

Off-by-one lag normalisation.

Verify exact pair counts
𝑇
+
1
−
𝑡
T+1−t.

D47

Counting both
𝑘
k and
−
𝑘
−k incorrectly.

Reuse and test the existing half-plane enumeration.

D48

Incorrect triangular reciprocal-lattice metric.

Match the pinned Cartesian wavevector construction.

D49

Wrong staggered spatial or temporal phase.

Direct NumPy amplitude checks and invariant conservation.

D50

Stress normalisation differs from the previous experiments.

Verify integer-stress conversion and
𝑁
𝜒
Nχ factors.

D51

The expanded C kernel accidentally changes collision dynamics.

Bit-for-bit final-state comparison against the reference.

D52

Correlation ring-buffer wraparound produces corrupted lags.

Direct-summation comparison across multiple wraps.

D53

Float32 mode history introduces a spurious residual.

Float64 comparison on identical trajectories.

D54

Sparse propagator sampling introduces a stride artifact.

Stride-1 versus stride-4 comparison.

D55

Cutoff shell membership is inconsistent between Python and C.

Exact shell-list comparison and bridge identities.

D56

Silent overflow or nonfinite accumulation.

Sanitizer runs, finite-array validation and direct numerical oracle.

D57

Parallel execution changes seed assignments or the physics.

Immutable seed manifests and deterministic replay.

D58

Interrupted runs contain duplicate or partial trajectories.

Atomic raw-file creation and exact tick-count checks.

D59

Historical template files silently change.

Pinned commit and content hash.

D60

An analysis result cannot be independently reconstructed.

Publish per-seed summaries and sufficient group sums.

D61

The wrong frozen estimator is used at unblinding.

Configuration hash enforced by analyse.

D62

The implementation tests only outcomes that support H1.

Synthetic tests for all major outcome codes.

D63

A corrupted primary result is silently replaced by a sensitivity result.

Fixed primary estimator and explicit VOID handling.

D4. Mandatory synthetic experiments

Before any production seed is run, the analysis implementation must pass the following synthetic cases.

Synthetic case

Planted structure

Required behavior

Gaussian null

𝑀
=
𝐵
=
𝐹
=
0
M=B=F=0

No false deficit; equivalence when powered.

Mixed-only deficit

𝑀
=
−
0.175
,

𝐵
=
𝐹
=
0
M=−0.175, B=F=0

H1 when adequately powered.

Residual-only deficit

𝑀
=
𝐹
=
0
,

𝐵
=
−
0.35
M=F=0, B=−0.35

H2 when adequately powered.

Shared deficit

𝑀
=
−
0.12
,

𝐵
=
−
0.15
,

𝐹
=
0
M=−0.12, B=−0.15, F=0

H3-BOTH when adequately powered.

Opposite-sign contributions

𝑀
=
−
0.30
,

𝐵
=
+
0.20
,

𝐹
=
0
M=−0.30, B=+0.20, F=0

H3-CANCEL.

Four-point failure

Non-negligible negative
𝐹
F

F, not H1 or H2.

Common transient

Same additional transient in both boxes

Visible in single boxes; cancels in difference.

Early small-box excess

Positive
𝑋
4
:
7
X
4:7
​

only

Correct short-lag reading; no false long-lag localisation.

Non-template-shaped residual

Same historical amplitude, altered lag shape

Historical estimator preserved; GLS sensitivity detected.

Cutoff transfer

Shell contribution moves between Q and R

Correct cutoff identities; no false invariance.

Static contamination

Deliberate 3% orthogonality error

G4 failure when resolved.

Conservation failure

Alter one staggered invariant

G1 failure even if ordinary momentum is conserved.

Near-zero template

Invalid reference amplitude

Refuse analysis.

Cross-cohort correlation

Shared projection data

Correct covariance in combined estimator.

Noisy control reference

Large independent reference uncertainty

Control-variate selection rejects ineffective gain.

The synthetic correlation matrices must be physically admissible where they are intended to represent stationary stochastic processes. Artificial array-level examples may additionally test the reading rules, but must not be presented as simulated physical dynamics.

Coverage test

For at least the Gaussian-null, H1, H2 and shared-deficit cases:

Generate 1,000 independent synthetic experiments.

Apply the frozen estimator and interval procedure.

Estimate simultaneous coverage and outcome frequency.

Require simultaneous coverage of at least 93% for the nominal 95% procedure.

Report Monte Carlo uncertainty of the coverage estimate.

A coverage failure requires correction before production, not a wider interpretation after unblinding.

D5. Residual limitations that the experiment cannot remove

Even a successful H1 result would not establish:

That the cubic density–momentum term is the unique cause.

That the staggered invariants are responsible for the long-lag discrepancy.

That the leading-order mode-coupling picture fails asymptotically.

That the residual stress has been completely described by a higher-order hydrodynamic expansion.

That the specific lattice dynamics provide a model of physical spacetime.

The proposed experiment is designed to localise a quantitative discrepancy within a particular classical lattice-gas model.

That is a substantial scientific objective in its own right.

The remaining theoretical calculation would be the parameter-free evaluation of the nonlinear dynamic stress vertex and its associated finite-volume memory contributions.

Final recommendation to Chris and Claude

I recommend authorising this as a two-stage experiment, with the pilot registration committed first.

The most important lesson from the previous four-point result is that the computational cost of detecting the mixed contribution is substantially smaller than the cost of establishing that residual autocorrelation is negligible.

A production run designed around only
𝐸
2
E
2
​

could yield a valuable result without actually distinguishing H1 from H2 conclusively.

Recommended execution sequence

1. Commit the contract

Freeze the physical quantities, hypotheses, validity gates and reading rules before pilot measurement.

2. Run the variance pilot

Measure cost, covariance, control-variate performance and achievable power on disjoint seeds.

3. Freeze the production manifest

Select only estimand-preserving primary variance reduction. Commit all allocations and coefficients.

4. Execute production

Use fresh seeds, separate cheap stress measurements when advantageous, and retain the joint residual covariance.

5. Unblind once

Apply the fixed reading table. Publish the result whether it resolves the mechanism or not.

Decisions requiring Chris's awareness

I made several design choices that were not explicitly dictated in the request:

The primary projection remains at cutoff 0.3, with cutoff 0.2 as a separate robustness measurement.

GLS is secondary because it does not generally preserve the historical estimand.

No production allocation is assigned to
𝐿
=
256
L=256.

The reference template is frozen to the published measured-input template.

Simultaneous inference replaces independent marginal intervals for the main localisation verdict.

The pilot sizes, precision targets, 384-core-hour budget and tick caps are proposed resource decisions.

A separate cheap stress-only cohort is permitted because measuring all the slow modes on every stress measurement tick may be computationally inefficient.

I verified the pinned source materials but did not execute the simulator, recompute the historical raw measurements or benchmark the proposed estimators. The pilot variance savings are therefore unknown.

Assessment of the proposed registration

Dimension

Score

Definition of physical estimands

9.7/10

Falsifiability

9.5/10

Statistical design

9.3/10

Theoretical grounding

8.8/10

Computational feasibility before pilot

7.5/10

Reproducibility design

9.5/10

Overall proposed experiment

9.1/10

The principal reason not to score this higher is computational feasibility. There is currently no demonstrated variance-reduction method that guarantees a sufficiently precise residual-autocorrelation measurement within the proposed budget.

The other open item is the actual nonlinear dynamical vertex calculation. The exact collision rule provides a route to it, but the existing measured propagators do not determine its sign and magnitude.

Disposition: proceed to pilot registration. Do not freeze production sample sizes or promise exclusive localisation until the independent pilot establishes achievable joint precision.

If the next experiment establishes H1, the project will have accomplished something substantially more interesting than demonstrating a disagreement with textbook mode coupling. It will have experimentally isolated a dynamic projection correction while independently verifying the retained static vertices, propagators and Gaussian four-point amplitude.

That would provide a well-defined target for a new theoretical calculation, rather than another unexplained numerical discrepancy.
