# ReactiveMD v0.1.1 | Normative erratum, 2026-12-28

This document overrides conflicting passages in [v0.1](CONTRACT_ReactiveMD_v0.1.md).
It resolves all **13** numbered items in the [OB report](../../runs/2026-12-28_reactive_md_cleanroom.md).
Numbers below correspond to OB. The state transition retains local research
ID **0x434D0001**. No registry entry changes. For reproducing validation
decisions, also record **contract revision 0.1.1** and the audit inputs.
A root alone never identifies an audit policy. Frozen OB results keep their
original interpretation. v0.2 is a separate law.

Here U = 2^20 position units per Å, Q = 2^24 units per eV or per one,
G = 2^62. All lower-case floors and signed right shifts round toward
negative infinity. Only conversion to tables, integer masses and drift use
ties to even. The ordered pair types are HH, OH, OO. Their type indices
0, 1, 2 are the sum of the two element codes.

## 1. Morse inputs

The following strings in inverse Å are exact inputs. Five-place widths in
v0.1 are display values. The v0.1 decimal depth, length, wavenumber,
switch endpoints, elemental mass and valence-unit columns remain exact.

| Pair | a | Rows including guard |
|---|---|---:|
| HH | 1.945044565699802395710257106106355133714 | 2961 |
| OH | 2.295880844459319842215033256532971025106 | 3319 |
| OO | 2.654344097940933611293905187126781041203 | 4098 |

Derivation for verification uses decimal masses H = 1.00794 and O = 15.9994,
μ = (H/2, H·O/(H+O), O/2), π = 3.14159265358979323846264338327950288,
c = 29979245800 cm/s, kg per amu = 1.66053906660e-27, J per eV =
1.602176634e-19. Compute factor = 2·π·c·1e-10, ratio = kg_per_amu /
(2·J_per_eV), then a = factor·w_e·sqrt(ratio·μ/D_e), left to right
within products and quotients. The strings control if derivations disagree.

**Keep ID.** These are the inputs reproducing the existing integer tables.
Giving the rounded-width variant its own future deployment would require
a new ID because it changes valid impulses.

## 2. Decimal protocol

Use a fresh private Decimal context for every calculation from the first
conversion constant and reduced mass through final quantization, including
squared thresholds. Set precision 40, ROUND_HALF_EVEN, Emin −999999,
Emax 999999, clamp 0, capitals 1, initially clear flags, traps only for
InvalidOperation, DivisionByZero and Overflow. Use decimal strings and
integers, correctly rounded sqrt and exp. Leave the caller's precision,
rounding, limits, traps and flags unchanged, including on failure. No
caller or mutable default may change a table. Ledger updates use integers.

The following SHA-256 vectors hash row-major little-endian signed int64
VR, VA, dVR, dVA, W, dW in increasing k including the last row.

| Pair | SHA-256 |
|---|---|
| HH | 8364f35edeee8fbd865163df008c04febeeb249caaa7ef0f5d2d513026ca3360 |
| OH | 328fe2586d0b8ee3ead7b72543e83b4927976c4746143c95a431968ff950496f |
| OO | d68604ace5867f017d62c1ace1648932aa219ff16b5c279b18f22f46b60fa469 |

**Keep ID.** The prescribed 40 digits reproduce every canonical cell.
Precision-9 import giving OH dVR[0] = −96529703190 is nonconforming.
The correct value is −96529703750. A leaked precision of 50 is a defect.

## 3. Table law

