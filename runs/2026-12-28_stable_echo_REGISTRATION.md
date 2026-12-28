# XB-11b | MA | 28 December 2026 | prospective protocol

Base 142ec5ecf7f95e6d93726ffbcd29a4f570aa220b. New experiment on
WalkerMagnetizedPlasma v0.1, 0x5250000C. XB-11 remains FAIL. Locally
SHA-256 this full file including final LF before simulations, numerical
forecasts, tests or mutations. This is ordering evidence without an
independent timestamp. Pin this digest at runtime. Print the optical
targets and continuum comparisons before any trajectory. No prior
observation arrays. No tuning, dropping bins or selecting launches.
First score stands. Disclose execution problems. Correct only failures
to implement this plan, never the registered choices or a scored miss.

PASS iff E (exact dynamics), N (numerics), T (transients), A (angles)
and C (controls) all pass. Every threshold applies individually.
Missing or nonfinite required data, invalid ratios, solver exceptions
or incomplete jobs fail the run. Abort on N or law failures. Tests and
mutation evidence cannot rescue a failed score. Units are lattice
units, phases in radians, frequencies in radians per tick.

## E | Four fresh 2D records

Keep XB-11's full 128 square, 48 transitions, ions on signed layers
l=x+y (mod 128) in {0,1,2}, paired links on 0,1. Fix u=1/4.
Cross t=1/8,1/4 with both of these offset launches. For i,j=-2..2
multiply each port by h[i+2]h[j+2], h=(1,3,4,3,1).

* A centered at (-3,-2), ports (2+i,1-j,-1+i+j,3-i).
* B centered at (2,0), ports (1+j,2-i+j,3+j,-2+i).

Put these real integers at center+(i,j), zero elsewhere. Both x
offsets differ from XB-11, changing the bias sampled by the walk.
All dynamical fields start at zero. No fitted or replaced currents.
Retain the frozen q=16 Grover walk, bias (0,x), quantization, support
and arrival rule. Apply law.start and every audited law.step with
integer coefficients only, old Moore neighbourhood, fixed backgrounds.
At every step require the law's exact identities including continuity,
Gauss, curl, norm, stock, clocks, signed Cayley kick, unreduced zero
magnetic work at each pair, switch price, work and conservation of
K+S+sum(E²+4b²-b CE+u p·(p-E))/2. Check both outer layers on each
stored axis and diagonal l for disturbances from genesis onward
(9+48 < 62). Require actual turning and simultaneous paired material,
walker density and nonzero p at a cell in each bright 2D job. Allow
feedback switches. No floating observer feeds the state.

Use the KA real embedding for physical values. Fourier sum exp(-iθx)
at fixed l for E,p,b at n=0..48 and crossing J[n] from n to n+1,
n=0..47. FFT at even bins using array x or signed x is equivalent.
Use both signed bins separately at positive frequency.

## N | Mandatory solver checks

Use NumPy complex128 with one BLAS thread. For every linear system
below use numpy.linalg.lstsq(A,b,rcond=None), then exactly one
unconditional iterative refinement x += lstsq(A,b-Ax,rcond=None)[0].
No normal equations, direct dense solve or fallback. For rectangular
data matches scale each row and its RHS by the reciprocal Euclidean
row norm before both solves. Zero row fails. All other solves unscaled.
Both passes require finite outputs, full min(shape) rank, finite
singular values and κ2=s_max/s_min <= 1e6 for square systems or
<= 1e8 for data matches. For the periodic equations form both
correction and final residual by explicit scalar-stencil substitution
(lower*x[l-1]+main*x[l]+upper*x[l+1], including both corners),
independently of the assembled matrix. Else use row sums of products.
After refinement require ||Ax-b||2/||b||2 <= 1e-10 for square systems
and <= 1e-8 for data matches (original units), also absolute <= 1e-8
for data matches. Zero RHS requires zero solution and residual.
Any breach fails N and XB-11b even if all physical errors are small.
Report maxima and counts. Use closed scalar formulas for 2 by 2
isotropic-plus-turn response, rejecting singular or nonfinite values.

## Lattice prediction

Set z=exp(-iω), h=z-1, R(x,y)=(-y,x), c=(1,-1), d=(-1,exp(iθ)).
With M=hI-t(z+1)R and H=(hI+uz M^-1)^-1, H=I/h off pairs,

    E_l=H_l [z(c† b_l+d† b_{l-1})-J_l]
    4h b_l+c E_l+d E_{l+1}=0.

