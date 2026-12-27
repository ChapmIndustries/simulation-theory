# XB-4 | A standing wave follows the dispersion of the rational walk

AA · 2026-12-26 · Local exact-integer experiment · 32 by 32 periodic box

**PASS.** Does an electric field swing faster when its stripes get
closer together? First picture a flat field. Every cell starts with
the same push. One complete cycle takes about 37.5 steps. Fit one
wave across the grid and the swing takes a little longer, about 37.8
steps. Fit two waves or three and it takes only 35.9 or 29.0 steps.
The stripes pulse in place. All four times passed the 0.4% test. The
field and the flow of charge also matched the predicted patterns. In
eight more trials we broke one connection at a time. The field
stayed fixed in all eight.

[Contract](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.2.md) ·
[Registration](2026-12-26_walk_plasma4_REGISTRATION.md) ·
[Runner](../experiments/walk_plasma4.py) ·
[Mutations](../experiments/walk_plasma4_mutants.py) ·
[Uniform predecessor](2026-12-26_walk_plasma3.md)

## Prediction and measurement

Use k=2πm/32 along r=x-y. The physical lattice wavevector is (k,-k).
The table compares the slow root with the measured mean time in ticks
between successive maxima located by the preregistered filter. The
relative error column uses the unrounded ideal period as denominator.
Angular frequencies are in radians per tick, computed as 2π/period
for display. Decisions used exact ratios against **both** endpoints.

| m | Predicted ticks | Measured ticks | Error | Predicted ω | Measured ω | Crossings | Gate |
|---|---:|---:|---:|---:|---:|---:|---|
| 0 | 37.502–37.503 | 37.499979130 | −0.00751% | 0.16753912 | 0.16755170 | 3 | PASS |
| 1 | 37.800–37.801 | 37.799956551 | −0.00063% | 0.16622097 | 0.16622202 | 3 | PASS |
| 2 | 35.932–35.933 | 35.931893283 | −0.00148% | 0.17486115 | 0.17486374 | 3 | PASS |
| 3 | 28.960–28.961 | 28.960940977 | +0.00043% | 0.21695469 | 0.21695377 | 4 | PASS |

The table asks two different questions. Did the measured time fall
inside the narrow range calculated for an ideal wave? Only the
pattern with three repeats (m=3) did. The other three times came in
just below their ranges. Did each time come within 0.4% of both ends
of its range, as the plan required? All four did. Write P1 for the
time with one repeat, P2 for two and P3 for three. P0 is the time
for the flat field. The periods ranked exactly as predicted, P1 > P0
> P2 > P3. Each estimate uses only two or three complete intervals
between peaks. The differences are deterministic. Extra digits let a
reader compare runs and give no estimate of statistical precision.

For a post-run diagnostic, I applied the identical estimator to the
registered analytic space-time series. It returned 37.500066820,
37.800000892, 35.931956961 and 28.960910025 ticks in m order. Each
measured value differs from this readout by less than 0.00009 tick.
Thus the estimator on a finite two-branch trace already accounts for
most of the displacement from the pole periods. This check changes
no gate and cannot separate finite pulse from phase rounding.

For C=cos k, g=355/904 and n=9/64, let A=gn(1+C)/2. The coin and
feedback give cos ω± = (C ± sqrt(2-C²-A))/2. In particular the
free slow sideband Ω=acos(C/√2)-π/4 has group velocity
sin k/sqrt(2-C²). The restoring branch initially bends down and
then up. A positive constant multiplying k² added to the uniform
squared frequency would miss the first change. The registered
derivation keeps the fast branch and the fixed charge offset.

| m | Free dΩ/dk | Coupled dω+/dk | Fast ω− | Static fraction | E relative RMS bound | J relative RMS bound |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 1.556794 | 0 | 0.00941% | 0.04776% |
| 1 | 0.191481 | −0.001749 | 1.576228 | 0.013321 | 0.04859% | 0.07928% |
| 2 | 0.357407 | 0.113534 | 1.631705 | 0.179086 | 0.02405% | 0.10023% |
| 3 | 0.485653 | 0.317971 | 1.716398 | 0.529034 | 0.00878% | 0.09647% |

