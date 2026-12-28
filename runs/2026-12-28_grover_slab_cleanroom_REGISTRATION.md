# LB | GroverSlab v0.1 | Differential registration | 2026-12-28

Base d80a725f70b677b88fd145154842c205e461af36. Freeze these bytes by
SHA-256 before implementing, testing, calling the subject, or generating
any trajectory. Local order only. No independent time attestation.
Use docs/contracts/CONTRACT_GroverSlab_v0.1.md, frozen XB-9 definitions,
the published XB-10b inputs and its published digest convention. Known
prior result and seven digest prefixes in runs/2026-12-28_grover_slab.md.
Do not read the GroverSlab source, original experiment or original test.
Freeze impl/grover_slab_ref.py before black-box binding. Runtime calls
and public signatures, state names and dimensions may guide adapters
only. Keep the two states independent. No reused walks or saved answers.

## Fixed population

Read only LAUNCH from runs/2026-12-28_grover_slab_REGISTRATION.md
(SHA-256 28fb4a050075229e21bb8f0455695a8e910075a9ddb1212b5183c2300a379367).
Use its exact 23 rows at x=-11..11, E,N,W,S real and imaginary at powers
0 and 4. Full n=1120, q=16, gauge zero, feedback on, start x=23.
Run (width, m) = (0,0), (3,0), (5,0), (5,256), (5,512), (5,1024)
and a separate (5,256) pinned null with only N=1,S=-1 at x=0.
These are all unique C and H jobs including both controls. Evolve from
genesis through t=512 inclusive. No sampling, tail cutoff, fitting,
reroll, optical rescoring or dependence of the update on diagnostics.

## Exact comparison

Expect ZERO different integers. At all 3,591 paired snapshots require
identical settings and tick, all denominators, every spinor coefficient,
mobile and fixed charge, signed crossings, phase indices, K, both E,
b, both potentials, both p, plasma charge, both local heat components,
support and scaled genesis total. Compare every additional integer in
the public state, including any other overlap or stored account. Adapt
only container/axis conventions. Separately compare exact four-component
field, bare, stagger, extensive thermal, support, K and joint energies
using native accounts where exposed and direct evaluation otherwise.
Energy units 8D², convert k via 2D²/d. Compare with the genesis
checksum. Compare work and switch if exposed. No residual-based support.
Check norm, continuity, Gauss, potential curl, flux, material bounds,
heat identity, walker repricing and guards. Require zero switched links,
zero cold heat, no vacuum response, slab response in each illuminated
material run, positive terminal heat for illuminated hot cases, and
exact static physical walk with zero currents and response in the null.
The same launch and a fixed phase path imply identical illuminated walks.

Compute independent final SHA-256 on both sides in published sequence
psi rho beta j links k e b a p charge heat support total, C order,
two-byte unsigned little-endian byte count then signed little-endian
integer of (bit_length+8)//8 bytes. Check all seven published prefixes
in table order e91f646da3ac18 27e364fbfe5222 ef04fb8672f63c
405540766b656b 41ffdd8f1b9922 2c9b0586cabf46 14dd4f35b0c141.
Also compare signed-byte link departure histories (post-step, axis
then x order, representative -8..7). Digests supplement direct equality.

Pass only for complete coverage, every check above and zero differences.
Record counts and first difference with job, tick, location and values.
Retain discrepancies and write contract errata with line references.
Do not reconcile the implementations. An incomplete run cannot pass.
Disclose execution or purely mechanical adapter faults and any retries.
Keep all original logs. Test examples, exact rounding, nonzero switching
and deliberate mutations of the comparison outside the registered jobs.

## Unscored domain probes

Compare construction and preparation, separately recording both verdicts
and exception types. Start at n=32, x=0 width 3, m=4, north example
(1,-1,1,1) at x=0. Change one item at a time to n=24, negative width,
interval past the right edge, negative m, fractional m, boolean m,
zero launch, non-Gaussian power, float coefficient, boolean coefficient,
wrong row shape, and a nonempty outermost guard column. Use the exposed
input representation. Distinguish contract exclusions from type policy
and guard enforcement. No domain finding changes the score.

Run from repository root with Python 3.11+ and NumPy. Use
PYTHONPATH=src:. python -m experiments.grover_slab_cleanroom
and python -m pytest -q tests/test_grover_slab_cleanroom.py.
Independent jobs may be scheduled in parallel. The base archive's src
on PYTHONPATH is equivalent. No hardware, network or random input in
the experiment.
