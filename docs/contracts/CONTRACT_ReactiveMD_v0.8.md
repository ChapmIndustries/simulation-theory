# ReactiveMD v0.8 | A local oxygen potential fitted to 0 K thresholds

TA · 29 December 2026 · proposed rule `0x434D0008` · [code](../../src/simtheory/contracts/reactive_md/coordination.py) · [RM-11](../../runs/2026-12-29_rm13.md)

This opt-in law changes the energy surface and receipt domain. It retains the
v0.6 subdivision, admission policy and cross-energy accounting. Select `ATCT`
from `simtheory.contracts.reactive_md` for start or genesis, forces,
potential, audit_block, apply_block, verify and undo. VA ports TA's
law using the shared schedule and boundary (v0.4 State). Its generic force, energy and step
shortcuts would select an earlier potential. The authenticated parent must
come from the intended rule history. No activation or registry edit is proposed.

## Physical convention

Free stationary atoms have zero potential. Fit the increase to those atoms
from a relaxed molecular minimum directly to gas-phase 0 K atomization.
This is an effective classical fit. It incorporates the thermochemical
effect of zero-point energy in the fitted depths. Adding a second zero-point
correction would double count it. v0.7 instead targeted electronic well
depths. Retain that distinction when comparing errors.

Use [Active Thermochemical Tables, network 1.222](https://atct.anl.gov/Thermochemical%20Data/version%201.222/),
column ΔfH°(0 K), gas ground states, ATcT identifiers below. The displayed
precision is part of the input. For molecule X take
`D0 = (sum of atomic h − h(X)) / 96.4853321233` eV for h in kJ/mol.
The conversion follows the exact SI definitions of e and the mole, rounded
as in RM-10. Network uncertainties are correlated. These arithmetic digits
do not specify experimental precision.

| Species | ATcT ID | h, kJ/mol | D0, eV | Fitted depth, eV |
|---|---|---:|---:|---:|
| H | 12385-13-6*0 | 216.034 | 0 | 0 |
| O | 17778-80-2*0 | 246.844 | 0 | 0 |
| H2 | 1333-74-0*0 | 0 | 4.478069 | 4.478 |
| O2 | 7782-44-7*0 | 0 | 5.116716 | 5.117 |
| OH | 3352-57-6*0 | 37.275 | 4.411064 | 4.411 |
| H2O | 7732-18-5*0 | −238.905 | 9.512503 | 9.513 |
| HO2 (HOO) | 3170-83-0*0 | 15.070 | 7.199561 | 7.200 |
| H2O2 (HOOH) | 7722-84-1*0 | −129.423 | 10.936160 | 10.936 |

The single OH depth is common to all chains. The water bonus is
9513 − 2×4411 = 691 meV. The radical OO depth is 7200 − 4411 = 2789
meV and peroxide OO depth is 10936 − 2×4411 = 2114 meV. Calibration
therefore reuses data. The common OH length, common bend, taper limits,
competition costs and slopes are model choices. This version gives up
the separate water and peroxide geometry and curvature fits of v0.7.
See the [earlier geometry sources](CONTRACT_ReactiveMD_v0.7.md).

## Integer interaction

Use the v0.2 frame and minimum-image orientation d(i,j) = x_i − x_j for
i < j. Q = 2^32 length ticks per Å, S = 2^96 per scalar and U = 2^59
energy ticks per eV. N(a,b) denotes nearest a/b with ties to even. Use
unbounded signed integers for arithmetic and the existing checked storage
limits. Coordinates, elements and momenta alone determine forces. Floating
point geometry proposals, graph counts and the thermostat stay outside
the law.

| Well | r0 in 10⁻⁵ Å | D in meV | a in 0.01 Å⁻¹ | taper lo, hi in 0.01 Å |
|---|---:|---:|---:|---|
| HH | 74144 | 4478 | 200 | 105, 140 |
| OH | 96966 | 4411 | 230 | 125, 168 |
| OO without H | 120752 | 5117 | 255 | 160, 200 |
| OO with one H | 133100 | 2789 | 255 | 160, 200 |
| OO with two distinct opposite H | 145180 | 2114 | 255 | 160, 200 |

For each edge set r = isqrt((d·d) << 128), t = reactive_bend.taper(100r,
lo,hi). This is the descending quintic 1−10x³+15x⁴−6x⁵ in the switch
interval with the original fixed-point floors. A zero t gives zero
energy and occupancy. Otherwise calculate

    dr = r − N(r0 S,100000)
    g = S − N(a dr,102400)
    repeat 10 times    g = floor(g²/S)
    L = N(t (g−S)²,S²)
    V = N(D (L−t),1000)
    w = t if dr ≤ 0 else t−L

V is in S units per eV. The occupancy w equals S on the compressed
side and approaches zero with the attractive tail. Add N(V U,S) for
each HH or OH. For OO, keep the bare w for competition between OO
edges and evaluate the following conditional energy once per edge.

For each O endpoint take all its OH arms with outward vectors. The
weight for empty is the product of S−w over those arms. The weight
for selecting one arm replaces its own factor by w. Divide either
product by S^(n−1) with N after multiplying all n factors. With no
arms the empty weight is S. Leave outcomes with multiple occupied
arms on one end in the blocked remainder. Inserting a zero-weight arm
is immaterial. Use x and y for the two resulting endpoint weights.
Let C = V_bare + N(5117 w_bare,1000), the repulsive part on compression
and zero on stretch. Initialize T = C S². For each pair of choices

* Empty on both ends contributes x y (V_bare−C).
* The same H selected on both ends contributes zero to T.
* One H or two distinct H select the corresponding row with its own
  V and w. Add x y [V−C+N(w A,S)] where A sums the present HOO
  bends and, for two arms, the twist.

Add N(T U,S³) once. The bare shortcut with no arms, or with zero bare
occupancy beyond the cutoff, gives N(V_bare U,S). The full OO well is
switched just once. An OH pair has no separate bond-order recovery
when the OO distance crosses 1.8 Å.

Each bend uses the v0.7 `_bend` with target −250380004/10^9 (104.5°).
For outward u,v the normalized numerator is N((u·v)S,m) with
m = isqrt(max(u·u,(Q/4)²) max(v·v,(Q/4)²)). Subtract the target
rounded to S units to get e. The bend returns N(2e²,S). Each HOO
axis points toward the other O. The inherited `_twist` takes the
projected OH cosine about OO, target −401947777/10^9 (113.7°),
and returns N(e²,10S), with the existing (Q/4)^4 normalization floor.

For each unordered pair of incident arms of weights x,y, add the
following terms, rounding each separately. All weights refer to
the ordinary HH, OH or bare OO row.

* At H use N(p x y U,1000 S²), p = 4800 meV for one H and one O
  neighbour, 5000 for two of the same element.
* At O with two O neighbours use p = 5800. A mixed pair has already
  been covered by the conditional bend. With two H neighbours use
  N((1000 bend−691 S) x y U,1000 S³) instead.
* At O also add N(6500 x y z U,1000 S³) for each unordered triple
  of H neighbours with weights x,y,z.

These are finite penalties. They impose no hard valence constraints.
A shared H can transfer between two O atoms. Close alternatives can
compete or exchange energy. Extreme overlap is a diagnostic input,
outside the range of the chemical fit.

## Scope of the single-well statement

At fixed equilibrium arms the OO conditional mixture selects a single
Morse row to rounding accuracy. For r ≥ r0 its attractive magnitude
is proportional to t(2g−g²) in normalized units. Both t and g are
nonincreasing, with 0 ≤ g ≤ 1. There is no independent OH order
depending on r. On an OH stretch with the other arms at their minima
the OO terms blend linearly in that arm's w. For H–OO, the maximum
possible extra OO binding is at most 5.117−2.789 eV, less than the
lost 4.411 eV. For HOO–H it is at most 2.789−2.114 eV. Bend and
twist errors vanish at the chosen geometry, and the water bonus
vanishes with the same occupancy. Other cross-pair interactions are
outside support on those outward cuts. This explains monotonicity
in the unrounded formulas. RM-11 separately tests the actual integer
values and plateau, allowing 10⁻⁸ eV total drawdown for lattice rounding.
Neither argument rules out all off-axis or many-body local minima.

## Local forces, conservation and receipts

The force support including the one-tick halo is at most 1.40Q+1,
1.68Q+1 and 2Q+1, contained in the old stencil. Retain the original
v0.2 graph flags separately, even when a force has already vanished.
For each edge independently and each axis compute the total integer
energy at d−1 minus that at d+1. Add this difference to i and its
negative to j. The optimized evaluation repeats only the edge, its
endpoint stars and, for OH, all adjacent OO conditional terms at
that oxygen. This includes blockers and transverse angular impulses.
A force never reads a census decision. Each dependency spans at most
three edges, so 3(2Q+1) < 7Q. Home cells of width at least 7Q and
their 26 neighbours suffice under periodic boundaries. The sparse
enumeration shares identical terms. Global reductions audit the result.

Apply [v0.6](../../src/simtheory/contracts/reactive_md/blocks.py) schedule
unchanged with Nsub = 8, skin Q/8, old support plus one tick and two skins,
including the speed promotion. A certified free atom coasts by eight
times its one rounded drift and keeps its full kinetic contribution at
all nine samples. If a displacement certificate expires, explicitly check
mixed contacts even at phase eight. Reject on contact. For a zero-tick
original frame lift to R = 16p+7J. For a supplied eightfold staggered
genesis use its R directly. A fine step uses R′ = R+2J followed by
D = N(R′,128M) per component, |D| ≤ Q, wrapped modulo box.

Let B0 = lcm(1032,16383), F = 1024 B0, DEN = F U. At each phase compute
A = F E + Σ(B0/M) R·(R+2J) for integer potential E. Require the genesis
reference at tick zero, all nine |A−reference| ≤ band × DEN by exact
cross multiplication, an exact band in [0,1/10] eV and preservation of
species, momentum, box and clock. For K = J_before+J_after enforce
the unchanged v0.4 increment identity and rounding bound

    ΔA = F ΔE + 2 Σ(B0/M) R′·K
    H = 2 |4 ΔE + Σ D·K| + Σ |K|₁
    8 |ΔA| ≤ F H

No prefix commits on rejection. Use v0.7 field widths and ordering for
AtctReceipt, domain st-chem-v08 with little-endian rule 0x434D0008. Hash
the parent, child, schedule length, schedule bytes, nine numerators and
eight bounds. Verification requires exact field types and replay from
the trusted parent. Undo subtracts each drift and twice the recovered
kick, then verifies forward. See [tests](../../tests/test_reactive_md_rm11.py).

## Worked checks

* HOO at OH 0.96966 Å, OO 1.331 Å and 104.5° has energy −7.200 eV.
  Add the opposite OH at 0.96966 Å, use OO 1.4518 Å, the same bends
  and torsion ±113.7° to get −10.936 eV. Both examples use a 10⁻⁸ eV
  tolerance. Stretch OO above 2 Å and two isolated OH give −8.822 eV.
* Three compressed OH arms along orthogonal axes at 0.96 Å incur
  exactly 6.5 eV after subtracting all single and pair contributions.
* H at (16Q−1,0,0) with p=M(12,−20,4) ends a free block at
  (15,16Q−16,0) and gives 140 M F for each A. With two stationary
  original H at 0.72 Å, a band of 3×10^16/DEN eV rejects the block
  even though both endpoints lie inside.
