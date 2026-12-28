# GroverSlab v0.1 | XB-10b

Proposed local research identifier 0x5250000B. No change to registry,
admission, codecs, grants, frozen rules or earlier measurements. See the
[registration](../../runs/2026-12-28_grover_slab_REGISTRATION.md) and
[run](../../runs/2026-12-28_grover_slab.md). Implemented in
[src/simtheory/contracts/grover_slab.py](../../src/simtheory/contracts/grover_slab.py).
The [frozen walker](../../src/simtheory/contracts/walk_radiate.py) and the
[XB-10 slab](CONTRACT_WalkSlab_v0.1.md) motivate this composition.

## What the rule measures

Does the current of a genuine Grover packet illuminate the cold slab
with the predicted optical coefficients? Does local momentum relaxation
turn some of the incident power into a nonnegative thermal balance?
The walk uses the frozen ON feedback path. There is no prescribed
current, cooling sink, guided orbit or field projection. The initial
state is chosen for measurable lines. The source includes an external
support account, as in XB-9. The fixed ions, bias and support can take
momentum. No mechanical momentum closure for an isolated universe is
claimed. K is the signed Floquet proxy, not kinetic energy of a particle.

## Geometry and units

Use an n by n square torus with n a multiple of 16. In gauge zero the
bias powers are (0,x mod 16), x=-n/2..n/2-1. Require a y-independent
Gaussian-integer spinor launch, nonzero, and zero electric field,
excess magnetic field, excess link potential, plasma momentum and heat.
All operations commute with row translation, including vertical shifts
and the vertical crossing difference. Repeating a row n times is an
exact invariant subspace. The program stores one row of the full packet.
It does not average independent trajectories. There is no y edge in
the quotient. All x guards apply from genesis.

Let d0=n times the sum of squared launch coefficients of this row.
Use d=d0 4^t, spinor denominator sqrt(d), current, mobile charge and
fixed background denominator d. The launch charge is +4 over the whole
torus and beta=-rho0. Store integer coefficient vectors as in XB-9,
zeta^8=-1, eight powers per port, four coefficients per real quantity
in 1 and zeta^j+zeta^(-j), j=1..3. A physical embedding can be
irrational. Every state entry is an integer, with explicit integer
scale factors. Arithmetic and comparisons in the map involve no float.

For m=0 set nu=0, f=4. For integer m>=1 set nu=1/m, f=8m.
Define r=1-nu and D=d0 f^t. Use D for E=(X,Y), excess b, a, plasma
momentum p and plasma charge c. Use 8D² for all energy balances except
k=4d K, as in XB-9. Heat is stored at its own link. Support and the
checksum of the initial total are extensive. Field and plasma terms
are summed over n copies of the row.

## Neighbour map

The following are physical values. The positive link belongs to its tail.
An active link has fixed ions of density N=M/4 on both ends, M=2^32.
The slab is a nonwrapping interval of L columns with the stated ion
density and equilibrium electrons, zero outside. Vertical links are
active throughout that interval. Only interior x links conduct. This
uses XB-10's exact linear unrounded transverse law. XB-10's guide keeps
X off material links. Here Grover tails can excite them. We therefore
retain the corresponding x response with the minimum-endpoint density
of [LatticeEM v0.2](CONTRACT_LatticeEM_v0.2.md). No longitudinal term
enters the transverse propagation equation under row symmetry.

1. Advance a'=a-E/4 and b'=b-CE/4, CE_i=Y_(i+1)-Y_i. Quantize a' by
   the frozen interval and even-tie rule, add bias modulo 16. At each
   site take the unnormalized sum of ports minus twice the departing
   port, shift by one link with the new phase or its inverse and flip
   the arrival port. Use the frozen hop, weights and arrived functions.
   The new norm denominator is 4d. Multiply the difference of arrival
   probabilities on each positive link by 4 to obtain J. This counts
   both directions. Check rho'-rho=-div J.
2. At each active link contract q_c=p-E/2 to r q_c with E held fixed.
   Add (1-r²)q_c²/8 to local thermal energy, then complete the kick
   p'=r q_c-E/2. Set p'=0 on inactive links. In the hot integer branch
   with P and U the old momentum and electric numerators, use
   P'=4[(m-1)(2P-U)-m U]. Multiply old thermal numerators by f² and
   add 16(2m-1)(2P-U)² using exact real-subring multiplication.
   Cold P'=4(P-U) adds no heat.
