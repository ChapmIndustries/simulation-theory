# XB-9c | Does a fixed turning current send energy across two squares?

HB, 27 December 2026. Base 4ea780eb4521ae047cc98f67e29d63a30f29d300.
Freeze this file by SHA-256 before launching, testing, mutating or measuring.
Verify its bytes at entry. Use one core, sequential, with no random samples,
period search, crop of the time series after inspection or discretionary
exclusions. The XB-9 and XB-9b records and TK section 3 informed this design.
The previous XB-9 FAIL stands regardless of this result.

## Fixed source and predictions

Run the unmodified rule 0x52500008 in gauge A, ONE-WAY, magnetic order
m=16 (the argument called q in Radiator). Use the XB-7 packet
packet(16, angles(1,16)) with its existing rounding, N=1099510193681,
on [-8,8)^2, zero elsewhere. Bias links (0,x) modulo 16, zero initial E,
excess b and residual a. Pinned charge beta=-rho_0, no countercurrent.
Use one 384 by 384 periodic square, t=0 through 180 inclusive.

Here q means **mobile charge**. The contract hardwires +4. Observe its
prescribed current at three strengths q=2,3,4 in a separate one-way
linear response calculation XB-9c-F1. These are three source loads on
one common orbit. No change to the walker, phase order or contract.
For each q separately, start from zero and advance

    J_q = (q/4) J_4            (rho,beta)_q = (q/4) (rho,beta)_4
    b' = b - C E/4             E' = E + C* b' - J_q

using the physical embedding of the measured crossings. Use binary64
response copies and compare E,b pointwise to the scaled exact trajectory
at every tick. Do not obtain one flux by multiplying another. The charges
and beta scale together to keep Gauss. By induction E,b scale linearly,
as does the projection below. Thus signed flux divided by q² must agree
at each radius to 1e-10 relative to the q=4 value. This is a homogeneity
check on implementation and readout. The sign, wave content and radius
tests below are separate physical forecasts for this source.

