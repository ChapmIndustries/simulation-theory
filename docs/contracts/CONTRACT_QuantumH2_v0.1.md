# CONTRACT_QuantumH2_v0.1

**Status.** Offline numerical comparison for SD, 2026-12-29. No block,
ruleset, provider, transition, or new dependency on a live service.
The [registration](../../runs/2026-12-29_quantum_h2_REGISTRATION.md)
fixes the experiment. The [run note](../../runs/2026-12-29_quantum_h2.md)
contains the coefficients and the computed comparison. The
[hardware draft](../QuantumH2_Hardware_DRAFT.md) has a separate verdict.

## 1. Observable and boundary

Compute the lowest clamped-nuclei energy of neutral H₂ with two electrons,
two unit point charges and no external field. Include nuclear repulsion.
Use nonrelativistic atomic units and the [2022 CODATA values][units]
1 bohr = 0.529177210544 Å, 1 hartree (Eh) = 27.211386245981 eV.
The registered interval is 0.40–3.00 Å. The molecular function accepts
finite distances through 20 Å for checks of the separated limit.
All floating-point work is offline and tolerances are absolute. None of
these numbers enters the ledger or a consensus hash.

The public functions in [h2_curve.py](../../src/simtheory/quantum/h2_curve.py)
give the Hamiltonian, statevector energy, single-atom reference, continuous
minimum and isolated ReactiveMD potential. No samples or fitting constants
from the ledger enter the quantum Hamiltonian. Conversely the ledger
receives only species, integer coordinates, integer box and zero momenta.

## 2. Integrals from first principles

Use the H 1s [STO-3G contraction][basis] on each nucleus. For each row the
primitive at A is (2α/π)^(3/4) exp(−α|r−A|²). Multiply by its weight.
Normalize each resulting contraction, including corrections for rounding
of the published weights.

| α (bohr⁻²) | weight |
|---:|---:|
|3.42525091|0.15432897|
|0.62391373|0.53532814|
|0.16885540|0.44463454|

The two atomic centres lie on one axis. All three-dimensional integrals
are evaluated analytically. For primitive pair (α,A),(β,B), define
p = α+β, μ = αβ/p, P = (αA+βB)/p and t = μ|A−B|². Its weighted overlap
is s = cα cβ (2√(αβ)/p)^(3/2) exp(−t). Complete the square in the
Gaussian product. The kinetic integral is μ(3−2t)s. Attraction to each
unit charge C contributes −2s√(p/π) F₀(p|P−C|²). For a second product
(q,Q,s′) the Coulomb integral is 2ss′√(ρ/π) F₀(ρ|P−Q|²), ρ = pq/(p+q).
Here F₀(t) = integral from 0 to 1 of exp(−t u²) du, equal to
√π erf(√t)/(2√t) for t > 0 and 1 at zero. Use full 3×3 and 3⁴ sums.
Divide each one-electron element by the same-centre raw overlap N and
each two-electron element by N². Both centres have the same N.

## 3. Symmetry reduction

Let A,B now denote normalized contractions, S = ⟨A|B⟩,
g = (A+B)/√(2(1+S)), u = (A−B)/√(2(1−S)). The one-electron
operator h contains kinetic energy and both attractions. Its diagonal
elements are hg = (hAA+hAB)/(1+S), hu = (hAA−hAB)/(1−S).

In chemists' notation (ab|cd) couples densities ab and cd.
Write U=(AA|AA), V=(AA|BB), W=(AA|AB), T=(AB|AB). Expansion gives

    Jgg = (gg|gg) = (U+V+4W+2T) / [2(1+S)²]
    Juu = (uu|uu) = (U+V−4W+2T) / [2(1−S)²]
    Jgu = (gg|uu) = (U+V−2T) / [2(1−S²)]
    K   = (gu|gu) = (U−V) / [2(1−S²)]

