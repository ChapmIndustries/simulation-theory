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

## Optional law 24 for RM-36b

The experimental `SCREENED_OXIDATION` dispatch uses `screened_oxidation.ScreenedFrame`,
ruleset `0x434D0017`, domain `st-chem-v23`, and the domain-specific
boundary and receipt. The original law 23 has the same bytes and
dynamics as before. Use the same graph, marks, integrator, groups,
units and paired impulses. No path label, thermal draw or global count
enters the added term.

For every **ordered** path O(i)–C(c)···O(j)–O(k) of four distinct sites
in the supplied graph, take the floor integer Q32 radii r = cj,
s = ci and t = jk. The C atom owns the term. Set Q = 2³², F = 2⁴⁰
and H = nearest-even(2068 F / 1000). Evaluate the existing law-21
Q40 barrier function twice.

    (v, dr, ds) = barrier(r - Q/2, s, H)
    (w,  _, dw) = barrier(7Q/4, t, F)

Use nearest-even Q40 multiplication M(a,b) = nearest-even(ab/F).
Add M(v,w) shifted left 19 to the Q59 potential. Use slopes M(dr,w),
M(ds,w) and M(v,dw) on cj, ci and jk respectively. Apply the ordinary
mixed projection once per edge **per path**, before summation. The
second call supplies exactly the taper and its derivative. The
approach support is open at 2 and 2.5 Å. Each other arm has full
weight through 1.5 Å, tapering to zero at 2 Å. All three edges are
inside the existing halo. No new state or neighborhood is required.

This suppresses access to the strong carbon bend when oxygen arrives
on an O–O arm. Both O2 and HO2 can present that geometry. More than
one path can contribute. Isolated CO + O, CO + OH and HOCO have
only two oxygen sites. Their dynamics cannot change. The barrier is
an intervention at a literature energy scale, with no fitted spin
crossing or third-body stabilization law. See the
[pre-registration](../../runs/2026-12-31_rm36b_REGISTRATION.md)
and [test](../../runs/2026-12-31_rm36b.md).


## ACTIVATED_OXIDATION · experimental law 25

Use `activated_oxidation.FluxFrame`, `FluxBoundary`, `FluxReceipt`, ruleset
`0x434D0018`, domain `st-chem-v24`. Derive energy, census bonds and
initial kicks from law **23**. Replace the law-24 extra term in full.
Keep the same frame fields, domain-separated root construction, units,
permanent IDs, H/O substitution, N marks, integrator, boundary and
audit. [RM-36c](../../runs/2027-01-01_rm36c.md) documents the calibration.
This is an effective local surface family. It has no electronic dynamics
or irreversible reaction command.

### Incident sheets

At C site c hash the concatenation of the unsigned 8-byte little-endian
frame seed and the ASCII decimal permanent ID (no leading zeros). Use
BLAKE2b, digest length 8, personalization `st-co-sheet`. Interpret the
digest as unsigned little-endian. Take successive 20-bit fields starting
at the low end. A field strictly below its width opens that channel.
The mark is the sum of the open bit values. F = 2^40 as before.

| Channel | Bit | Width / 1048576 | Open peak in Q40 |
|---|---:|---:|---:|
| O2 | 1 | 27167 | 2273965949316 |
| HO2 | 2 | 28389 | 855579688430 |
| O | 4 | 1109 | 0 |

Closed peak for each is 6 F. Denote the resulting three integer heights
by B, P and A respectively. The two open nonzero peaks are nearest-even
F × (8617333262145 / 10^17) × (24000 or 9030). The small O fraction
models the spin-forbidden crossing relative to measured unrestricted
capture. Neither a 1/3 multiplicity guess nor a second suppression in
the reference is warranted. The marks persist for the whole trajectory,
including across bath events and changes of partner. In particular both
ends of a donor use the same mark. Sparse marks on 24 carbons need not
represent an ensemble well. A closed peak is finite.

### Local potential and kick

Use Q = 2^32, integer floor radii and the exact law-21 function
`barrier` above. For each distinct ordered i–c···j (O–C···O)
take r = cj within (2, 2.5) Å and s = ci below 2 Å. At j list every O
neighbor k other than i within 2 Q + Q/8. Its factor D(j,k) is
`barrier(7Q/4, jk - Q/8, F)` using value and last derivative.
At any o in {i, j, k}, list H neighbors h within 2 Q − floor(Q/5).
For W(o,h) use `barrier(7Q/4, oh + floor(Q/5), F)`. Let U(o) denote
the **list** of complements of W(o,h), each (F − value, −derivative).
Use strict cutoffs. Each list is individually sorted by increasing
permanent neighbor ID. A missing list supplies no factors.

Each row below contributes a separate term. For the last two rows,
use each k from j's list once. Apply factors from left to right.
For clarity, a list in the table means append its individual entries.

| Height | Ordered factors |
|---|---|
| A | complements of all D(j,k), U(j), U(i) |
| P | D(j,k) |
| B − P | D(j,k), U(j), U(k) |

Start each term at `barrier(r − Q/2, s, height)` with the two
corresponding derivatives. For each factor (w,dw), multiply every
existing derivative by w using nearest-even Q40 multiplication.
Append M(old value,dw) on the factor edge, then replace the value
by M(old value,w). Project each final derivative separately with the
law-23 equal and opposite impulse, **before** summing rows. Add each
value shifted left 19 to the Q59 potential. Keep the signed third row
even for B < P. Do not combine rows before rounding. This resolves
competing neighbors without discontinuous bond-state decisions. All
edges lie in the old halo and all paths fit the periodic neighbor read.
The native accelerator takes the same carbon marks from Python.

On a linear isolated O–C···O–O approach with both bound arms at
equilibrium the C–O peak above separated reagents is 2.068159983 eV on
the open sheet. The extra term vanishes if the incoming oxygen instead
has an intact OH arm and no other O donor. The HOCO_PATH terms themselves
are unchanged. A dissociating OH in its 1.30–1.80 Å taper can expose
the atomic barrier. An O–O arm with attached H interpolates to the
lower peroxide peak when open. Several O donors contribute additively.
This rule permits rearrangement and back reaction. A macroscopic
activation energy fixes neither the unique molecular saddle geometry
nor a microscopic spin probability. The 2.25 Å coordinate, closed
peak and fitted bin widths are model choices.
