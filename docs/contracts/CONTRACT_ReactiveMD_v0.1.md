# ReactiveMD v0.1 | Atoms that bond into molecules

Proposed ruleset 0x434D0001 (local research identifier; no change to the
registry or to earlier rulesets). Implemented in
[src/simtheory/contracts/reactive_md/__init__.py](../../src/simtheory/contracts/reactive_md/__init__.py),
tests in `tests/test_reactive_md.py`. First registered test: RM-1
([registration](../../runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md),
[run](../../runs/2026-12-28_reactive_md_hydrogen.md)).

## Why

Every earlier contract moves identical tokens or fields. None of them can
make a molecule, because nothing keeps its identity and nothing attracts.
ReactiveMD is the first contract where matter is made of atoms of real
elements that move continuously, attract, bond, vibrate, collide and break
apart, with the numbers taken from measured molecules.

## State

A cubic periodic box of edge L (integer, even, in 2^-20 A) holds N atoms.
Each atom is one "wallet" with:

- element e in {H = 0, O = 1}, never changed by the contract,
- position X (3 integers in [0, L), unit 2^-20 A),
- momentum P (3 integers, the momentum half a tick before X; unit below).

Integer masses M = round_half_even(1024 m): H 1032 (m 1.00794), O 16383
(m 15.9994). The state root is BLAKE2b-256, person `st-chem-root`, over
ruleset, L, tick, N (8-byte little-endian unsigned), then the elements
(1 byte each), X and P (8-byte little-endian signed, atom-major).

## Units

Energies are integers in 2^-24 eV, dimensionless numbers in 2^-24 (ONE).
The tick dt satisfies dt^2 / (1 amu A^2 fs^-2 in eV) = 2^-14 exactly, so
dt = 0.0795352 fs. With these choices an atom moves round_half_even(P / M)
position units per tick, and a pair force term becomes an integer impulse
J = floor(dX * D / 2^27), where D is dE/ds in 2^-24 eV per A^2 and
s = r^2. Kinetic energy in eV is P_old . P_new / (2M) / 2^36.

## The law (one tick)

1. **Kick.** P += J(X), where J is the impulse computed below from the
   current positions.
2. **Drift.** X = (X + round_half_even(P / M)) mod L.

Both parts are exactly invertible (`unstep`: X -= round(P / M), then
P -= J(X)), so the rule is bit-reversible: any history can be run
backwards to its genesis to the last bit.

## Energy

For every pair i < j of elements (e_i, e_j) closer than the pair's cut-off,

E = sum over pairs [ V_R(r) - B_ij V_A(r) ],

V_R = D_e exp(-2a(r - r_e)) fc(r),  V_A = 2 D_e exp(-a(r - r_e)) fc(r).

With B = 1 this is exactly the Morse curve of the real molecule:

| Pair | D_e (eV) | r_e (A) | w_e (cm^-1) | a (1/A) | switch (A) | valence units |
|---|---|---|---|---|---|---|
| H-H | 4.7446 | 0.74144 | 4401.21 | 1.94504 | 1.10 to 1.70 | 1 |
| O-H | 4.621 | 0.96966 | 3737.76 | 2.29588 | 1.30 to 1.80 | 1 |
| O-O | 5.213 | 1.20752 | 1580.19 | 2.65434 | 1.60 to 2.00 | 2 |

a = 2 pi c w_e sqrt(mu / 2 D_e) with the real reduced mass (Huber and
Herzberg constants). fc is 1 below the switch, 0 above it, and
1 - (6t^5 - 15t^4 + 10t^3) in between (t linear in r across the switch).
The same function W = fc counts an atom's partners.

**Valence (bond order).** Element valence: H 1, O 2. For the pair ij,
atom i's excess coordination is

x_ij = sum over k != j of (units_ik W(r_ik)) - (valence_i - 1).

O=O counts 2 units because it is a double bond. xe is x after a C1 ramp
(0 for x <= 0, x^2 / (2 delta) below delta = 1/4, x - delta/2 above) and

b_ij = (1 + c xe)^(-1/2),  B_ij = b_ij b_ji,  c = 22859298 / 2^24 = 1.36252.

