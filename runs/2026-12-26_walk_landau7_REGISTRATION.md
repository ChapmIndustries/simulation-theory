# XB-7 | Can the walk turn in a magnetic field?

DA, 26 December 2026. Base d8746ace1a3065a5291d0021350246760a7f8993.
Freeze these LF bytes and record SHA-256 before computing numerical
spectra, simulating, testing or mutating XB-7. Recheck at runner entry.
Predictions below are analytic. Separate the physical hypothesis from
the checks on its prediction. No tuning or substitution after the run.

## What is possible

Test the v0.2/v0.3 transport coin H first. Every path in EN advances
x+y by one per tick, every WS path by minus one. The pairs never mix.
Thus the centre on the cover obeys Δ(x+y)=t(P_EN−P_WS). Equal weights
confine it to a line too. Predict FAIL for a genuine two-dimensional
cyclotron orbit, regardless of links. A periodic recurrence is insufficient.
Predict FAIL for two-dimensional flat bands even at small field.

Light.start also fixes b=0 and the full periodic kick has zero total
curl. Its Gaussian rational Cayley products cannot equal a primitive
q-th root for q=8,16,32. The only roots of unity in Q(i) are ±1,±i
(the trace and the trace after multiplication by i must be integers).
Do not round angles, force an invalid Light or change the frozen laws.
Use local research rule 0x52500004 for H on an external flux bundle
with generalized Cayley phases and arbitrary launches. Check against
production transport at q=4 including rational frame factors. Report
the original-coin result even if the following new coin succeeds.

In a separate static arm G, rule 0x52500005, let directions communicate
by a four-port reflection and a reversal of the arriving channel. Predict
flat low bands and a rotating centre for an explicitly prepared pair of
levels. This is a changed walk. No claim about a generic packet, dynamics
of the source, or a continuum electron. Any feedback trial has its own
registration and cannot rescue a failed static gate.

## Geometry and algebra

Square q by q, coordinates X,Y in [-q/2,q/2), positive directions E,N.
Make an integer LatticeEM vacuum snapshot, uniform Bz=p, one quantum
per q counts. Require unchanged grids after one production step, Gauss
zero and unchanged energy. Read p from the grid. Use positive-tail link
exponents A=(0,pX) and independently B=(-pY,0), mod q. Check every
oriented plaquette including seams equals p mod q. Reverse by conjugating
at the positive tail. B=A+grad g with g=-pXY. Let z=exp(2πi/q), so the
unit step is the Cayley factor (1+i u)/(1-i u), u=tan(π/q), represented
algebraically. Links are powers, including -1. Each numerator belongs to
Z[z]/(z^(q/2)+1) for q a power of two. Multiply by z by signed rotation.
No floating point in a transition. Only the four neighboring sites and
the sender itself enter. Global diagnostics cannot affect transport.

H sends E+N,E-N,W+S,W-S then streams with divisor sqrt(2) per step.
G sends sum(all)-2 times each channel, streams with divisor 2 and
places an arrival in its opposite slot. For every magnetic time series
evolve A and B independently, transforming genesis by z^g. Require
coefficient equality B_t=z^g A_t at every site, channel and slice.
This implies identical exact probabilities. Require exact norm balance
by integer isometry checks and measured total probability within 1e-9
of one. These are probes in a static support. Account for transferred
momentum by the support, with no closed matter-energy claim.

## One-step predictions

Take exp(i k·x) spatial synthesis, eigenvalue λ=exp(iω), radians/tick.
For every p/q in 1/8,3/8,1/16,3/16,5/16,7/16,1/32 compute the exact
magnetic-cell band equations. Check them against independent numerical
one-step matrices at (q kx,q ky)=(0,0),(π,π),(.37,1.11). Require
unitarity and spectral agreement on the unit circle within 2e-7,
including multiplicity. Report the full spectrum reproducibly via the
polynomials. Compute it before processing the lattice time series.

H: a=exp(-i q kx), b=exp(-i q ky), c=2^(-q/2). EN has
λ^(2q) - c(a+b)λ^q + ab = 0. WS reverses k. The product over q
successive vertical factors permutes the roots for odd p. Equivalently
the EN phases are -(kx+ky)/2 + [2πm ± acos(c cos(q(kx-ky)/2))]/q.
All wind along the diagonal. A common momentum displacement π/q shifts
them by π/q in magnitude. Compare to the smallest positive separation
of the two ladders at zero twist, 2 acos(c)/q. Flatness requires width
<=1% of the gap, so the diagonal alone should reject it. Predict a
torus beat period πq/acos(c). It does not imply a return on the cover.

G: let V map f to (f,f,f,f)/2, S the phased flip-flop stream. Then
U=S(2VV*−I), S²=I, and D=V*SV is the magnetic nearest-neighbor average.
Its q by q Harper matrix 4D has horizontal hops 1 with seam twist,
diagonal 2cos(ky−2πpX/q). Each μ of D contributes phases ±acos μ,
plus q each of 0 and π from the complementary space. For s=4μ use

    P(s) = 2 + tr product_X [[s−z^(pX)−z^(-pX), -1], [1, 0]]
    P(s) = 2cos(q kx) + 2cos(q ky).

