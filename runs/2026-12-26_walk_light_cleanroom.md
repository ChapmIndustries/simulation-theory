# CB | Independent replay of RationalPhaseWalk v0.3

**PASS.** The two implementations agreed on every compared field
and all 3,766 snapshot roots. Every scheduled history finished. No
first divergent tick or field occurred. The controls passed, and
each path reproduced the published XB-5 digest. The two complete
runs also emitted byte-identical stdout. The separate import probes
below show why a valid-looking snapshot still needs a replay check.

The SHA-256 of all raw CB roots on each path is
`3ec3747e3c466b8cad94b78d09040ec25f2d6ecc5b4808ce62c350a7a569fff2`.

| History family | Histories | Transitions | Snapshot pairs | Stored site pairs | Site transitions |
|---|---:|---:|---:|---:|---:|
| Standing waves and controls | 18 | 1,440 | 1,458 | 31,104 | 30,720 |
| Driven below and above cutoff | 4 | 512 | 516 | 12,384 | 12,288 |
| Seeded, including drives | 256 | 1,536 | 1,792 | 52,920 | 45,360 |
| **Total** | **278** | **3,488** | **3,766** | **96,408** | **88,368** |

One pair is the reference and production at the same tick. The counts
include initialization in the snapshot column. They count each stored
representative once. The comparison spans 385,632 complex channel pairs,
771,264 signed amplitude integers per path, and 176,736 directed positive
link updates. Lifting the stripes would give 1,092,272 physical site
slices and 1,065,696 site transitions, many repeated by symmetry.

## What was frozen and when

CB brief at 36ec8964078c90bcf5c051f17479006ccdca2b52. Technical
base 8f21374b8721f297a7c716db4b16cdb37585a63c. I used a scratch
subset of this commit and read AGENTS.md first. Administrative
project material supplied no rules for the walk. The only technical
inputs to [the reference](../impl/walk_light_ref.py) were the
[v0.3 text](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.3.md)
and [XB-5 registration](2026-12-26_walk_light5_REGISTRATION.md).

Local UTC sequence on 26 December 2026, without external timestamping.

1. By 17:16:02 I had hashed the completed reference and made it
   read-only. Its SHA-256 is
   `52a8df88918393a678cc7b4ccf9bd01d28d3fceec4fad3460dd3bcc51f6faf67`.
2. At 17:16:05 I first obtained the production walk_light.py, together
   with the BB note. The supporting laws, launcher, worked tests
   and XB-5 result followed. The published history digest was known
   when I registered this replication. The independent law stayed
   byte-for-byte frozen.
3. At 17:17:02 I froze the [CB registration](2026-12-26_walk_light_cleanroom_REGISTRATION.md)
   and checked all seven input hashes. Its own SHA-256 is
   `b37f6d7c49248f78c5ba3866dbd44108376e3b433c2949ce46ce44135bdee2e2`.
   The first smoke checks began at 17:18:39, including two seeded
   histories, one standing launch and a driven input. No simulation,
   test or fault injection preceded registration.
4. The first full run started at 17:18:53 and ended at 17:39:42.
   The delivered driver started at 17:22:15 and finished by 17:42:09.
   The runs overlapped in separate working trees. The second driver
   adds type information, clearer error reporting and redundant
   failure guards. It uses the same registration, seeds, transitions,
   checks and digest ordering. Both exited zero. I compared stdout
   byte for byte. An earlier shell timing wrapper failed before
   starting Python and produced no data.

Existing repository files edited — **none**. The six delivered paths
are additions. The contract and the old registrations and transcripts
are unchanged. No remote repository edit, IBM submission or ledger
operation was made.

## How to reproduce

Use a Linux checkout at the specified code base with LF line endings
and the six bodies saved as UTF-8, each retaining its final LF. Python
3.11+ suffices for the standard library runner. Run these commands
from the repository root.

    export PYTHONPATH=src
    python3 -B experiments/walk_light_differential.py > cb.stdout
    sha256sum cb.stdout
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -p no:cacheprovider -q tests/test_walk_light_differential.py
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -p no:cacheprovider -q tests/test_walk_light*.py
    ruff check --no-cache impl/walk_light_ref.py experiments/walk_light_differential.py tests/test_walk_light_differential.py

