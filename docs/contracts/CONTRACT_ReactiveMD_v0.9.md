# ReactiveMD v0.9 | Hydrogen transfer barriers

VA · 29 December 2026 · proposed TRANSFER, 0x434D0009

[Precommitment](../../runs/2026-12-29_rm13_REGISTRATION.md) · [Results](../../runs/2026-12-29_rm13.md) · [Law](../../src/simtheory/contracts/reactive_md/transfer.py)

Import ATCT or TRANSFER from simtheory.contracts.reactive_md. Each implements
start, genesis, potential, forces, audit_block, apply_block, verify and undo
with the same Boundary representation as PEROXIDE. A caller must already know
which law applies. A boundary alone cannot authenticate the history. No default
or activation changes. Use the law's own forces for the stagger and its own
receipt type even when a frame has no mixed stars.

## Exact change from [ATCT](CONTRACT_ReactiveMD_v0.8.md)

Free atoms set the energy zero. Retain the five ATCT wells and all of its star,
conditional, angle and torsion terms. Define S = 2^96, U = 2^59 per eV and
Q = 2^32 position units per Å. N(a,d) rounds a/d to nearest with ties to even.
Use exact signed integers throughout. For each hydrogen t and each incident
H–H edge e={t,h} and O–H edge f={t,o}, add one term. Include all combinations.
There is no factor of 1/2. If both H atoms see the same O, both centres count.

For an arm of kind k = 0 (HH) or 1 (OH) and graph vector d, get the second
integer returned by ATCT _well8(k, isqrt((d·d) << 128)). This is the
dimensionless occupancy in units of S, equal to S on the compressed side,
tapered to zero by 1.40 or 1.68 Å. Let x be the HH value and y the OH value.
The complete extra energy in integer units is the sum of

    z = S - y
    P = -139 S² + 1996 S z - 406 z²
    T = N(U x y P, 1000 S⁴)

Round per triple only at the displayed division after obtaining the two ATCT
occupancies. In particular, do not truncate the product into a narrower type.
This changes the mixed competition cost of 4800 meV. At full occupancy of
both arms the cost becomes 4661 meV. At half OH occupancy the coefficient
of the product becomes 5557.5 meV. Either absent arm makes T zero. At
no point do molecule labels, a bond decision, global composition, temperature,
a reaction identifier or a random number enter the force.

## Force, support and accounting

Use independent edge arguments d = x_i − x_j with the minimum image and i < j.
Keep a one-position-unit margin on both arm radii even when the central
occupancy is zero. For each axis of each arm, add T(d−1) − T(d+1) to the kick
of i and subtract it from j, holding all other arguments fixed. The impulse is
exactly antisymmetric. Evaluate every affected triple. Do not vary the third
edge or perturb the Cartesian position of a whole atom in this difference.
The separate graph used by the whole-component census remains that of v0.2.

A mixed term reads only the two arms incident on its centre. Its longest
dependency spans at most 3.08Q + 2. All ATCT dependencies still fit within
3(2Q + 1) < 7Q. One periodic cell and its 26 neighbours of width at least
7Q suffice for a home force. Use the whole periodic box if it is smaller.
The sparse edge enumeration uses finer bins and joins incident edges.
The schedule is unchanged because both supports with their one-unit margin
fit within the old pair limits. The global sums below are audits.

Reuse [blocks](../../src/simtheory/contracts/reactive_md/blocks.py) with
Nsub = 8, skin Q/8 and no native bend-only shortcut. Keep stagger lift
R = 16p + 7J for an original frame, or R = 16p_centered − J after bath draw.
Each fine update adds 2J and then drifts by nearest R'/(128M), periodically.
The translation to a new rule does not authorize reusing an old reference.
Use the ATCT numerator, work identity and rounding bound with the **new**
energy and impulses. Keep all nine cross energies within the exact user
band ≤ 1/10 eV, including interior phases, retain free spectator energy,
check mass/species, clock, box and momentum, reject atomically on failure.
No floating field enters the ledger. In RM-13, redraws between blocks
post the gas cross-energy and momentum losses to the reservoir with opposite
sign to the gas change. Reference changes only by this accounted exchange.

TransferReceipt hashes exactly the same fields as AtctReceipt in the same
order, with BLAKE2b-256 personalization st-chem-v09 and rule 0x434D0009
encoded in eight little-endian bytes. Reject a foreign receipt, including
when parent and child agree. Verify by replay from the trusted parent.
Undo each drift and the corresponding impulse, then verify forward.
A caller may not supply a cached force, schedule or phase prefix.

## Worked checks and scope

* In a 32 Å box put H, H, O on x = −0.74, 0, 0.96 Å, rounded onto Q.
  Only the middle H contributes. Subtract the ATCT potential and obtain
  −80128044570175865 integer energy units. At x = −0.70, 0, 0.92 Å
  the outer H also sees O at 1.62 Å. Counting only the middle H is wrong.
* With f = x/S and g = y/S on the stretched collinear O+H₂ patch, the
  ideal unrounded energy relative to the entrance in eV is
  4.478(1−f) − 4.411g + f g K(g), with
  K(g) = 4.661 + 1.996(1−g) − 0.406(1−g)².
  At the ideal OH spectator angle for OH+H₂, change 4.411 to 5.102.
  This is an off-ledger reduction for fitting. The full integer graph
  decides every scored energy, including all spectator interactions.
* For one free H, ATCT and TRANSFER have the same child but different
  postings. See [tests](../../tests/test_reactive_md_transfer.py) for a
  full-energy oracle, permutation and periodic checks, mixed coasting,
  the three hydrogen paths and the two-sample pair rule.

A single scalar potential has no state-resolved spins, zero-point dynamics,
tunnelling, nonadiabatic transitions or pressure-dependent master equation.
Using effective D0 wells and selected electronic barriers is a mixed empirical
convention. The cited external crest is measured above separated reactants.
It cannot certify a saddle geometry, the shape below that level, residence
times, sticking, branching or a rate coefficient. See the results for the
specific failures of geometry and the post-fit box test.