Compute integer coefficients exactly, require all nonconstant
cyclotomic components cancel. Only the winding Fourier terms depend
on twists (magnetic translation and degree q). Ordered real roots
range between the two equal-twist corners as the right side spans
[-4,4]. Certify corner roots by rational sign brackets of width <=1e-9
in s or exact multiplicity for a central double zero. For p=1,q=16,32
gate the widths of both lowest positive dispersive phases at <=1% of
their zero-twist gap. Exclude the trivial 0 and π bands. With β=2π/q
the small-field expansion is 1−μ_n ≈ (2n+1)β/4, hence ω_n ≈
sqrt((2n+1)β/2). Report this comparison, score only the exact map.

## Local spectra

At p=1 on the q by q torus use H for q=8,16 and G for q=8,16,32.
Launch a single E at (0,0) for H and V delta there for G. Record the
complex return amplitude against the initial spinor at ticks 0..8q.
For H the return vanishes off multiples of q, and equals cos(m acos c)
at t=mq. Expect all 2q phases of EN at zero twist with equal weights.
For G expect q^-1 sum_j cos(t acos μ_j), since V*U^t V=T_t(D) and
magnetic translations equalize all diagonal elements. Only zero cell
twists appear because both box periods equal q. Combine coincident
lines, expect no dark ±1 modes. Require maximum complex time-domain
error <=1e-8 against each prediction.

Blindly fit each record by a matrix pencil with two shifted 4q by 4q
Hankel matrices starting at ticks 0 and 1. Retain singular values above
1e-8 of the largest. Fit complex line weights by least squares on all
samples. Require all and only the predicted distinct lines, modulus
error <=1e-5, maximum reconstruction error <=1e-6, absolute weight
error <=1e-5 and every signed phase within 1% of its predicted absolute
value. No pilot frequencies or prescribed ranks enter the fit.

## Packet tests

H, p=1, q=8,16. Launch (1,i,0,0) at the centre, measure 4q ticks.
Integrate signed directional arrival probabilities every tick for the
centre on the cover. Check x+y=t to 1e-9. Report distance at the nearest
integer to the predicted beat period, and the independently fitted
positive-line spacing period from the two peaks nearest zero (both signs).
Require beat period error <=2%. Never grade the beat as cyclotron motion.
Require displacement <=0.1 cell after a period and nonzero area for an
orbit. Expect physical FAIL. Check the straight zero-field trajectory
(t/2,t/2) to 1e-9 on the same preparation, and exact whole-state
agreement with one quantum every tick.

G, p=1, q=16,32. Use zero-twist ω_0,ω_1 (two smallest positive
dispersive phases). Predict T=2π/(ω_1−ω_0). Construct the spatial
projectors P_n of D on the q by q torus by resolving every ky. Set
f_0=normalized P_0 delta. For f_1 project
[sin(2πX/q) ± i sin(2πY/q)] f_0 with P_1, normalize the larger-norm
projection (tie minus). Launch the equal in-phase sum of normalized
(V−exp(iω_n) S V) f_n, divided by sqrt(2). Offline only, quantize its
real and imaginary parts to nearest 2^-20, ties even. Use those integers
unchanged and normalize diagnostics to their actual norm. A single beat
is expected since each level has a single phase on this finite torus.
No filtering of the evolved packet.

For 120 ticks measure Z=<X>+i<Y> in the centred tile (split an exact
half-box tie equally between the two images). Require mass on the cut
X=-q/2 or Y=-q/2 below .02 throughout. Fit Z[t+1]=a Z[t]+b by complex
least squares with intercept over the whole history, independently of
the prediction. Centre b/(1−a), radius R=mean absolute distance from it.
Require R>=.25 cell, maximum radial deviation <=.10 R, at least three
full turns in one sense with no backward increments, and measured
2π/|arg a| within 2% of T. Require linear interpolation at T,2T,3T to
return within .10 R of launch. Print trajectory samples. In addition,
run the identical quantized launch at zero and one quantum for 120
ticks, requiring identical states throughout and a centre different
from magnetic by >.25 cell at some tick. Independently test exact
ballistic G transport for 2q steps with only W=S=1 on X+Y=0 mod q.
It must translate to X+Y=t with unchanged physical amplitudes,
giving velocity (1/2,1/2). Require one-quantum identity here too.

## Verdict

Keep separate the physical H flatness and orbit (both predicted FAIL),
the validity of the H predictions and controls, and the G physical
and diagnostic gates. No overall positive verdict for the old walk
from a successful new coin. Require every named case, >=16 executed
behavioral mutants killed by relevant checks, passing focused pytest
and byte-identical XB-3 through XB-6 stdout. Report any exceptions.
Use the repository NumPy extra, single-thread BLAS, PYTHONPATH=src,
python experiments/walk_landau7.py and its _mutants.py companion.
Record registration and captured stdout SHA-256. No file or run from
a previous experiment is replaced.