The [driver](../experiments/walk_light_differential.py) checks the
registration and seven inputs, verifies imported module paths and the
XB-5 schedule, runs the checks again in each worker, and verifies
integrity before reporting. I used CPython 3.12.16 with nine workers.
Job completion order does not affect the transcript.

## What the two calculations share

The reference visits positive links and scatters the two oppositely
directed coin outputs. It also scatters each magnetic plaquette onto
its four boundaries. Production gathers arrivals from neighbors and
evaluates the dual curl by site. Each implementation constructs its
own initial state, advances only its own previous state, and serializes
each snapshot independently. They share the prescribed input values
and both use standard Python integer arithmetic and hashlib. Every
hop depends only on the local stencil. Global checks never select a hop.

The reference computes the signed nearest-even bin with absolute
values, applies all twelve ternary factors and transports in a fixed
rational frame. It checks each kick, both curls, circulation, charge,
Gauss, continuity, total norm, magnetic flux and summed crossings.
In both paths each slice's direct staggered field energy and the two
cumulative work numerators must satisfy

    energy + work + external = copies (B/2^p)^2 sum_stored |pulse|².

The driver checks the geometry, neighbor table, inputs, integer clock,
amplitude and field scales, spinors, link fields, magnetic field,
mobile charge, measured current, work, external and energy directly.
It then compares the 32 raw bytes of each snapshot root. A field
failure names the first unequal entry in comparison order, including
nested indices and the history and tick. Very large scalar diagnostics
use the bit length and SHA-256 of the signed integer encoding. A
failed row cannot be scored as passing. Other rows continue.

### Preparing all XB-5 inputs

The driver independently encloses pi by Machin's identity, with the
first 40 alternating terms for atan(1/5) and atan(1/239) and their
next terms bounding the remainders. It reduces each cosine argument
to [0,pi], rounds the lower argument down at 128 fractional bits,
and uses the cosine series through degree 48. The degree-49 Taylor
remainder is bounded by x^50/50!. The interval also covers the
argument error by |cos'|<=1 and outward rounding of the center.
Sines use the complementary angle. Each full linear combination
must give a unique nearest-even integer across its enclosure.

These inputs are compared with XB-5's actual launch arrays and
arrival sheets. All standing rows use 80 transitions, both s values,
the three (W,m) pairs and all modes. The four driven rows start cold
and use 128 arrivals each. The control checks compare electric and
magnetic fields directly and track measured current separately from
the feedback switch. The driver also checks transverse polarization
and uniform charge at every XB-5 slice.

### Seeded family

Use the exact generator and draw order in the registration. Each seed
has six nonzero drive arrays. The 1,536 arrays are all distinct. The
plaquette differences preserve zero divergence with arbitrary winding
offsets. Pulse, frame, drive and rectangular aspect ratio vary.
The seeded genesis SHA-256 is
`62dfab9ee40c651f4972b3801a20ea608c1d10d64826c34058e286195a007942`.

The random drives have a separate input fingerprint. Concatenate
the v0.3 encodings of their integers in seed, tick, stored site,
x then y order without headers or separators. The SHA-256 is
`503c1eb80e4ea7c141b32191d82ebfe202ca7d09d1ff5eafbcd3fc030b610b35`.

| Quantity | Values in order | Counts |
|---|---|---|
| Layout | full mesh, stripe | 128, 128 |
| Mode | full, feedback off, phase off | 86, 85, 85 |
| s | 1, 2, 3 | 87, 85, 84 |
| p | 20, 24, 32, 44, 64 | 46, 68, 55, 48, 39 |
| F | 1, 5, 13, 65, 65535 | 54, 45, 45, 59, 53 |
| Mesh | 4×4, 4×8, 8×4, 8×8, 12×4, 12×8 | 10, 33, 15, 21, 25, 24 |
| Stripe W | 4, 8, 12 | 39, 52, 37 |

### Reading the digests

CB hashes the raw roots for each implementation separately in order
of family, history and time, with time fastest. For the independent
check against [the published XB-5 stream](2026-12-26_walk_light5.md)
the driver instead interleaves modes inside each standing tick, then
hashes each triple and each drive separately. It hashes those ten
raw digests in registration order. These conventions give different
summary values for the same underlying snapshots.

