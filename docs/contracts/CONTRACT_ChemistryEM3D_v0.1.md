# ChemistryEM3D v0.1 | Formal ions in three dimensions

PA, 2027-01-02b. Research box **0x454D000A**. One accepted step advances
the two clocks together. This contract combines the MD rule and the two
matter schedules of [ChemistryEM](CONTRACT_ChemistryEM_v0.1.md) with
the vacuum stencil of [LatticeEM3D](CONTRACT_LatticeEM3D_v0.1.md).
The module is `src/simtheory/contracts/chemistry_em_3d.py`. The research
root does not activate a chain rule or change either inner codec.

## Boundary

Use State(frame, labels, em, band, steps=1 or 32). The default is 1.
The schedule is immutable and committed. Use the original ReactiveMD
bend box with unrestricted 3D positions and momenta, side nA. Use a
periodic n by n by n EMState3D, n >= 3, whose eight signed int64 grids
are Ex,Ey,Ez,Bx,By,Bz,pos,neg indexed [z][y][x]. Require both canonical
inner states and equal tick in [0,2^63). The two sign grids are nonnegative.
Labels in permanent atom order are a tuple of Python integers -1,0,+1
with sum zero. For every state require exact sign reconstruction and
totals, and backward div E = pos - neg at each vertex. Use unbounded
scratch integers and reduced fractions. Nearest means nearest integer,
ties to even, including negative arguments.

The unchanged constants are Q=2^32 position units/angstrom, A=7Q,
D=A/256, R=2D^2, U=2^59 energy units/eV, g=49 eV, S=2R^2,
C=2Ug/A. The wave speed at long wavelength is 1/2 cell/tick.
No SI charge is assigned. The two MD species and all chemical forces
and energies follow the inner MD rule in ChemistryEM without modification.

## Deposit and transport

For each coordinate x take i,u = divmod(floor(x/256),D). Weights are
D-u at i and u at i+1. Wrap spatial indices modulo n for storage.
To split an integer v along z use h=nearest(v u_z/D) on the upper
layer and v-h on the lower. Split each of the four unsigned horizontal
amounts 2 w_x w_y this way, then add to the grid selected by the label.
Skip zero labels. No cancellation between sign grids is allowed.

An exact six-path tensor product with the old D would require a
normalization of 6D^3, beyond int64. The specified split preserves
the two-dimensional token scale and every xy projection exactly. The
cost is a preferred rounding axis. A vertex differs from trilinear
assignment by at most half a token. This rule makes no assertion of
exact rotation symmetry under exchanging z with x.

For each displaced carrier independently, unwrap z along the shortest
signed displacement. Use the inherited xy and yx transport, with legs
split at cell faces, including the periodic seam. Explicitly, take the
shortest signed difference of the floored horizontal subdivisions
modulo nD. Intersect the traversal with each touched link interval of
length D, retaining the sign on each length l. For each segment along
x or y, at its lower axial index, use the other horizontal coordinate's
two transverse weights. For each endpoint (old and new), split
q l w_transverse onto z using that endpoint's z. Sum the two contributions.
The factor two is already in R. A stationary leg contributes nothing.

For each horizontal column let d be that carrier's signed deposit
change plus the backward divergence of its two horizontal currents.
Starting at zero below the lowest touched layer, set Jz(k)=Jz(k-1)-d(k)
through the higher endpoint's home layer. Require the last flow to
equal d one layer above. This follows from the xy projection and proves
continuity vertex by vertex. Reverse transport negates the current
because the horizontal sum is symmetric in endpoints apart from the
signed length, and the vertical closure is linear. After adding all
carriers check continuity again. Both sign totals are preserved.

## Local update

At a particle's old position gather component i from the four i-links
of its home cell. Interpolate in the two transverse coordinates j,k.
Use nearest(q C sum(E_i w_j w_k)/(R D^2)). There is no magnetic kick.
Any remaining mismatch between interpolation and transport is measured.

