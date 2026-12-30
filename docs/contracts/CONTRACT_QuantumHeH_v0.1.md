# CONTRACT_QuantumHeH_v0.1 | a two-qubit HeH⁺ reference

Status — offline molecular reference and conditional device protocol.
See the [registration](../../runs/2026-12-29_quantum_heh_REGISTRATION.md)
and [measurements](../../runs/2026-12-29_quantum_heh.md). The numerical
model lives in simtheory.quantum.h2_curve alongside the H₂ integral
engine. heh_draft uses the existing h2_draft plan and readout helpers.
No force, ruleset, state, transaction or provider access is added.

## What the model represents

One fixed ⁴He nucleus and a proton, separated by R, with two electrons
and total charge +1. Use the nonrelativistic electronic Hamiltonian at
clamped nuclei. The isotope choice matters for the nuclear spectrum.
HeH⁺ is the smallest change from H₂ that removes inversion while retaining
a full two-electron, two-spatial-orbital calculation. LiH would introduce
a core or an active-space approximation on top of the minimal-basis error.

The input is a finite real separation in [0.05,20] Å. Use a₀ =
0.529177210544 Å and 1 Eh = 27.211386245981 eV. Internally use bohr and
hartree. The public helpers heh_ao, heh_lowdin, heh, heh_energy, helium,
heh_minimum and radii use no external integral service. Float64 here is
for offline comparison only. No floating result enters a ledger block.

### Integrals

STO-3G uses a single contracted 1s orbital per center. In descending
exponent order, the tuples in a₀⁻² are He (6.36242139, 1.15892300,
0.31364979) and H (3.42525091, 0.62391373, 0.16885540). Both use
(0.15432897, 0.53532814, 0.44463454) on normalized primitives. These
published basis parameters also occur in PySCF's STO-3G library. PySCF
checks integral evaluation and FCI independently of our implementation.
The basis constants themselves are shared inputs.

For primitive exponents a,b and centers A,B put p=a+b, μ=ab/p,
P=(aA+bB)/p and t=μ(A-B)². A pair contributes

    s = c_a c_b (2√(ab)/p)^(3/2) exp(-t)
    T = μ(3-2t)s
    h = T - 2s√(p/π) [2 F₀(pP²) + F₀(p(P-R)²)]
    F₀(x) = √π erf(√x)/(2√x),    F₀(0)=1.

With a second pair q,Q,s′, use ρ=pq/(p+q) and contribution
2ss′√(ρ/π) F₀(ρ(P-Q)²) to the chemists' ERI. Sum pair contributions
with fsum. Divide by the product of the corresponding contraction
norms. Two copies of the origin in _h implement Z_He=2.
Use C=S^(-1/2), rotate every index, and add 2/R once. The separated
reference is 2h_He,He + (He He|He He) in the lone helium function.
The bare proton contributes zero. No finite-distance offset, ghost
basis or zero-point correction enters De.

### What the two qubits encode

Order four spin orbitals 0α,1α,0β,1β. Odd parity of each two-mode
spin block forces exactly one occupied mode per spin. With prefix
parities p_i, fix p₁=1,p₃=0 and retain q₀=1 xor p₀, q₁=p₂. They label
the two orbital choices. In strings q₁q₀, the row ij means β in i,
α in j, always with the α creator first. In orthonormal orbitals

    H[ij,kl] = h[i,k] δ[j,l] + δ[i,k] h[j,l]
               + (ik|jl) + (2/R) δ[i,k]δ[j,l].

The two opposite-spin exchanges have the same sign. Transform both
orbital choices by the same proper rotation U(a) with first column
(cos a,sin a). Minimize the doubly occupied determinant energy by a
128-direction search over one period followed by bisection of its
stationary condition. The oracle also checks RHF. Use trace(PH)/4
for P in II, ZI, IZ, ZZ, XX, IX, ZX, XI, XZ. Odd-Y coefficients vanish
by reality. Symmetry within each product density equates the 00↔11
and 01↔10 elements, eliminating YY. Test the entire reconstructed matrix.

