# WalkerMagnetizedPlasma v0.1 | XB-11

Proposed research identifier 0x5250000C. This rule composes the
[XB-9 walker](../../src/simtheory/contracts/walk_radiate.py) (0x52500008)
with the imposed-guide, linear cold limit of
[LatticeEM v0.4](CONTRACT_LatticeEM_v0.4.md) (0x454D0004).
See the [rule](../../src/simtheory/contracts/walker_magnetized_plasma.py),
[registration](../../runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md)
and [run](../../runs/2026-12-28_walker_magnetized_plasma.md).
Existing contracts, chain admission and encodings stay unchanged.

## Scope and state

A charged Grover walk, excess Yee fields and cold electron momentum
occupy one N by N periodic lattice. A cell owns its outgoing x and y
links. The magnetized runs allow the electron gas to respond on the
same links that carry the walker's current. The walker sees the
original quantized link potential. We fix its plaquette phase at
one sixteenth of a turn before adding the excess flux. A separate
dimensionless coupling t sets the electron response to a prescribed
guide. Varying t does not change the walker's charge or bias. In
particular t=0 is the [GroverSlab](CONTRACT_GroverSlab_v0.1.md)
cold limit. This experiment cannot infer a common charge-to-mass
ratio or a self-consistent evolution of the imposed guide.

Use N divisible by 16, signed coordinates -N/2 through N/2-1, and
layer l=x or signed (x+y) modulo N. Material occupies an interval
of layers, with fixed ion stock M u per site, M=2^32. Activate a
link iff both ends are material. For diagonal layers both forward
links increase l by one. Three ion layers give two conducting
pairs along a ray. For axial layers the y link on the last layer
still conducts. A full interval includes the periodic seam.

Grid parameters are inverse density a_u=4 or 8 and inverse guide
m=4 or 8, with m=0 denoting t=0. Thus u=1/a_u and t=1/m when
m>0. Store all spinor amplitudes as eight integer coefficients
in powers of ζ=exp(2πi/16), ζ^8=-1. Real quantities use four
integer coefficients in 1, ζ^j+ζ^(-j) for j=1,2,3. A real number
in this embedding may be irrational. There are no floating values
in the state or the update. Gaussian-integer initial data have
nonzero coefficients only at powers 0 and 4. Let d0 be the sum
of squared launch coefficients over the entire square. Start with
d=D=d0>0. The spinor has divisor sqrt(d), its densities and
crossings have divisor d, and the stored overlap k is 4d K.
Electric E, excess b, link potential A, momentum p and perturbed
material charge c have divisor D. The support and initial checksum
have divisor 16D². Initially all these dynamical fields, momentum,
perturbation and support vanish. The fixed charge β is minus the
initial walker density ρ=4 sum_ports |ψ|². Total walker charge is 4.

For axial geometry the prepared row is repeated N times. All
stencils, including the vertical crossing difference, preserve this
symmetry in gauge zero. Store one representative row, multiply
extensive values by N and keep the full normalization. For diagonal
geometry store and evolve every cell. The reduction to tangential
Fourier components occurs only in the measurement.

## Local step, in physical units

Write C E=Δx⁺ E_y-Δy⁺ E_x and C* b=(Δy⁻ b,-Δx⁻ b), where forward
differences are next minus here, backward differences here minus
previous. Divergence uses the two backward differences. Rotate by
R(x,y)=(-y,x).

1. Set A'=A-E/4 and b'=b-CE/4. Add the frozen interval-quantized
   A' to (0,x) modulo 16. Use the unchanged XB-9 coin, hop and
   reversed ports. On each link J is four times the difference
   of the two crossing probabilities with positive direction first.
   Check ρ'-ρ=-div J. Re-evaluate the signed proxy K=-Im〈ψ,Uψ〉
   and independently compute the switch L=-Im〈ψ,(U'-U)ψ〉 with
   the old spinor. Require K'-K=L. In the overlap after the hop
   one may use the old spinor with U' since U' is unitary.
2. On active pairs solve p'-p=-E+tR(p'+p). If just one component
   conducts, use p'=p-E on it. Set inactive components to zero.
   This is v0.4's midpoint solve with equal densities, b8 chosen
   so DEN b8/(16 M)=t. The unpaired case has zero minimum density.
   Use the imposed guide only, dropping the product of fluctuating
   b and momentum in the small-signal law. Store the exact linear
   flux u p' without rounding, donor competition or a collision
   term. A separate stock bound below rejects excessive amplitudes.
