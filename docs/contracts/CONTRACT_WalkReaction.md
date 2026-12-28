# XB-12 | Who can pay for a wave?

MD · 28 December 2026 · Research addendum to the XB-9 transfer law

[Registration](../../runs/2026-12-28_walk_reaction_REGISTRATION.md) ·
[Run](../../runs/2026-12-28_walk_reaction.md) ·
[Native account](../../src/simtheory/contracts/walk_reaction.py) ·
[Recoil rule](../../src/simtheory/contracts/dipole_recoil.py)

The first experiment keeps the magnetic Grover transfer rules unchanged.
It asks whether the wave can be paid for by a positive mechanical
quantity carried by that walk. The second changes the matter equations.
It asks whether a moving dipole can pay exactly for the wave, and
whether the outgoing power of XB-9g then predicts its deceleration and
change in angular speed. Only the first addresses the original walker.

## Scope and clocks

Local research states from the constructors only. No network ruleset,
block codec, phase-1 change, seeds, projection or hardware. The comparison
rule is 0x52500008. Each prepared run fixes its law, geometry and support
mode at genesis. These are distinct experiments, with no mode splice.
A block is a sequence of local passes, as in [YA §3](CONTRACT_CoupledBlock_v0.4.md).
A pass can read its own site and immediate neighbours. Whole-grid
reductions, validation, hashing, Fourier calculations, fitting and the
decision to accept a proposal supply no value to the equations of motion.
Launch design and reporting can use floating point. State is integer.
The native cyclotomic ring is represented by integer coefficient vectors
and explicit integer divisors throughout, as in XB-9. The dipole uses
ordinary integer numerators and a positive common denominator.

Write x east and y north, arrays in y,x order. T_i translates a read one
cell forward, R_i=I+T_i, and C E=(T_x−I)E_y−(T_y−I)E_x. A face sits
northeast of its anchor and a positive link starts at its anchor. C* b
has components b−T_y⁻¹b and T_x⁻¹b−b. The divergence is backward.
All boxes are periodic. At height t, b is at t−1/2 and E at t. Guide
fields are prescribed and do no mechanical work. Use excess b only.

    b' = b − C E/4
    E' = E + C* b' − J
    rho' = rho − div J,   div E = rho
    H = sum (|E|²/2 + 2 b² − b C E/2)
    W_x = J_x · (E_x + E'_x)/2     [here x denotes a site]
    H' − H = −sum W_x

To obtain the last line, the face-energy change is −b' C(E+E')/2.
The electric term contributes (E+E')·(C* b'−J)/2. The curl terms
cancel by adjointness. The form obeys

    H >= (1−1/sqrt(2)) sum (|E|²/2 + 2 b²)

by ||C||<=sqrt(8) and the arithmetic-geometric mean inequality.
It defines a positive quadratic norm. A cold field cannot supply
net energy. The static countercharge contributes no current.

### What crosses a square

Use the [XB-9g convention](../../runs/2026-12-28_walk_radiate9g_REGISTRATION.md).
The faces run from −R through R−1 on each axis. Each shared edge
contributes (E_old+E_new)_tangent (b'_inside+b'_outside)/4.
The tangent is +y, −x, −y, +x going E,N,W,S. Sum all 8R signed terms
and all ticks, without clipping incoming energy. The two cuts in the
dipole experiment cannot be reached by their periodic images before
the last observation. Even R=16 leaves 160−16−2 > 128 cells of travel.
In the native torus R=16 is a local diagnostic. Current outside the
square, wraparound and stored near energy preclude a far-zone claim.
In neither case is the net outward count automatically the total work.

## N. Mechanical state of the native walk

U=SG consists of the normalized Grover reflection G and the unitary
magnetic flip-flop S. Both are Hermitian involutions. Multiply each
spinor by sqrt(D) to store integer coefficients in powers of z, where
z^(q/2)=−1. No square root is needed by the rule. The raw step is T=2U.
The new D is 4D. At the start use the bias links. Subsequently use the
last applied links for the stored mechanical account. Let

    chi = (T−T†) psi,        m_x = 256 ||chi_x||²/(16D),
    M = sum m_x,             0 <= M <= 256.