These equations include the relative phase of the two outgoing links.
In uniform material the symbol is 4h/z+C H C†=0 for
C=(-(exp(i ky)-1),exp(i kx)-1). In vacuum let X=4 sin²(ω/2),
δ=θ/2, f=acos((1-X)/cos δ), k=(f+δ,f-δ). Exterior layer multipliers
P±=exp(i(-δ±f)). Require propagating forward branch for the sweep.
For complex z outside the unit circle choose P+ inside and P- outside
using cos f=(1+h²/z)/cos δ. Solve the three source-free b equations
at -1,0,1 with b[-1]=1+r, b[-2]=1/P+ + r/P-, b[2]=P+ b[1].
Predict reflection r at -1 and power |r|² (equal normal speed magnitudes).

## T | Eight conditional echoes

Each fresh launch at each t and θ=±π/4. Keep every distributed source.
Zero-pad J to 256 after dividing by ρ^n, ρ=exp(32/256). FFT at
z=ρ exp(2πik/256), k=0..255. For each bin solve the periodic 128-row
equations above with J restricted to signed l<=-2 in vacuum (I),
and separately its complement in the actual slab (D). Read b[-1].
Predict echo r(z) I. Invert I,D,rI by IFFT and multiply by ρ^n.
On n=0..47 compare b_measured[-1]-I-D against predicted echo,
multiplying each waveform by sin²(πn/47). Require predicted L2 norm
>1e-10 and relative L2 error <=1e-5 for every case. Conditional on
observed current, including the tails inside and beyond the slab.

## A | Signed incidence and Hall phases

Take θ=2πm/128 for m=±4,±8,±12,±16,±20,±24,±32,±36 at
ω=.754034,.965094 and both t (64 directed cases). Report actual
wave-normal tilt atan2(δ,f) and ray tilt atan2(sin kx-sin ky,
sin kx+sin ky) from the (1,1) normal towards (1,-1). Also report
|k|-2ω and |k|-sqrt(2)acos(1-X) to separate total vacuum dispersion
from its directional change at fixed ω.

Independently synthesize each r from both launches. Use all 96
transition columns, each tapered by sin²(πn/47). Constrain v'-zv=0
for E on -1..2, p on 0..1, b on -1..1, and J=0 on -1..2. Impose
b'[-2]/z-b[-1]/P-=1/P+ - 1/P- and b'[2]/z-P+ b[1]=0.
Measure b[-1]-1 from the weighted combination. No interior optical
parameters or target values enter these 25 rows. Require |r_pred|>1e-6,
relative complex and relative power errors <=1e-5. Define the signed
Hall reflection phase Φ=Arg(r(θ) conj(r(-θ))), the full mirror
difference at fixed guide (equivalent to guide reversal by axis swap).
Compute it separately from predicted and measured pairs. Require
wrapped absolute phase error <=1e-5 rad and relative complex error
of exp(iΦ) <=1e-5. Also check the microscopic Hall phase on pair
layer 0 by independently matching p'-zp=0, E=(1,0) with the same
columns and taper, four rows. Predict p_y/p_x=t(z+1)/h=i t cot(ω/2).
Require |p_x|>1e-8, complex relative error <=1e-5 and wrapped phase
error <=1e-5 rad. Use principal phases throughout.

For comparison only, use the isotropic continuous space/time limit
at the same ω, conserved q=θ/sqrt(2), thickness L=2/sqrt(2) between
b[-1] and b[1]. In (normal,tangent) axes R(n,s)=(s,-n).
Let G=[-iωI+u(-iωI-2tR)^-1]^-1=aI+dR. Then k_n²=4iω/a-q²
and E_s/b=Y±=i(dq±a k_n). Use positive real or positive imaginary
root. Vacuum k0=sqrt(4ω²-q²), Y0±=∓k0/ω. Match b and E_s at
0,L with unit incidence, outgoing right and internal waves exp(±i k_n n).
Report continuum tilt asin(q/(2ω)), reflected power and Φ, differences
lattice minus continuum including wrapped phase and complex amplitude
distance at every angle. This comparison includes temporal and interface
effects. It is not itself a tolerance target. The local continuum
Hall ratio is 2it/ω, with the same phase and different magnitude.

## C | Cold limit, vacuum and null

Run the unchanged XB-11 control jobs C0,C3,C5 and P from this base,
including their law checks and guards. Cold u=1/4,t=0, N=1120,
KA launch, slab at x=23, widths 0,3,5, 512 ticks. Keep original
n=192..511 sin^6 lock and both flux cuts at .318332,.435702,.754034,
.965094. Positive vacuum cuts and every vacuum flux, cold R and T
within 1e-5 relative of the XB-10b finite-window values (frozen VAC
and COLD arrays in experiments/walker_magnetized_plasma.py). No
switches. For the uniform pin at u=t=1/4 require 192 ticks of fixed
physical spinor, zero switches, currents, charge perturbation, fields,
potential, momentum, support and energy accounts. 27+512+2 < 558.
No claims about collisional heating, autonomous damping or momentum
closure. Supply at least ten isolated behavioural mutations with
unified diffs and actual failing test output.
