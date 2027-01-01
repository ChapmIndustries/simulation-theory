# MIXED_CHEMISTRY v0.1 · law 23

Ruleset `0x434D0016`, domain `st-chem-v22`. This experimental rule lets the
same oxygen participate in H/O transfer, a HOCO chain and an N–O–O
barrier in one update. See the [RM-36 registration](../../runs/2026-12-31_rm36_REGISTRATION.md).

## State and graph

Use `reactive_md.mixed.Frame(box, species, x, p, tick=0, *, seed=0, temperature=2000)`.
Follow [the law-21 coordinate convention](CONTRACT_ZeldovichSaddle_v0.1.md)
with law-20 carbon added. H, O, N and C have IDs 0 through 3 and masses
1032, 16383, 14339 and 12288 in units of 1/1024 u. Preserve atom order.
For Q = 2^32, the even periodic side satisfies 7Q ≤ box < 28Q. With
`box // (7Q)` cells per axis the home cell plus its 26 periodic neighbors
span the cube. Count periodic aliases once. Use minimum-image edges
i < j, d = x_i − x_j. Include squared lengths ≤ HALO², where
HALO = round(252 Q / 100) + 1. This retains the longer HOCO approach.

The all-owner `evaluate` entry takes that graph directly. When computing a
disconnected component separately, supply its original atom indices in
`ids` and use local indices for edges. A missing edge has no interaction.
The caller supplies the complete local list. No bond flag gates the forces.

## Electronic preparation

At N site i use law 22's exact `draw((N,O,O), temperature, seed + i)`.
The seed and every nonce fit unsigned 64 bits. Preparation temperatures
are integer tags 2000, 2500 or 3000 K. A mark is recoverable from the
frame, independent of the current velocities, distances and tick. Each N
keeps its doublet, quartet or closed sextet assignment through partner
exchanges. This approximation also tags N in N2. There is no independent
reverse or O + N2 entrance draw. Repeated contacts of one N share a mark.

## Single potential and kick

Let G contain all edges, H its restriction to H/O endpoints, A all edges
except N–O edges incident on a sextet N. Add each of the following once,
using the original integer rounding at every step.

1. Apply HOCO_PATH (20) to A, including carbon saturation, bend, both
   saddles, the basin and C–N cross interactions.
2. Subtract HOCO_PATH on H alone. No carbon chain survives here, so this
   equals the original carbon pair kernel on H. Add TRANSFER (9) on H,
   including the ATCT coordination wells and mixed H-centered stars.
   Perform this substitution for both potential and kick. With pure
   H/O the first two terms cancel exactly.
3. For every removed N–O edge add only the law-22 repulsive radial
   energy and slope. The edge participates in no attraction norm.
4. For each open N–O arm and each O–O edge incident at that O, add the
   law-22 barrier and both radial derivatives, using the height of the
   N site's sheet. Count both centers if both paths exist. Use the
   [law-21 barrier shape and projection](CONTRACT_ZeldovichSaddle_v0.1.md)
   with the sheet height. On each edge add the rounded impulse at i and
   its exact opposite at j. At zero radius skip the projection. Shift
   the additional Q40 energies left 19 bits to combine with Q59 terms.

Retain law-20 bonds on A for the common census. Hence a bond requires the
inner-radius test and more than half the norm in attraction amplitude.
The new rule embeds the HOCO and air corrections while sharing H/O wells.
Absolute isolated law-20 and law-22 energies and rates need not carry
over. The cross-edge saturation arithmetic follows the carbon rounding
order. No cluster membership switch changes the energy at a contact.

## Time and commitments

Reuse law-20 staggered mechanics, eight fine phases per block. Add twice
the kick J to p, then drift by the new p divided by 128 times the atom
mass, rounded ties to even, and wrap. Undo by reversing drift and then
kick. Use the carbon cross energy, denominator
`1024 × 2^59 × lcm(1032,16383,14339,12288)`. The isolated receipt uses
the usual carbon boundary, band and replay checks with the new domain.
The RM-36 experiment separately accounts for scheduled bath contacts.

First compute the law-20 frame hash with the new domain, ruleset and law
ID. The final frame hash is BLAKE2b-256 personalized by the new domain,
over ASCII `mixed`, the raw 32-byte first hash, seed (8 bytes) and
temperature (2 bytes), both unsigned little-endian. Thus even a dormant
surface preparation is committed.
