# Can spin selection explain the missing 2OH yield?

ZB · 30 December 2026 · proposed law 14 · isolated H + HO₂ encounters

An unpolarized H(²S) and ground-state HO₂(²A″) each carry spin ½.
The four entrance spin states resolve into one singlet and three triplet
states. Draw the surface in this proportion **once per encounter**.
The eventual products must emerge from the motion. In particular, a
singlet capture can return to H + HO₂ before the energy spreads through
the peroxide. Counting every singlet as a split would hide that failure.

## Electronic reference

Jasper, Moberg, Tao, Klippenstein & Sivaramakrishnan, *Frontiers in
Physics* **10**, 1003010 (2022), [DOI 10.3389/fphy.2022.1003010](https://doi.org/10.3389/fphy.2022.1003010).
I checked [Table 1 and Fig. 1 in the paper](https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2022.1003010/pdf).
Energies below are electronic, **excluding** zero-point motion, in kcal/mol
relative to H + HO₂. They use ANL1 except where the authors specifically
use MRCI+Q/CBS for the multireference singlet abstraction saddle.

| Spin | Path | Saddle | Well or separated limit |
|---|---|---:|---:|
| Singlet | Capture into HOOH | barrierless | −93.6 |
| Singlet | HOOH to two OH | dissociation threshold | −39.2 |
| Singlet | HOOH to H₂OO | −41.1 | −47.6 |
| Singlet | H₂ + ¹O₂ | +8.4 (MRCI+Q) | −32.7 |
| Singlet | H₂O + O(¹D) | — | −12.5 |
| Triplet | H₂ + ³O₂ | +2.3 | −54.9 |
| Triplet | H₂O + O(³P) | +15.3 | −57.9 |
| Triplet | two OH | +16.0 | −39.2 |

The well-to-2OH rise is 54.4 kcal/mol, still leaving a 39.2 kcal/mol
downhill exit relative to the entrance. A long-lived intermediate is
possible even with that energy available. The reported reduction from
inefficient vibrational redistribution, 0.81 at 300 K and 0.47 at 2500 K,
is a dynamical finding. Applying either number to the simulated rate
would count the dynamics twice. Triplet abstraction has the lowest of
the listed triplet saddles. Neither surface implies an exclusive exit.

## Candidate potential

Use a prepared collision in the permanent order incoming H (0), resident
H (1), O (2), O (3). The two oxygen roles are interchangeable. The
incoming H tag explicitly breaks H exchange symmetry of this approximation.
The ledger represents a single collision with that entrance history,
including any recrossings. Other launch compositions receive TRANSFER
without modification. For a gas with overlapping encounters one would
need persistent local molecule/encounter identities, arbitration and
release rules. This design makes no bulk claim.

For L use the existing smooth OO taper from 1.60 to 2.00 Å. For W use
the v0.8 occupied fraction of the specified pair. The total potential is
TRANSFER plus the following switch, in eV.

| Multiplicity | Additional energy |
|---|---|
| 1 | (0.265 × L) × (W₀₁ × (W₁₂ + W₁₃)) |
| 3 | (5.105 × L) × (W₀₂ + W₀₃) |

The first term disfavors mixed H–H and resident O–H contact while keeping
the opposite-end addition route open. The 0.265 eV scale comes from the
6.1 kcal/mol difference in abstraction saddles. The second term counters
the incoming OH well (4.411 eV) plus an allowance of about 0.694 eV
from 16.0 kcal/mol while OO is intact. As OO stretches the latter cost
falls, so it can also promote rupture once addition succeeds. We have
not fitted a stationary point, scattering cross section or a rate.
Neither coefficient is the actual barrier of the resulting many-body
surface. All separated 2OH, H₂ + O₂ and water + O products have zero
correction. In particular the same H₂ + O₂ asymptote remains for both
labels. The law does not resolve electronically excited products. A
returned H + HO₂ with exchanged H identities can still carry the triplet
penalty. This is a limitation of the entrance tag and can bias returns.

Use S = 2⁹⁶ internally for existing well/taper functions, then nearest-even
conversion to U = 2⁵⁹. Quantize each coefficient to U and round after every
displayed multiplication in the indicated grouping. The independent
one-coordinate ±1 probes vary all affected edges, including the taper.
Apply their signed differences with opposite signs on the two endpoints.
The longest contributing chain has three local links, bounded even with
the one-coordinate halo by 3(2Q + 1) < 7Q, Q = 2³². Thus the inherited
7Q cell and its 26 neighbours suffice. No product graph or energy ranking
decides a kick. At the 2 Å contact surface the incoming HH and OH
occupancies are already zero. The block audit remains active for finite
steps that move inside the switch.

## Replay and observation

Seed and encounter counter are explicit unsigned 128- and 64-bit integers.
Use keyed BLAKE2b-256 with the seed as little-endian key, counter as
little-endian message and personalization st-chem-v13. At first contact
of site 0 with any target site at or within 2 Å, select multiplicity 1
when the first byte modulo four is zero, otherwise 3. The registered
isolated launches all use counter zero. The native runner can precompute
the draw because it is independent of geometry. It uses zero until contact.
It never draws from the sampler's mutable random stream. Conditional
observations by label exclude uncontacted launches. The rate estimator
retains them in the denominator, with no second spin factor.

SPIN_WEIGHTED.genesis takes an already staggered eight-substep cycle,
an exact band, seed and optional counter. The state wraps the physical
boundary and binds the seed, counter, contact tick (−1 when uncontacted)
and label (0 when unset). The fixed full schedule preserves site roles.
The receipt uses ruleset 0x434D000D and domain st-chem-v13 with separate
state and receipt tags. Verification recomputes the full audit. Undo
uses the recorded crossing tick to remove the label only when reversing
past first contact, then replays to check it. No extra fields enter
earlier states or receipts. The isolated trajectory accelerator measures
endpoint defects and momentum. It does not mint block receipts.

The [registration](../../runs/2026-12-30_rm21_REGISTRATION.md) defines
deadlines, exits, clocks and the only adoption gate. Compare the
in-range [NIST 218](https://kinetics.nist.gov/kinetics/Detail?id=1986TSA/HAM1087:218)
and [217](https://kinetics.nist.gov/kinetics/Detail?id=1986TSA/HAM1087:217)
evaluations, Tsang & Hampson (1986), 300–2500 K. Both have factor-two
uncertainty. Also show the RM-15 extrapolation. Baulch et al. (2005),
[DOI 10.1063/1.1748524](https://doi.org/10.1063/1.1748524),
[Table 4.1, p. 780](https://srd.nist.gov/jpcrdreprint/1.1748524.pdf#page=24),
gives 250–1000 K for both H + HO₂ rows. The 1500 K comparison is outside
those ranges. Neither comparison supplies zero-point corrections, tunnelling,
nonadiabatic transitions, pressure stabilization or a validated quantum
potential. See the [run note](../../runs/2026-12-30_rm21.md) for the verdict.
