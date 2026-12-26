# BB | Independent replay of RationalPhaseWalk v0.2

**PASS.** Every compared integer and every state root agreed in all 297
histories. All 3,528 transitions completed. No seed, control or tick was
dropped or replaced. The wave and legacy projection digests reproduced
the [published XB-4 digests](2026-12-26_walk_plasma4.md). The eight
items below distinguish choices left open by the two texts from
differences found by deliberately altering imported states.

| Histories | Rows | Steps | State and root pairs | Gauss sites | Continuity sites |
|---|---:|---:|---:|---:|---:|
| XB-4 waves and controls | 12 | 1,632 | 1,644 | 52,608 | 52,224 |
| XB-4 legacy compatibility | 27 | 344 | 371 | 5,936 | 5,504 |
| XB-4 curl and gauge | 2 | 16 | 18 | 288 | 256 |
| Seeded nonuniform | 256 | 1,536 | 1,792 | 41,216 | 35,328 |
| **Total** | **297** | **3,528** | **3,825** | **100,048** | **93,312** |

The 12 wave rows cover m=0,1,2,3 in full, feedback-off and phase-off,
all to t=136. All eight control fields stayed fixed. Each feedback-off
probe carried current at some time. All four phase-off probes remained
silent. The legacy comparison ran to tick 8 with the s=3 base full
row continuing to tick 136. The curl rows each ran to tick 8, including
the signed magnetic impulse. No Gauss or continuity residual was nonzero.

The combined SHA-256 of the 3,825 raw v0.2 roots in each stream was
`27ac8d77e2087633a23e4e262dc49802a3f6e532b56971740876c5e83c634803`.

## Independence and execution order

Brief at `8437c89ee19085b954f6c43b6bc7fe2aa03603f6`. Code and
technical inputs at `cf13eee70c63ff080d4a11c98630e65344330bac`.
I used a scratch subset of the requested checkout. I read the brief,
then AGENTS.md at that base. Administrative project reading supplied no
walk rules. The independent law used only the v0.2 contract and XB-4
registration. I did not use the older law, its clean-room
implementation, tests, run notes or production code to write it.

UTC sequence on 26 December 2026, recorded locally without external timestamping.

1. 13:15:23. I wrote and hashed the new [BB registration](2026-12-26_walk_waves_cleanroom_REGISTRATION.md)
   before any trajectory or test. SHA-256
   `db3e320550fd115406f27fbfbb0d37792713135e286d608daba65f555b6d846f`.
2. 13:16:27. The [reference](../impl/walk_waves_ref.py) was complete
   and hashed. SHA-256
   `b05cf9d606fd6f6ff1f25cb611bc58d992d5d24e085f89d2cb1c0e5e749d39c8`.
   At 13:16:44 I made the files read-only, verified both hashes and
   ran independent worked checks including the 4×4 curl case through
   tick 8. Its genesis and tick-8 roots are in the tests.
3. 13:16:48–49. I first opened the production module
   `src/simtheory/contracts/walk_waves.py` and registered runner
   `experiments/walk_plasma4.py` in the same fetch batch. Both local
   files were written at 13:16:49. This was also the first access to
   AB's note and the XB-4 result. I then read the legacy module, the
   v0.1 contract and the existing targeted tests. All adaptation to the
   actual production interface and legacy output format is outside the
   frozen reference.
4. 13:18:30. The full differential started. It finished at 13:29:53. The driver verifies seven
   inputs by SHA-256, checks imported module locations and repeats
   integrity checks at worker start and before reporting. The complete
   pin list appears in the captured stdout.

Existing repository files edited — **none**. All six paths are additions.
The errata are proposals. No remote branch changes, IBM calls, ledger
changes, or edits to old transcripts, contracts or registrations.

## What the counts mean

One slice comparison includes both constructions at the same tick.
The totals count each stored representative once, including genesis.
Gauss is checked on every slice. Mobile and compensator continuity start
at the first arrival. The control current always means the measured probe.
The signed current applied to the field is zero in feedback-off.

The 100,048 site pairs cover 400,192 complex channel pairs or 800,384
signed amplitude integers. The 93,312 site transitions give 186,624
positive oriented edge updates. Expanding the exact translation orbits
would represent 1,829,456 site slices and 1,796,736 site transitions.
Those larger figures count repeated cells in the same translation class.

- Waves use 32 representatives for each 32×32 box. The driver encloses
  each half-angle square root between integers at scale 2^96. It accepts
  a pulse numerator only when both bounds give the same nearest-even
  value at scale 2^30. A test compares all 12 preparations against
  XB-4's actual launch function and takes three further steps each.
