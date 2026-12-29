# XB-16 | Where the recoil goes

[Registration](2026-12-29_xb16_momentum_ledger_REGISTRATION.md) ·
[Observer](../src/simtheory/momentum_ledger.py) ·
[Replay and scoring](../experiments/xb16_momentum_ledger.py) ·
[Tests](../tests/test_momentum_ledger.py)

Registration SHA-256 425abf1b9ce036d654e846a9aa8e5b029dc5128501f7801392627629c68a8e2d.
QD, 2026-12-29. Base 5c8f0ea85220430b4f74cada02fbdcf71232685d.
[XB-15 law](../docs/contracts/CONTRACT_MassiveWalker_v0.2.md),
[histories](2026-12-28_free_recoil.md) and
[review, part 4](../docs/reviews/REVIEW_ReactiveMD_v0.2_UC_Gemini_2026-12-28.md).

**Yes, XB-15 conserves its specified total momentum exactly.** The centre
exchanges momentum with the entire field. For a box containing the source,
their combined change equals the signed stress impulse across the sides.
For a whole torus the sides cancel in pairs. A change of where a receipt
is booked produces an exact spatial difference. The update leaves no
additional lattice impulse. Recoil alone generally differs from minus the
momentum outside a cut, even after the source stops.

## What the calculation tests

Use ordinary q² units, q=1/(256 Q), tick and spacing one. Multiply by
1/1048576 for Q=4 or 1/4194304 for Q=8 before comparing physical momenta.
A vector gives east then north. All equality tests use integers or reduced
fractions. Decimals in the tables are rounded.

| Frozen group | Decision | Evidence |
|---|---|---|
| 1. Exact identity | PASS | 8/8 transcripts matched. Zero kick, field, routing, combined and cumulative defects on 5,352 box steps. |
| 2. Leading edge | FAIL under the strict common-front reading | Timing and size bands pass. The third stroke changes the exact impulse. |
| 3. Cold start and release | PASS | Exact pulse, pivot projection, square-torus diagonal and subsequent coast |
| 4. Live sizes and R=8 reproduction | PASS | All four radii at both charges. Each published R=8 component within 10⁻⁸. |

The failure in group 2 concerns the first boundary value. There is no
corresponding failure of the conservation law.

## The local identity

Write T_x,T_y for forward shifts and D_i=1−T_i⁻¹. At a fixed anchor take
i=x or y, j the other axis, s=+1 or −1 respectively, A=T_i, C=T_j.
Write X=E_i, Y=E_j at the old integer time, B at the preceding half time,
b at the new half time, E' after the current J and rho=div E at the old
time. Products are pointwise. In the two-layer expression B pairs with E,
and b with E'. The scheme is

    K E = (T_x−1) E_y − (T_y−1) E_x
    K* b = ((1−T_y⁻¹)b, (T_x⁻¹−1)b)
    b = B − K E/4             E' = E + K* b − J
    rho = D_x E_x + D_y E_y.

Use the existing XB-15 face density and a stress whose positive high-side
value adds momentum to the volume. The first stress index names the
component transported, the second the side normal. For either row use

    p_i(E,B) = 2s B (1+A)Y
    S_ii^E   = [X (A X) − A(Y²)]/2
    S_ij^E   = (C X) (1+A)Y/2
    S_ii^B   = −2 b (A b)                     S_ij^B = 0
    f_i      = X (1+A)rho/2 + 2s b (1+A)J_j.

The stress is staggered. It need not be symmetric at a single anchor.
In spatially uniform fields its electric terms reduce to
(X²−Y²)/2 and XY, and its magnetic pressure is −2b² in these units.
This is one consistent choice of density, anchoring and stress.

**Derivation.** Expand the product change with old E in the magnetic
increment and new b in the electric increment. The old curl contributes

    2s (b−B)(1+A)Y
      = −(A−1)(Y²)/2 + [(C−1)X] (1+A)Y/2.