The velocities are derivatives of the dispersion in r per tick.
These standing waves measure periods. Packet velocities were not
measured. The RMS entries round outward from the integer bounds.
Both gates allow 5% RMS. Each compares all 4,352 samples of its
series over 32 representatives and 136 arrival times, with no
filtering. The positive and negative lobes therefore have to stay
in place. A traveling wave at the right frequency would still have
to pass both spatial comparisons.

The fixed charge keeps a static fraction 2(1-C)²/[2(1-C)²+A] of
the initial mode in the tangent solution. At m=3 this exceeds
half the initial signal. Timing the raw sign changes would risk
missing the oscillation. The centered difference cancels that offset,
and the symmetric filter reduces the fast coin beat. Neither uses a
predicted frequency. The raw space-time check still includes both.

## Controls and exact identities

The field can steer the walk, and the moving charge can change the
field in return. We broke that loop in two ways. First we let the
field steer the walk but cancelled the current’s effect on the
field. Charge still flowed in all four patterns. An equal and
opposite current and a compensating charge kept Gauss’s law exact.
Then we switched off the field’s effect on the walk’s phase. In
those four trials the measured current was zero at every site and
tick. The field stayed exactly fixed in all 137 snapshots of each
control. Neither control reproduced the current history of its fully
connected run. The timing filter found no crossings. All eight
controls passed by showing no restoring oscillation.

The main histories are longitudinal. A separate 4 by 4 pulse
produced opposite magnetic values of magnitude 2^-16, a nontrivial
plaquette product and eight steps of exact checkerboard gauge
covariance. An [independent scatter test](../tests/test_wave_oracle.py)
used rational arithmetic on an asymmetric 8 by 4 box with five gauge
frames in all three modes. It checked direct staggered energy plus
signed work, phases, crossing charges, spinors and fields over five
steps. A separate test compared the representative calculation with
all 1,024 sites of the m=3 box for four steps.

Total mobile charge, norm, local continuity, Gauss and the stated
work balance held exactly. The prescribed coin can exchange momentum
with its support. There is no closed walker-plus-field energy or
recoil claim. This is a finite coherent diagonal-wave result. It
does not establish isotropy, thermal Bohm–Gross physics, convergence
to a continuum law or transverse plasma-wave dispersion.

## Compatibility, cost and reproduction

The new m=0 row uses the same 12-digit link representation as the
waves. Its pulse and timing rule differ from XB-3. The separate
compatibility path uses the original Cayley encoding and the new
2D update on an explicit grid. All 371 compared slices matched,
including the projection onto the old root format. This covers all
27 original preparations through tick 8 and the s=3 base full
preparation through tick 136. The unmodified XB-3 runner independently
passed 27 histories of 1,024 ticks and 27,675 replay comparisons.

D has 438 bits and each final L has 59,494 bits, 7,437 bytes of
unsigned magnitude. This is L alone. The full 2D law costs much
more than the quotient used here. The roots stream contains 1,644
ordered 32-byte roots, with time fastest.

Base fb12df0a005284cd353db5a992cd7148b448b2d1. Existing files edited
**none**. All nine delivered files are additions. No IBM submission,
remote commit, chain admission or change to any old registration,
contract or transcript. The local registration was written, hashed
and made read-only before the first trajectory or test. This records
local ordering only. It is not a public timestamp.

Run at repository root. Use a clean Python environment with the
repository CI requirements for tests, lint and typing. The runners
need only the standard library and project code. Use LF for source
and redirected stdout.

    export PYTHONPATH=src
    python experiments/walk_plasma4.py > XB4.stdout
    python experiments/walk_plasma3.py > XB3.stdout
    python experiments/walk_plasma4_mutants.py > XB4-mutants.stdout
    sha256sum XB4.stdout XB3.stdout XB4-mutants.stdout
    python -m pytest -q tests/test_walk_waves.py tests/test_wave_oracle.py tests/test_walk_plasma4.py
    ruff check src tests experiments
    mypy src
    MYPYPATH=src mypy --explicit-package-bases src/simtheory/contracts/walk_waves.py experiments/walk_plasma4*.py tests/test_walk_waves.py tests/test_wave_oracle.py tests/test_walk_plasma4.py

