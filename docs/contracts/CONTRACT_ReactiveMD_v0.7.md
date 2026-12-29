# ReactiveMD v0.7 | Hydroperoxyl, hydrogen peroxide and water

SB · 2026-12-29 · proposed rule 0x434D0007 · [reference implementation](../../src/simtheory/contracts/reactive_md_v07.py) · [RM-10](../../runs/2026-12-29_reactive_md_rm10.md)

This opt-in research law changes the local potential and the posting domain.
Hydrogen identity, excess coordination and angular terms follow from
positions, atom IDs and elements. No molecule is created by decree. No species
classification, temperature or global count feeds a force. This contract
does not activate a rule on a live ledger.

## References and fitting convention

Take a stationary ground-state molecule and separate it into stationary,
individually relaxed fragments outside all cutoffs. Compare the resulting
increase in potential to an effective equilibrium dissociation energy De.
A zero-point level gives D0. A classical minimum has no vibrational
zero-point energy (ZPE), so using D0 directly would shift the target.
For each species take h = gas ΔfH°(0 K) and z = ZPE, in kJ/mol.

| Species | h | z | Geometry fitted or retained, Å and degrees | Geometry source |
|---|---:|---:|---|---|
| H | 216.034 | 0 | atom | — |
| O | 246.844 | 0 | atom | — |
| H2 | 0 | 26.07 | HH 0.74144 | [NIST WebBook X state](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1000) |
| O2 | 0 | 9.42 | OO 1.20752 | [NIST WebBook X state](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1000) |
| OH | 37.275 | 22.14 | OH 0.96966 | [NIST WebBook X state](https://webbook.nist.gov/cgi/cbook.cgi?ID=C3352576&Mask=1000) |
| H2O | −238.905 | 55.46 | both OH 0.958, HOH 104.4776 | [NIST CCCBDB, Hoy and Bunker](https://cccbdb.nist.gov/expgeom2x.asp?casno=7732185) |
| HO2 | 15.070 | 36.70 | OH 0.971, OO 1.331, HOO 104.29 | [NIST CCCBDB, 1984Lub/Ama](https://cccbdb.nist.gov/expgeom2x.asp?casno=3170830) |
| H2O2 | −129.423 | 68.35 | both OH 0.962, OO 1.4518, both HOO 100.0, absolute HOOH 113.7 | [Herberth, Giesen and Yamada, 2019](https://doi.org/10.1016/j.jms.2019.05.011), [Table 5, This work](https://arxiv.org/pdf/2105.09186#page=15) |

All h values are from the 0 K column of [ATcT network 1.222](https://atct.anl.gov/Thermochemical%20Data/version%201.222/),
including gaseous water and Dioxidanyl (HOO). All molecular z values
are the first kJ/mol entries of Burgess, [J. Res. NIST 121 (2016)](https://doi.org/10.6028/jres.121.005),
[Table 11](https://nvlpubs.nist.gov/nistpubs/jres/121/jres.121.005.pdf#page=14).
Atoms carry no vibrational ZPE. Use the CCCBDB equilibrium internal
coordinates, including for HO2 where the displayed Cartesian example
need not give the same numbers. The peroxide geometry is a semi-empirical
equilibrium fit using isotopomers. Its quoted uncertainties are 0.0006 Å
(OO), 0.001 Å (OH), 0.1° and 0.2° respectively. It admits either hand.

Compute D0 = Σ h(products) − h(parent), and De = D0 + z(parent) − Σ z(products).
Divide by 96.4853321233 kJ/mol per eV. The columns below separate the directly
published [ATcT 1.110 0 K BDE rows](https://atct.anl.gov/Thermochemical%20Data/version%20earlyBeta%201.110/)
from the newer derived D0 used here. The older values provide a check on
fragment identities and conventions. They share thermochemical evidence.

| Cleavage | Products | 1.110 D0 | 1.222 D0 | Derived De, eV |
|---|---|---:|---:|---:|
| H–H | 2 H | 432.068 | 432.068 | 4.748266 |
| O–O in O2 | 2 O | 493.688 | 493.688 | 5.214347 |
| O–H | O + H | 425.62 | 425.603 | 4.640529 |
| HO–H | OH + H | 492.215 | 492.214 | 5.446776 |
| H–OO | H + O2 | 200.854 | 200.964 | 2.365582 |
| HO–O | OH + O | 268.93 | 269.049 | 2.939400 |
| HO–OH | 2 OH | 203.98 | 203.973 | 2.363499 |
| HOO–H | HO2 + H | 360.67 | 360.527 | 4.064628 |

These are relaxed thresholds on a single effective surface. They are
derived from ground-state thermochemistry, including the convention for
atomic ground levels. They cannot resolve electronic or spin surfaces.
No 298 K enthalpies enter. Targets and tolerances were fixed in the
[registration](../../runs/2026-12-29_reactive_md_rm10_REGISTRATION.md).
Absolute limits are 0.05 eV, 0.003 Å, 0.3° per bend and 1° per torsion.
These engineering limits allow the inherited isolated OH depth of 4.621 eV
to differ from the reference by about 0.01953 eV, twice in HO–OH.
The thresholds obey Hess cycles. Eight entries do not imply eight
independent constraints.

## Exact energy

Use [v0.2](CONTRACT_ReactiveMD_v0.2.md) oriented independent edges,
[v0.5](CONTRACT_ReactiveMD_v0.5_DRAFT.md) water stars and
[v0.6](CONTRACT_ReactiveMD_v0.6.md) clocks, units and admission at
base ffaf685384243d64abda939d0622c4246b387886. The position scale is
Q=2^32 per Å. Energy uses U=2^59 per eV. Intermediate scalars use
S=2^96. N(x,d) rounds x/d to nearest with ties to even, including
negative x. All shifts right round down, and isqrt rounds down.
Use unbounded intermediate integers. The inherited decimal table
compiler runs off ledger. Coordinates, momenta, energy and the
policy numerator and denominator are integers.

Start with F5 = F2 plus the exact reactive_water5.star_energy on every O.
Retain all shielding, excess-valence penalties and census definitions.
For each unordered OO edge with i<j let d point from i to j, the negative
of the stored minimum-image edge. Its raw radial row (v,a,w,_) is from
reactive_bend.radial before the OO coordination weight is doubled.
Either end lists every other incident arm in increasing permanent ID
order, pointing outward. Keep stencil candidates even if their weight
is presently zero. At each end select either no arm, or exactly one H
arm. Begin a weight at S. For each incident arm other than the central
OO, multiply by its raw w if selected, S−w otherwise, shifting right 96
after each multiplication. Thus an additional fully switched O blocks
all choices on that end. Skip zero products. Form all left/right pairs
with weights x,y, omitting the empty/empty pair and pairs using the same
H twice. One occupied end selects HO2, two select H2O2. The choices are
disjoint events in a Bernoulli model of the arms before flooring, hence
their total normalized weight is at most one per OO. H occupancy on
other stars is governed by the inherited energy. No transitive graph
traversal occurs.

For arm u and depth D in meV, center r in 10^−4 Å and inverse length a
in 0.01 Å^−1, define a fixed-point Morse function

    dr = isqrt((u·u) << 128) − N(r S,10000)
    g = S − N(a dr,102400)
    repeat 10 times   g = (g g) >> 96
    M(u,r,D,a) = N(D g (g−2S),1000 S)

This specifies a power approximation to the exponential. For any
nonzero raw weight, define V(row,q) = N((v − ((a q) >> 96)) S,w),
where a in the row denotes its switched attraction. Within this
function q is an S-scaled order. Recover only the arm's nominal
energy, leaving other interactions and crowding in F5. Set q to
reactive_bend.order(2 wOO − S) for OH, and to S for OO. The first
expression is the isolated OH order in the presence of the OO switch.
Its dependence on that switch is important to the force.

| Choice | rOO | DOO | rOH | 10^9 cos HOO |
|---|---:|---:|---:|---:|
| HO2 | 13310 | 2959 | 9710 | −246829884 |
| H2O2 | 14518 | 2403 | 9620 | −173648178 |

We assigned 4621 meV per OH inside these motifs. Subtracting one
or two such contributions from the rounded target atomizations
7580 and 11645 meV gives the OO column. These parameters are a
decomposition of a many-body well. A single column cannot predict
all cleavage thresholds. O2 itself retains its v0.2 curve.

Let L=(Q/4)^2. For a selected arm u with OO axis e pointing toward
the other oxygen and bend target c from the table, use

    t = N((u·e) S, isqrt(max(u·u,L) max(e·e,L))) − N(c S,10^9)
    B(u,e) = N(2 t²,S)

For peroxide with left arm u and right arm v, put l=d·d, a=u·d, b=v·d.
The projection onto the plane perpendicular to d gives a signed cosine
of the unsigned dihedral. Define

    z = isqrt(max((u·u) l−a²,L²) max((v·v) l−b²,L²))
    t = N(((u·v) l−ab) S,z) − N(−401947777 S,10^9)
    T = N(t²,10 S)

The denominator floors keep overlaps and collinear cases finite.
A reflected pair has equal energy. For a radical take T=0. Use e=d
on the left and −d on the right. Each allowed selection adds

    G = M(d,rOO,DOO,255) − V(OO,S) + T
        + Σselected [M(u,rOH,4621,230) − V(OH,q) + B(u,e)]
    ΔF = N(G wOO x y U,S^4)

Skip wOO=0 before division. F7 is F5 plus the sum of the individually
rounded ΔF. At an isolated calibrated geometry all selected switches
are one and all nonselected arms have zero weight. In particular the
other oxygen lies beyond the terminal H's OH cutoff. F7 replaces the
nominal pair values up to rounding. With no H on either end of an
isolated OO there is no correction. When a bond is beyond its cutoff
its weight is zero, recovering the separated fragments.

The width parameters 2.55 and 2.30 Å^−1, the 2 and 0.1 eV penalties,
the projection floors and the interpolation between coordinations are
model choices, **unverified** as physical force constants or barriers.
The HOO and HOOH reference cosines are rounded to the nearest 10^−9.
No frequency, pathway, cross section or equilibrium yield is fitted.
The registration tests local minima and relaxed fragment thresholds.
A secondary well near the OO switch is documented in the run report
and is a limitation for kinetics.

## Forces, clocks and verification

For a stored edge X_i−X_j with i<j, apply the difference F7(d−unit)
minus F7(d+unit) to i and the opposite to j on each axis. Here d in
this difference is the stored edge. When working with outward vectors,
add the corresponding difference to the tip and subtract it at the
origin. Differentiate the integer sum by differencing each rounded
term. Vary even zero components of an OO axis. Recompute both sides
including choices where the varied edge merely blocks the term.
The original sparse stencil evaluates F2. Each water star and OO term
uses its own local differences, with all other independent edges fixed.

Edge discovery uses periodic bins and only their home and adjacent
cells. The raw radial support is at most 2Q+1 including the difference
halo. Every new interaction depends only on its central OO and the
two incident stars. Even between opposite blockers the maximum path
is three edges, 3(2Q+1)<7Q. The v0.2 dependencies have the same bound.
Thus any receiver can compute its contributions inside its own 7Q
wallet cell and its 26 neighbours. The Python enumeration computes
each local term once and transfers opposite signed impulses. Reductions
for admission, reporting and hashing cannot select a force. Locality
is per phase. Atom order is permanent even under active-set compaction.

Retain v0.4 boundary State and encoding. Use subcycle n=8 and denominator
DEN=C U, C=1024 B0, B0=lcm(1032,16383). An original frame at zero lifts
to R=16p+7J7 so that R+J7 = 8(2p+J7). Already staggered genesis uses
the supplied R and sets reference to the v0.7 cross numerator. Use
v0.7 functions to lift, advance and measure. The old State container's
subcycle energy and step shortcuts would use v0.2 forces.

Use v0.6 schedule verbatim. At entry set s=Q/8 and promote both ends
of any pair within (hQ/100)+1+2s, h=170,180,200 for HH, OH, OO.
Additionally promote any atom with 64|D|²>s², D=N(R,128M) componentwise.
All other atoms coast once by 8D, including the factor after rounding.
Rebuild the active stencil each phase. If accumulated drift exceeds s,
test all actual mixed contacts at that phase through hQ/100+1 inclusive
and reject on contact. Check even phase eight. An unchanged certificate
excludes all mixed contacts by the triangle inequality. Removing
coasting atoms therefore changes no nonzero terms. Preserve their
constant kinetic numerator in each sample.

Use R′=R+2J7, drift D=N(R′,128M) with |D|≤Q and periodic wrap. Enforce
the exact cross numerator at phases 0 through 8,

    A = C F7 + Σ (B0/M) R·(R+2J7).

Require genesis equality and |A−A0| ≤ β DEN throughout by integer cross
multiplication for exact 0≤β≤1/10 eV. At each increment with shared R′
and K equal to the two kicks added, require

    ΔA = C ΔF7 + 2 Σ (B0/M) R′·K
    H = 2 |4 ΔF7 + Σ D·K| + Σ |K|₁
    8 |ΔA| ≤ C H.

This is the v0.4 work identity and nearest-even rounding bound. Audit
arithmetic is exact. Mechanical energy can vary within the policy.
Check the clock, range, species and total momentum. Publish no prefix
on rejection. Use the v0.6 posting format with rule 0x434D0007 and
BLAKE2b-256 personalization st-chem-v07. The posting binds parent and
child roots, ordered counts, all nine A and all eight H. Require a
v0.7 Receipt and full replay from a trusted parent. To invert, subtract
each outgoing drift, reconstruct the v0.7 force and remove twice that
kick for eight steps. Recheck the parent commitment and forward replay.

## Worked examples

* For O at the origin and H at (2518621751,±3252845051,0) modulo 16Q,
  positive y first, F7=−5814874900635093409. In O,H,H order the kicks
  are (2,0,0), (−1,0,0), (−1,0,0), as in v0.5.
* Place O at the origin, the other at (1.331,0,0) Å and H at
  0.971(cos 104.29°,sin 104.29°,0) Å. Round components to Q units.
  One fully selected OH gives −7.580 eV within 0.00001 eV. With two
  arms of length 0.962 Å, OO 1.4518 Å, each bend 100° and projected
  separation ±113.7°, expect −11.645 eV to the same tolerance.
* A single H at (16Q−1,0,0) with original p=M(12,−20,4) coasts to
  (15,16Q−16,0). Each numerator is 140 M C. See the
  [tests](../../tests/test_reactive_md_v07.py) for seam crossings,
  partial blockers, malformed postings and a rejected grazing contact.
