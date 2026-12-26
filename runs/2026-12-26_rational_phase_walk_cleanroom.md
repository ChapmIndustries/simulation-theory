# AB | RationalPhaseWalk v0.1 clean-room differential

26 December 2026 | Source base fb12df0a005284cd353db5a992cd7148b448b2d1

**PASS.** The two walks agreed on every integer and state root through
all 64,783 transitions. No row was invalid or replaced. I found two
differences in checks on deliberately unreachable control states. They
are outside both replay sets and are documented in items 1–2 below.

## Evidence and scope

| Replay set | Pairs of histories | Transitions | Pairs of states and roots | Gauss site checks | Continuity site checks |
|---|---:|---:|---:|---:|---:|
| XB-3 | 27 | 27,648 | 27,675 | 442,800 | 442,368 |
| seeded | 270 | 37,135 | 37,405 | 598,480 | 594,160 |
| Total | 297 | 64,783 | 65,080 | 1,041,280 | 1,036,528 |

Counts are per differential run. Each state pair contributes 16 cells × 4
complex channels, giving 4,165,120 complex comparisons (8,330,240 signed
integers) in the reconstructed grids. Each transition compares both oriented
positive edges at all sites, giving 2,073,056 edge updates. These are logical
checks on a translation class. The paired streams are counted once.

There are 3 settings × 3 densities × 3 modes and exactly one prescribed
injection per combination. The 270 seeded histories use ten stratified
random stop ticks per combination, with independent construction and fresh
evolution on each side. No perturbation of the walk is admissible. The 297
(parameter tuple, stop) jobs are all distinct. Collapsing common prefixes
leaves 27,954 distinct (parameter tuple, tick) coordinates, including
27 injections. Eighteen histories extend the matrix by 279 transitions.
The base full row at s=3 reaches tick 1057. All nine fine rows reach 1024
in the fixed set. Repetition adds no statistical independence.

The registration fixes the seed, generator, intervals, root order, formulas
and gates. Here are the longest sampled stops. Each triple is ordered full,
feedback-off, phase-off. The complete ordered schedule is regenerated and
checked against its independent pre-run digest before any row is launched.

| (Q,p) | s=1 | s=2 | s=3 |
|---|---|---|---|
| (2^30,17) | 1029, 1056, 1030 | 1046, 1030, 1055 | 1057, 1032, 1055 |
| (2^31,17) | 508, 279, 481 | 298, 406, 506 | 299, 306, 506 |
| (2^30,18) | 1025, 1037, 1026 | 1030, 1045, 1054 | 1047, 1027, 1030 |

## Independence and provenance

The AB brief was fetched at b2d3432091a336c635bd5caf11f795d4aa252cc3.
I read AGENTS.md first at the requested code base. The project guidance
and administrative Drive preflight supplied no dynamics. My only technical
inputs for the reference were docs/contracts/CONTRACT_RationalPhaseWalk_v0.1.md
and runs/2026-12-26_walk_plasma3_REGISTRATION.md at that base. I used a
scratch subset of files checked against their Git blob IDs.

Local clock sequence, UTC on 26 December 2026, without external timestamping:

1. 09:14:20 — recorded the prospective AB registration SHA-256
   557ef0970086aa33d24a1f220afce7f532fb9e756c94a0e0302bba9a689485c3
   before the first trajectory or test. The earlier seeded schedule
   calculation evaluated no dynamics.
2. 09:15:24 — the independent implementation was complete. I had checked
   the genesis example, ties, bins, first arrivals, second velocity and
   advanced all 27 reference preparations through tick 11. The reference
   SHA-256 was d4ad1364ededf8af10a42ab104862c352b6ed218eaf6a0208e4894a6eadc5eb2.
3. 09:15:29–09:15:30 — after rechecking both digests I first opened
   src/simtheory/contracts/rational_phase_walk.py and then
   experiments/walk_plasma3.py. Both were fetched within that interval.
   I read existing tests and the published run note later. The reference
   used in the comparisons retains its original bytes.

