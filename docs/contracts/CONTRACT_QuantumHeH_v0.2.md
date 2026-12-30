# QuantumHeH v0.2 | Folded energy measurement

This is an offline two-qubit benchmark. The [registration](../../runs/2026-12-29_quantum_heh_wc_REGISTRATION.md)
sets the decision rule. The [results](../../runs/2026-12-29_quantum_heh_wc.md)
record the decision. No Hamiltonian, force, sample or floating-point
estimate enters a block. The ledger, conservation rules, locality and
charged-species policy are unchanged.

## What changed

The [VC molecular contract](CONTRACT_QuantumHeH_v0.1.md) fixes the
two-electron STO-3G Hamiltonian, RHF orbital convention, q1 q0 = beta alpha,
nuclear repulsion, real state and one-CX preparation. Keep both coordinates
and the same physical pair. VC already used a shared confusion matrix.
The new element is measuring the whole Hamiltonian in one basis per noise
scale. The eight VC Pauli diagnostics are retired for WC.
Two extra measurement circuits at each distance still estimate ZZ and XX.

For H = V diag(e) V^T in ascending order, orient the real columns as
registered and apply U = V^T after a preparation barrier. Assign outcome
k the full energy e[k], including nuclear repulsion once. Verify
U† diag(e) U = H on the full space including excited states. The ideal
ground state returns outcome 00 with unit probability. This removes
the product-basis variance in the noiseless limit. The analysis unitary
also adds noisy gates. All four outcomes carry physical energies. No
measurement is replaced with an assumed ground-state return. The method
requires classical diagonalization for both preparation and measurement.
It demonstrates neither quantum advantage nor independent discovery of a
molecular energy.

Compile to the local RZ/SX/X/CZ basis, map the two active wires directly
to 136 and 143 and verify support, state projector, observable, terminal
readout and probabilities. For scales s = 1, 3, 5 fold every physical
unitary in preparation and spectral analysis to G (G† G)^((s-1)/2).
Use virtual Z conjugation for the inverse SX, ignoring global phase.
The folded circuits are final. Further optimization could erase the test.
This assumes phase updates are noiseless and the effective noise changes
smoothly with s. It cannot undo arbitrary coherent error or drift.

## One job and one estimator

Use wc_plan() in order. For prepared j, column j of A is the vector
of observed frequencies, in order 00,01,10,11. Measure these columns
inside every job. Require diagonal >=0.90 and 2-norm condition <=2.
Preparation faults can enter A. For raw science column f_g solve
p_g = A^-1 f_g. Retain signed results without clipping or renormalizing.

With gaps h = e - e[0], the three corrected errors are h^T p_g.
This shift is algebraically identical to taking the full observed energy
minus the exact reference since every solved column sums to one.
The primary error is their dot product with a = (19,2,-5)/16.
The weights satisfy sum a = 1, a dot s = 0. Quadratic extrapolation
cancels one more term but has sum |a| = 3.5 instead of 1.625. Under
equal single-shot SD and optimal allocation the variance ratio is
(3.5/1.625)^2 = 4.64. Report it as a diagnostic, never select the more
favorable estimate. Use the unfolded witness W = ZZ - XX and its VC
trusted-axis assumptions on independently prepared copies.

For any functional sum h_g^T p_g, let q_g = A^-T h_g. Use

    C(f,N) = (diag(f) - f f^T)/(N-1)
    d_j = sum_g p_g[j] q_g
    var = sum_g q_g^T C(f_g,N_g) q_g
        + sum_j d_j^T C(A[:,j],N_j) d_j.

Include a[g] in h_g for energy. Add gradients before squaring for
calibration shared across scales and axes. One SEM is sqrt(var).
The two energies also share calibration. Score the joint event directly
per job. Never multiply marginal pass fractions. This first-order
sampling error excludes coherent bias, drift, model error and basis
incompleteness. A zero count can underestimate a rare event.

For example at 1.20 Å, all corrected population in 00 implies zero
energy error relative to -2.845425337793 Eh. A linear trend b + s*c
extrapolates to b. The independent witness still has to pass. Require
both absolute error and SEM <=1.6 mEh at each R. This is one chemical
accuracy unit at one standard error plus a separate realized accuracy
test. It is weaker than VC's 0.5 mEh precision condition. It gives no
95% guarantee of chemical accuracy. Keep |ZZ| and |XX| <=1+3 SEM and
W-3 SEM(W)>1. Missing or malformed data invalidate a record. A failed
numerical gate fails the entire job. A Wilson lower limit below 0.90
fails offline qualification. For the exact gates and shot order see
the registration. Do not pool any trials from the preflight with these.

## Preflight and evidence

Use Python 3.11+ and the pinned versions in the run note. With PYTHONPATH=src:.
an authorized operator with an existing service object can call

    from scripts.heh_preflight import preflight
    preflight("ibm_fez", service)

This read-only check requests fresh properties, tests the registered
pair and prints a modeled probability plus GO or HOLD. It cannot submit.
Running the script directly exercises only two local fixtures.
The optional timing=(subjobs, shot_us, overhead_s) must contain verified
upper bounds. A separate cap_verified=True attests to independent
enforcement. Omitting either blocks GO. These flags cannot overrule
an offline failure. GO would only permit review.

Use dated T1, T2 and gate durations for relaxation and reported gate
error for the residual depolarizing component via Aer device channels.
Use both directional assignment errors from properties. Evolve the
two active wires in exact density matrices, apply assignment once,
then sample all PUBs including the shared calibration. No idle-delay
or simultaneous-neighbor model is implied. A stale field, missing data,
nonoperational hardware, unsupported basis, excessive error, invalid
cap, software mismatch or failed probability gate blocks approval.
An ECR-only target needs a separate compilation and registration.

No statement of measured IBM performance follows. Before any future
approved attempt, independently timestamp the registration and reviewed
code, record calibration/target, exact options, allocation, layout, QPY,
timing proof and approvals. Archive every job ID, usage, unmodified
result, ordered bits, counts and scores with hashes. Validate names,
registers, provenance and completeness before numerical scoring.
The offline replay checks consistency, not authenticity.

## Optional basis comparison

scripts/audit_heh.py projects cc-pVDZ integrals into the two leading
natural orbitals of the full singlet FCI one-particle density at each
geometry. The 4 by 4 matrix uses the same (ik|jl) indexing as VC and
one nuclear constant. Expand by trace(P H)/4 in the VC Pauli order.
Verify against a PySCF CASCI calculation in those orbitals. The
variational loss and basis-set error are separate. This is an expensive
compression diagnostic. No projected coefficient changes the WC circuits.
