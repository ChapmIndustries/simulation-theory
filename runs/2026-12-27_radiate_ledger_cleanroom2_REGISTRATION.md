# JB | Second independent replay of rule 0x52500008

27 December 2026. Base dcdc5b89a18b5e38effe625de4e72bef66aa5851.
Freeze this registration by SHA-256 before executing any prediction,
including examples or tests. Hash the independent module before importing
any oracle or viewing fixture code. Hold both fixed. The driver must
check both hashes before running. Preserve the first comparison and any
mismatch. No adaptations to the independent module after unblinding.

## Scope and inputs

Use the corrected RadiatingWalkLedger v0.1 text, its standard core
header and the XB-9 written law (including the "What the rule does"
section and its cited curl convention). No reading radiate_ledger.py,
walk_radiate.py or radiate_ledger_ref.py. IC's registration identifies
the population and mutations only. The repository supplies the fixed
input parameters and ungauged integer launches after the freeze. No
state, arithmetic, codec, hash helper or transition is shared with the
independent implementation. Build each genesis token independently.
Use A=0, B=1, feedback ON=1, centred x,y for the bias and frame, +y
north, signed negative background. Store k and re in 4D units, field
above bias and support in 4D² units. Include support in the wire total.

1. In order, use the canonical XB-9 G launches at q=16 and q=32 on
   96 by 96 and the published 16 by 16 seam example, all with the
   ledger examples' flags. Score every height from 0 through 32.
   Require seam root at zero to be
   eefd8be4df8103f716deb63c3def4cbb44afbb5ce1f7d64b6bffb1d2dbed397e.
2. Then generate 200 chains i=0..199 from one Python random.Random
   seeded with 202612271206 (IC used 2026122708). Each has q=n=16,
   gauge i%2, feedback (i//2)%2 and 8+i%25 steps. Use sample(range(1024),
   count) where count=(1,2,7,31,128,256,512,1024)[(i//4)%8].
   In sample order draw real then imaginary via randint(-4096,4096)
   for each selected port-major, y-major, x-fast slot. Map (0,0) to
   (1,0). All unselected slots are zero. No other draws or rerolls.
   Require 200 distinct tokens. Score genesis and every subsequent tick.

## Decisions and controls

For each case compare the exact genesis bytes, then at every height the
32-byte state root, 148-byte header and 32-byte block hash, in that order.
Link each side only to its own prior hash. Retain side-specific SHA-256
traces in case and height order over tokens, roots, headers, hashes and
(root || block hash) pairs. Keep fixed traces identifiable. Count all
differences. Report the first by case order, height and component, with
bytes, offset, and the controlling contract sentence on divergence.
Parallel scheduling may change completion order only.

On the seam, accept an honest genesis and first block. Against each
validator separately require rejection of (1) first trusted-root bit
flipped and (2) a trailing zero token byte at genesis, and at height 1
one change per trial to (3) parent hash, (4) height, (5) ruleset,
(6) reserved mass, (7) producer, (8) state root. Flip the low bit in
the first byte of each selected field. Confirm the accepted prefix and
state stay intact and the valid block still passes. Additionally exercise
a correct and a corrupted canonical claim and require correct decisions.
Only an explicit validation failure counts as rejection.

Predict zero differences, all eight paired rejections and all controls
passing. A mismatch or accepted attack fails. An invariant failure,
incomplete run or unintended exception cannot pass. Report any harness
problems separately. This tests reproducible ledger bytes under the
corrected text. It cannot establish damping or a closed physical system.