For k = 0 through floor(1024·off²)+1 inclusive let r = sqrt(k/1024),
rd = max(r, 0.1). At radius u let t = clamp((u−on)/(off−on), 0, 1),
W = 1−t³(10−15t+6t²), W_r = −30t²(1−t)²/(off−on), g = exp(−a(u−re)),
V = D_e·g·g and A = 2·D_e·g. Both end slopes are zero. At **r** evaluate
VR = V·W, VA = A·W and W. At **rd** evaluate every occurrence, including
the switch and exponential, in dVR = V·(W_r−2aW)/(2rd),
dVA = A·(W_r−aW)/(2rd), dW = W_r/(2rd). Quantize all six columns
independently by nearest-even(value·Q). For k,f = divmod(sigma,1024)
return T[k]+floor((T[k+1]−T[k])·f/1024) for each quantized column.
Coincident atoms contribute coordination and energy even though dX is zero.

**Keep ID.** This specifies the existing whole-derivative clamp. A
denominator-only clamp would require a different ID.

## 4. Distances and orientation

Use permanent indices i < j in lexicographic order. Reduce X_i−X_j in each
axis to [−L/2,L/2) before squaring, including +L/2 → −L/2. For a retained
candidate compute sigma = floor(sum(dX²)/U). Accept exactly when sigma <
floor(off²·U), respectively 3030384, 3397386, 4194304. Square the exact
decimal radii before flooring. Count each edge once even if periodic search
keys alias. Apply the floor to the signed oriented product only once.

**Keep ID.** These are the original cutoffs and signs. Independent
orientation rounding would change momentum conservation.

## 5. Coordination and kick

Use one switch fc = W. In the following equations div means floor division.
Weights are (1,1,2), valences (1,2). For every atom sum u = weight·W into
z over its incident edges. For each directed endpoint define

    x = z_i − u_ij − (valence_i−1)·Q
    δ = Q/4
    (height,slope) = (0,0)                                 if x ≤ 0
                   = (x² div (2δ), (x·Q) div δ)            if 0 < x < δ
                   = (x−δ/2, Q)                            otherwise
    H = (height·22859298) div Q
    S = (slope·22859298) div Q
    y = Q² div (Q+H)
    b = isqrt(y·Q)
    cube = (((b·b) div Q)·b) div Q
    h′ = −((cube·S) div (2Q))

Use the floor integer square root. Subtract the partner's **entire** u,
including the OO factor two. Extra coordination weakens attraction
continuously. Compute both endpoints, then

    B = (b_ij·b_ji) div Q
    λ_ij = (((VA·b_ji) div Q)·h′_ij) div Q
    Λ_i = sum_j λ_ij
    cross = (Λ_i−λ_ij)+(Λ_j−λ_ji)
    D = dVR − ((B·dVA) div Q) − ((weight·dW·cross) div Q)
    J_axis = (dX_axis·D) div 2^27

Start each net impulse at zero, subtract J from i and add J to j.
Guard every partial sum. Apply the resulting net impulse once to P.

**Keep ID.** This fixes prose about saturation, signs, floors and the
common switch while preserving production ordering and integer results.

## 6. Domain and root

Require integers, excluding booleans and integral-valued floats. Validate
before any narrowing. The four unsigned little-endian 64-bit words are
(0x434D0001, L, tick, N). L is even and at least 4194306. N = 0 is legal
with empty vectors of shape (0,3). Atom order persists. Append N bytes
(H = 0, O = 1), then all position triples, then all momentum triples, each
xyz component signed little-endian int64, no padding. X is in [0,L). X
and P also obey §10. Hash with BLAKE2b-256, personalization
`st-chem-root`. Exclude all caches, observers and diagnostic energy.
Mass is derived from species, H 1032, O 16383. A 2 Å box is invalid.

**Keep ID.** This preserves the production minimum image domain, canonical
bytes and masses. Lossy casts and malformed input have no valid root.

## 7. Tick and inverse

Tick counts completed updates in [0,2^64−1]. At t the stored P is P(t−½).
For drift let q,r = divmod(P,M) with 0 ≤ r < M. Add one to q iff 2r > M
or 2r = M and q is odd, for either sign. Forward requires tick below
maximum. Kick at X(t), then add drift of the new P modulo L. Inverse
requires tick > 0. Subtract drift of the current P modulo L, then subtract
the impulse evaluated at that recovered X. Increment or decrement tick
only at the final commit. Enforce §10 in both directions.

