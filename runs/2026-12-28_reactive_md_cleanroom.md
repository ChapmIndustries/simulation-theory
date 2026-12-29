# OB · ReactiveMD v0.1 independent comparison · 2026-12-28

Registration SHA-256 `1f879c74468673e0e062059b9a88108d5160094b15bfb6d35bfd2f4298ac15c9`

Frozen reference SHA-256 `5a639f51c306a649c8303f07febe614c5bf43c9783fba8c21dd619146f6ab819`

Production SHA-256 `35089117e2cbbe3fc4b71cbce412142e0a83d87a1007e5b905c0842f05fb7c35`

**FAIL on the registered zero-difference prediction.** The printed Morse widths
lose enough digits to change integer impulses. With the three widths derived
from the frequencies and explicitly specified conversion constants, the
post-freeze diagnostic matched all tables and all compared states. This
identifies the source of the observed divergence. It does not turn the
registered comparison into a pass.

## Provenance and scoring

The brief is at `c2bf2b7d31c75fc45e03c4d4ef4b471c938523c2`. All project
inputs for the comparison came through GitHub at its designated base
`2864ae48a46026c9decdc298adcf6996fdba89e1`. Eight local input blobs matched
their Git IDs. The sole dynamics source before freeze was
`docs/contracts/CONTRACT_ReactiveMD_v0.1.md` (SHA-256
`ab8b64d9320d167958ce7473b893047c096964fb2050c0cc0a7e135c5fc95aed`).
The registration and independent module were hashed and made read-only
before opening production, its tests or the demo. This is a local ordering
record, without a third-party timestamp. No production or ruleset registry file was changed.

CPython 3.12.16, NumPy 2.3.5, pytest 9.2.0. The reference uses only the
standard library. A periodic spatial index enumerates candidate pairs. The
reference uses unbounded integer arithmetic with explicit guards, a local
40-digit Decimal context for tables, and exact rational diagnostic energy.
The mixed-species and H-only ten-atom starts deliberately include a seam, a
three-edge chain, switches and an isolated atom with half ties. The exact
seed generator is in the test and in the registration. The external water
fixture is `experiments/reactive_md_water.py::initial_state(1)`, 32 O then
64 H, 20 Å box and 1,500 K. Its existing initializer uses floating-point
draws before conversion to an integer genesis. We imported only the resulting
integers into the reference. Its root is
`935fddacf4f702bc8e595ee8f8552d70c043b1048830d22ef26100f1328893d3`.
The experiment is a short replay of that start. It does not test the long
flame run, cooling or equilibrium yields.

For each case F includes ticks 0 through 128. R starts from each side's own
endpoint and visits ticks 127 through 0. These are 12,416 forward and
12,416 inverse updates per engine, with 24,929 paired observations including
97 initial states. The two streams never resynchronize by copying. Each
inverse endpoint is also compared with its own stored forward observation.
We check the fixed ruleset, box, tick, atom count, all ordered element codes,
all XYZ and half-step momenta, the derived mass cache, canonical bytes and
both state roots. We compare the interaction counts by type, exact bond
edges and every molecular count, including isolated atoms. We recompute
forces at the observed X for both directions. The observer is a separate
depth-first traversal using the repository's post-freeze bond definition.
The contract alone cannot uniquely predict that definition.

## Numerical results

| Pair | Rows | VR differences | VA | dVR | dVA | W | dW |
|---|---:|---:|---:|---:|---:|---:|---:|
| H–H | 2,961 | 2,675 | 2,801 | 2,874 | 2,921 | 0 | 0 |
| O–H | 3,319 | 2,837 | 3,035 | 3,098 | 3,233 | 0 | 0 |
| O–O | 4,098 | 3,822 | 3,955 | 4,000 | 4,052 | 0 | 0 |

The reference and production differ in **39,303 of 62,268 table cells**.
As an example, H–H VR[0] is 1424092176 versus 1424101817. All 20,756
W and dW cells agree. Recomputing only the width inputs in a separate
instance of the frozen module eliminates all 39,303 differences. The
diagnostic computes widths from constants at 40 digits. It reads no
production table values to choose those inputs.

