# CB | Prospective exact comparison of RationalPhaseWalk v0.3

26 December 2026. Base 8f21374b8721f297a7c716db4b16cdb37585a63c.
This is a replication. XB-5's published result is known. The new
predictions concern equality of two implementations and exact checks
on each history. Freeze this UTF-8 LF file before any new simulation,
test or fault injection. Record and verify its SHA-256 in the driver.
The independent module was frozen before access to the production
law, earlier implementations, worked tests, BB note or XB-5 program.
Post-freeze adaptation is confined to the driver and tests.

## Input pins (SHA-256)

    150ba557d82bf512b6b4425188083d6978dcc6ef9e909286959e22f44807cf62  docs/contracts/CONTRACT_RationalPhaseWalk_v0.3.md
    16f33bc642babcf6a574c71e23fb34caf39d2b4e76bd8bba5f1155a61abd650a  runs/2026-12-26_walk_light5_REGISTRATION.md
    52a8df88918393a678cc7b4ccf9bd01d28d3fceec4fad3460dd3bcc51f6faf67  impl/walk_light_ref.py
    8924a359491c3de5259b22de460d95bde74edd3e0cc785a48879a3934edfeac4  src/simtheory/contracts/walk_light.py
    fbd2dcc403f0439632b7a2d155826f0445d0e1ac36bc85461b52d3bad133bf03  src/simtheory/contracts/walk_waves.py
    d8386d4686f44763a20f98e5a9f84e680381c89acec5cef843283c9d9f830723  src/simtheory/contracts/rational_phase_walk.py
    f6b2e6a1a9720137979c313b3e75d8b61e8ec122d7acc03a98e6893baa605f56  experiments/walk_light5.py

## Ordered design

1. Standing. For s in (2,3), then (W,m) in ((24,1),(16,1),(24,2)),
   then mode in (0,1,2), take 80 steps without sources. Pulse at
   r=(x+y) mod W is (a,-a), a=roundEven(2^32 cos(2 pi m r/W)).
2. Driven. For each s in (2,3), below then above, use W=24, mode=0,
   cold start and 128 arrivals. Put H(r)=choose(8,(r+4) mod 24),
   zero for indices above 8. Use source (a,-a) where a is rounded
   once to nearest even after evaluating the entire expression

       below   2^24 H(r) sin(pi t/40)
       above   2^24 [H(r-4) cos(pi t/9) - H(r) sin(pi t/9)].

   Both families use the XB-5 square stripe, F=1, frames (1,0),
   p=44, q=0. Certify input integers independently with rational
   trigonometric enclosures. Compare to the actual XB-5 launch and
   sheet functions, including full input arrays and every arrival.
   Each implementation advances only from its own preceding state.
3. Seeded. Use i=0..255, seed 0xcb260000+i, six driven steps each.
   Mode=i mod 3, s=1+(floor(i/3) mod 3), stripe=i mod 2, q=0.
   Use SplitMix64 with seed as state. For each draw increment state by
   0x9e3779b97f4a7c15, copy to z, then replace z twice by
   (z xor (z >> shift)) times multiplier for the ordered pairs
   (30,0xbf58476d1ce4e5b9), (27,0x94d049bb133111eb). Return z xor
   (z >> 31). These generator operations alone use unsigned 64-bit
   arithmetic. For a choice take the next output modulo list length,
   starting at index zero. A signed draw of radius A uses the ordered
   integers -A through A. No filtering, retries or seed replacement.

   Choose W from (4,8,12), then H from (4,8) only on full meshes
   (H=W on stripes), p from (20,24,32,44,64), F from (1,5,13,65,65535).
   In stored order (x fastest or increasing r), draw both pulse
   components of radius 2^(p-16) for all sites. Then choose a frame
   per site from successive counterclockwise quarter turns (0..3) of
   each of (F,0), (3F/5,4F/5) if integral and (5F/13,12F/13) if
   integral, in that order. Lift pulse and frames to the full mesh.
   Each tick draw two uniform spatial offsets u,v then one z per
   stored plaquette, all of radius 2^(p-17). Supply independent
   circulating currents plus winding currents using

       source[i] = (u+z[i]-z[south], v+z[west]-z[i]).

   The two backward differences commute, hence zero divergence.
   Require a nonzero source array on each seeded transition.

## Gates and diagnostics

Predict exactly 18*80 + 4*128 + 256*6 = 3,488 transitions, 278
independent starts and 3,766 paired snapshots including every t=0.
Every gate is conjunctive. Require zero missing, rejected or different
rows, zero tolerances and identical independently computed 32-byte
BLAKE2b state roots at every tick. Also require exact integer equality
of header, geometry, neighbours, pulse, frames, positive-link e and v,
signed b, all eight spinor integers per representative, B, rho, j,
energy and both work accounts. Check t against the schedule. Compare
even when a field is absent from the hash. Locate the first divergent
field/component and tick per failed history, including the side on
exceptions. Keep processing other histories. Any integrity failure,
incomplete coverage, exception or disagreement precludes PASS.

Enforce the contract's local and integrated checks on both paths.
For f=2(D F²)², U=B/2^p, R=rho and C=s² 2^(p-8), the following
residuals must vanish on every applicable site or slice.

    div e - U div pulse - (R-4 C U) [mode != 1]
    R' - f R + div j'
    energy + work + external - copies U² sum_stored |pulse|²

Here copies=W for stripes, 1 otherwise. Check each curl update, the
kick, total norm, summed magnetic flux, measured current sum and
curl v=1420 b (v=0 in mode 2 instead). The unrounded coordinate
is retained. Check XB-5 polarization and uniform charge, a magnetic
response in every standing row, probe current present at some tick
iff mode != 2, equality of control E and b on all slices and a
connected history distinct from the controls in each triplet.
These controls compare fields directly. They do not compare the
control roots to each other.

For each path, hash raw roots by family and overall in the order
above with tick fastest. Separately reproduce XB-5's known digest.
Hash each standing triple in (tick,mode) order with mode fastest,
and each driven history in tick order. SHA-256 the concatenation of
these ten raw SHA-256 digests. Require both results to equal
2ab98e4442bc542e0d2cf2a918cf630da8bca0d2786e5d40e3dc4c85b9ddac55.
Report stdout SHA-256 separately. Parallelism cannot change the order.

Worked examples, invalid data, injected discrepancies, lift and import
probes are separate tests. Require the new tests to pass for delivery.
Keep the original files intact. Do not infer a spectral fit, physical
validation, universal equivalence or arbitrary-state reachability from
this comparison.
