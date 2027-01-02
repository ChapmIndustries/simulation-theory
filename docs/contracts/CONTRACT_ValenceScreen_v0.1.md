# VALENCE_SCREEN v0.1 · law 32

Experimental ruleset `0x434D001F`, domain `st-chem-v31`. The Python
implementation is [valence_screen.py](../../src/simtheory/contracts/reactive_md/valence_screen.py).
[RM-54](../../runs/2027-01-02_rm54.md) measures its limits.

## Inherited behaviour

Use the graph, integer units, environment, marks, pair kernel and
observable bond census of [law 28](CONTRACT_BondOrderValence_v0.1.md).
Keep all of ABSTRACTION (law 29), including its preparation and the
inherited chain, basin and H/O terms. Add CO_ENTRY's carbon approach
term `_entry` exactly once. Omit CO_ENTRY's quartet correction entirely.
Add the two terms below. All inputs are local. The mixed frame restricts
the periodic box to one neighbourhood. Use the mixed 2.52 Å halo with
its one-tick guard, the original site IDs, seed and temperature. Ignore
sheet-6 N–O edges in the new terms. Retain the inherited repulsion.

For each active edge e with a nonzero radial row, s(e) is the law-28
cubic contact with its inherited endpoints. Missing contacts are zero.
S(t) is the clipped smoothstep of law 28. All new energies and radial
derivatives use the same Q40 arithmetic as its sparse weights. Round
products separately. In the expressions below, the source fixes the
order of operations. Contribute the Q40 energy shifted left 19 to Q59.
For each length derivative, add the mixed equal-and-opposite radial
impulses to the two endpoint kicks. The pulse at zero length is zero.
These corrections do not vote on the census.

## N–H–H

For each N neighbour n of H site h and each other H neighbour k of h,
let y = s(h,k). Add the law-29 atomic-H sharing energy with n as donor,
using exactly the same coefficient –1191 meV and rounding. The product
is s(n,h) times [1 − s(n,k)] times the normalized peak
(256/27) y³ (1 − y) times the coefficient. The vacancy prevents the
term from acting between two fully attached N hydrogens. There is no
N–H–O extension or new fitted nitrogen coefficient.

## Carboxyl radical

For each C site c and distinct O neighbours u (terminal) and v
(hydroxyl), consider each H neighbour h of v. Use both orientations
where present. Define the incoming occupancy at site i from ligands
outside an exclusion set L by

    B(i,L) = S(sum_j s(i,j) S(capacity(j) − sum_{k≠i} s(j,k)))

The first sum excludes L. Capacities are H 1, O 2, N 3 and C 4. A
hydrogen fully bound to another hydrogen cannot use the same slot to
screen a carbon. This is a continuous sigma-contact estimate. It can
misrepresent bond multiplicities or a partially detached ligand.

Set q = B(c,{u,v,h}), p = S(B(u,{c,h}) + B(v,{c,h})). The arm function
is A(s) = s [1 − (1−s)(1+(1−s)²)/2]. Each oriented claim has weight

    w = A(s(c,u)) A(s(c,v)) A(s(v,h)) (1−p).

Multiply its fitted contribution by w / (1 + sum of all other w at c).
Differentiate both numerator and denominator. The reciprocal of denominator
D uses nearest(F²/D), derivative −reciprocal² times D'. In real arithmetic
the weights sum to at most one since every denominator is at least the
total claim. This bound is on the additional fit only.

The fit interpolates trans and cis corrections. Use S(10(2.50−r(u,h)))
for cis and its complement for trans, with distances in Å. For a missing
u–h or c–h distance use 3 Å and zero derivative. Both interpolator and
extrapolation clip have already flattened before the halo boundary.
Use the following tangent data in millionths of eV, Å and eV/Å.
The four distances are c–u, c–v, v–h and c–h, in that order.

| Basin | Offset | Centre | Slope |
| --- | ---: | --- | --- |
| trans | 5001390 | 1176303, 1339274, 960292, 1871692 | −9934030, 1758991, −3313296, 36641 |
| cis | 4883455 | 1181492, 1326401, 970231, 1870905 | −10332462, 2902655, −3787427, 30674 |

Let y be displacement from each centre. At width a = 0.18 Å, clip
each displacement to f = y (1−y²/(3a²)) inside ±a and sign(y) 2a/3
outside. The derivative inside is 1−y²/a². Let V be the offset plus
the dot product of slopes with f. Let P = sum f² S(−100y). Return

    V + q (5.001390 − V) + (40 − 30q) P

for each basin before interpolation. The short-range term penalizes
compression. Occupying the extra carbon site screens the radical slope
while retaining the trans reference energy. The coefficient has units
eV/Å². No old pair kernel is substituted. The bounded extrapolation is empirical.
Its accuracy outside the calibration neighbourhood is unknown.

## Ledger and worked examples

Use the mixed genesis stagger, eight fine steps per block, reversible
drift, exact energy band and momentum checks, and carbon receipt rules.
Bind the mixed frame to the new identity and wrap its digest bytes with
the ASCII prefix `valence-screen` and BLAKE2b-256 personalized by the
domain. Require the law-specific frame, boundary and receipt types.

In a 20 Å cube centre the following mÅ offsets at (10,10,10) Å, rounding
to Q32 as in [the tests](../../tests/test_valence_screen.py). Prepare
seed 7, label 2000, IDs in input order. COOH at (0,0,0), (−709,939,0),
(1339,0,0), (1633,−915,0) has Q59 energy −9764744300422220587. Adding
H at (−550,−953,0) gives −11717001925852384043. Instead adding H2 at
(−646,−1298,0) and (−976,−1962,0) gives −11684599141139712944. The
last case keeps the quartet residual and every corresponding impulse
unchanged relative to law 29. The total energy still responds to H2.
