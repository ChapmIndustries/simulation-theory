# SD | QuantumH2 v0.1 | local registration | 2026-12-29

Base ffaf685384243d64abda939d0622c4246b387886. Freeze the UTF-8 text
including its last LF with SHA-256 before evaluating any energy, gate,
mutant or forecast. This establishes local order only. External reference
values, basis data, repo inputs and package availability may be checked
first. This registration grants no access to a device or provider.

## Offline predictions

Neutral H2, fixed nuclei, nonrelativistic STO-3G. Use normalized primitive
s orbitals with (exponent, weight) = (3.42525091, 0.15432897),
(0.62391373, 0.53532814), (0.16885540, 0.44463454). Normalize the
contraction. Use 0.529177210544 Å per bohr, 27.211386245981 eV per Eh.
Compute all Coulomb terms, including +1/R once. Use even spin singlets
|g²>, |u²>, positive off-diagonal K. Write H = I0 I + z Z + x X.
Grid in Å, in order, is 0.40, 0.50, 0.60, 0.70, 0.74144, 0.80,
0.90, 1.10, 1.40, 1.70, 2.00, 3.00. No removal of points.

A. At all 12 points the two numerical eigenvalues agree with
I0 ± hypot(z,x) to 1e-11 Eh absolute. The state Ry(atan2(-x,-z))|0>
attains the lower one to 1e-11 Eh. It lies below the omitted odd
triplet, allowing 1e-11 Eh. Cross-check lower energies against independent
PySCF STO-3G FCI (input in bohr) to 1e-8 Eh, and the Z and X expectations
against Qiskit statevectors to 1e-11 absolute. Those are offline audits,
not runtime requirements for the integral code.

B. Check the whole 0.40 to 3.00 Å interval every 0.01 Å, bracket the
lowest sample by its neighbours and use golden section on the statevector
energy down to a bracket narrower than 1e-7 Å. Report its midpoint.
Use twice the separate one-centre STO-3G H energy for the asymptote.
Predict r_e in [0.69,0.74] Å, D_e in [5.0,5.9] eV, shorter and deeper
than both ReactiveMD PAIRS[0] and the task benchmarks (0.741 Å, 4.75 eV).
Expect the 3 Å energy within 0.05 eV of separated atoms. Compare to
the actual isolated pair on the integer ledger (nearest position,
8 Å box, zero momenta). At 0.74144 Å expect its energy within 1e-4 eV
of -4.7446 eV and at 2 and 3 Å exactly zero. No fit to either comparator.

C. Require all ordinary targeted tests, ruff and mypy on new Python files.
Exercise at least 10 distinct single behavioural changes against the same
tests. Count only failed behavioural assertions, never syntax, import,
timeout or abort. Report every attempted mutant. PASS offline requires
A, B and C. Any measured miss is FAIL. Missing evidence alone is
INCONCLUSIVE. Keep the first results visible. Never retune after scoring.

## Hardware prediction | DRAFT only | deliberately unexecuted

One proposed ibm_fez SamplerV2 job, one fixed physical qubit for all
points, 24 one-bit circuits in grid order, Z then X (H before readout
for X), initialized in zero, 1536 shots each, no mitigation or twirling.
One attempted job at most after separate approval and a frozen physical
manifest. No device query, submission or dry run in SD. Budget estimate
2 seconds per sub-job plus 350 microseconds per shot. Stop if the planned
total is not strictly below 20 QPU seconds or cannot be checked.

Independent shots, independent settings. After all ideal gates insert
rho -> 0.996 rho + 0.004 I/2 once per circuit, then symmetric recorded-bit
flip probability 0.0125. This is a fixed hypothetical channel. Set
v = 0.996 (1 - 2*0.0125), d = hypot(z,x). Predicted zero counts are
independent Binomial(1536,(1-v*a/d)/2) for a = z,x respectively.
For m = 2 n0/1536 - 1, Ehat = I0 + z mZ + x mX. The complete curve
prediction is mean I0 - v d and variance
[z² (1 - (v z/d)²) + x² (1 - (v x/d)²)] / 1536 in Eh². Also express
the mean relative to the same classical two-atom reference in eV.
No fitting, rescaling, omitted identity, or moving the energy zero.

Primary future check is a simultaneous count test. For each setting use
inclusive endpoints Q(0.05/48), Q(1-0.05/48), with Q(t) the least
integer k such that binomial CDF(k) >= t. PASS if all 24 counts are in
range, FAIL for any miss on valid evidence. Family false rejection <=5%
by union bound under this channel. No alternative gate on the minimum.
Missing, incomplete, repeated, unauthorized or mismatched jobs, layouts,
ordering, settings or counts are INVALID for scoring. Without a job the
status is UNRUN. Preserve raw counts, metadata and all attempts. An offline
pass says nothing about the hardware verdict.