| Starts and direction | Observations | Unequal states | Unequal roots | X scalars | P scalars | Bond or census differences |
|---|---:|---:|---:|---:|---:|---:|
| H only, 0–47 F | 6,192 | 6,144 | 6,144 | 51,452 | 148,515 | 0 |
| H only, 0–47 R | 6,144 | 6,096 | 6,096 | 50,675 | 147,239 | 0 |
| H/O, 48–95 F | 6,192 | 6,144 | 6,144 | 13,709 | 131,900 | 0 |
| H/O, 48–95 R | 6,144 | 6,096 | 6,096 | 13,433 | 130,695 | 0 |
| Water F | 129 | 40 | 40 | 37 | 304 | 0 |
| Water R | 128 | 39 | 39 | 34 | 292 | 0 |
| **Total** | **24,929** | **24,559** | **24,559** | **129,340** | **558,945** | **0** |

The 1,999,460 integer comparisons count four header values and 7N atom
values per observation. Of them, 688,285 differ. No ruleset, L, tick, N,
element, mass cache or interaction-count difference occurred. All cases
had a momentum and root difference. Only seed 58 had no position difference.
Every H-only and mixed state at positive tick differed. For the water
start ticks 0–88 matched and 89–128 differed. The first water position
difference was at tick 105. All comparisons include the return path, so
the observations are not independent trials.

| Example from F | Tick | Zero-based field | Frozen | Repository |
|---|---:|---|---:|---:|
| Seed 0 | 1 | P[1,x] | −10761054 | −10761053 |
| Seed 0 | 17 | X[8,x] | 13709002 | 13709003 |
| Seed 48 | 1 | P[0,x] | 3617048 | 3617047 |
| Seed 48 | 49 | X[5,x] | 6670393 | 6670394 |
| Water | 89 | P[32,z] | 465859 | 465860 |
| Water | 105 | X[67,y] | 4137552 | 4137551 |

**Exact invariants and observers passed.** All 97 cases finished without
a replacement or exception. Every inverse state on each of the three paths
matched its own forward history. All conserved total momentum and element
identity. The reference forward observations included 33,109 H–H, 22,039
O–H and 8,546 O–O edge occurrences, of which 15,050, 7,800 and 2,413 were
in the switch, respectively. There were 10,841 nonzero cross corrections,
680 coordinate wraps, 718 graph changes and 716 changes of molecular counts.
Both observers agreed throughout. P, graph and census perturbations were
detected separately. Controls also cover signed ties, periodic aliasing,
cutoff and bond thresholds on both sides, short separations, coincidence,
block rejection, a third-edge dependency, exclusion of a fourth-edge
effect, and H2, OH, O2 and H2O examples.

In the extra axial pair probes at 1/16 Å, P[0,x] after one tick was
6533850 versus 6533911 for H–H, 40733224 versus 40733304 for O–H, and
383937384 versus 383941559 for O–O. In each case P[1,x] is the exact negative,
other momentum components remain zero, and integer drift gives equal X.
At coincidence and at the shared-domain half-box tie the two results agree.
These controls are separate from the registered trajectory counts.

**Diagnostic verdict.** The derived-width run has 0 table, state, root,
graph, census or interaction-count differences. It used the same starts,
step counts, independent evolution and reversal checks. This is a causal
check on this corpus. It neither qualifies the printed-width result as a
pass nor establishes equivalence for all inputs. The energy-band decision
and pathologies listed below were not part of the main agreement gate.

## ERRATA and proposed wording

1. **Blocking ambiguity in the Morse widths.** The text prints five decimal
   places and gives a formula for a. It never ranks them or pins the SI
   conversions. The reference treated the table as exact. Production
   implements the formula with more information. The printed values are
   incorrect inputs for reproducing this repository. There is no unique
   integer choice from the text alone. Add “Widths displayed to five places
   are descriptive. For the integer tables use the following decimal strings
   in H–H, O–H, O–O order.” The 40-digit diagnostic used
   `1.945044565699802395710257106106355133714`,
   `2.295880844459319842215033256532971025106` and
   `2.654344097940933611293905187126781041203`.
   These are reproducible with the real decimal masses 1.00794 and 15.9994,
   reduced mass m1 m2/(m1+m2), π = 3.14159265358979323846264338327950288,
   c = 29979245800 cm/s, 1 amu = 1.66053906660e-27 kg and
   1 eV = 1.602176634e-19 J. The factor for inverse metres to inverse Å is
   1e-10. Pin the table digests below as conformance vectors.
2. **Production precision and context.** Production computes reduced masses
   at import in the caller's Decimal context. Its width property then changes
   the precision from 40 to 50, including for table generation, and leaves
   that context changed. This violates the stated 40-digit procedure. Under
   the default import precision, using 40 digits throughout with the derived
   widths changed zero repository table integers. In a fresh process with
   precision 9 before import, O–H dVR[0] changed from −96529703750 to
   −96529703190. Specify “Use a fresh private Decimal context with precision
   40 and ROUND_HALF_EVEN from the first constant calculation through final
   quantization. Never inherit or update caller precision or rounding.”