Spin exchange leaves a triplet (01−10)/√2 and a singlet space spanned
by 00, (01+10)/√2 and 11. The singlet dimension alone gives a two-qubit
lower bound for a faithful representation of that space. For H₂ the
inversion-even sector can be smaller. Here RHF stationarity removes
00↔single, but 00↔11 and 11↔single both survive. With e=00, the three
columns e,He,H²e span the singlet space at each device geometry.
In a common symmetric-orthogonalization convention, the two 3×3
singlet restrictions also have only scalar commuting matrices. The
stacked linear map X ↦ ([H₀,X],[H₁,X]) has rank eight. A fixed extra
symmetry projector would be a nonscalar element of that kernel.

For the normalized real ground amplitude matrix M[β,α], concurrence is
2|det M|. Separate changes of orbital basis on α and β preserve it. Its
nonzero value rules out preparation from 00 by local unitaries alone.
Diagonalize the symmetric M as U(φ) diag(d₀,d₁) U(φ)ᵀ, choosing the
dominant signed eigenvalue positive by global phase. Apply Ry(θ) on q₀
with θ=2 atan2(d₁,d₀), CX(0,1), then Ry(2φ) on each wire. This requires
one entangler. A state-specific encoding could compress a known vector,
and natural orbitals can diagonalize M. Neither operation gives a fixed
one-qubit representation of this singlet Hamiltonian family. The state
is computed classically. This experiment cannot show quantum advantage.

## Device observable and evidence

The registered plan freezes one real orbital frame at each geometry,
angles from the noiseless eigensolver, four product bases, calibration,
layout, shots, estimator, uncertainty, timing and abort conditions. An H
before Z readout measures X. Use the assigned basis for each Pauli only.
In particular IX and ZX share shots, as do XI and XZ, so one measures
their near cancellation without adding two independent variances.

If f_g is an observed frequency column and calibration A has observed
rows and prepared columns, solve p_g=A⁻¹f_g. Signed elements remain.
For outcome weights h_g the differential of the measured sum is

    Σ_g (A⁻ᵀh_g)ᵀ [df_g − (dA)p_g].

Sum each calibration column's gradients across all groups before forming
its variance. Center single-shot weights and divide the empirical variance
by N−1 for an estimated variance of the mean. Use the same calculation
for energy, all eight Paulis and W=ZZ−XX. W≤1 for a product state by
Cauchy-Schwarz on its two local (z,x) Bloch vectors. Convexity covers
mixtures. This diagnostic assumes trusted common preparations, local axes
and stationary calibrated readout. It cannot certify device independence.
Calibration with X also absorbs preparation errors. Drift, coherent bias,
correlated faults beyond the model and simultaneous confidence coverage
are outside the quoted SEM.

For later review only, compile_vc(target) accepts a target supplied by
the caller. Pair the circuits with plan() in order and use each spec's
shots. budget() checks supplied upper bounds. It cannot enforce billing.
Use score() on ordered tc.Histogram objects only after validating external
evidence. Check approval, timing, hashes, physical wires, signed job record,
PUB names, one two-bit c register per PUB and every raw bitstring against
the corresponding counts. Retain all raw and calibration data. An empty
Score.failures() on a verified record is the numerical PASS. A malformed
record is INVALID. The offline outcome governs whether to proceed at all.

## Worked examples and boundaries

At 1.20 Å the lowest (1,1) energy is −2.845425337793 Eh and concurrence
is 0.098865617885. At 0.7743 Å the energy is −2.851467686281 Eh. The
atomic limit is −2.807783957540 Eh. The registered tests exercise these
values and the shot budget, calibration, Pauli mask orientation, signed
weights and strict witness boundary. tests/test_heh.py also checks
uncertainty by finite differentiation of the inversion on asymmetric data.

No existing species code can stand for a charged HeH⁺ pair. Any future
interaction needs its own reviewed integer or rational ruleset, charge
and mass accounting, neighbor-only reads and exact recoil/energy audits.
This contract gives no permission to import a measured energy as a force.
