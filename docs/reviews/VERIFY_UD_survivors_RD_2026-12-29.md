# RD | ReactiveMD boundary tests for the four UD survivors

Base d17d6736d990cbc0e51366a867e35a068f46c80a. See the
[UD review](REVIEW_PA-PD_UD_Grok_2026-12-29.md). The production code
stays unchanged. Each mutant below was applied alone to a fresh copy.
The last column is the full affected test file, with the new fixtures.

| Variant | Classification | pytest summary |
|---|---|---|
| Original subcycle | control | 21 passed in 0.39s |
| B9 drift > to >= | rejects a legal step | 1 failed, 20 passed in 0.54s |
| Original fast | control | 18 passed in 6.25s |
| C10 halo <= to < | changes the candidate set only | 2 failed, 16 passed in 10.69s |
| C12 margin 100 to 50 | changes a kick and child root | 3 failed, 15 passed in 10.10s |
| C13 divisor 2Q+1 to 2Q+2 | equivalent under the pair-set and physics contracts | 18 passed in 8.48s |

The fast differential test alone still passes for all three C mutants.
All four fast runs share the 4,160-root digest
`cf23807de2bae7fc4a518927714f400422c81622884c4e041e63ea4094096c1a`.
An exact comparison is only as discriminating as the states it visits.

## B9 | The allowed ball includes its surface

Take a free H, n=2, p=(±n M Q,0,0). Both impulses are zero. The
subcycle stores 2np, so division by 2n²M yields exactly (±Q,0,0).
The clean step wraps across either seam and inverts. B9 raises
`ValueError("excess drift")` at equality. Adding nM to the transverse
momentum makes the squared displacement Q²+1, which must be rejected.
The distinction survives through the public step API.

## C10 | An exact pair-set witness, with no physical effect

Put two O atoms across the seam at distance 2Q+1. The reference
neighbour graph and the inclusive fast halo retain the pair. C10 drops
it. Tests check the pair itself and one unit on either side, independently
of the implementation's HALO constant. This is a gap in checking the
specified one-unit candidate margin. It is a white-box kill.

Proof of physical equivalence on accepted v0.2 states follows from
10000 s = (off Q + 100)², with integral squared distance s. It requires
100 to divide off Q. Since Q=2³², only off=200 among 170,180,200 works.
Thus every removed pair is OO at radius 2Q+1. By the reverse triangle
inequality each unit stencil sample is at least 2Q. The taper is exactly
zero at and beyond this radius, even after the integer square root.
There is no bond, radial contribution, coordination, angle arm or
hydrogen screening role. For a different edge's stencil this zero pair
stays fixed. It can disable an isolated-edge shortcut, but the general
branch then adds zero for it and the varied edge still excludes its own
weight from its order. Hence the evaluation, steps, inverse and roots
agree. Counting this as a physical failure would overstate coverage.

## C12 | A missed sample changes an integer impulse

For Q=2³² use a 7Q periodic box, four oxygen atoms, zero momenta and
these positions modulo the box, in order.

    (0, 0, 0)
    (-2Q, -92682, 0)
    (Q, 0, 0)
    (1073741788, 234380, 149898)

This is an adversarial rounding fixture, not a proposed equilibrium
geometry. Edge 01 has s=4Q²+92682². Since (4Q+1)² < 4s < (4Q+2)²,
its distance is strictly between 2Q+1/2 and 2Q+1. The base taper is
zero. The inward x sample at s-4Q+1 has taper 20, adding 40 to the
oxygen coordination. The isolated 01 pair energy still rounds to zero.
The other three atoms form a triangle of full-weight OO edges. On 03
the order changes from order(S)² shifted right 96 to order(S+40)
times order(S) shifted right 96. Here S=2^96. The order decreases by 6.
Before rounding the 03 energy numerator, its residue modulo 2^37
moves from 641 below the half step to 154 above it. This adds one
energy quantum on the inward side. The exterior atom has no other
incident edge. Its kick is (-1,0,0) on both reference and clean fast
paths and (0,0,0) under C12.

The first child positions agree, but its stored momenta differ.
The clean and slow child root is
`9a8db11185063c5ea66e668528b63a2ae7466a93ac3c493d8ff37a2d5ecd0ba6`.
C12 gives
`88059c3c477aa0a86a0c283453d5e1555ac6dd2c999a258bc1203b15ff46081b`.
The fixture uses just integer constants. The search that found it is
unnecessary for testing. Keep the full margin.

## C13 | Wider cells preserve completeness and multiplicity

Let L be either divisor, box length B at least 7Q and n=floor(B/L).
Then n>=3 and the true cell width B/n is at least L. For every eligible
pair, each coordinate of its minimum-image separation has magnitude at
most 2Q+1. Lift one position by an integer number of boxes to realize
that difference. Two real indices xn/B differing by at most one have
floors differing by at most one. The lift changes that floor by a
multiple of n. Thus each earlier particle is found in the same or
adjacent periodic cell on every axis, including equality and seams.
All 27 keys are distinct because n>=3. Insertion after querying ensures
one encounter per unordered pair. Both variants then use identical
minimum images and pair filters. Extra scanned pairs cannot leak through.

The only relevant ordering risk is fixed-point multiplication with a
right shift after each hydrogen mask factor. The code constructs these
factors in sorted oxygen order with sorted arms. The other reductions
are exact integer sums and bonds are sorted. No observable depends on
cell traversal order. For B=8Q+4 the cell count changes from four to
three. At x=(2Q+2,2Q,2Q+1), y=z=0, the last two emitted edges switch
order from 12,02 to 02,12. This order is unspecified. The test checks
sorted edge/displacement lists, including multiplicities and wrapping,
plus the public evaluation. Avoid freezing the partition or iterator
order to force a kill. This proof makes no performance claim.