* With steps=1, add the old chemical and electric impulses to the old
  half-step momentum. Drift each coordinate by nearest(p_new/M).
  Reject a displacement of norm above Q before wrapping.
* With steps=32, P is synchronous in 1/64 momentum units. Make two
  passes from the same original frame, each with a fixed electric
  vector per atom. Repeat T=P+I_m(X)+e, X'=X+nearest(T/(2048 M)),
  P'=T+I_m(X')+e 32 times, nearest componentwise. Wrap after checking
  the full three-component microdrift norm <= Q/32. First use the old
  gather. Transport that endpoint on the old field, then gather the
  predicted field at the **old** positions. Round each mean of the
  old and predicted integer impulses to even. Repeat with that mean
  and commit only this second endpoint and its field.

For either field pass, clear both sign grids on a copy and call
EMState3D.step(). This disables autonomous token grants and checks
the vacuum intermediate. In symbols, B' = B - nearest(curl+ E/4)
and E' = E + curl- B' - J. Check the final int64 fields and clock,
replace sign grids by the moved deposit and validate the candidate
before publishing. The proof div- curl- = 0 preserves Gauss. Independent
face rounding can generate nonzero div+ B as in the inner law.

Each stage reads a cell and its 26 neighbours only. The inherited
7-angstrom MD halo fits the local graph evaluation. Route the two
endpoints first between adjacent owners. A crossed segment is in one
of their axial cells. Its transverse sends use the endpoint owning
the corresponding weights. For each single-carrier column, exchange
the incident horizontal links and deposit changes locally. At most
three consecutive z vertices are involved, so vertical prefix flow
needs at most one further adjacent transfer per link. Curls, gathers
and force rebuilds are successive stages. Each predictor can be routed
back to the old owner. Global sums may reject a state, never supply a
force. This does not imply a radius-one cone for an entire tick.

## Exact receipts

Dots include all sites. In eV use

    Hf = g/S (E.E + 4 B.B - B.curl+ E)
    K1 = sum p_minus.p_plus/(4 M U)
    K32 = sum P.P/(64^2 4 M U)
    Hclosed = Hf + K + V_MD/U + heat + reference_work

The boundary is periodic. Heat and reference work are exactly zero.
The instantaneous diagnostic omits the curl cross term and uses incoming
momentum squared. The energy reference is the genesis closed total.
On reload supply that original fraction and the accumulated signed
integer support vector. Genesis requires zero support and no reference.
Require absolute deviation <= band (exact fraction in [0,1/10] eV).
The RM-50 drift in meV is 1000 times that signed deviation.
A snapshot alone cannot authenticate its parent history.