This work tests exact agreement for finite histories. It does not
refit the spectra, rerun BA's separate mutation or legacy experiments,
establish that arbitrary imports are reachable, or test a closed
matter-plus-field Hamiltonian. The field balance includes the drive
and the support can exchange momentum.

## Ambiguity list and proposed wording

The [errata proposal](../docs/contracts/ERRATA_RationalPhaseWalk_v0.3.md)
gives full insertions for the following interpretation choices. No
proposed wording entered the frozen reference.

1. **Setup boundary.** The text names a v0.2 type without its field
   order. I used a separate input record and mapped it after freeze.
   Suggested text — “Use Setup(Mesh(W,H,0),p,s,mode,frames,F,pulse,q=0).
   Arrays are tuples of plain integer pairs in x-fastest order.”
2. **Compression boundary.** Genesis and step take different shapes.
   Suggested text — “Supply W H pulse and frame pairs even for a
   stripe. Validate their lift before retaining y=0. Require exactly
   W pairs per stripe drive and W H otherwise. None means all zeros.”
3. **Which current and when.** The launch has no incoming transition.
   The phrase “applied current” can suggest that every walk current
   has vanishing divergence. Seed 0xcb260000 at t=2 disproves that
   reading. Suggested text — “Set j_0=0. Only S must be divergence
   free. Use measured j' in B' units for continuity, with applied
   walk current zero in mode 1. S first enters e' and external'.”
4. **Range checks.** Pulse admissibility alone cannot guarantee a
   valid kick. Suggested text — “Compare the rounded bin, inclusive
   at ±265720, before every hop. Check v on validated import. The
   last allowed arrival is 136. Reject the next call atomically.”
5. **Imported work and phase.** Production accepts two altered cold
   feedback-off snapshots at t=1. One moves one integer unit from
   external to work. The other sets v=(B,0) everywhere. Each passes
   local checks and changes the root. No incoming sheet could give
   either altered account or kick. Suggested text — “Verify each
   account by replay. In mode 1 work is always zero. Treat slice
   validation as necessary for replay, insufficient for reachability.”
6. **Constructed containers.** For v=(904B,0) on that same slice,
   production rejects import. The reference's local check accepts
   the container and the next kick rejects it. Suggested text —
   “Use start and step for trusted construction. Do not interpret
   direct field assignment or a local balance audit as an importer.”
7. **Wire conventions and hand units.** Suggested text — “A negative
   sign byte is 1, otherwise 0. Zero is five zero bytes. Each stored
   site contributes 17 integers after the 12-integer header. One
   pulse unit means numerator 1. Distinguish h from f h.”
8. **Exact representation and aggregation.** Identity frames may be
   represented at several denominators. The roots distinguish them.
   Suggested text — “Use F=1, stripe=1 for XB-5. Hash binary roots
   including genesis, mode fastest within standing triples, and then
   the ten component digests as specified in the errata.” The original
   run note supplies this grouping after the two clean-room inputs.

## Verification

All 54 new tests passed separately. All 73 cases in the three-file
walk_light suite passed with pytest 9.2.0. The other two test files
were test_walk_light.py and test_walk_light_oracle.py. Ruff 0.17.8
passed lint on all three new Python files. This was a targeted suite.

The [tests](../tests/test_walk_light_differential.py) exercise both
hand calculations, exact signed ties and endpoints, invalid inputs
and atomic rejection, nonidentity lifts in three modes, locality
across both seams, a real 136-step path followed by rejected step
137, every registered XB-5 preparation and sheet, the seeded matrix,
pins and digest order. Deliberate faults cover fields and caches,
a channel, a wrong root, an exception, a wrong drive, incomplete
results, frame and neighbor data, a boolean clock and a corrupted
stream. Imported-slice probes are outside the registered histories.