Existing repository files edited — none. All five paths in this handoff
are new at the base. No changes to pins, earlier registrations, transcripts
or validators. No hardware call or remote repository write.

## What the comparison checks

- Production gathers at the origin. The reference expands the four carrier
  phases, mixes each sender and scatters its four outputs to torus
  neighbours. It measures outgoing flux from the head and tail arrivals
  and forms both signed edge fields. It checks the entire grid against
  the carrier before returning the compressed next state. Scalar-square
  memoization is confined to a call. No grid sum selects a local update.
- Both histories advance from their own prior state. At each tick the
  runner checks settings, clock, L, B, U, V, W, I, both parts of each
  origin numerator, all weights, charge scale, mobile and pinned charge,
  actual probe currents, both field components and every site amplitude.
  The common amplitude divisor follows from equal positive L and equal t.
  The mix count equals t by construction. Both clocks appear in the root.
- Per transition it checks a, b, c, D, f, the unrounded link kick, scale
  growth, both switched field equations and both passive accounts.
  The reference computes work from the two-axis dot product. Production
  uses the collapsed x expression. Each constructor checks energy.
- The production balance operator checks the uniform representative.
  The reference takes finite differences of the actual outgoing and
  incoming edges, including wrap-around. The runner compares each set
  of 16 residuals to the corresponding zero production residual. Genesis has
  Gauss and zero probe current. Continuity starts on the first hop.
- The reference frames signed magnitudes with a little-endian struct and
  hashes the concatenation independently. Production streams its own
  encoding. The runner compares all 32 bytes every time, then SHA-256
  hashes the two ordered raw streams separately, including genesis.
  No stored expected trajectory supplies either evolution.

As a separate cross-check after freezing the implementation, both XB-3
streams matched the ordered digest published in runs/2026-12-26_walk_plasma3.md
at the specified base. That file was read only. The AB runner does not
import or execute walk_plasma3.py. This result covers trajectory and
encoding agreement in the specified sector. It supplies no independent
test of restoration thresholds, period fits or nonuniform dynamics.

## AMBIGUITY LIST

The first two items account for actual local-constructor differences on
deliberately unreachable imports. Item 3 is a shared limitation of both
local screens. The remaining items clarify implementation choices. The
quoted sentences are proposed contract text only. H means B/2^p throughout.

1. **How far to check feedback-off imports** (§4, lines 154–161).
   Replace V with zero at the end of the first true base mode-1 hop.
   Production accepts the altered slice. The reference rejects it.
   Keeping U=H for each step implies V/H drops by 355 each tick, even
   when the transport bin rounds. The phrase “control restrictions”
   leaves this check unspecified.

   Proposed wording — “For both controls require U=H and W=0. In mode 1
   require V=−355 t H on construction, including imports. The unswitched
   probe current and its support impulse remain observable.”

2. **Whether phase-off validates the denominator** (§2.3, §4).
   Relabel the base full tick-one state as mode 2 and set V=0. Its j is
   zero, yet L=4Q²+3217². Production accepts it. The reference rejects it
   because every phase-off D must equal 4Q². Both items 1 and 2 propose
   stronger cheap import checks. Neither changes any trusted trajectory.

   Proposed wording — “In mode 2 require V=jx=jy=0 and L=(4Q²)^t, including
   on import. Passing these checks establishes local consistency only.
   Replay from injection is required to establish reachability.”

3. **Which L inequality governs construction** (§§4–5, lines 158, 185–195).
   At t=1, Q=2^30, set L=2^62+2^44+1. This exceeds the largest legal D
   by one but passes the geometric upper bound. With mode 0, origin
   L·((-1,-1),(-1,1),(1,1),(1,-1)), U=2L² and V=W=I=0 both constructors
   accept this witness. The test demonstrates why a stored root alone
   cannot establish a valid predecessor.

   Proposed wording — “For the generic local screen require L>0,
   bit_length(L)=1+b0 t and (2^18−t)L≤2^(18+b0 t). The tighter product
   bound is a trajectory invariant. At every transition require L'=D L
   with D from that predecessor's kick, without cancellation.”

