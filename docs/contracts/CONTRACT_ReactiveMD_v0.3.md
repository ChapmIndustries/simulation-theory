# ReactiveMD v0.3 | Integer subcycling for the RM-3 study

PB, 2026-12-28. Proposed research domain `0x434D0003`. The implementation
is [reactive_subcycle.py](../../src/simtheory/contracts/reactive_subcycle.py).
This domain changes the clock and momentum representation. The [v0.2
potential, edge kick and locality](CONTRACT_ReactiveMD_v0.2.md) remain
normative and unchanged. The new law has no automatic admission to a
registry. A successful raw simulation carries no authority to post a block.

## Units and state

A state consists of a positive exact integer n below 2^63 plus an immutable
v0.2 frame carrying the box, species, positions, **R** in the momentum
slots and a substep count. Use v0.2 frame validation including its i64
vector bounds, periodic box and u64 clock. All intermediate arithmetic
uses unbounded integers. The denominator n is fixed for the entire run.
One tick lasts h=dt/n where dt²=C_m/2^14. R is in units of 1/(2n)
of a v0.2 momentum unit. Q=2^32 per Å and U=2^59 per eV.
M_H=1032 and M_O=16383.

To lift a nonempty tick-zero v0.2 frame with incoming half momentum P,
form the synchronized vector v=2P+J(X), then R⁻=nv−J(X). A controlled
pure-species experiment may cyclically permute the list of v before
this subtraction at genesis. That permutation is an initial condition,
never an update. At n=1 without permutation the lift gives R⁻=2P.
For the root, use BLAKE2b-256 with personalization `st-chem-sub`.
Concatenate unsigned little-endian 64-bit ruleset and n, followed by
the 32 raw bytes of the v0.2 frame root evaluated with R in its slots.

## Local map

At each substep use the identical integer F and oriented-edge differences
J from v0.2. Every output atom needs only the v0.2 cell and 26 neighbours.
The global sums, minimum distance, roots and census belong to diagnostics.
Each step computes

    R⁺ = R⁻ + 2J
    D  = nearest_even(R⁺ / (2 n² M))       per coordinate
    X' = (X + D) mod L
    R' = R⁺

Reject if any |D|²>Q² or if the next frame is invalid. Increment the
substep counter. Drifts route at most one wallet cell. For the inverse,
subtract the same drift computed from R', recompute J at the recovered
positions and subtract 2J. No rounded division enters the kick. The
incidence rule gives zero net impulse, so atom identities and total R
are invariant. The physical impulse is J/n in old units, and motion
lasts 1/n of the old interval. This accounts for both factors of n
in D. For n=1 with even R, projection by exact halving reproduces v0.2.

## Energy and acceptance

Use exact rationals. The integer-time cross observable in eV is

    E = [ F + Σ R⁻·R⁺ / (16 n² M) ] / U.

For synchronized energy replace the dot product by |R⁻+J|². At genesis
the latter is independent of subdivision. At fixed n it exceeds the
cross expression by Σ|J|²/(16 n² M U). These are different observables.
For adjacent evaluations f and g set K=J_f+J_g. The shared half-step R
gives 4U ΔE = 4ΔF + Σ [R/(2n²M)]·K. Rounding the bracket to D costs
at most half a lattice unit per coordinate. Thus

    8U |ΔE| ≤ 2 |4ΔF + Σ D·K| + Σ |K|₁.

This diagnostic bounds a measured increment, with no uniform accuracy
guarantee. For posting, apply_block takes exact int/Fraction reference
and nonnegative band plus an exact nonnegative integer length. Check all
endpoints including the initial one and every interior time for the
absolute reference band, momentum and species. Reject atomically on
failure. RM-3 measures unrestricted raw trajectories and keeps failures.

## Worked example

At n=2 put one H in a 16Q box at (16Q−1,0,0), incoming original
P=(4M_H,0,0). There is no kick. R=(16M_H,0,0), D=(2,0,0), so the next
position is (1,0,0) and the inverse crosses the seam back. Both energies
are exactly 4M_H/U eV. With the same n, R components of 4M_H, −12M_H,
20M_H give D components of 0, −2, 2 by ties to even. See
[the tests](../../tests/test_reactive_subcycle.py).

The 127-body insertion and 128-body validation samplers are offline
equilibrium integrals. Their stochastic proposals and continuous
momentum integrals define no change to any ledger transition.