The induction and current contributions are

    2s b (1+A)(E'_j−Y)
      = −2 b (A−A⁻¹)b − 2s b (1+A)J_j.

Adding f_i cancels the last term. The longitudinal-axis part of the
electric force gives X(A−A⁻¹)X/2 = D_i[X (A X)]/2. For Z=(1+A)Y,
the other part completes the product difference

    [(C−1)X] Z + X (1−C⁻¹)Z = (1−C⁻¹)[(C X) Z].

Also (A−1)Y²=D_i A(Y²) and b(A−A⁻¹)b=D_i[b (A b)]. Thus, site by site,

    Δp_i + f_i = D_i(S_ii^E + S_ii^B) + D_j S_ij^E.              (1)

No continuum product rule or long-wave approximation entered. An
independently supplied rho with Gauss defect G=rho−div E would leave
X(1+A)G/2 on the right. Here the observer uses div E and XB-15 checks
it against deposited charge. A violated premise would be a different
diagnosis from Umklapp.

### Moving the receipt and cutting the lattice

The actual site/link gather before summing to the centre is

    m_i = rho (1+A⁻¹)X/2 + 2s J_j (1+A⁻¹)b
    m_i − f_i = −D_i L_i
    L_i = X (A rho)/2 + 2s b (A J_j).

Subtract the two products and shift the second copy back one site to
verify the middle line. One may use m_i in (1) by subtracting L_i from
the diagonal stress. Mixing these conventions on a cut through the
deposit would create a spurious residual. The check on a dense torus
finds different pointwise forces with exactly equal sums.

For any fixed set V, let Phi_i be the sum of the right-hand side of
(1) over V, evaluated **only at the boundary**. For [-R,R)², in each
normal direction sum the high anchors at R−1 and subtract the low
anchors at −R−1, transverse index −R through R−1. Then

    Δ(P_m,V + sum_V p)_i = Phi_i + U_i
    U_i = ΔP_m,V,i − sum_V f_i
        = ΔP_m,V,i − sum_V m_i − sum_V D_i L_i.                 (2)

For a cut that separates the centre from its distributed receipts one
must account for their transport to the centre. If matter crosses the
cut, ΔP_m,V also includes the change of membership. For the fixed cuts
here |X_centre|∞≤1, current and charge coordinates have magnitude at
most two, and the shifted products fit inside R≥4. Both boundaries of
L are quiet and the whole gather is the mechanical kick. Hence U=0.
For the complete periodic lattice every D sum vanishes. In particular
there is neither a missing surface at the wrap nor an independent
Umklapp-like sink for this specific observable. This proves no general
theorem for other couplings, interpolations, canonical crystal momentum
or a continuum definition of radiation.

The code scales old integers by F'/F before taking products. Each
channel then has denominator 2(F')². The old and new mesh densities,
two source terms and three stress products are assembled separately.
The guard layer allows all shifts including the low cut. Although
rho is shifted, A div E needs only the same anchor, axial neighbours
and one diagonal. The composed divergence of stress has the same
property. The observer uses the two existing time layers. Reductions
and the four side sums never enter the equations of motion.

## Which field counts as the wake?

The full E occurs in p. Omitting its gradient part while retaining the
same force would change the balance. Conversely a second wake debit
would count part of the field twice. A spatial cut also contains
travelling fields. Two exact checks separate these issues.

**A local component.** Put G₀=grad⁺ delta_origin. Its squared norm is
4 and its inner product with E is −rho₀. The projection −rho₀ G₀/4
therefore has outward links +rho₀/4 and incoming links −rho₀/4. Its
integrated momentum on every cut used here is

    W = rho₀/2 (B_NE+B_NW−B_SE−B_SW, B_NW+B_SW−B_NE−B_SE).

NE is the face anchored at the origin. The other faces share that site.
B here means the half-time layer of the state being diagnosed. At t=2
W=(539,−5929)/7263392. This single gradient direction does not measure
the entire longitudinal field. Even the sign of the diagonal can differ.

**An exact full-sector statement at t=2.** Consider a square torus large
enough for the cold stencil. Write J₁=w delta and J₁+J₂=v delta.
Then B₂=K J₁/4 and E₂=−v delta+K*B₂. Decompose E₂ into gradient,
K*psi and constant. The constant contributes zero because sum B₂=0.
With H=(K K*)⁺ on zero-mean faces,

    psi = B₂ − H K(v delta)
    P_transverse,i = 2 <B₂, (T_i⁻¹−T_i) psi>.

The B₂ self-product vanishes by skew symmetry. H is symmetric and
commutes with shifts, so the remaining bilinear form in (w,v) is
alternating. In two dimensions it is proportional to det(w,v).
Swapping axes exchanges the two components and reverses that
determinant. The two curl signs cancel. Thus P_transverse,x plus
P_transverse,y is zero. The true gradient contribution along (1,1)
is the entire field diagonal, **1991/3631696** at each Q, whereas
W_x+W_y=−2695/3631696. No inverse is computed in the observer.

As an independent test, fold the pulse onto a 4×4 torus. On gradients
the eigenvalues of −grad⁺ div⁻ are 2,4,6,8, from the sum of two
one-axis values in {0,2,4}, excluding the zero mode. The product of
(I+grad⁺ div⁻/lambda) over those four eigenvalues removes the gradients
and preserves the other modes. Four integer neighbour passes with the
denominator kept separately give the same t=2 diagonal. The gradient
field vanishes on the return at 3. At live release 217 it also vanishes
by Gauss and periodicity, including the zero-mean convention on the
potential. A harmonic constant is separate. Later driven values below
report only W and the full field. A general Hodge projector is nonlocal.

## First crossing and a missed prediction

For each of the 24 charged history/cut pairs the first nonzero net impulse
came at R+2. All 24 sizes passed the frozen band. The registration says
the first two strokes determine the leading front in both charges. The
scorer tests this strictly as an identical first impulse across charged
histories, taking pulse4 as reference. That equality is stronger than
the explicit time and size bands. It fails on 16 comparisons to pulse4.
Even within live and within frozen, Q=4 and Q=8 differ. The two
pulses agree. The numbers below resolve the miss.

| R | First t | Pulse 16^R Phi, exact numerator over 3631696 | Scaled infinity norm |
|---|---|---|---|
| 4 | 6 | (−4429, −40667) | 0.0111977984941 |
| 6 | 8 | (−5527, −52745) | 0.0145235173869 |
| 8 | 10 | (−6625, −64823) | 0.0178492362797 |
| 10 | 12 | (−7723, −76901) | 0.0211749551725 |

| History | 16^R (Phi_first − Phi_pulse), all four radii |
|---|---|
| live4 | (4.23017218e−10, 8.34327130e−9) |
| live8 | (1.05773296e−10, 2.08596967e−9) |
| frozen4 | (4.23084004e−10, 8.34387866e−9) |
| frozen8 | (1.05773296e−10, 2.08596967e−9) |

### Follow-up derivation, outside the registration

The outermost new magnetic face is set by J₁. Its **inner neighbour**
enters the same normal stress. That neighbour already sees a displaced
third stroke. This produces a genuine physical flux difference within
the model, with zero balance defect.

For the x component put (u,v)=(1,−11)/244 and (a,d)=(181,−649)/14884,
the two pivot currents. Let h=K J₃, with arguments (x,y). The exact
first input in these histories satisfies

    16^R Phi_x =
      [4(va+ud−2ua) − (8+6R)u(u−v)]/8
      + 2[v h(−2,0) − (u−v)h(1,0) + u h(1,−1)].

For y exchange the two components of each current and use −h transposed.
For the short pulse the second line vanishes. The six parametrized
follow-up tests check the formula with exact J₃ at every radius and
verify the early support bounds used here.

To see the coefficients, eliminate E to obtain

    B_(t+1) = (I + sum_four_axial_shifts/4) B_t − B_(t−1) + K J_t/4.

At t=R+2, multiply the magnetic slices by 4^(R+1). On x=R and −R−1
the resulting outer profiles are f=(u−v)delta_0−u delta_(−1) and
g=v delta_0 in y. These come from paths of R outward steps from B₂.
At one face inward there can also be one stay, one transverse step,
an arrival from the opposite starting slice, a second stroke with
R−1 steps, or an extended third stroke with R−2 steps. Thus the two
inner profiles are

    4R f + R(T_y+T_y⁻¹)f + g + 4 f₂ + 16 h(1,·)
    4R g + R(T_y+T_y⁻¹)g + f + 4 g₂ + 16 h(−2,·),

where f₂,g₂ use a,d in place of u,v. A backward-time term loses
two steps. No fourth stroke reaches either inner slice here because
its current tails stay in [−1,1]². Later tails lie in [−1,2]².
Before t=R+2 there is no outer magnetic factor or corresponding
electric product at the cut. At first arrival the scaled normal
electric input is (||g||²−||f||²)/2. The leading shear sums to zero
by pairing a profile with its skew transverse difference. The magnetic
input is the low inner/outer dot product minus the high one, divided
by 8. Substitution gives the displayed expression. An exploratory
calculation initially missed the 4 on the second stroke. Restoring its
one shorter path fixed the pulse calculation. The moving-source
correction then explained the residual differences without changing
the law, thresholds, data or scoring.

## Measured balances

At live tick 216 all four cuts enclose the same mechanical kick for a given Q.
The pivot projection W is included in the inside column. The electric
and magnetic impulses in this first table are **source** terms.

| Q | Centre P | Electric kick | Magnetic kick | W |
|---|---|---|---|---|
| 4 | (-0.0022273438, -0.0068860678) | (-0.00027601928, 0.00050209697) | (-0.00041002561, -0.00046603442) | (0.00072802682, -0.00027504984) |
| 8 | (-0.0024125632, -0.0067389661) | (-0.00017400194, 0.00064358028) | (-0.00030360327, -0.00036030962) | (0.00047265575, -0.00012962419) |

The next table uses ordinary q² for inside momentum and accumulated input
from launch. The last two columns give **surface** impulses on tick 216
in millionths of q². They are independently summed at the sides.

| Q | R | Inside | Cumulative input | Electric ×10⁶ | Magnetic ×10⁶ |
|---|---|---|---|---|---|
| 4 | 4 | (0.0057591315, 0.003267657) | (0.0035317877, -0.0036184108) | (8.01064, -16.7814) | (-2.62643, -24.6244) |
| 4 | 6 | (0.0056718322, 0.0034348979) | (0.0034444884, -0.0034511699) | (16.2821, -6.51769) | (11.0297, -12.7705) |
| 4 | 8 | (0.0055446924, 0.0034909443) | (0.0033173486, -0.0033951235) | (10.8614, 1.94299) | (5.57068, -1.07783) |
| 4 | 10 | (0.0054904618, 0.0035217251) | (0.0032631181, -0.0033643427) | (5.6834, -6.75332) | (-2.78806, -6.34418) |
| 8 | 4 | (0.0059708963, 0.0030738082) | (0.0035583331, -0.0036651579) | (7.0052, -17.029) | (-4.79942, -24.1317) |
| 8 | 6 | (0.0058952072, 0.0032502425) | (0.0034826441, -0.0034887236) | (16.2738, -8.48103) | (10.4871, -14.5027) |
| 8 | 8 | (0.0057632938, 0.0033186849) | (0.0033507306, -0.0034202812) | (12.1999, 1.61184) | (6.94221, -1.63691) |
| 8 | 10 | (0.0057004242, 0.0033459758) | (0.003287861, -0.0033929903) | (5.74612, -5.76311) | (-2.47192, -5.41277) |

For example, at Q=4 and R=8 the cumulative input is approximately
(0.00331735, −0.00339512). This equals centre plus inside and is the
negative of the exterior momentum. Keeping only centre plus exterior
would leave (−0.00554469, −0.00349094), exactly minus the inside
contribution before rounding. The stress integral and the exterior
are two ways to book the same exchange. Adding both as independent
impulses would double count it.

At release (217 live, 3 pulse) the return current still acts. The
remaining field is source free. The next table uses R=8 throughout.
It includes coast endpoints and the charged control with frozen turn
readback. Each outside entry is the negative of the measured cumulative
surface term, cross-checked against the direct whole mesh minus inside.

| Mode | Q | t | P | Inside | Outside |
|---|---|---|---|---|---|
| live | 4 | 217 | (0.005088748, -0.0050897698) | (-0.0017502099, 0.0016924213) | (-0.0033385381, 0.0033973485) |
| live | 4 | 221 | (0.005088748, -0.0050897698) | (-0.0016464516, 0.0016347788) | (-0.0034422964, 0.003454991) |
| live | 8 | 217 | (0.0052844715, -0.0052847619) | (-0.0019101794, 0.0018604037) | (-0.003374292, 0.0034243582) |
| live | 8 | 221 | (0.0052844715, -0.0052847619) | (-0.0018048531, 0.0017912507) | (-0.0034796184, 0.0034935112) |
| pulse | 4 | 3 | (0.00004619054, -0.00004619054) | (-0.00004619054, 0.00004619054) | (0, 0) |
| pulse | 4 | 16 | (0.00004619054, -0.00004619054) | (-0.000046320861, 0.000045238626) | (1.3032127e-7, 9.5191382e-7) |
| pulse | 8 | 3 | (0.00004619054, -0.00004619054) | (-0.00004619054, 0.00004619054) | (0, 0) |
| pulse | 8 | 16 | (0.00004619054, -0.00004619054) | (-0.000046320861, 0.000045238626) | (1.3032127e-7, 9.5191382e-7) |
| frozen | 4 | 216 | (-0.002445412, -0.0066537595) | (0.0058056089, 0.0032259922) | (-0.0033601969, 0.0034277672) |
| frozen | 8 | 216 | (-0.0024459022, -0.0066571181) | (0.005807613, 0.0032284959) | (-0.0033617108, 0.0034286223) |

For live 221, all four inside and outside pairs are nonzero at both Q.
The neutral control keeps every term zero. The frozen control remains
charged at 216. The pulse keeps its exact recoil 11(1,−1)/(16·122²)
through 16 while the wave crosses the cuts. The command record contains
the remaining radius rows and per-history counts.

## Reproduction and audit limits

The registration was hashed locally and its digest posted in the
conversation before evolving a state, testing a fixture or probing a
prediction. This records order without an independent timestamp.
Relevant files were read at the specified base through the GitHub
connector. The staged law, helpers, original runner, forecast module,
prior test and pyproject matched their Git blob IDs. No clone or TLS
override was needed. This is a passive diagnostic for prepared states.
The moving source, centre chart, rounding, deposit order, staggered
fields, release and controls are unchanged.

From the root, with dev, fast, ruff and mypy available and a fresh
scratch directory name, run

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    sha256sum runs/2026-12-29_xb16_momentum_ledger_REGISTRATION.md
    python3 -u experiments/xb16_momentum_ledger.py replay crops
    python3 -u experiments/xb16_momentum_ledger.py score crops
    python3 -m pytest -q tests/test_momentum_ledger.py tests/test_free_recoil.py
    files="src/simtheory/momentum_ledger.py experiments/xb16_momentum_ledger.py tests/test_momentum_ledger.py"
    ruff check $files
    mypy $files

The score command intentionally exits 1 on a missed prediction. Inspect
the history misses by group. Tests cover the derivation and the measured
behavior, including the independently explained miss. They do not erase
the prediction failure. Replay was launched by importing the same replay
function while the scoring portion was being written. Scoring starts after replay. Scratch crops contain integer hex records
only, with their own byte digests. A fresh replay requires about 744 MiB.
The published scalar/current hashes omit mesh entries. As well as matching
all eight hashes, replay recomputed direct whole-grid energy and momentum
60 times (every pulse height, 2,3,216 for the two long controls and those
heights plus 217–221 for live, at both Q). Every tick uses the original
Gauss and continuity checks. Whole-grid direct sums were sampled. The
enclosed densities and stress products were evaluated on every transition.

The scoring digest is e3445f3d301d217bb93981a2ef251b7fce0fcc0f0dbf6d0934ffb7a7fcbc6e88.
Order is pulse4, pulse8, neutral4, neutral8, live4, live8, frozen4,
frozen8, increasing tick and radius. One LF line starts with tag, decimal
tick and decimal R. Then come x,y pairs of Python hex numerator and
denominator for inside, change, kick, electric and magnetic source,
electric and magnetic surface input, routing, cumulative input and W,
all separated by single spaces. The handoff retains raw streams.

An additional all-site pass took each channel for each adjacent pair
from frames(), checked field_defect() and routing_defect() on [1:-1,1:-1]
and counted both axes across 21×21 interior sites and 1,338 transitions.
All 1,180,116 component checks per identity passed. The original growing
mesh prevents wrap, so two tests also exercise real periodic seams.
One constructs arbitrary dense integer data with a rescaled step on
7×7. The other evolves a 5×5 torus driven by the same short current
and sees magnetic pressure across the seam after release at both Q.

Python 3.12.16, NumPy 2.3.5, pytest 9.2.0, ruff 0.17.8, mypy 2.5.0.
All three new Python files passed ruff and mypy. All 38 new tests
(including 22 isolated single-source mutations) and 13 prior XB-15
tests passed. Each mutation had to trigger a numerical assertion in
the same torus or cut checks that pass on the baseline. Syntax,
import and unexpected runtime errors do not count as kills. Tests
include an injected current error that leaves the combined remainder
unchanged while the two independent component checks fail.
An interim unused-import warning disappeared when the mutation tests
using that import were added. No claim about unrelated tests.

Replay, score and the additional pointwise pass used 438.149, 83.897
and 53.100 CPU seconds respectively, about 0.1598 CPU-hours together.
The full command record including checks and setup is below the 1.5
CPU-hour budget. Temporary caches and source inputs are excluded from
the handoff.

## Physical scope

The model describes a neutral assembly with a chosen inertia, local
deposit and force law. The result concerns its momentum accounting. Molecular binding and
experimental radiation rates remain outside this test. Its momentum
depends on the staggered discretization. A periodic wave can return.
There is no asymptotic outgoing-radiation condition here. After the
return stroke the entire remaining field evolves freely. During the
drive the same momentum expression includes both charge-associated
and travelling fields. The exact local identity explains why a correct
whole-grid conservation check can coexist with a nonzero apparent
far-only imbalance.
