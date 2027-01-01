# RM-43 | Law 27 out-of-fit atomization | LE | 2027-01-01

Local prospective registration before any RM-43 evaluation, including pilots
or tests. No independent timestamp. Base PR 151, 9e7c857ac8bab99380da72699d18327afbd90c72.
The contract and the existing unregistered valence_benchmark report were
read first. Ten rows have prior results against MGAE109, and the contract
mentions methanol splitting. This is an out-of-fit replication with expanded
coverage, not a blind discovery. I predict FAIL on the maximum error because
of acetylene. No change to law 27, ruleset 0x434D001A, parameters or census.
Pin valence.py SHA-256 caf1f6ecc61af09586bc20f21f66ba433f6e9496d885ed068c7f8b1beed8631e.

## Targets fixed before optimization

All twelve compositions and intended edges have pair types. Score the
following neutral gas-phase structures when retained. The law has no spin
resolution for these states and no independent single/double/triple label.
Triplet CH2 (and ground NH) identifies the reference, not a selectable
multiplicity. Use H-C-N, O=CH2, HCCH, H2CCH2, H3CCH3, H2NNH2 and H3COH.
The other cases are single-centre hydrides. Exclude CH4 and NH3 (beta fits).
Include CH and NH per brief but show the subset without these inherited
diatomic depths separately.

Use ATcT 1.148 standard formation enthalpies at 0 K in kJ/mol, gas only.
Atomic H, O, N, C are 216.034, 246.844, 470.583, 711.404. D0 is their
stoichiometric sum minus the molecule. Add the NIST CCCBDB ZPE to D0 for
an estimated De. Use the detailed Irikura values for CH and NH, and
fundamental-based estimates otherwise (CH2 half of 2806 + 963 + 3190).
Also repeat scores using the ZPE column in Petruzielo et al., supplement
Table 5, with the same D0. Only the NIST correction decides the gate.

| Molecule | ATcT ID | Hf0 | NIST cm^-1 | Alternative kcal/mol |
|---|---:|---:|---:|---:|
| CH | 114 | 592.994 | 1416.074 | 4.04 |
| CH2 | 65 | 391.079 | 3479.5 | 10.55 |
| CH3 | 33 | 149.879 | 6362.3 | 18.55 |
| NH | 133 | 358.75 | 1623.563 | 4.64 |
| NH2 | 91 | 188.92 | 4008.9 | 11.84 |
| HCN | 47 | 129.685 | 3412.5 | 9.95 |
| H2CO | 38 | -105.380 | 5643.5 | 16.52 |
| C2H2 | 39 | 228.88 | 5660.5 | 16.5 |
| C2H4 | 31 | 60.90 | 10784.7 | 31.66 |
| C2H6 | 28 | -68.38 | 15853.5 | 46.23 |
| N2H4 | 336 | 111.71 | 11204.9 | 32.68 |
| CH3OH | 34 | -189.91 | 10848.5 | 31.72 |

Use exact SI h, c, e and Avogadro constant and 4.184 kJ/kcal. Retain
unrounded rational energies through scoring. References are never inputs
to the search. Report the source URLs, D0, ZPE, De, and signed error.

## Procedure

Use the Python valence.evaluate on mixed.neighbours in a 20 Å periodic
box, seed 7, preparation tag 2000 K (no N-O pair here), Q32 integer
positions, potential in units of 1/2^59 eV, isolated atomic zero checked.
No dynamics, thermostat, native approximation, external forces or fixed
bonds. Start near textbook geometries in Å (linear CH, NH, HCN and C2H2,
bent CH2 and NH2, planar CH3, H2CO and C2H4, staggered ethane, gauche
hydrazine and staggered methanol). Use nominal, 94% and 106% uniformly
scaled sizes, displacing individual Cartesian components deterministically
by at most 0.015 Å on the scaled starts to break symmetry. For each
two-heavy-atom case also shift the entire second group along the heavy
axis to start at 1.12 and 1.78 Å heavy separation. Report every start.

Relax all atoms by integer kick descent with adaptive step, strict potential
decrease, max coordinate move 0.04 Å and backtracking. Stop at max absolute
kick / 2^28 <= 0.0002, no downhill step at grid precision or 4000 accepted
steps. Check every endpoint independently by central potential differences
on all coordinates at h = 2^-14 Å. Require max absolute component <= 0.002
eV/Å for stationarity. A molecule with no stationary endpoint is unresolved
and prevents PASS. Never drop a species for large error.

A represented molecule needs a stationary endpoint with the intended
law-27 bond census (up to identical-site permutation), and positive energy
cost > 0.0001 eV to separate across each target bond with intrafragment
coordinates held fixed. Compute each cost by removing all cross-component
interactions and reevaluating the unchanged groups at infinite separation.
This detects fragments, not global thermodynamic stability. For each
molecule choose the lowest potential among qualifying endpoints (first
in start order on ties). Report -V as relaxed De. If no endpoint qualifies,
report why and show the lowest stationary endpoint separately as a
diagnostic. No fragment sum is a molecular De. Local searches cannot
prove global absence of a well.

## Decision

Signed percent = 100 (law De - reference De) / reference De. Give each
represented molecule one vote. Require both unweighted mean absolute
percentage error <= 10% and maximum absolute percentage error <= 25%,
inclusive. Empty sample or unresolved search cannot pass. Publish coverage
and exclusions beside the gate. Also show diagnostic scores for the lowest
stationary endpoint of every composition regardless of identity, and
for the primary set without CH and NH. Neither can rescue the primary gate.
Limit total compute to three CPU-hours.