Each site norm adds four squared port magnitudes. Compute T† by flipping
the incoming channels with the same link table and applying 2G. Both
terms read one neighbourhood. The measuring scale 256 is a declared
choice, not a measured rest mass. On eigenphase theta this kinetic
observable has value 256 sin²(theta), quadratic near zero and even
under theta -> theta+pi. It cannot assign opposite work to the two
checkerboard copies of XB-9b. It is gauge invariant under static frame
changes. It is band-degenerate and is not a unique Hamiltonian. Its
scale and choice do not enter the closed-loop impossibility below.

### Transition and payment

1. Apply the unmodified potential kick, magnetic update, quantization,
   Grover stream, signed charge-4 crossings, continuity and Ampere law
   of [XB-9](../../runs/2026-12-27_walk_radiate9_REGISTRATION.md).
   Denote the old and proposed link tables by L and L'.
2. At each site compute c_x=m_x(psi,L')−m_x(psi,L) before moving
   the walker. Because T' commutes with T'−T'† and T'†T'=4I,
   the global mechanical increment equals sum c_x. The local
   differences due to streaming are transported energy. They are
   not a collection of local work demands. Equivalently, transport
   chi by the same coin and one-link shifts as psi.
3. Funded mode gives each site an independent initial balance 2^24.
   Store the change from that constant, B'_x=B_x+W_x−c_x.
   There are no loans between sites. In zero-work mode a nonzero
   W_x−c_x at any site rejects the entire proposal. A rejected
   proposal advances neither time nor field. Permitted steps conserve
   M+H+sum B_x. In the zero-work case all B_x stay zero.
4. Independently evaluate the new M from the new spinor, the new H
   from the fields and the sum of the per-site payments. With d=4D
   the child m array is in units 1/(4d), bank and H in 1/(4d²).
   The local increment in bank numerators is
   2 sum_axes J_num(E'_num+4E_num) − 4d(m_switched,num−m_old,num),
   where both m terms have the old divisor. Products are real ring
   products, never products of independently embedded doubles.
   Check the XB-9 norm, field and old K/S identities in parallel.
   K and S exist solely to reproduce that separate transcript.
5. For the zero-coupling control set both charges and J identically
   zero. After preparing the spinor use only the constant guide.
   The cold Maxwell recurrence stays zero by induction. Store this
   sector implicitly and verify M, norm and the coin impulse on
   each of the 124 transitions. With no source, work vanishes.
   This differs physically from sending current into a one-way field.

The finite initial credit suffices without a floating point solvency
test. Since sum |J_i|<=4 over all links and free transport preserves H,
the triangle inequality for sqrt(H) gives sqrt(H_t)<=4t/sqrt(2).
Thus ||E_t||_2<8t for t>0. A site's |W_x| is at most 4·8·124
and |c_x|<=256. Even 124 consecutive maximal debits cost at most
124(3968+256)=523776 < 2^24. Reject steps beyond this budget horizon.
No global deficit enters a site's balance.

### Worked native example

On a 16 square, put one real unit in the east-labelled incoming slot
at (8,8), q=16. The raw outgoing slots are (−1,1,1,1).
The six unit contributions to ||chi||² give M=96 at both endpoints
of the first proposal. Each of four incident links carries one charge
unit in magnitude. The field gains 2. The central site pays 1 and the
west and south tails pay 1/2 each. Doubled walk momentum changes from
(−2,0) to zero. The mount takes (−2,0). Supported admission succeeds
and unsupported admission fails. Conversely, preimages under G of
equal opposing streams on a single edge have zero net current and
pass the first unsupported step.

## O. Why the obstruction is stronger than one bad energy choice

With E=b=a=0 the first link kick vanishes. Any field-free integral
of U stays fixed. H1=sum J1²/2 is positive as soon as any edge
has a nonzero net crossing. No normalization of M repairs this.

There is also a closed two-tick counterexample without assuming a
quadratic form, a particular scale, locality of the observable or
field-free invariance. On the 2q torus trace a q by 2 rectangle
starting at array index (0,0). All its horizontal links have phase
zero and the vertical legs have x divisible by q. The perimeter
L=2(q+2) is even. At alternate vertices set +1 toward the next
vertex, −1 toward the previous one, zero elsewhere. D0=L.
Every occupied coin sums to zero. G multiplies it by −1.
At the complementary vertices the two arrivals again sum to zero.
After the first step |J1|=4/L on each perimeter edge. E1=−J1,
b1=0 and H1=8/L. The second potential kick has size at most 1/L,
strictly inside the half-count dead zone. S therefore acts just as
before. The spinor returns exactly after normalization, psi2=4 psi0
and D2=16D0. The sampled links and the fixed charge also return.

But J2=−J1, b2=C J1/4 and E2=C* b2. Substitution into H cancels
the electric and staggered terms. Each of L outside faces and
2(q−2) single-edge inside faces has |b2|=1/L. The four inside
corners cancel because consecutive currents alternate. Hence
H2=2·4q/L² > 0. No single-valued time-independent function of the
normalized walker, the sampled links and fixed data can fund this
history. Allowing an unrounded field, history, fuel, momentum state,
or a new transition changes the proposition. An undisclosed clock
encoded by the growing raw denominator is not mechanical energy.

## D. Recoil with a dynamical velocity

Here the matter model is a signed electric dipole on three sites.
Its moment is g z relative to the fixed central tail. Excess charge
at the east and north heads is g z_x and g z_y. The tail has the
negative sum. This is a neutral polarization distribution with a
moving dipole moment. There is no claim of a positive probability
distribution, a literal particle tracing a path between distant
cells, or a faithful projection of a four-port wavefunction.

At the centre store z,v, initially (0,0),(1,0), mass 64. Write
u=(v+v')/2 and Q(x,y)=(−y,x). Define ell=floor(256(1−|v|²)),
B=B0(1+ell/512), B0=20 or 15. The guide is transverse and
energy dependent by design. It provides a definite chirp prediction.
It has no dissipative term. At each step use b' above and solve

    m(v'−v) = B Q u + g (E+E')/2
    z'=z+u,  J=g u  on the two links, zero elsewhere
    [(4m+g²)I−2B Q]u=4m v+g(2E+C* b').

The determinant (4m+g²)²+4B² is positive. Use its rational inverse
at the one tail, then scatter J and finish E'. All cells use integer
arithmetic, with an exact shared representation scale. A common
divisor change is only a rescaling of the representation. Equivalently
each cell may use its own exact fractions. The scale does not carry
a signal to a remote neighbour. No current sample from an earlier
experiment drives this source.

Dot the force law with u. The transverse term vanishes and
K'−K=W, K=m|v|²/2. Thus H+K=32 and |v|<=1 at every tick.
There is no support-energy account. The field acts back on v and
therefore also on the next J. Even a positive net mechanical loss
can contain intervals of returned work. A cold launch has
u=256(a,c)/(a²+c²), a=256+g², c=2B0. The first field increment
is g²|u|²/2 and the kinetic decrement has exactly that magnitude.
When g=0, K=32 and the rotation is exactly 2 atan(B0/128) per tick.

## Momentum in both experiments

Use doubled impulse and the summation-by-parts identity in YA §5,
with the actual net charge rho=div E including any static background.

    P_F = 4 sum b (R_x E_y, −R_y E_x)
    L_x = E_x R_x rho + 4 b' R_x J_y
    L_y = E_y R_y rho − 4 b' R_y J_x
    P'_F − P_F = −sum L

The last line follows from Ampere, Faraday and periodic shifts.
Terms proportional to b' R_i(T_i⁻¹−I)b' vanish by skew symmetry.
The native arrival slot i carries velocity −d_i. Its doubled
momentum is −2 sum d_i |psi_i|²/D. Compute the pre-stream coin
output independently and cross-check the new momentum against the
summed oriented current divided by two. Each fixed site takes L
minus the coin impulse there. In D only the pivot also takes
−2m(v'−v). Accumulate the sum of these local receipts and check the
two components against direct field and matter values each tick.
Immobile constraints can absorb impulse at zero displacement.
This is an externally guided system. It has neither a freely
translating magnet nor a hidden supply of energy in its impulse log.
Unlike the active moving tag of YA, no moving support spends fuel
in the zero-work experiments.