- The legacy rows use explicit 4×4 grids. The reference law received the
  three (q,p) pairs as data after freeze. A third path advances v0.1.
  At every site it must agree with the reference grid. The comparison
  accumulates two-axis signed work and support impulse independently,
  constructs v0.1 bytes, and checks the projected root at every time.
- The two curl trajectories include both gauge choices. Tests check the
  nonidentity loop and cross-multiply the fields, currents and every
  amplitude across gauges at ticks 0 through 8.
- Seeds 0xbb260000 through 0xbb2600ff each run six steps. There are
  128 full meshes and 128 quotients, 86 full-coupling histories and
  85 of each control. The ordered genesis digest is
  `3dce2cded4a967faaf7f55a63f48bbc1a9183a3cf095c4d7fa8c646bd47d4212`.
  The generator first draws both pulse components at each site. Its frame
  pool takes successive quarter turns of (F,0), then of (3F/5,4F/5)
  when 5 divides F or of (5,12) when F=13. No rejection sampling.

## Comparison method

The [driver](../experiments/walk_waves_differential.py) gives both laws
the same immutable preparation data. Each computes its own genesis and
always advances from its own last slice. The reference scatters signed
coin outputs. Production gathers from four neighbours. The reference's
signed tie rule uses absolute values and symmetry. Production uses
floor division. All state and decisions use integers.

Each transition compares unrounded kicks, signed bins, both Gaussian
components of each transport, M and f=2M². Each slice compares geometry,
periodic neighbours, metadata, frames, pulses, t, L, B, all e, v and b
numerators, ordered complex amplitudes, weights, mobile charge, measured
crossings and 32 independently encoded root bytes. Matching t and L
also fixes the amplitude divisor L sqrt(2^t). Diagnostic scans do not
choose any hop. The reference checks the local balances and forms
twice the staggered energy times B² directly as

    T = multiplicity × sum(|e|² + b (4 b − curl e))
    T' − f² T + multiplicity × sum((e' + f e) · j_source) = 0.

Production uses the factored work residual. Both paths check magnetic
updates, field updates, phase circulation, norm and integrated streaming
momentum. The driver also compares Gauss, mobile continuity and
compensator continuity residuals against zero. There is no tolerance.
SHA-256 summaries concatenate raw root bytes in row order, then time
fastest, without delimiters. The two paths have separate streams.
The all-row order is wave, legacy, curl, seeded. Only the v0.2 roots
enter that aggregate. The projection stream is separate.

This test concerns exact finite histories. It does not estimate wave
periods again, replay 1,024-tick XB-3 benchmarks, rerun AA's mutants,
establish reachability of arbitrary imported states, or prove a closed
energy or momentum law.

## AMBIGUITY LIST

Items 2 through 5 include deliberate probes outside the registered
trajectories. The [tests](../tests/test_walk_waves_differential.py)
make these differences reproducible. The reference's public construction
path for trusted histories is Setup.start followed by advance. A bare
Slice is a container. Its audit is a separate call.

1. **Legacy inputs and Cayley sign.** The permitted v0.2 text refers
   to the three v0.1 settings and a single Cayley factor. It does not
   enumerate the pairs or write that numerator. The frozen reference
   requires an external three-pair table for q≠0. The post-freeze driver
   supplies and checks the table. Proposed wording — “The ordered
   profiles are (2^30,17), (2^31,17), (2^30,18). The first is base.
   Require the full 4×4 mesh, F=1, g=(1,0), pulse=(1,−1) at every site.
   Use a=nearest_even(qh/(904B)), Z=(4q²−a²,4qa), M=4q²+a² without
   cancellation. Use the conjugate of Z on reverse crossings.”

2. **Inherited guards.** The legacy link helper in production rejects
   a=q/256+1. The independent formula can still evaluate it. Rescaling
   a legitimate phase-off tick-one L and all amplitude numerators by
   3/2 and the fields by 9/4 keeps the stated bit length, norm and
   physical values. The reference audit accepts this import. Production
   rejects it by its envelope. Proposed wording — “For q≠0 reject
   |a|>q/256. Set b0=2 bit_length(q). Require positive L, bit length
   1+b0 t and (2^18−t)L≤2^(18+b0 t) on construction. Require L'=ML
   on every hop. Keep the v0.2 cap of 136.”

3. **Which checks apply when a slice is imported?** Adding 904B to
   every x angle numerator at curl tick one preserves circulation.
   Production rejects the stored phase immediately. The reference audit
   accepts it and the next kick rejects overflow. Changing just one b,
   or adding and subtracting one between two plaquettes, passes the
   production constructor but fails the reference's flux or circulation
   audit. Reversing the sign of every genesis spinor passes that local
   reference audit but fails production's prescribed injection check.
   Proposed wording — “At t=0 compare every stored integer to the
   prescribed initialization. On all imports require sum b=0, curl v=1420 b
   for modes 0 and 1, and v=0 for mode 2. Check each stored phase bin
   using v and B on construction. Check h again before each hop. At
   t=136 permit inspection and hashing only. Reject a failed transition
   atomically. Establish reachability separately by replay.”