This is the Brenner (REBO) form of hydrogen chemistry. c is the one fitted
number: it makes the collinear H + H2 saddle 0.416 eV high, the real
value (the saddle also lands at 0.945 A against the real 0.930 A, which
was not fitted).

## Integer evaluation (normative)

- dX = X_i - X_j wrapped to [-L/2, L/2); sigma = (dX . dX) >> 20 (unit
  2^-20 A^2). A pair interacts when sigma < floor(r_off^2 2^20).
- Six tables per pair type on s = k 2^-10 A^2, k = 0 .. floor(r_off^2 2^10) + 1:
  V_R, V_A, dV_R/ds, dV_A/ds, W, dW/ds, each round_half_even(value 2^24),
  computed with Python `decimal` at 40 digits (exp and sqrt are correctly
  rounded there). Derivatives use r >= 0.1 A.
- Lookup: f = T[k] + floor((T[k+1] - T[k]) * (sigma mod 2^10) / 2^10),
  k = sigma >> 10.
- z_i = integer sum of units * W over i's pairs; x_ij = z_i - units_ij W_ij
  - (valence_i - 1) 2^24.
- Ramp: xe = floor(x^2 / (2 delta)) or x - delta/2, slope floor(x 2^24 / delta)
  or ONE; both then times c, floor(... / 2^24).
  y = floor(2^48 / (2^24 + xe)), b = isqrt(y 2^24),
  h' = -floor(floor(floor(b^2/2^24) b / 2^24) slope / 2^25).
- B = floor(b_ij b_ji / 2^24). Lambda_i = sum over i's pairs of
  lam_ij = floor(floor(V_A b_ji / 2^24) h'_ij / 2^24).
- Per pair: D = dV_R - floor(B dV_A / 2^24)
  - floor(units dW ((Lambda_i - lam_ij) + (Lambda_j - lam_ji)) / 2^24).
- J = floor(dX D / 2^27) per component; P_i -= J, P_j += J.
- Any intermediate whose magnitude reaches 2^62 (2^40 for D) rejects the
  block atomically.

## What is exact and what is not

Exact at every tick, by construction: the number of atoms of each element,
total momentum (each pair impulse is applied once with both signs), and
reversibility. The state root is a pure function of the previous root's
state. Energy is not an exact integer identity: a finite tick conserves a
nearby "shadow" energy, so KE + PE oscillates with no drift. Audits accept
a block when KE + PE stays inside a stated band at every tick (`apply_block`
runs the ticks on a copy and rejects atomically; RM-1: 0.5 eV per run of
128 atoms; seen 0.19 to 0.53 eV over 63 ps). Angular momentum is not checked (periodic box).

## Locality

Every quantity an atom's impulse depends on comes from atoms within three
cut-offs (pair, partner's partners, their coordination): 3 x 2.0 A = 6 A.
With wallet cells of edge 6 A or more, a cell's next state needs only the
cell and its 26 neighbours. The reference code evaluates all pairs and
masks by distance; the result is identical.

## What real physics it reproduces (checked in tests)

- Bond energies and lengths of H2, OH, O2: exact at the minimum.
- Vibration frequencies of H2, OH, O2 from the dynamics: within 0.04%
  (4401.09, 3737.70, 1579.63 cm^-1 against 4401.21, 3737.76, 1580.19).
- H + H2 exchange barrier 0.416 eV at 0.945 A (real 0.416 at 0.930).
- H3 triangle, H3O and H2O + H unbound; water forms with two O-H bonds.
- Two atoms alone never stay bound; a third body is required, as in real
  three-body recombination.

## Known gaps (v0.2 candidates)

- Classical: no zero-point energy or quantized vibration; real H2 holds
  4.48 eV against dissociation, here the full 4.74.
- No bond-angle term, so water is not bent (linear H-O-H is 0.08 eV lower
  than 104.5 degrees) and its atomization energy is 9.24 eV against 10.1.
- Ozone is not bound (real O3 is bound by 1.1 eV against O2 + O).
- No charges, no electronic excited states, no radiation; collisions are
  the only way to move energy in or out of a bond.
- Short cut-offs (1.7 to 2.0 A) replace the Morse tail beyond the switch,
  as in REBO; the bottom of each well is exact, the far tail is not.
