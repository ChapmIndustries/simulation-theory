# BE | Independent law 15 replay | 2026-12-30e

Base 2d8db97. This is a software equivalence check, with no rate claim.
Freeze impl/zeldovich_ref.py by SHA-256 before opening nitrogen.py or
experiments/zeldovich.*. Only PROPOSAL_NITROGEN_ZELDOVICH.md and
2026-12-30_rm23_REGISTRATION.md supply the law. Do not fit any parameter.
Keep the frozen implementation and report the original comparison even
if a diagnostic interpretation later explains disagreements.

Predict exact equality of Q59 potential and all signed J components on
8,192 random configurations plus deterministic fixtures. Use Python
random.Random(23020261230), 3 to 8 atoms with H, O and N represented,
including at least 2,048 random five-site systems. Include periodic
seams, a 7 Å minimum box, crowded and disconnected configurations,
chains, stars, coincidences, all pair types and lattice points at or
bracketing switches. Check total J = 0 and the three-edge dependency
limit. Count a case once per failing observable. No numerical tolerance.

Replay 120 complete trajectories. For case 6 use n=90000, T=10500 K,
for 7 use n=30000, T=2500 K. For j=0..59 use index floor(j*n/60)
in each channel and the RM-23 seed rule. Use the production launch as
the common input because draw order is not fully specified. Hold the
comparison open through the production stopping frame including active
windows. Use the production measurement clock or its exact transcription.
No subsampling, replacement, energy-band rejection or early success.
Compare the entire integer frame (box, species, tick, all positions
and staggered momenta) at tick zero and after every fine step. Also check
exact total momentum and both endpoint cross-energies. Predict zero
discrepant trajectories. A nonzero difference fails its prediction.
Log first divergence and sufficient inputs to replay each kind of failure.
If different paths result, continue comparing through the same horizon.
If needed, isolate a rounding choice separately from the frozen result.
Never amend the frozen sources in response to an output.

Report the cases and frame counts, exact mismatches, reproducible hashes,
limits of independence, tests and tool results. A clean replay cannot
reverse the RM-23 kinetic verdict.