Use radiate_metrics._orbit and XB7[16] on centres 0..124 (its native
length). Require its whole orbit gate. Over all 181 slices bound mass on
the periodic cut by exact zero. Check the unmodified exact audits on all
slices and transitions as applicable, including norm, no net excess flux,
continuity, Gauss, potential curl and kick, Faraday, Ampere, frozen links,
fixed beta, D=N 4^t and the coefficient ledger. With one-way links L=0,

    W=<J,(E'+E)/2>             H=(||E||²+4||b||²-<b,CE>)/2
    delta H=-W                 delta K=L=0
    delta S=W-L                H+K+S=K_0.

The constant bias contributes another 2 times the grid area. Recheck
work using the current and both E slices. For each load cross-check the
exact lifted balances by clearing the factor 16 in (H,S,W)_q=q²(H,S,W)_4/16,
keeping K fixed. Report a digest over the native exact ledger. Support is
open. No prediction of a sign of mechanical walker energy, damping or
radiation reaction. No extrapolation to feedback ON.

## Geometry, time and images

Let a_i=sin²(k_i/2), s=a_x+a_y. For the free curl wave, sin²(omega/2)=s/4.
Then |grad omega|²=(s-sum a_i²)/(s(4-s)) <= 1/4 since sum a_i² >= s²/2.
Long waves approach 1/2. With period P=19.7378021 the long-wave
wavelength is about 9.87 cells. Choose R=22,30 (2.23 and 3.04 wavelengths,
versus orbit radius 1.226071). For each square of faces [-R,R)^2 use
all 8R shared edges. Use the SAME 79 transitions t=102..180, t denoting
the new slice. The centre-to-outer-corner estimate is 2 sqrt(2) 30 =
84.85 ticks. Allow another ~17 ticks for source extent and dispersion.
79 is nearest to four periods. The window tests sustained transport,
without aligning observed peaks or claiming an exact turn-on time.

An image of the initial patch is at least 384-8-30-2=344 cells away
including a two-cell margin. At 1/2 this takes >=688 ticks. A long wave
from launch needs >=2(192-8-2)=364 even to reach the seam. Group speed
does not constrain all precursors or the walker. A hop grows support by
at most one in each coordinate. Forward curl followed by its backward
adjoint also grows it by at most one in each coordinate in a full tick.
Thus 8+180+2=190 < 192 excludes even seam contact, including late source
motion. For speed one may store the exact zero exterior implicitly, growing
a centred multiple-of-16 box with zero padding and fresh matching bias
before each step as needed. Keep at least a two-cell zero guard and
check it. Evaluate the torus projections on the full grid.

## Field split and flux law

On oriented edges g_i=exp(i k_i)-1, C E = D_x E_y - D_y E_x with forward
differences. At k != 0 take E_L=g (g† E)/(g†g), or equivalently solve
div grad phi=div E with zero mean and set E_L=grad phi. Remove the
constant harmonic E_0 separately. E_T=E-E_L-E_0. Split J in the same
way. Gauss fixes div E_L=rho+beta and C E_L=0. Transverse here means
coexact. This projection separates the instantaneous charge field, but
it can still include near fields. It is nonlocal even before wave arrival.
As a finite-volume check at q=4, repeat the window flux with E zero
padded to 768 square before projection and the same local b. Require
each integrated flux to change by <=0.5% of its 384 value. The larger
projection tests sensitivity, not exact independence of torus size.

Let e=E_T, j=J_T, M=(e'+e)/2. For a face p with lower left index p
use h_p=sum_{four edges} e²/4 + 2 b_p² - b_p (C e)_p/2.
Its sum is the transverse staggered energy. The right and upper fluxes are

    F_x(p)= M_y(p+x) [b'(p)+b'(p+x)]/2
    F_y(p)=-M_x(p+y) [b'(p)+b'(p+y)]/2.

Left and lower fluxes are the negatives of the neighbours' contributions.
Use signed sums, without clipping, per-edge averaging of the contour sum,
demeaning the products or including the uniform bias. The curl term and
magnetic difference in delta h combine to -b' C M. The edge energy
difference gives half the four M (C* b' - j) products. Grouping by
shared edge gives delta h + div F = -w with w=sum_edges M j/2.
The projected current need not vanish in the annulus.

For each load require finite measurements and maximum absolute errors
<=1e-9 for response against exact copies, split reconstruction, zero means
of L and T, curl L, div T, Gauss, orthogonal energy split, transverse
Ampere, and each square's integrated local balance **per transition**.
Check the split of J against div J. Exact equalities never use a tolerance.

## Decision fixed before measurement

For every q and R require all four window side sums outward (>0),
total signed integrated transverse flux I_R > 1e-4 q², shared-edge b RMS
> 1e-6 q and physical tangential J RMS < 0.01 times b RMS, pooling the
whole contour and window. For shared-edge b (mean of the adjacent faces)
subtract each edge's window mean, use the symmetric Hann window, sum
squared DFT magnitudes over edges on an 8192-point real transform,
take the first maximum over bins 1..4096. Require |f P-1| <= 0.08
as in XB-9. Padding only interpolates four cycles.

Radius prediction with a fixed budget. Let A be outer minus inner faces,
D = H_T,A(180) - H_T,A(101) and W_A the signed sum of w over A in the
window. Summation gives I_22-I_30=D+W_A. A steady pure beat nearly
cancels endpoint storage (79-4P is about 0.049 ticks). We allow two
mean inner tick energies for residual storage and one for net projected
work in this weakly sourced annulus. These are falsifiable allowances
for transient and non-harmonic content, not universal bounds from Maxwell.
Independently require

    |D| <= 2 I_22/79             |W_A| <= I_22/79
    |I_22-I_30-D-W_A| <= 1e-9
    |I_22-I_30| <= (3/79) I_22 + 1e-9.

Thus the radius band is 3.7975% plus numerical slack. Neither a balance
identity alone nor a fitted tolerance can pass this gate. Use the actual
unadjusted contour sums for the radius and charge tests. Report I and
I/79, budgets, component gates and conjunction. All requirements must
pass. Exact audit failure invalidates the run. Retain any failed forecast.
Exercise at least 12 single behavioural faults against clean controls.
Credit only a changed decision or a named failed audit. Crashes do not
count. Keep all pre-existing files and frozen streams unchanged.