Four spin orbitals with two electrons allow six determinants. Inversion
symmetry leaves just two even states, both spin singlets. Encode the
ordered determinants |gα gβ⟩ as |0⟩ and |uα uβ⟩ as |1⟩. The off-diagonal
matrix element is +K in these phases. The odd subspace has a spin triplet
at hg+hu+Jgu−K+1/R and a singlet 2K above that triplet. Checking the
triplet against the lower even energy and checking unrestricted determinant
space by full configuration interaction (FCI) on the grid test the projection.
No general reduction of larger molecules to one qubit follows.

    G = 2hg + Jgg + 1/R             U2 = 2hu + Juu + 1/R
    I0 = (G+U2)/2                   z = (G−U2)/2             x = K
    H  = I0 I + z Z + x X          matrix rows (G,x), (x,U2)

R here is in bohr. Both diagonals include the same nuclear term.
Use numerical symmetric diagonalization as the reference. The roots
are I0 ± d with d = hypot(z,x). Apply a single Ry(θ) gate to |0⟩.
The real statevector (cos(θ/2), sin(θ/2)) gives expectation
I0 + z cos θ + x sin θ. The vector antiparallel to (z,x) minimizes it,
so use θ = atan2(−x,−z). Evaluate the matrix contraction independently
of the eigensolver. This is a classically chosen optimum on a fully
expressive one-qubit ansatz. It makes no claim of quantum advantage.

## 4. Well depth, minimum and ledger

Compute E_H with one normalized contraction, kinetic energy and a single
attraction. Set Vq(R) = (E(R)−2E_H) × 27.211386245981 eV, so the separated
atoms define zero. D_e = −min Vq. The terminal grid sample still has a
finite interaction. The exact isolated-H energy of −0.5 Eh would also
mix levels of theory. Use the 261-point scan and golden-section refinement
in the registration. Quote numerical resolution separately from physical
accuracy. D_e excludes nuclear zero-point energy.

Use [ReactiveMD v0.1.1](CONTRACT_ReactiveMD_v0.1.1.md) at base
ffaf685384243d64abda939d0622c4246b387886. The authoritative input is
[PAIRS[0]](../../src/simtheory/contracts/reactive_md/__init__.py) with D_e =
4.7446 eV, r_e = 0.74144 Å, a = 1.945044565699802395710257106106355133714 Å⁻¹.
A lone pair has unit bond order. Its continuous reference is
D_e (y²−2y) w, y = exp(−a(R−r_e)), R in Å. With t clipped to [0,1]
from (R−1.10)/0.60, w = 1−10t³+15t⁴−6t⁵. It reaches zero at 1.70 Å.

The reported ledger column comes from ChemState.forces(), including
integer table interpolation and the cutoff. Put two H in an 8 Å box at
(0,0,0) and (round(2²⁰ R),0,0) in position units, both at rest. Divide
the integer potential by 2²⁴ using Fraction. This uses the existing local
neighbour search. The quantum calculation never reads a grid. No step
occurs, so no ledger mass, energy or momentum changes. The continuous
parameter minimum and the discrete tabulated energy can differ slightly.

## 5. Worked example and acceptance

At 0.74144 Å expect (I0,z,x) ≈ (−0.328763951906, −0.787918245028,
0.181291047684) Eh, θ ≈ −0.226152585256 rad and E₀ ≈ −1.137269737178 Eh.
The reference is 2E_H ≈ −0.933163699115 Eh. This gives Vq ≈ −5.55400824 eV
and Vledger ≈ −4.74459952 eV. At 3 Å expect a small residual quantum
attraction while ReactiveMD has no pair edge. See
[test_h2_curve.py](../../tests/test_h2_curve.py) for the worked tests.
The predeclared spectrum and statevector tolerance is 1e−11 Eh.
Use 1e−8 Eh for cross-code ground states and 1e−11 for Pauli means.
All A–C requirements in the registration apply together.

[basis]: https://vergil.chemistry.gatech.edu/static/content/basis-sets.pdf#page=15
[units]: https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf#page=45
