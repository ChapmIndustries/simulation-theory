# NITROGEN_COMPETITION | experimental law 30

The N + NO → N2 + O beam in RM-36f reacted 3.705 times as fast as
the Baulch central estimate. This proposal asks whether the missing
electronic restriction on the incoming N can account for that excess.
It preserves every separated well. See [RM-36g](../../runs/2027-01-01_rm36g.md)
for the comparison against other possible N sinks and the decision.

## State and locality

The Python module `contracts/reactive_md/nitrogen_competition.py`
defines law 30, ruleset 0x434D001D, domain `st-chem-v29`. Use the
law-25 mass table, Q32 coordinates, staggered integer momenta, species,
temperature tag, u64 seed, tick, bounds, minimum images, and local
edge construction. Use the inherited mixed root with the new identity.
Use the inherited carbon boundary and receipt representation with the
law's own exact types and domain. The counter draws are deterministic
functions of existing committed state. No extra mutable state is needed.

For each N site i keep the low bits of the original site mark. Set bit
3 exactly when the law-22 NNO draw on nonce seed + permanent_id(i)
returns 3. The NNO species prefix distinguishes this from the NOO
mark at the same nonce. At 2000 K, the exact probability is
3 × 10¹² / (4 × 3830514693449), the connected triplet multiplicity
divided by the incident N and NO partition product. All calculations
use the existing rational partitions and unbiased deterministic draw.
Non-N marks are unchanged. Read local copies with their permanent
site IDs. A connected incoming N need not be able to bind oxygen.

## Single correction

Start with the full law-25 evaluation. For every ordered X–N–O path
with X also nitrogen, include an extra term only if the central N has
oxygen mark 2 or 4 and X does not have the triplet bit. Let r and s
be the integer square roots of squared edge lengths X–N and N–O.
Use the existing saddle kernel on r − Q/2 and s with height 6F, where
F = 2⁴⁰. Equivalently in real units inside the support,

    u = 4 (r_Å − 2.25)
    B = 6 (1 − u²)³ w(s_Å) eV

The term is zero at and outside 2 < r_Å < 2.50. The taper w is one
through 1.50 Å and zero from 2 Å. Between these lengths, t = 2s_Å − 3
and w = 1 − 10t³ + 15t⁴ − 6t⁵. Use the kernel's Q40 rounding, including
its short-tail branch. Add B_Q40 shifted left by 19 to the potential.
Apply each returned derivative once to its own edge with mixed._pulse,
which rounds each component to nearest even and adds the opposite
integer to the other endpoint. Sum contributions before the normal
integrator update. No change to the bond graph test.

Each term uses two incident edges and three fixed site identities.
The center owns the path. Its diameter is less than 4.50 Å within the
existing one-cell neighbourhood. An oxygen can participate in multiple
paths. The same potential applies on exit and in reverse order in time.
No geometric history, rate, count, collision decision or global population
is an input. The 6 eV wall is a spectator model inherited from law 25.
The fixed orientation-specific marks are a coarse closure. They cannot
establish a thermal reverse rate or microscopic detailed balance across
electronic manifolds. Reverse O + N2 traversals and dense complexes
containing the same path may also change.

## Worked limits and checks

A closed X at 2.25 Å with an eligible N and N–O at 1 Å adds exactly
6 eV and zero impulse. At 2.125 Å and 1.75 Å the increment is 81/64 eV.
The two derivatives are 81/4 and −1215/128 eV/Å. Removing either arm,
closing the target's oxygen mark or opening the projectile triplet
removes the term. No isolated N+OH, N+H2, N+NH, N+N2 or diatomic
surface changes. Tests cover these limits, permutations, a boundary
crossing, disjoint material, domain separation and exact undo.