The runner checks the registration and the simulation gates. The
external XB-3 stdout comparison and separate mutant script also
have to pass for the overall verdict.

| Record | Bytes | SHA-256 |
|---|---:|---|
| Registration | 8802 | 236d07dd3773705d4c0ee3762cf007e9aa4d5c97d6a4032a42b6cf4f4166059c |
| XB4.stdout | 1089 | e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057 |
| XB3.stdout | 2590 | 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce |
| XB4-mutants.stdout | 2291 | 1647cc5dd5cadf0657d4d7223230415b43da4a7124052eda32997c111fae84d5 |

XB-4 reproduced all stdout bytes on a second execution. Between
executions I made the fixed general denominator explicit before
the edge loop, added per-step unrounded kick and circulation checks,
and simplified the exact gauge comparison to a multiplication.
The registration, parameters, measurement rules, observed periods
and state-root stream were unchanged. Mutant hashes below refer to
the delivered source.

## Verification

On CPython 3.12.16 with the repository CI lock, all 36 AA tests and
35 XB-3 tests passed together. This includes a post-run regression
fixture for the projected root stream. The pre-run predictions are
certified separately by bounding cosines and checking all four
dispersion brackets and the fixed pulse coefficients. Ruff 0.16.9
passed over src, tests and experiments. Mypy 2.4.1 passed over all
68 source modules and in a separate check of all six AA Python files.

The focused 71-test run covered all 245 executable statements of
the new contract. The wider check used the pinned source snapshot
and the 162 test modules in five pytest groups. I stopped a preliminary
coverage invocation after finding that the system program named go
was a board game. I used the checksum-verified Go 1.24.13 compiler
for the grouped suite. The optional four-chain Go replication passed.

The first quiz browser invocation failed because Playwright had no
browser executable. All six unchanged quiz tests passed in a rerun
with Chromium 158, including the check of 132 choices. For the two
archive tests I loaded the original signed commits, relevant trees
and 43 blobs into an isolated Git object store and checked their
exact Git identities. All seven documentation checks passed. No
test or fixture from the base was changed.

Optional simulator tests used the CI versions of Qiskit, Aer,
Runtime and the QASM importer offline (170 passed, eight expected
failures). Taking one result per pytest case across the five groups
and these follow-ups gives 4,070 passed, four opt-in skips and ten
existing expected failures. No unexpected failures remained. The
four skips require IA_FULL=1 for degree-four closure comparisons,
including 64 by 64 cases documented at about 8 GiB. The expected
failures are existing hardware-record checks in the IBM read-only,
QRG6 and record-threat suites. None belongs to the wave experiment.

## XB-4 stdout

Errors are upper bounds in parts per trillion of reference squared
power. The period display truncates to nine places. A control's
gate passes when restoration fails in the specified way.

    XB-4 registration_sha256=236d07dd3773705d4c0ee3762cf007e9aa4d5c97d6a4032a42b6cf4f4166059c
    curl_gauge=PASS legacy_slices=371 legacy_roots_sha256=68c15d81aafad58968b254966494a2be9473cdd24542902d933858bbd8ccc055
    m mode crossings ticks e_ppt j_ppt constant active restored L_bits gate
    0 full 3 37.499979130 8845 228043 0 1 1 59494 PASS
    0 feedback-off 0 - 3070565301024 323406071388800 1 1 0 59494 PASS
    0 phase-off 0 - 3070565301024 1000000000001 1 0 0 59494 PASS
    1 full 3 37.799956551 236040 628470 0 1 1 59494 PASS
    1 feedback-off 0 - 3055764706771 83587894276962 1 1 0 59494 PASS
    1 phase-off 0 - 3055764706771 1000000000001 1 0 0 59494 PASS
    2 full 3 35.931893283 57814 1004567 0 1 1 59494 PASS
    2 feedback-off 0 - 2994710804252 5646152474993 1 1 0 59494 PASS
    2 phase-off 0 - 2994710804252 1000000000001 1 0 0 59494 PASS
    3 full 4 28.960940977 7699 930468 0 1 1 59494 PASS
    3 feedback-off 0 - 950833110070 2507086614357 1 1 0 59494 PASS
    3 phase-off 0 - 950833110070 1000000000001 1 0 0 59494 PASS
    order=PASS roots_sha256=94d0eb348bddcc305d2491ecdb70dc2fc081f2f7c57fad15ccb8c1be3e076506
    XB-4=PASS