3. With C* b'=(0,b'_(i-1)-b'_i), install
   E'=E+C* b'-J+p'/4. Update c'=c+div(p'/4) for the plasma charge,
   electrons N-c. A zero active density has zero momentum. The charge
   continuity signs preserve div E=rho+beta+c. P' is divisible by four
   and D'/d' is integral. No donor can run short in accepted states.
   For p and c require 16 times the sum of absolute numerator coefficients
   below M D. This implies physical magnitudes below M/8. At most four
   outflows each below M/32 fit within N-c. The guard is sufficient,
   deliberately restricted to this small-signal domain.
4. Reprice K from the old spinor and new hop using the overlap, and
   independently price L=-Im <psi,(U'-U)psi> using the changed links
   and old spinor. Require K'-K=L. Add W-L to S with
   W=sum J dot (E+E')/2. The support account prices actual currents and
   switches. It receives no measured energy discrepancy.

The update reads only a column and immediate neighbours. Totals, integer
audits and diagnostics never steer a step. In the full lattice the
corresponding one-tick stencil fits the Moore neighbourhood. No exponent,
frequency, observed waveform, vacuum field or measured attenuation drives
the law. The verifier checks transitions from a trusted prepared parent
and the internally computed matter map. It is not an importer or a
standalone validator for untrusted serialized spinors.

## Energy identity

Use physical half units here, with sums over the square. Write

    Hf = sum [X²+Y²+4b²-b CE]/2
    Hp = sum_active [p²-p E]/8
    Ht = sum of local heat
    H  = K + S + Hf + Hp + Ht.

The p E term is per component. Completing the square yields
p(p-E)=q_c²-E²/4. The contraction reduces Hp by exactly the increment
in Ht at every active link. The remaining kick and electric update
change Hp by -p'(E+E')/8 relative to the contracted state. This cancels
the electric work of p'/4. Similarly 4b²-b CE=4(b-CE/8)²-(CE)²/16.
Using sum(CE)²<=4 sum Y² leaves positive field-plus-kinetic shadow for
any nonzero E, b or active p. Individual stagger terms can be negative.

For the local field, kinetic and heat density h of column i, the
difference is

    h'_i-h_i = F_(i-1)-F_i - J_i dot (E_i+E'_i)/2
    F_i = b'_i (Y_(i+1)+Y'_(i+1))/2.

The staggered curl terms telescope. Thus Hf+Hp+Ht changes by -W, and
K+S changes by W. Every tick recomputes all terms against the scaled
genesis total in all four real coefficients. Separately check the
plasma heating increment from the before and after centered squares.
The runner reports physical extensive accounts and uses twice F for
ratios, matching XB-10.

## Why the predictions differ above and below cutoff

Use Y_n=Y z^n with z=exp(-i w). The kick implies
p/Y=-(1+r)/(2(z-r)), so q_c/Y=-(1+z)/(2(z-r)). Eliminate b and p
to get the three-site relation Y_left+Y_right=C Y in the registration.
In vacuum sin²(k/2)=4 sin²(w/2). At nu=0 inside,
sin²(k_s/2)=4 sin²(w/2)-1/4. Imaginary k_s allows tunneling through
a finite layer. Matching both faces retains internal reflections.

For incident peak amplitude one the mean doubled flux is
sin(k) cot(w/2)/8. Mean doubled heat is
(1-r²) sum |q_c_hat|²/8. Evaluating the square at zero rate gives
the first derivative of A since the prefactor already vanishes there.
This yields the registered slope. The measured absorption uses momentum
and electric records. The independently predicted absorption uses the
scattering solution. The exact time-domain heat includes every frequency,
transients and both components. It is never equated to a single-tone ratio.

## Worked examples

On n=16 at x=0 take ports (1,-1,1,1) repeated in each row and a slab
covering x=0..2. The north crossing is 1/4, giving Y=-1/4. The first
extensive field account is 1/2 and S=-1/2. With m=4 the second tick
gives p_y'=7/32, b'_0=-1/16, and heat 7/8192 per excited vertical link.
With a cold all-east launch (-1,1,1,1), the second p_x at zero is 1/4
if both ends are in the slab and zero otherwise. The charge perturbations
are +1/16 and -1/16 at the two ends for that interior kick.

Run the [tests](../../tests/test_grover_slab.py) and the
[isolated faults](../../tests/grover_slab_mutants.py) from the repository
root with the commands in the run note.
