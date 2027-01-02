# Law 34 | NITROGEN_THREE_BODY | Experimental

The purpose of this variant is to test whether a wider encounter region
and a bent exchange intermediate let a third N atom remove enough energy
to leave a bound pair. The reversible NHH path tests angular accessibility
at a higher collinear saddle. No event is selected by a reaction rule.
A measured rate never enters the dynamics.

## Identity and scope

The module is [nitrogen_three_body.py](../../src/simtheory/contracts/reactive_md/nitrogen_three_body.py).
Law 34, ruleset `0x434D0021`, domain `st-chem-v33`. Use its Frame,
Boundary, Receipt and NITROGEN_THREE_BODY. Earlier roots have different
domains. See [law 33](CONTRACT_NitrogenRecombination.md) for all unchanged
terms, marks, Ar restriction, dimensions and staggering. In particular
there is still a positive 0.200 eV inner NH shift. The species maps,
H/O transfer, oxygen and carbon surfaces, isolated NN, HH and NH terms,
bond graph and seeded marks are unchanged. The common traversal calls
one exchange kernel and one transfer kernel. Neither law calls both
versions of a kernel.

All extra interactions read two minimum-image arms at one center.
The new longest arm is 2.50 Å, inside the existing 2.52 Å mixed halo.
No searches along a second edge are needed. Retain law 33's 4.5 Å
N–Ar halo only for its optional Ar inventory. The periodic box restriction
is unchanged. The kernel rejects a coincident arm of a participating
triplet. The accelerator retains its own short-distance guards.

## Energies and forces

Write W(a,b;r) for 1 up to a, 0 from b and
1 − t³(10 − 15t + 6t²) in between, t = (r−a)/(b−a).
Distances below are in Å and energy in eV. Let c be the clamped dot
product of the outward arm unit vectors. Call the law 33 window for
both the value and its radial derivative.

For each unordered pair of N neighbors at N with radii r,s < 2.50 add

    d = r − s
    K = 8 if c < −1/2, otherwise 1/2
    z = 1.80 + 1.60 d² + K (c+1/2)²
    w(r) = W(1.40,1.95;r)
    L(r) = (1 − W(1.35,1.80;r)) W(1.80,2.50;r)
    V = z w(r) w(s) − 0.08 L(r) L(s).

This replaces the law 33 equal-arm penalty. The first term prefers a
bent, balanced center. The second is an exploratory attraction when
both arms are stretched. It vanishes at either cutoff. For an equilateral
triangle there are three centers. An intact short bond switches off the
outer term at each of its own ends, but both distances to a third atom
can still qualify at that other center. This finite-range term cannot
produce the 4.182 Å van der Waals minimum.

At a transferring H, r = NH < 1.85 and 1.05 < s = HH < 1.70.
With C(s) the original signed law 33 Hermite bridge, use

    q = (1−c)/2
    f = q² (3−2q)
    B = C(s) + (1−W(1.05,1.18;s)) W(1.18,1.70;s) / 8
    V = W(1.35,1.85;r) B f.

Both H centers are eligible. Relative to q², the new gate retains
more attraction at bent angles. The derivative df/dc is −3q(1−q).
In both kernels use the product rule for the windows and include angular
derivatives. With axes x and y pointing outwards, the gradient on the
first neighbor is V_r x + V_c (y−c x)/r. Interchange the two arms for
the second. Give the center the opposite of each rounded impulse.

## Exact state and audit

Arm components are Q32 integers. Take the floor integer square root of
the squared norm. Values, axes and derivatives use Q40 and the ordered
nearest-even products of the Python implementation. Divide each negative
Cartesian gradient by 4096 with nearest-even rounding. Convert the added
energy to Q59 by a 19-bit left shift. The integer drift and its inverse,
symmetric doubled kick, exact staggered kinetic energy, block length
eight and reference band follow the parent. The isolated public contract
uses the parent denominator including Ar. The RM-36 wire uses the exact
smaller common denominator for H/O/N/C. Gas plus heat plus signed work
correction stays fixed, as does momentum plus recoil. No fitted work
withdrawal, random energy loss or change to bath frequency is allowed.
The static searches and the random launch generator operate outside
the ledger. The counters observe positions without altering a kick.

The optional mixed accelerator uses selector 5. It collects N arms
before the ordinary NN pair cutoff, evaluates the same Q40 products
and checks segment endpoints against Python. For four sites the complete
six-edge candidate list is still filtered by the same cutoffs. A free
three-atom scatter must be receding outside the pair support and have
fewer than two arms within the outer reach. A product must be isolated
outside the mixed halo. Keep all RM-55 energy and separation checks.

## Worked limits and tests

* With one NN arm and no H, the correction is zero and the pair force
  agrees exactly with law 33. The root changes.
* At r = s = 1, c = −1/2 the central exchange term alone is 1.8 eV
  rounded to Q40 and has three zero derivatives. At r = s = 2 only
  the attractive term remains. At s = 2.50 both terms vanish smoothly.
* For collinear NHH at the bridge peak q = 1 and the added radial
  height is 0.125 eV at full NH weight. The angular gradient vanishes.
* [Tests](../../tests/test_nitrogen_three_body.py) check these limits,
  Cartesian finite differences, permutations, periodic translations,
  isolation, block replay, cross-law rejection and optional phase parity.
  [RM-57](../../runs/2027-01-02_rm57.md) specifies observed performance.