3. **Derivative clamp and interpolation.** Specify “Use r = sqrt(k/1024)
   for unprimed values. For derivatives replace every r, including the
   exponential and switch arguments, by max(r,0.1) before dividing by 2r.
   Clamp t to [0,1]. Endpoints have zero switch slope. Quantize each of the
   six independent columns before interpolation. At exact coincidence the
   edge still contributes to z and energy.” A clamp only in the denominator
   would be a different rule.
4. **Discrete distance and ties.** Specify “Use permanent indices i < j.
   With U = 2^20, reduce each component of X_i − X_j to [−L/2,L/2)
   before squaring. Compare sigma strictly below (3030384,3397386,4194304)
   in pair order. Traverse each unordered pair once, even for coincident
   periodic search bins. Floor the signed product once and apply opposite
   impulses. Never round each orientation separately.” Define on and off
   radii from decimal strings before squaring. Do not round a radius to
   position units first.
5. **Coordination, signs and floors.** Specify “For x ≤ 0 use zero height
   and slope. At x ≥ Q/4 use the linear branch, Q = 2^24. Multiply the
   height and slope separately by 22859298, then floor each division by Q.
   Use the scaled height in y. The minus in h′ is outside the last floor.
   Exclude the partner's entire contribution including the factor two
   for O–O. Use one switch for both W and fc.” Some production comments
   describe unequal switches or saturation at zero, unlike the implemented
   formula. Those comments should follow the equations.
6. **State domain and serialization.** “Use a positive even integer
   L ≥ 4194306 if the production minimum-image restriction is intended.
   Validate before narrowing. Atom order persists. Store four little-endian
   uint64 values (ruleset,L,tick,N), N element bytes, all X triples then
   all P triples as signed little-endian int64, xyz within each atom, no
   padding. Exclude caches, energy and observers.” State whether N = 0
   is allowed. The text permits a 2 Å box, where a half-box tie can
   interact. Production rejects that box. The reference accepts it.
7. **Genesis and inverse boundaries.** “Tick counts completed updates in
   [0,2^64−1]. Reject underflow and overflow before mutation. Inverse drift
   also wraps modulo L. P is the old half-step momentum. Nearest-even
   quotients apply to both signs.” A production unstep from tick zero
   currently creates −1, which cannot be serialized in the specified header.
8. **Missing bond and molecule definitions.** “Given forces at the same
   X as the observed state, accept an edge iff B > 8388608 and sigma is
   strictly below (1268776,1772093,2684354) by pair type. Count each connected
   component once, including singletons. Write H then O with multiplicities
   above one, except HO becomes OH. Omit zero counts. Sort for display by
   decreasing key length then lexicographically.” The provisional reference
   census counts all interacting pairs. A switched OH at 1.5 Å has one
   interacting pair and two singleton components. Reporting the two
   statistics interchangeably would be wrong.
9. **Water fixture and observation time.** “Bind the initializer version,
   seed, integer genesis root, update count and cooling policy. At sample t
   use X(t) and forces evaluated at X(t).” The demo loop passes forces from
   before drift with a state already advanced by one step. Its sampled bond
   graph therefore belongs to the old positions, whereas snapshot coordinates
   are new. This comparison never reuses stale forces.
10. **Overflow is a production defect.** “Reject a required product, sum or
    stored state value at magnitude ≥ 2^62, or D at ≥ 2^40, before any
    narrowing, reduction or wrap. Explicitly state whether geometry may be
    culled by component before squaring. Give a distinct range for unsigned
    headers and arbitrary-precision audit arithmetic. Apply guards in both
    directions and reject atomically.” With L = 2^33, two H atoms at
    (2^32,0,0) and (0,0,0) and P = 0, the exact sigma is 2^44. The int64
    square wraps to zero. Production reported a pair at sigma 0 and accepted
    a one-tick block with x impulses −15889492512 and +15889492512 at
    reference energy 0 and band 1000000 eV. A spatial implementation can
    safely cull this far pair, as the reference did. An implementation that
    forms the overflowing product must reject. Neither valid reading admits
    this force. Production also accepted P_x = −2^63 in a one-atom step
    because int64 absolute value cannot represent its magnitude. Test
    signed bounds directly. These were additional probes outside the seeded
    corpus. The frozen reference is an oracle for the tested domain, not a
    certification of every guard or large-box input.