## Mutation evidence

Each edit changed a unique site in the new contract source and
compiled in isolation. The eight distinct target tests passed on
clean code. The harness required pytest exit 1, a single failure
of the selected named test, AssertionError in the failure message
and the test file in the traceback. Import errors, skips and
timeouts cannot count. The digest on each line hashes the complete
modified source. This matrix samples faults and is not exhaustive.

    clean=8 PASS
    KILL reverse-trits test_digits a739c1f194c4a818215f4b742d66e44265e1c4444b17afa47a83fb6e1aa1dfe4
    KILL invert-rotation test_digits 5086d8e946bc92143b74f2441249c1d9b12387cb1f7387eabfd450a7cc25ab3d
    KILL double-angle test_bins 385f7a1448350a4c0eb6233cae1e4c6882fb50c667fbedf6478c6cf576f23e4c
    KILL truncate-phase test_bins 923fcb594b86766cf7f709cf352b149bada0dfb2f49efd2edb28a33f0b4bed25
    KILL sum-coordinate test_geometry 2b4c66b1163afd05d5ff1ef2d5e45b0468b0c0a95b9c79579e840681c588a786
    KILL north-wrap test_geometry 10679c4dfabad11a3513184f4a018ca2d40c5fd5d57c623c70178c62faaf1809
    KILL div-sign test_geometry 2d9914d9996e6185c13e6bee24f2bc378b2e940af9014b6dc6b9652d10fdb0f2
    KILL curl-sign test_geometry f4934efef947314ef4dc0c0407f7a005e2fca1f9452c4b23c6706155dc4ec506
    KILL dual-x test_geometry a2f005fcdceefeb3a71b4d34c636cf48360b5d9277a1fd450fa87f56d945fabf
    KILL dual-y test_geometry 934bf9dc11a11059753901ef588334254eabdc09bde02f5df2af59e282a0354d
    KILL east-sender test_hop 0ebcbb454ff31aea5f6a06c6ee626ddb1404c4a521b30220f531d9dd313e8b6f
    KILL north-coin test_hop c0fc11a0ea7219bf5ab9ace517e03c1125675aa60143962a0a90f3a52f212df6
    KILL west-no-conjugate test_hop aca8b1f7861598c6f6c50a01c3b03e4ec9b891ac2a60a6fc9f786da87033d248
    KILL south-no-conjugate test_hop 965c2420a30093f42c50c22b56d5486dd8ffff65d27772d94d8995addf51e550
    KILL tail-transport test_hop 3ff59c97dd3ed36d803395f0ba677ad9a91a92eb76b9f0ec0c92a21fa1505145
    KILL east-flux test_crossings 93a7320c0663769b1dc08e93319c00a6d6931291db0e667e2ee3daa7f984b8e0
    KILL south-flux test_crossings e4faaa4e39e23a76ad66b29ea42e359e65224a3aa3d06fff387616f505c7833b
    KILL kick-sign test_kick eb8eb7efc5e8268c96f56ef9efc002a98170ef1eeaac160c71f502cd7bb822a7
    KILL kick-strength test_kick d5899b54908ba3768922d05aeeec199b681c1a9866304c688605444f1e720732
    KILL switch test_kick ed44089ff736760bf9d0887c8a74314c8625ff11b22404215b5a5976e15396d3
    KILL wrong-head test_frames 8017e8fb1c3dcacf5d166e39c5c35b45d6b958079a9b8a2aebceac2d36b66dba
    KILL wrong-tail test_frames fcf76a7866a010db7724fec85a2b0838e0af34c28997ab5b67aca80f57794086
    KILL frame-scale test_frames f85d0dd61e1a911eaaa5888bf6ebed1714543bdb5e3faaa10612811b7f070a64
    KILL root-magnetic test_root e42567fa44d18c969e6d3b7c6e78551f21826580ab390d4b186e5d4d094478e9
    assertion_kills=24/24 PASS