Mypy 2.5.0 with MYPYPATH=src and --explicit-package-bases reports one
var-annotated diagnostic in the frozen reference at line 163. The
coin buffer starts with `out = []`. A scratch-only shadow replacing
that line with `out: list[Pair] = []` gave zero diagnostics on all
three files. The coin's compiled instructions, constants and variable
and identifier tables matched. No shadow file entered either run.
The reference remains exactly as hashed before exposure.

## Captured stdout

2,578 bytes with SHA-256
`ee6c97cc534e433db1a10ac257626144cbbbd0ee6d758002d5264435504d926f`.
Remove four leading spaces per output line and retain the final LF.

    sha256 b37f6d7c49248f78c5ba3866dbd44108376e3b433c2949ce46ce44135bdee2e2 runs/2026-12-26_walk_light_cleanroom_REGISTRATION.md
    sha256 150ba557d82bf512b6b4425188083d6978dcc6ef9e909286959e22f44807cf62 docs/contracts/CONTRACT_RationalPhaseWalk_v0.3.md
    sha256 16f33bc642babcf6a574c71e23fb34caf39d2b4e76bd8bba5f1155a61abd650a runs/2026-12-26_walk_light5_REGISTRATION.md
    sha256 52a8df88918393a678cc7b4ccf9bd01d28d3fceec4fad3460dd3bcc51f6faf67 impl/walk_light_ref.py
    sha256 8924a359491c3de5259b22de460d95bde74edd3e0cc785a48879a3934edfeac4 src/simtheory/contracts/walk_light.py
    sha256 fbd2dcc403f0439632b7a2d155826f0445d0e1ac36bc85461b52d3bad133bf03 src/simtheory/contracts/walk_waves.py
    sha256 d8386d4686f44763a20f98e5a9f84e680381c89acec5cef843283c9d9f830723 src/simtheory/contracts/rational_phase_walk.py
    sha256 f6b2e6a1a9720137979c313b3e75d8b61e8ec122d7acc03a98e6893baa605f56 experiments/walk_light5.py
    first_seed=0xcb260000 last_seed=0xcb2600ff
    seeded genesis_sha256=62dfab9ee40c651f4972b3801a20ea608c1d10d64826c34058e286195a007942
    standing histories=18 transitions=1440 slices=1458 gauss_sites=31104 continuity_sites=30720 channel_pairs=124416 oriented_edges=61440 differences=0
    standing reference_roots_sha256=10f4fb873343425c7aba9993d7f7933daa5f7a2687f13d1306b5c3b09cc212e2
    standing production_roots_sha256=10f4fb873343425c7aba9993d7f7933daa5f7a2687f13d1306b5c3b09cc212e2
    driven histories=4 transitions=512 slices=516 gauss_sites=12384 continuity_sites=12288 channel_pairs=49536 oriented_edges=24576 differences=0
    driven reference_roots_sha256=a57e777a3dcac1a48ab8ea69901e1b143222ecde30997c0ae484b353c326924e
    driven production_roots_sha256=a57e777a3dcac1a48ab8ea69901e1b143222ecde30997c0ae484b353c326924e
    seeded histories=256 transitions=1536 slices=1792 gauss_sites=52920 continuity_sites=45360 channel_pairs=211680 oriented_edges=90720 differences=0
    seeded reference_roots_sha256=d92acc88a25eaf59e9a377d670235578e1bb3ff283657f9dd8517ba03f4d3fc9
    seeded production_roots_sha256=d92acc88a25eaf59e9a377d670235578e1bb3ff283657f9dd8517ba03f4d3fc9
    all histories=278 transitions=3488 slices=3766 gauss_sites=96408 continuity_sites=88368 channel_pairs=385632 oriented_edges=176736 differences=0
    all reference_roots_sha256=3ec3747e3c466b8cad94b78d09040ec25f2d6ecc5b4808ce62c350a7a569fff2
    all production_roots_sha256=3ec3747e3c466b8cad94b78d09040ec25f2d6ecc5b4808ce62c350a7a569fff2
    XB-5 reference_roots_sha256=2ab98e4442bc542e0d2cf2a918cf630da8bca0d2786e5d40e3dc4c85b9ddac55
    XB-5 production_roots_sha256=2ab98e4442bc542e0d2cf2a918cf630da8bca0d2786e5d40e3dc4c85b9ddac55
    CB differential=PASS