3. Set E'=E+C* b'-J+u p' and c'=c+div(u p'). The physical electron
   count is M u-c on material. Require div E=ρ+β+c, curl A=b,
   zero net c and excess flux, unchanged norm and no momentum
   outside active links. Require 64 sum |v_i| < M D for every
   momentum or perturbation numerator v. Physical magnitude is
   then below M/32. At least 3M/32 electrons remain. Four outgoing
   demands together are below 4(1/4)M/32=M/32.
4. Set W=sum J·(E+E')/2. Book S'=S+W-L. This uses the actual link
   work and price change. It never uses a measured energy error.

In integer units d'=4d and D'=fD with f=a_u(1+m²). For a paired
magnetic kick with old numerators P and U for p and E,

    P'=a_u [(m²-1)P-m² U+m R(2P-U)].

Ordinary active components use f(P-U). Thus P'/a_u, f/4 and D'/d'
are integers. The verifier multiplies out the original midpoint
equations. For every pair it separately multiplies the components
of p'-p+E and p'+p and sums the two products. Antisymmetry makes
even the unreduced coefficient convolution zero. No cancellation
across sites or time is allowed.

All proposals read only the old cell and its Moore neighbourhood.
For example the backward dual curl uses forward curls at the cell
and two adjacent tails. Their furthest old data lie one diagonal
away. The phase used for either crossing comes from that same
link's old A,E. Charge uses neighbouring proposals whose kicks
use their own old fields and fixed geometry. Norms, headroom checks,
accounts, guards and spectral analyses cannot steer a proposal.
The implementation accepts prepared states. It does not validate
arbitrary serialized snapshots.

## Why the ledger closes

With every sum over the full square, define

    Hf = sum (E²+4b²-b CE)/2
    Hp = u sum_active (p²-p·E)/2
    H  = K+S+Hf+Hp.

The reported kinetic columns separate the bare square and stagger
correction. From the exact zero work test,

    (p'-p+E)·(p'+p)=0
    ΔHp = -u sum p'·(E+E')/2.

Using C* as the adjoint of C, the magnetic part of ΔHf cancels
the dual-curl term in the electric square, leaving
ΔHf=sum (u p'-J)·(E+E')/2. Consequently Δ(Hf+Hp)=-W and
Δ(K+S)=W. Audit all four real coefficients versus genesis on each
tick. Completing squares leaves the field-plus-plasma shadow
nonnegative since ||CE||² <= 8 ||E||², u<=1/4 and the subtractions
inside the half sum are ||CE||²/16 and u||E_active||²/4.
K is a signed Floquet proxy and S an external support. The fixed
ions, guide and support can take momentum. No isolated mechanical
momentum conservation or orbit damping follows from energy closure.

## Predictions and readout

Use z=exp(-iω), h=z-1 and X=-h²/z=4 sin²(ω/2). In a uniform
axial medium, eliminate p and b in Fourier space. For nondegenerate
frequencies,

    sin²(k/2) = [(u-X)²-t²X(4-X)] / [(1+t²)X-4t²-u].

At t=0 cancel the removable factor to obtain X-u. The numerator
gives two cutoffs at k=0 for t>0. The denominator gives the
upper-hybrid pole with transverse drive held fixed. In particular
the pole need not be a free-box peak. Direct elimination of p_y
and the longitudinal electric field gives

    (1+t²)(p_x[n+1]+p_x[n-1]) =
        (2-u-2t²)p_x[n]+J_x[n-1]+t(E_y[n]+E_y[n-1]).

This permits an unconstrained three-coefficient estimate in the
driven record. A different fit uses the four spatially summed
state coordinates after adding back J in the electric targets.
The independent launch forecast propagates all spatial harmonics
and tapers the same finite record. See the [spectral functions](../../src/simtheory/walker_plasma_optics.py).

For a diagonal interface set kx-ky=θ. The exterior relation is
X=sin²(kx/2)+sin²(ky/2)=1-cos(θ/2)cos(ky+θ/2). Normal energy
velocities have opposite signs and equal magnitudes on the two
branches, so reflected power is |r|² for the b-amplitude ratio.
Group velocity is proportional to (sin kx,sin ky). It generally
differs in direction from k. The surface is also sensitive to the
phase of the paired link components. Specifically for D_i=exp(i k_i)-1
the curl contributes the matrix (-D_y,D_x)†(-D_y,D_x)/4.
The antisymmetric part of the plasma response couples to the
imaginary off-diagonal component. A scalar continuum index would
lose this dependence on geometry and on the sign of θ.

The [diagonal solver](../../src/simtheory/diagonal_echo.py) matches
three affected b rows at the two interfaces. Its estimator instead
combines observed transitions with prescribed harmonic advance,
zero local drive and vacuum incident and outgoing conditions. The
unknown internal amplitudes come solely from data. This works by
linearity of the driven field subsystem even when the full walk
switches. The transient check separately propagates the actual
distributed current through both media, isolating the echo due to
sources on the incident side. It is conditional on measured current.
The contour inverse suppresses later periodic images by exp(-32)
per 256 ticks. Spatial images cannot enter the observed time interval.

## Worked examples

On a 16 square replicated row put ports (1,-1,1,1) at x=0 and
ions on x=0,1,2. At u=t=1/4 the first J_y=1/4, E_y=-1/4,
Hf=1/2 and S=-1/2. At tick two, p=(-1/17,4/17) there, b=-1/16
and the charge changes at x=0 and 1 are -1/68 and +1/68.
The magnetic impulse (-1/17,-1/68) dotted with p is zero.
With only x=0 occupied by ions, the transverse link is unpaired,
p_y=1/4 and c stays zero. The [tests](../../tests/test_walker_magnetized_plasma.py)
also compare all four coefficient kicks with v0.4 and check the
unreduced frozen walker through a genuine link change.