4. **Uniform control imports.** Both pinned production constructors
   accept AB's two unreachable witnesses in the corresponding encodings.
   In feedback-off, setting V=0 just after tick one discards a real kick.
   In phase-off, relabelling a full first step and zeroing V retains
   L=4q²+3217². Both altered roots differ from trusted replay. Proposed
   wording — “For q≠0 put P=B/2^p. Both controls require e=(P,−P),
   b=0 and projected W=0. Feedback-off requires v=(−355tP,355tP).
   Phase-off requires v=j=(0,0) and L=(4q²)^t at every site, including
   import.” The [separate errata](../docs/contracts/ERRATA_RationalPhaseWalk_v0.1-v0.2.md)
   give both v0.1 and v0.2 amendments.

5. **Scope of constant fields.** A nonuniform x pulse with curl
   changes E on the first step in both controls even with zero probe
   flux. Proposed wording — “The registered longitudinal controls keep
   E fixed. General q=0 controls retain both curls, L=F(DF²)^t and
   all frame factors. Mode 1 disconnects only the current source.
   Mode 2 suppresses only the kick. Do not impose the uniform field
   or compatibility denominator on these slices.”

6. **Exact representation for scoring.** The registration permits
   translation reduction, yet roots bind that choice. The checkerboard
   parity and unreduced identity frame also matter. Proposed wording —
   “For the 12 scored waves use Mesh(32,32,1), p=44, s=3, F=1, q=0,
   identity frames and pulse[r]=(w_r,−w_(r−1)). For the separate curl
   cases use Mesh(4,4,0), p=14, s=3, mode=0, q=0 and pulse[0]=(1,0)
   with all others zero. Use F=1 for the plain run. For F=5 use
   (3,4) where x+y is odd and (5,0) where even.”

7. **Arrival units, compensation and multiplicity.** Divergence can
   vanish identically on a uniform example even with wrong indexing.
   Proposed wording — “Set j_0=0. At arrival t+1 use B' units for j,
   the forward weight at the head minus reverse weight at the tail,
   multiplied by C. In mode 1 set R_c=s²B/64−R and j_c=−j. Else both
   are zero. Require R'_c−f R_c+div j_c=0. Apply j+j_c to the field
   and to work, while retaining j for diagnostics and impulse. Use W
   copies per diagonal representative only in extensive sums.”

8. **Projection and stream framing.** The v0.2 root is independent of
   the older passive accounts. Proposed wording — “Encode each negative
   flag as byte 1 for x<0 and 0 otherwise. Zero occupies five zero
   bytes. Hash 1,644 raw v0.2 wave roots in (m,mode,t) order, t fastest,
   including genesis. Keep compatibility projections in a separate
   stream ordered by profile, s, mode, t. At the origin start W=I=0.
   Accumulate W'=f²W+(f e+e')·j_source/2 and I'=f(I+jx)−jx' with
   the arrival current as source after switching. Serialize the origin
   under v0.1 §5 using U=ex and V=vx. Do not encode W or I in v0.2.”

## Reproduction and checks

Use Python 3.11+ in the specified checkout. Write the six bodies in
UTF-8 with LF, keeping the last LF. No new runtime dependency is needed.
Use pytest for tests. From the repository root run

    export PYTHONPATH=src
    python experiments/walk_waves_differential.py > bb.stdout
    sha256sum bb.stdout
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_waves_differential.py
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_waves_differential.py tests/test_walk_waves.py tests/test_walk_plasma4.py tests/test_wave_oracle.py
    python -m ruff check impl/walk_waves_ref.py experiments/walk_waves_differential.py tests/test_walk_waves_differential.py

I used CPython 3.12.16, six workers for the full run, pytest 9.2.0 and
Ruff 0.16.9. Worker count affects elapsed time. The parent collects in
input order. Each error identifies the first affected step for that
history. No result is emitted as a pass if any job fails.

The [75 BB cases](../tests/test_walk_waves_differential.py) passed.
The four-file targeted suite passed all 111 cases. Ruff passed on the
three new Python files. Tests cover the worked vectors, bin limits and
ties, malformed inputs, a trusted terminal rejection, seam orientation,
locality, quotient expansion, the curl loop and frames, registration
and module checks, legacy projection, control import witnesses, and
deliberate field, amplitude, cache, work, residual, link and root faults.
An initial test run with plugin autoload produced an unrelated AnyIO
deprecation warning. I disabled external plugin autoload for the final
targeted runs. The scope was the four files listed above.