**Keep ID.** Negative ticks and oversized headers never had a legal
encoding. Every accepted transition has an admissible inverse.

## 8. Bonds and molecules

At the position sample under observation require B > 8388608 and
sigma < floor(on²·U), respectively 1268776, 1772093, 2684354. Count
all connected components once, including isolated atoms. Concatenate
H then O with multiplicities above one and no zero-count element.
Render HO as OH. Omit absent species. Sort formula keys by decreasing
length then lexicographically. An OH pair at 1.5 Å interacts yet yields
separate H and O components.

**Keep ID.** These are observers outside the root. The frozen reference's
interaction census has a different meaning.

## 9. Water and observation time

The PA fixture is `experiments/reactive_md_water.py::initial_state(1)`
at 3ebfda1ffbbb368444404d12f92e9cf671355626 with NumPy 2.3.5,
32 O then 64 H, 20 Å, 1500 K, no cooling, 128 steps forward then
128 inverse. Require integer genesis root
`935fddacf4f702bc8e595ee8f8552d70c043b1048830d22ef26100f1328893d3`.
Random floating-point initialization is external. The integer genesis
defines the replay. A sample t must pair X(t) with forces from X(t).
A step returns forces at the **pre-drift** position. Save the old positions
for a pre-drift sample or recompute forces after drift. A supplied Forces
argument fixes the graph time. Never label it with later coordinates.
The historical demo's mixed-time snapshots cannot serve as aligned evidence.

**Keep ID.** This binds a fixture and sample convention only. It does
not qualify cooling, the long flame run or equilibrium yields.

## 10. Overflow and atomicity

Use open signed bounds −G < v < G for each stored X or P component and
every required integer force or transition intermediate, including each
product before division or shift, each partial sum before cancellation,
and net impulses. Require −2^40 < D < 2^40. Evaluate exactly then check,
or prove the tighter bound before fixed-width arithmetic. No saturating,
wrapping or narrowing first. Compare signed limits directly. Never take
a fixed-width absolute value of an unchecked signed minimum.

* Header words use §6. Exact index construction, unsigned header handling,
  conversion of constants and unbounded audit arithmetic in §11 are separate
  from signed force arithmetic. Computations of a branch not selected by
  the law are unnecessary. Never speculatively square a linear-ramp input.
* Cull bins beyond the adjacent stencil. **Discard** a candidate with any
  wrapped component of magnitude ≥ 2U before squaring. This is the normative
  short circuit, including with a large L. No such candidate can pass any
  cutoff. The retained squared norm is < 3·2^42. For L = 2^33 and positions
  (2^32,0,0) and (0,0,0) the mathematical sigma is 2^44. The two H atoms
  with zero P have no edge and stay still. Never accept the wrapped zero.
* Normative table entries have magnitude below 2^50, so a difference times
  f is below 2^61. Interpolation stays between adjacent values. For the
  ramp x < δ bounds x² and xQ below 2^46. After the guarded height product
  the scaled height is < 2^38. b ≤ Q, S ≤ 22859298. Their products in the
  cube, slope and y calculations fit. The bounds on dX and D imply
  |dX·D| < 2^61. Accumulations must still be guarded in §4 order.
* Revalidate input fields on every transition, including after external
  mutation. Guard both input and candidate P. The sum or difference of
  two guarded signed operands fits int64 but may violate the open bound.
  Guard raw X ± drift **before** periodic reduction, the wrapped X before
  conversion, and the opposite raw displacement at that candidate using
  the same drift. The last check enforces a symmetric acceptance domain.
  For example, X=0, L=G, drift=−1 would otherwise yield G−1 and its
  inverse would have raw coordinate G. Both directions must reject.