11. **Energy audit.** “Use sum(VR − floor(B VA/Q)) in energy quanta, then
    add the exact rational sum of P_old·P_new/(2 M 2^36) in eV after
    converting potential to eV. State the external or initial reference,
    exact band, whether equality passes, the inclusive sample indices and
    the rejection type. Commit a copy only after every check passes.”
    Production compares float energies to a caller's reference on the
    pre-drift samples 0 through n−1. The independent helper uses an exact
    genesis reference and samples 1 through n. Their block decisions are
    outside the trajectory claim. A reported 0.53 eV excursion cannot be
    interpreted against 0.5 eV without specifying the statistic and run.
    Reversibility alone does not prove a bound on energy drift.
12. **Locality versus migration.** “For an impulse, read old positions in
    a radius of at most three pair cutoffs. A spatial wallet of edge ≥ 6 Å
    needs only itself and adjacent wallets for that calculation. Specify
    ownership transfer separately or bound per-tick drift if the same
    restriction is required for incoming atoms.” Unrestricted P can carry
    an atom across several cells. The independent kernel uses bins at
    least 2 Å wide when the box permits, and three passes along local
    edges. Global roots, conservation checks and component counts are
    observers, outside the force rule.
13. **Interpretation of physical examples.** “The analytic isolated Morse
    curve has its stated minimum where the switch is unity. Supply tolerances
    for the discretized minimum and oscillator measurements. Two initially
    separated incoming atoms in the stated scattering setup show no stable
    capture over the measured window.” An already bound pair can remain
    bound. The broader prose about two atoms is not an invariant of every
    initial state. This comparison measures agreement, not chemical accuracy.

## Table fingerprints

SHA-256 over increasing k, six signed little-endian int64 values per row
in VR, VA, dVR, dVA, W, dW order, including the guard row. These are the
production and 40-digit derived-width values.

| Pair | SHA-256 |
|---|---|
| H–H | `8364f35edeee8fbd865163df008c04febeeb249caaa7ef0f5d2d513026ca3360` |
| O–H | `328fe2586d0b8ee3ead7b72543e83b4927976c4746143c95a431968ff950496f` |
| O–O | `d68604ace5867f017d62c1ace1648932aa219ff16b5c279b18f22f46b60fa469` |

## Reproduction and complete difference record

Use the pinned checkout with the three supplied files at their indicated
paths. Install the project's dev and fast dependencies. From its root run

    PYTHONPATH=src:. python3 -m pytest -q -s -rx tests/test_reactive_md_cleanroom.py tests/test_reactive_md.py

The first direct assertion of zero differences failed. The transcript
preserves that run. In the delivered tests only that assertion is marked
as a strict expected failure. A separate regression test requires the
observed difference count and exact stream hash, with no observer errors.
The derived-width gate independently requires zero differences. These
post-run checks do not replace the original prediction. Use `--runxfail`
to see the primary assertion fail directly.

Every unequal table cell and every unequal state scalar and root for every
case and direction is in the handoff's lossless appendix. To recover the
full list from a saved copy in the checkout root, run

    PYTHONPATH=src:. python3 tests/test_reactive_md_cleanroom.py --expand OB-handoff_ChatGPT_2026-12-28e.txt expanded.jsonl

To produce a fresh measured record and compare both files, use new output
names and run

    PYTHONPATH=src:. python3 tests/test_reactive_md_cleanroom.py --capture measured.txt measured.jsonl
    cmp expanded.jsonl measured.jsonl

The JSONL stream has **752,147 rows, 32,299,829 bytes**, SHA-256
`a0c3a1fcffe3085f7b555028a220908e07ca1427b49ad2ee01ee248749abd535`.
The row count is 39,303 table entries + 688,285 state integers + 24,559
root pairs. Each row is
`[case,leg,tick_or_k,field,index,axis,frozen,repository]`.
Table cases are table0, table1 and table2, leg T. F and R use integer seed
or "water", with zero-based indices and axes 0,1,2. Null means inapplicable.
The record includes no equality rows. The short pair and separate invalid
or extreme-input probes are reported explicitly in this note and transcript.

The appendix contains Base64 of an XZ stream. It stores signed little-endian
int64 table differences in pair/column/k order and observed X and P
differences in case/field/atom/axis order, first-differenced over forward
time from equal genesis. It embeds the water integer genesis immediately
before its series. The decoder replays the frozen reference, adds the
measured differences, computes roots and recovers reverse rows by the
verified exact return paths. It does not call the production step function
during expansion. The full checkout is still needed for test imports.