**Static typing.** Running mypy 2.4.1 on all three new files with
MYPYPATH=src and --explicit-package-bases produces two diagnostics in
the frozen reference. At line 310 it cannot exclude an unset M. At
line 332 it infers None entries from the temporary scatter buffer.
Every legal mesh is nonempty and each directional translation is a
permutation. Invalid layouts fail the audit. I preserved the exact
pre-exposure file. In a separate scratch copy I added a guard for M
being None, typed the buffer as list[list[Pair | None]], and unpacked
each row into four pairs with an explicit missing-slot check before
returning a Spin. The three files passed mypy with that shadow file.
For all 297 setups the scratch copy agreed with the frozen reference
on roots through tick two and on both sets of currents. No scratch
variant entered the registered comparison.

## Captured stdout

2577 bytes. SHA-256
`de7c43e895b3cce42de52be8b0ff9e44a9a580edd70c56b38e8c464cda9ae8bd`.
Remove the four leading spaces on each line below and retain the final LF.

    sha256 7b3f25ac4424489626f7305d812eece175882c23c189a5f7ed25eaff6206440a docs/contracts/CONTRACT_RationalPhaseWalk_v0.2.md
    sha256 236d07dd3773705d4c0ee3762cf007e9aa4d5c97d6a4032a42b6cf4f4166059c runs/2026-12-26_walk_plasma4_REGISTRATION.md
    sha256 fbd2dcc403f0439632b7a2d155826f0445d0e1ac36bc85461b52d3bad133bf03 src/simtheory/contracts/walk_waves.py
    sha256 d8386d4686f44763a20f98e5a9f84e680381c89acec5cef843283c9d9f830723 src/simtheory/contracts/rational_phase_walk.py
    sha256 d6e00bc5d967e4bcce9fd429e95611ba8c5df8ad45fa6d16a6b944cd8aab7ef0 experiments/walk_plasma4.py
    sha256 db3e320550fd115406f27fbfbb0d37792713135e286d608daba65f555b6d846f runs/2026-12-26_walk_waves_cleanroom_REGISTRATION.md
    sha256 b05cf9d606fd6f6ff1f25cb611bc58d992d5d24e085f89d2cb1c0e5e749d39c8 impl/walk_waves_ref.py
    first_seed=0xbb260000
    wave histories=12 transitions=1632 slices=1644 gauss_sites=52608 continuity_sites=52224 channel_pairs=210432 oriented_edges=104448 differences=0
    wave reference_roots_sha256=94d0eb348bddcc305d2491ecdb70dc2fc081f2f7c57fad15ccb8c1be3e076506
    wave production_roots_sha256=94d0eb348bddcc305d2491ecdb70dc2fc081f2f7c57fad15ccb8c1be3e076506
    legacy projected_roots_sha256=68c15d81aafad58968b254966494a2be9473cdd24542902d933858bbd8ccc055
    legacy histories=27 transitions=344 slices=371 gauss_sites=5936 continuity_sites=5504 channel_pairs=23744 oriented_edges=11008 differences=0
    legacy reference_roots_sha256=5057939f0ebac677270b78d991a76ecdce5ad29b0f6f29c1ad3f30c665bc0229
    legacy production_roots_sha256=5057939f0ebac677270b78d991a76ecdce5ad29b0f6f29c1ad3f30c665bc0229
    curl histories=2 transitions=16 slices=18 gauss_sites=288 continuity_sites=256 channel_pairs=1152 oriented_edges=512 differences=0
    curl reference_roots_sha256=dea04f4c8808b3cce0cc50364736736535ec693017ab1d3bf1fd8c325e657b9e
    curl production_roots_sha256=dea04f4c8808b3cce0cc50364736736535ec693017ab1d3bf1fd8c325e657b9e
    seeded histories=256 transitions=1536 slices=1792 gauss_sites=41216 continuity_sites=35328 channel_pairs=164864 oriented_edges=70656 differences=0
    seeded reference_roots_sha256=a23105afc11370147c6f26e1dc954a7c2343a0d218dcc953c3d679cd830c30ba
    seeded production_roots_sha256=a23105afc11370147c6f26e1dc954a7c2343a0d218dcc953c3d679cd830c30ba
    all histories=297 transitions=3528 slices=3825 gauss_sites=100048 continuity_sites=93312 channel_pairs=400192 oriented_edges=186624 differences=0
    all reference_roots_sha256=27ac8d77e2087633a23e4e262dc49802a3f6e532b56971740876c5e83c634803
    all production_roots_sha256=27ac8d77e2087633a23e4e262dc49802a3f6e532b56971740876c5e83c634803
    BB differential=PASS