* Reject arithmetic or tick violations with OverflowError and malformed
  inputs with ValueError. Reject P_x = −2^63 even for a lone atom. Step and
  unstep must compute in temporaries and commit X, P and tick only after
  success. No exception may change input fields or alias contents. A block
  validates its tick interval up front and returns a new state only after
  the entire private evolution and audit succeed.

**Keep ID.** Existing v0.1 already rejects out-of-guard arithmetic.
The patch removes invalid acceptances and makes the reversible domain
explicit. No legal in-range impulse is replaced. Rejecting a transaction
that an unchecked implementation accepted can change historical admission.
Do not silently reinterpret old receipts under this revision.

## 11. Exact audit

For a block starting at t with n ≥ 0 updates, use external reference R in
eV and nonnegative band A in eV. Require integers or exact rationals.
The compatibility API converts a finite binary float to its exact stored
ratio. Reject infinities, NaNs, booleans, invalid lengths and negative bands.
For each k = t,...,t+n−1 use the coordinates before drift at k and the
momenta immediately before and after its kick. Compute

    PE_q = sum_edges (VR − (B·VA div Q))
    E_k = PE_q/Q + sum_atoms [dot(P_old,P_new)/(2·M·2^36)] eV.

The potential and its ordered partial sums obey §10. Use unbounded integers
for global momentum and kinetic dot products, and exact rationals for
the final comparison. After every step require unchanged species counts
and exact total momentum. A violation rejects with ValueError. Require
|E_k−R| ≤ A, equality included. Otherwise raise EnergyBandError. A zero
length checks no samples. No post-terminal force evaluation is implied.

**Keep state ID, version audit policy.** The force, position and momentum
mapping and canonical bytes are independent of this external predicate.
Float comparisons near equality can change admission. Record v0.1.1,
R, A, t and n with every decision. A system hashing admission policy into
its consensus ID must version that policy before activation. A historical
sampled max-minus-min span (RM-1 atoms seed 1, 0.526 eV) is distinct from
maximum absolute deviation about R. Preserve all historical gate decisions.
Reversibility proves no energy bound.

## 12. Locality and migration

Build a periodic spatial index of the old positions. The reference
partition has floor(L/(2U)) bins per axis, key floor(X·count/L). Read
only each bin and its 26 periodic neighbours for direct edges. Deduplicate
periodic aliases. Exchange z and Λ along these edges. The impulse has at
most three edges of dependence, within 6 Å. Equivalently, a wallet cell
of side ≥ 6 Å can use its own and its 26 neighbours' old data for the
force. If L < 6 Å one wallet covers the box.

The atom owns its identity throughout drift. Route the resulting record to
the new bin before the next force calculation. A distributed implementation
restricted to neighbour communication must relay long migrations through
adjacent cells without extra physical ticks or intermediate forces. No
single-hop velocity bound is assumed. Only global observers reduce roots,
momentum, energy and connected components across the box.

**Keep ID.** Indexing and routing change no included edge. A future speed
limit or a force during a relay would be a different rule.

## 13. Physical meaning and tolerances

At unit bond order the unswitched analytic pair curve attains −D_e at r_e.
On the grid, test the rounded equilibrium positions against −D_e within
2·10^-6 eV and the measured wavenumbers within 10^-3 relative error
using the original 0.01 Å displacements and 1500, 1500, 3000 ticks.
For the collinear exchange scan use 0.416 ± 0.003 eV and 0.930 ± 0.030 Å.
For the three original incoming H pairs (12 Å box, initial x = 3 and 8 Å,
opposed 0.02 Å/fs velocities, impact parameters 0, 0.3, 0.6 Å), require
a separation below 1.1 Å at some sample and above 1.7 Å after 3000 ticks.
This is a finite scattering check. Already bound states can remain bound.

**Keep ID.** These are test tolerances and interpretation. Agreement
between engines does not establish fidelity to molecular chemistry.