4. **Meaning of a history and its clocks** (§1, lines 28–41).
   Sampling arbitrary norm-preserving amplitudes would count states outside
   the prescribed family. The word “history” needs an endpoint convention.

   Proposed wording — “A finite history specifies (s,Q,p,mode,T). It starts
   at the unique injection and contains t=0 through T inclusive. The mix
   count always equals t. Sampling may select the tuple and T but may not
   change the injection, parameters or transitions. Count repeated prefixes
   separately from distinct reachable coordinates.”

5. **Arrival indexing, units and the switch** (§2.3–4, §4).
   One symbol j is used near old and new scales. Applying the mode-1
   switch to the measured current would erase real probe motion.

   Proposed wording — “Define j_0=0. For the hop t→t+1, j_(t+1) is the
   arriving flux numerator over B_(t+1). Use rho_(t+1)−f rho_t+
   div j_(t+1)=0 and I_(t+1)=f(I_t+jx_t)−jx_(t+1). Only the field and
   its work use A, which vanishes in mode 1. Read v_(t+1) from the
   unswitched x numerator divided by rho_(t+1). Test Gauss also at t=0.”

6. **Which work increment and which W** (§2.4 and §4, lines 142–149).
   Subtracting unscaled consecutive credit numerators would compare
   different units. West and the work account also share a letter.

   Proposed wording — “Write W_ch for the west channel and W for credit.
   The physical work increment is W'/B'²−W/B²=(W'−f²W)/B'²
   =(fU+U')A_x/B'². It is per site for both axes and can be negative.”

7. **Terminal and angle guard order** (§2.1, §4, §5).
   A stored legal angle can fail the next kick. The inclusive endpoint
   matters because the outer bin is even.

   Proposed wording — “A slice at t=cap is valid to inspect and hash.
   Reject a step if t≥cap. On construction check 2Q|V|≤(Q/128+1)904B.
   Before transport apply the same bound to h in place of V, with old B.
   Equality is legal. A rejection leaves the input unchanged.”

8. **The second-tick velocity uses the first link** (§6, lines 199–203).
   The new rotation preserves the mixed weights. The earlier relative
   phase determines the velocity measured after the next coin.

   Proposed wording — “Index a_k,b_k,c_k,D_k by arrival tick k. For each
   injection v_1=0 and v_2=−b_1 c_1/D_1². This is positive in modes 0
   and 1 and zero in mode 2.”

9. **Scope of the 66,076-bit component guard** (§4, lines 158–160).
   Applying that width to every integer would reject valid U and work
   values before the advertised L cap. B itself is derived and unencoded.

   Proposed wording — “Limit each signed real or imaginary walk numerator
   to 66,076 magnitude bits. Use the distinct bounds for L, U and V and
   the account identities for W and I. The 8,193-byte budget is exclusively
   for the unsigned magnitude of L.”

10. **What a uniform divergence check can detect** (§§2–4).
    A reversed neighbour index can survive a zero-divergence check on
    a uniform grid. The extra isolated seam fixture in the tests has one
    nonuniform sender and a small test multiplier. It is never a walk
    history or part of the differential totals.

    Proposed wording — “Compute each positive flux as forward arrival at
    the head minus reverse arrival at the tail. In divergence subtract the
    fluxes on the edges whose tails lie west and south, wrapping modulo 4.
    A translation reduction may reuse an edge value after establishing
    carrier symmetry. Test indexing separately with unequal edge data.”

## Reproduction and checks

Use the named base with all five new files. Store the bodies as UTF-8
with LF, retaining one final LF. The experiment itself needs the Python
standard library. From the repository root run

    python experiments/rational_phase_walk_differential.py --workers 5 > ab.stdout
    sha256sum ab.stdout
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_rational_phase_walk_differential.py
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_rational_phase_walk_differential.py tests/test_rational_phase_walk.py tests/test_rational_phase_oracle.py tests/test_walk_plasma3.py
    python -m ruff check impl/rational_phase_walk_ref.py experiments/rational_phase_walk_differential.py tests/test_rational_phase_walk_differential.py

I ran the delivered runner with CPython 3.13.5 and five workers. A first
full run used CPython 3.12.16 and eight workers. Its runner differed
only by the absence of the explicit missing-module-path guard and one
local type annotation. Both used the same five pinned inputs. Their raw
stdout matched byte for byte. Process completion order does not change
the ordered result. Tests ran on CPython 3.12.16 with pytest 9.2.0.

The 69 new pytest cases include the published vectors, near-boundary
rounding, terminal rejection, control witnesses, oriented seam geometry,
source drift, individual scalar and component faults, bad edge data, a
root-only fault at tick three and malformed result streams. The combined
targeted run passed all 104 cases. Testing covered the four files listed
above. An early test assumed the first connected D allowed an
exact half-bin boundary in integer V. Its divisibility assertion failed
before exercising the guard. The corrected local fixture uses a zero-bin
denominator with enough powers of two. No registered row, gate or reference
byte changed. Ruff 0.17.8 passed on all three new Python files.

**Static typing caveat.** Mypy 2.5.0 reports two diagnostics in the frozen
reference (lines 66 and 71). It infers a variable-length tuple for a
four-element rotation and needs a type for the empty arrival lists.
The runtime constructor enforces four pairs. I preserved the pre-exposure
source hash. A separate type-checking copy passed mypy on all three files
with these three declarations replacing the corresponding ones. I also
compared its roots with the frozen reference through tick 8 for all 27
preparations. This optional typing change was excluded from both replays.

    Cell = tuple[Pair, ...]
    phases: list[tuple[Pair, ...]] = [origin]
    arrivals: list[list[Pair]] = [[] for _ in SITES]

## Captured deterministic stdout

1,522 bytes. Remove four leading spaces per output line and keep the last LF.

SHA-256 `3c27bf160f9688300068559e6821d7999e86d2d1dd881ceb08a547e5bde817fd`

    sha256 24818334398a800a71745b640e7442fe34abb6a6a585050b235ac0cae160ed2c docs/contracts/CONTRACT_RationalPhaseWalk_v0.1.md
    sha256 6dbd5f2d2b22584ad4a85b1e673eb07e3aecdfbf39bd3e11b3ee4daddc24b314 runs/2026-12-26_walk_plasma3_REGISTRATION.md
    sha256 d8386d4686f44763a20f98e5a9f84e680381c89acec5cef843283c9d9f830723 src/simtheory/contracts/rational_phase_walk.py
    sha256 557ef0970086aa33d24a1f220afce7f532fb9e756c94a0e0302bba9a689485c3 runs/2026-12-26_rational_phase_walk_cleanroom_REGISTRATION.md
    sha256 d4ad1364ededf8af10a42ab104862c352b6ed218eaf6a0208e4894a6eadc5eb2 impl/rational_phase_walk_ref.py
    seed=0x41425f5250573031 schedule_sha256=bc185ae8330615b16ed977390aad6d30b3a971861b1ec5b0c7c382a1c44b428e
    XB-3 histories=27 transitions=27648 state_pairs=27675 beyond_1024=0 max_abs_a=6588398 max_L_bits=65537
    XB-3 gauss_sites=442800 continuity_sites=442368 edge_updates=884736 channel_pairs=1771200 differences=0
    XB-3 production_roots_sha256=33fa3da40e69aa841abe1448cbbf2699ba3688d71762e9f28afc389831f0610d
    XB-3 reference_roots_sha256=33fa3da40e69aa841abe1448cbbf2699ba3688d71762e9f28afc389831f0610d
    seeded histories=270 transitions=37135 state_pairs=37405 beyond_1024=279 max_abs_a=3397143 max_L_bits=65535
    seeded gauss_sites=598480 continuity_sites=594160 edge_updates=1188320 channel_pairs=2393920 differences=0
    seeded production_roots_sha256=9e9f5b54ecc4bf6be88b4f082597c751401117419563aee00f21264b5351b045
    seeded reference_roots_sha256=9e9f5b54ecc4bf6be88b4f082597c751401117419563aee00f21264b5351b045
    AB differential=PASS