For r=4(B'-B)+curl+ E, L=g r.(B+B')/S, W=g J.(E+E')/S require
delta Hf=L-W. Periodic summation by parts cancels both curls. For
steps=1 use W_a=sum p_plus.(I_a+I_a')/(4 M U) separately for electric
and chemical kicks. For steps=32 sum each accepted half kick's
(P_before+P_after).I_a/(64^2 4 M U). Require delta K=W_e+W_m exactly.
The drift increment is L + (W_e-W) + W_m + delta V. No compensator
is applied. The Work fields are electric, chemical, delivered, rounding.

For each cyclic i,j,k define T_i as the forward shift on axis i.
Use field momentum

    P_f,i = 4 C sum [ B_k (1+T_i) E_j - B_j (1+T_i) E_k ].

Compute local impulse contributions to component i by the two terms
below followed by the same terms with j,k swapped and sign reversed.

    C (r_k - curl+ E_k) (1+T_i) E_j
    4 C (curl- B'_j - J_j) (1+T_i^-1) B'_k

Here the component suffix on a curl denotes the component of its
result. These are the Faraday change at fixed old E and the Ampere
change at fixed new B. Shifting the second term under the sum gives
exactly delta P_f, without assuming zero magnetic divergence. Subtract
their sum and S times the summed applied electric kicks from support.
Check S sum P + scale (P_f + support) unchanged, with scale 1 or 64.
The stationary mesh takes impulse and does no work.

Root is BLAKE2b-256 personalized by st-chem-em3d-01 over little-endian
u64 ruleset, one schedule byte, raw bend and EM3D roots, then one q+1
byte per atom, then support xyz, reference numerator and denominator,
band numerator and denominator. Encode these last seven integers as in
ChemistryEM (sign byte, u64 byte count, minimal little-endian magnitude).
Render lowercase hex. Receipts and derived forces are recomputed.

## Worked examples and scope

On n=4 put H+ and O- at (1/2,1/2,1/2) and (1/2,1/2,3/2) cells at rest.
Set Ez=R/8 for x,y,z in {0,1}, all other fields zero. Each sign has
eight R/8 entries, each xy column has equal and opposite endpoint
charge and Hf=49/16 eV. The old z kicks are +/-7 times 2^25. After
one ordinary tick Bx[0][1][0]=R/32 and By[0][0][1]=-R/32. See
`tests/test_chemistry_em_3d.py`.

For the separate planar example in [RM-50](../../runs/2027-01-02_rm50.md)
copy identical xy matter to integer z layers, one population per layer.
Then Jz=0, the deposit and horizontal currents in every layer equal
their 2D values, and the z derivatives vanish. No two layers interact
through the short-range surface. Each field, matter and forecast stage
therefore commutes with this lift. Extensive accounts scale by n.
An isolated pair centred between layers does not satisfy this premise.
The law retains the neutral HH surface, imposed bias in the encounter,
cloud self-fields and fixed formal charges. A close pass or temporary
bond cannot establish physical hydrogen recombination.



## v0.2 | Shared-edge Faraday law and unrestricted flight

QA, 2027-01-02c. Use `CHEMISTRY_EM_3D.EDGE_CURL` (0x454D000B).
The call is `State(frame, labels, em, band, steps=32, ruleset=EDGE_CURL)`.
The default outer ruleset remains 0x454D000A. Both outer rules preserve
the choice of 1 or 32 steps, the xyz gather, per-carrier current and
three-component momentum above. The v0.1 scalar already allowed z motion.
The axial restriction was in RM-50's large encounter. No projection,
symmetry constraint or transverse velocity reset is part of either law.

Bind 0x454D000B to 0x454D0009 and 0x454D000A to 0x454D0008. Reject
unknown and mismatched headers. Always recover the specified field
ruleset from the frozen outer state, both at reload and for each
candidate. Previously passing an edge field to the old constructor
silently reconstructed the legacy field. Such mixed headers are now
invalid. All v0.1 histories using its specified field retain the same
update, receipts and root bytes.

For v0.2 require forward div B exactly zero at every stored boundary,
including genesis. Apply the following rule in the predictor as well
as the accepted pass. At each edge form Qe=nearest_even(E/4). At each
face use B'=B-curl+ Qe with an exact integer curl. The new electric
field remains E'=E+curl- B'-J. The identity div+ curl+=0 follows by
commuting forward differences. Similarly div- curl-=0 and exact
continuity preserve electric Gauss. The edge values are shared by all
incident faces. This needs only adjacent reads at each stage.

Use the **unrounded** curl of E in both energy and the defect
r=4(B'-B)+curl+ E. The four work accounts and the support recurrence
above are unchanged. In particular the closed energy change equals
the independently specified work residual exactly. A nonzero residual
is a physical drift of this discretization. No balancing account is
added. Use the same root layout, with personalization st-chem-em3d-02,
outer ID 0x454D000B and the inner field's own 0x454D0009 root.

Worked tie example on a 4-cube with zero B and one neutral H at rest.
At all x set Ex[z][y] for z,y=0,1 to rows (0,2) and (3,4), otherwise
zero. Electric Gauss holds because Ex has no x dependence. The shared
quarter values are (0,0) and (1,1). At y=1,z=0, By'=-1. In v0.1
the difference 4-2 rounds to zero after division, giving By'=0 and a
magnetic divergence of +1 at the origin. In v0.2 it stays zero at
every site. The tie case, a charged xyz example on both clocks, and
rejection of corrupt boundaries are in `tests/test_chemistry_em_3d.py`.
The [RM-53 run](../../runs/2027-01-02_rm53.md) distinguishes an
off-axis dynamical turn from a demonstrated loss of binding energy.

## v0.3 | Transpose charge gather

RA, 2027-01-02d. Select `CHEMISTRY_EM_3D.CIC` (0x454D000C) explicitly
as the outer ruleset. Only the shared-edge field 0x454D0009 is valid.
Both schedules, zero forward magnetic divergence at stored boundaries,
neutrality, all geometry and time checks, frozen state, and field and
support receipts follow v0.2. The default stays 0x454D000A. The v0.3
root uses the existing byte order with outer ID 0x454D000C and BLAKE2b
personalization `st-chem-em3d-03`. No derived sampler data are serialized.

### One prescription for scatter and gather

Let W_p(v) be the actual unsigned integer tokens from the cloud above,
including the floored subdivisions and the same rounded upper z share.
Their sum is R. Use the same W at the eight wrapped vertices for all
three components. First center each electric component at the vertex by
averaging its outgoing and incoming directed links. Keep the factor two
in the denominator until the final nearest-even operation.

    T_i(p) = sum_v W_p(v) [E_i(v) + E_i(v-e_i)]
    I_i(p) = nearest(q C T_i(p) / (2 R^2))

Use unbounded integer products. A uniform E returns nearest(q C E_i/R).
A neutral label returns zero. At schedule 32 this replaces **both**
gathers, each at the old positions. The existing corrector averages
the resulting integer kicks. The charge transport, including vertical
closure, is unchanged. Edge origins per gather lie in the home cell
plus offsets in {-1,0,1}^3. Even at the triple seam the lower adjacent
origins wrap in all three coordinates. No global solve enters a step.

### Exact static identity

On the torus choose G(0)=0 and solve the seven-point equation
(-Delta)G = delta_0 - 1/n^3. Uniqueness modulo constants and reflection
symmetry give G(v)=G(-v). For electrostatics E_i(v)=phi(v)-phi(v+e_i)
with phi=G*rho. The centered kernel is

    K_i(d) = [G(d-e_i) - G(d+e_i)]/2 = -K_i(-d).

The self term in the unrounded impulse is proportional to
sum_{u,v} W_p(u) W_p(v) K_i(v-u). Interchange u and v. Each product
is unchanged, each kernel changes sign, and diagonal and self-inverse
displacements vanish. Thus the rational sum is zero at every position
even with the preferred z rounding axis. Exchanging two separate
clouds gives opposite cross terms. Nearest-even is odd, preserving this
for an isolated pair. In general individually rounded forces on many
particles can leave a remainder. The unchanged support update accounts
for the actual applied impulses and field momentum on every step.

The uniform subtraction only defines a one-source Green function for
the proof and static oracle. Live genesis still requires zero net charge.
The identity concerns a static longitudinal self-field. Real transverse
fields, preparation errors, a bias, and retarded fields can exert forces.
Transpose charge gathering preserves the above symmetry. The current
used for work is a different link operation, so the closed energy can
drift even when every field, matter and support identity is exact.
The live band must still reject a violating candidate.

### Worked vector

For the earlier n=4 H+, O- vertical example with the edge field,
steps=1 and band 1/10 eV, each ion samples one vertex layer at R/16
and one at R/8 in z. The kicks are (0,0,+176160768) and its negative.
Hf stays 49/16 eV at launch. With label bytes 02 00 the inner EM root
is `c1178782e23df39daa00e37cde0acee9ae39ec7ebc919353a11d722e84fe507e`
and the v0.3 root is
`edccac6669cef21f92406ab25cc6ee0ac82b4ffa9317ba9d6c3c47745414ddad`.
See `tests/test_chemistry_em_3d.py` and the [RM-56 run](../../runs/2027-01-02_rm56.md).
