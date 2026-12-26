# AC-1 | Exact ledger replay and sampled detection

26 December 2026 · XB-3 base full · 4 × 4 periodic · mobile density 1/64

**PASS.** The verifier replayed 1,000 transitions from the trusted injection.
A second calculation with only the east and north channels reproduced all
1,001 native roots and the commitments to all 16,000 expanded child cells.
The three detection counts met their predeclared gates. For one hidden
bad cell in a single row of this 1,000-transition publication, the timed
sample checks it with probability **1 in 250**. Use full replay for ledger
acceptance. Use the separate row checks to verify expanded output claims.

[Registration](2026-12-26_rphase_ledger_REGISTRATION.md) ·
[Contract](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.1.md) ·
[Runner](../experiments/rphase_ledger_chain.py) ·
[Packet](2026-12-26_rphase_ledger/) ·
[Mutation log](2026-12-26_rphase_ledger/mutants.txt)

## What the block commits

Use s=1, Q=2^30, p=17, mode=0 throughout. The 20-byte binary genesis
is five unsigned little-endian 32-bit words in order, ruleset 0x52500001,
s, Q, p, mode. The packet supplies it in lowercase hex with a final LF.
H below is unkeyed BLAKE2b-256 with the specified ASCII personalization.
The genesis parent is H(st-rp-genesis, binary genesis). Each later parent
is the previous st-block hash. Use the existing 148-byte header, ordered
as parent[32], height u64, law u32, native root[32], 72 zero bytes for
gas accounts and producer. Use little-endian numbers and existing
eight-field chain text. Strict checks precede comparisons, including the
cached B and four cached weights. The validator rejects booleans even
where Python would compare them equal to integer fields.

Each native root is the original st-rphase-v01 digest. The optional
checkpoint is precisely its signed, length-framed 32-integer preimage.
The decoder bounds lengths, rebuilds checked immutable values and
re-encodes to enforce canonical signs, constants and clocks. A matching
nonzero checkpoint only establishes membership given an accepted header.
The validator binds that predecessor, recomputes from its four periodic
neighbours through the existing contract, and checks the successor.
Any supplied claim must agree with this recomputation. Failures leave
the chain unchanged. The gas slots stay zero because the walk enforces
its own norm, charge, work and support accounts with zero tolerance.
Those accounts do not establish closed mechanical recoil.

| Independently retain these identifiers | Hex |
|---|---|
| Genesis state | `235687e6bed0f021c2d088e817e609aa5c3f8a317f3923c39a625cb1c1df829a` |
| Height 1000 state | `fc9ba9b965266a735be5973fa5639c5c4b4b93de996f89d2a3afb53624c60573` |
| Height 1000 block | `7db8d9b48f9e596be931ce719db9ebfa61b9a3e41bec00a0a8084eccbe1b7ef4` |
| Expanded publication | `b6ee1ec62f7543c9c64742156f7a2066fd0073bc8eae6db39c55b6d60aed0c91` |

Supply genesis root out of band. For completeness retain length and
terminal hash or the entire chain digest too. Like the other field
modes, the CLI accepts valid prefixes and reports their actual height.
Exit 2 means unusable arguments or genesis. Exit 4 identifies the first
bad line, counting genesis as zero. A rehashed wrong root at height 8
gave reject 8. A wrong external root gave exit 2.

## Why a cell has a second commitment

The carrier constrains every site to be the origin amplitudes times
i^(x-y). An isolated site edit is impossible in a canonical state.
A producer who publishes an expanded grid can still lie about one
site. The extra manifest commits that separate assertion. It adds
no freedom to the physics and changes no consensus bytes.

For height h and site j=x+4y, encode the eight ENWS integer components
in native order and scale. Hash u64(h), u8(j) and that encoding under
st-rp-cell. The 16 indexed digests form a 512-byte vector. The row is
H(st-rp-row, child hash || vector). Use rows.hex in increasing height
order, one 32-byte digest in lowercase hex per line. The publication is
H(st-rp-pub, tip hash || u64(T) || raw ordered row digests).

Before revealing a fresh 32-byte beacon, fix the genesis root, T, tip
hash and publication. The verifier checks the entire header path and
manifest, requests the parent preimage and digest vector at each selected
height, binds both and replays the native transition. It compares only
the selected entries against local predictions. A missing required
opening rejects. Digest comparisons establish consistency of claims
under the usual binding assumption. They do not establish data availability.

The sampler draws distinct heights then distinct sites with unbiased
partial Fisher-Yates draws, using independent domain tags. The probability calculation
assumes uniform draws and a beacon unpredictable until after commitment. The
public deterministic beacons here provide reproducible tests. In live
use a producer who knew the beacon could choose its publication to evade
a sample. No test here measures that adaptive scenario.

## Registered trials

Each arm uses the same eight-transition prefix, 4,096 challenges, k=4.
The two spatial arms cycle through 16 false terminal rows. They negate
all four complex pairs at one index, preserve all weights and recommit.
The orbit arm uses one rehashed false terminal state with every origin
amplitude negated. That global sign preserves weights in the fixed gauge
but changes the bytes of every cell. The counts measure distinct challenges
to these fixed false outputs on one deterministic history.

| Arm | Heights drawn | Prediction | Expected | Inclusive gate | Observed | Rate |
|---|---:|---:|---:|---:|---:|---:|
| cell | 8 | 1/4 | 1,024 | 926–1,124 | 1,037/4,096 | 25.317% |
| joint | 2 | 1/16 | 256 | 202–313 | 235/4,096 | 5.737% |
| orbit | 2 | 1/4 | 1,024 | 926–1,124 | 1,024/4,096 | 25.000% |

The spatial probability for one affected height and d wrong sites is
(m/T) × [1 − C(16−d,k)/C(16,k)]. At d=1 it is (m/T)(k/16).
A changed native result is detected when its transition is sampled,
with probability m/T. Each gate inverts both inclusive exact binomial
tails at 1/6000. The family false rejection bound is 0.001 under that
model. The independent dense sampler agreed on every draw and every
outcome, including the cause and location of each hit. The complete
short-prefix census rejected the one wrong site. The honest 1,000-height
audit checked four sites per height with zero false alarms. The timed
16-height sample would catch a single false native transition with
probability 2/125. An unsampled discrepancy can pass.

## Bytes and work

The consensus header stays 148 bytes. Text takes 141 plus the decimal
height length per line, 142–145 bytes including LF. Genesis plus 1,000
children is 144,035 text bytes or 148,148 binary header bytes.
Children alone average 143.893 text bytes. The scale grows inside
the witness, with exactly 1+62t bits in L. Snapshot bytes include the
work and support integers, both clocks and the framing of all 32 fields.

| Height | L bits | L magnitude bytes | Native checkpoint bytes |
|---:|---:|---:|---:|
| 0 | 1 | 1 | 194 |
| 1 | 63 | 8 | 295 |
| 2 | 125 | 16 | 484 |
| 8 | 497 | 63 | 1,376 |
| 100 | 6,201 | 776 | 15,029 |
| 250 | 15,501 | 1,938 | 37,285 |
| 500 | 31,001 | 3,876 | 74,380 |
| 750 | 46,501 | 5,813 | 111,474 |
| 1,000 | 62,001 | 7,751 | 148,566 |

All child preimages sum to 74,455,803 bytes, averaging 74,455.803 per
transition. All parent witnesses plus all vectors need 74,307,431 +
512,000 = 74,819,431 bytes before transport overhead. The packet omits
these regenerable witnesses. Its three replay and audit inputs total
209,076 bytes. The complete directory with logs totals 214,641 bytes.

| Check on this host | Native steps | Expanded digests checked | Wall ns | Process CPU ns |
|---|---:|---:|---:|---:|
| Full replay | 1,000 | 0 | 51,173,600,049 | 21,007,633,167 |
| Sampled heights | 16 | 64 | 1,092,313,243 | 592,854,537 |
| All heights, four sites | 1,000 | 4,000 | 42,297,511,271 | 30,439,859,414 |

Wall time varied with concurrent jobs. Use the process CPU column
when comparing the computational work of the three checks.

The sample drew heights 80, 195, 256, 290, 296, 316, 365, 397, 404, 423,
653, 737, 775, 834, 836 and 897. Its time includes path and manifest
verification, witness decoding, canonical checks and native replay.
The in-memory provider had already built the witnesses. The sample used
1,151,218 parent bytes and 8,192 vector bytes in addition to 148,148
binary header bytes, 20 genesis bytes and 32,000 manifest bytes.
That is 1,339,578 bytes before framing or anchors, compared with 148,168
for native binary replay. Here sampling saves computation while costing
more data. It still processes every header. The sector has only one
independent orbit per tick, so sampling cells alone saves no native steps.

Without a provider or cached states, a verifier holding just the packet
can rebuild through the last requested child at 897, generating the
selected vectors on the way. This costs 897 steps from genesis. A verifier
cannot infer what an unavailable dishonest producer actually held. The
runner explicitly prepares the full history for demonstration. The
separate standalone oracle checks every expanded record via a different
recurrence. Timings below concern this shared host, without disk or
network delivery in the in-memory comparison. They are descriptive.

The full replay took 46.85 times the sample's wall time and
35.43 times the process CPU time. Separately, the full build took
71,921,199,047 ns. Checking the history and round-tripping its snapshots
took 83,656,350,593 ns. Creating all vectors and row commitments
took 9,767,228,189 ns. The fresh CLI process took 15,251,792,869 ns.
The 12,288 trials took 27,597,255,667 ns. The timing log gives the last run.
The independent full packet check took 0m17.754s elapsed, including
all 16,000 cell digests and independent state generation.

## Reproduce

Source subset fb12df0a005284cd353db5a992cd7148b448b2d1, brief at
b2d3432091a336c635bd5caf11f795d4aa252cc3. Git blob identities checked.
Only two pre-existing files change, src/simtheory/ledger.py and
src/simtheory/verify_tool.py. Before editing I searched fetched runners,
tests, sources, workflow and registration texts for the filenames and
old digest prefixes. The coupled mutation harness targets both files.
Its existing edit sites were preserved. No contract, registration,
previous transcript or golden vector was modified. No hardware job
or remote repository change was made.

Local branch chatgpt/rphase-ledger. The AC-1 registration was hashed
and committed locally at 34f676c6f00672227d3e4525645dece00f143593 before
the first test or trajectory. This records ordering without a public
timestamp. Its SHA-256 is
`e87c52de7a36a09ac46006fe4dc195dc5c9b38b590f1c20dcb4c07483a0eae4a`.
The runner checks both that digest and the pinned law digest before
building. Use UTF-8 and LF with each file's final newline.

From the repository root, use an unused directory for regenerated files.
The generator needs only Python. The test suite and mutation harness use
pytest. Use the repository CI lock for the wider regression checks.

    export PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    packet=runs/2026-12-26_rphase_ledger
    sha256sum runs/2026-12-26_rphase_ledger_REGISTRATION.md
    work=$(mktemp -d)
    python experiments/rphase_ledger_chain.py --output "$work/rebuilt" > "$work/out" 2> "$work/times"
    cmp "$work/out" "$packet/stdout.txt"
    for name in base.hex base.chain rows.hex
    do
        cmp "$work/rebuilt/$name" "$packet/$name"
    done
    python -c 'import sys; sys.stdout.buffer.write(bytes.fromhex(sys.stdin.read()))' < "$packet/base.hex" > "$work/init.bin"
    root=235687e6bed0f021c2d088e817e609aa5c3f8a317f3923c39a625cb1c1df829a
    python -m simtheory.verify_tool --verify --rphase "$work/init.bin" "$root" < "$packet/base.chain"
    python -m pytest -q tests/test_rphase_*.py
    python tests/test_rphase_publication.py
    python experiments/rphase_ledger_mutants.py > "$work/mutations"
    cmp "$work/mutations" "$packet/mutants.txt"
    python -m ruff check src tests/test_rphase*.py experiments/rphase*.py
    MYPYPATH=src python -m mypy --explicit-package-bases src tests/test_rphase*.py experiments/rphase*.py

## Verification record

I worked from a hash-verified source subset. This is a targeted test record.
I did not run the full repository suite. Python 3.12.16, pytest 9.2.0.
The clean rerun used requirements/ci.lock with hash checks, including
NumPy 2.4.6, Ruff 0.16.9 and mypy 2.4.1. Ruff passed. Mypy passed on
75 files covering src, the AC runners and the AC tests.

The focused suite passed 378 tests including all 20 AC tests. The
Python verdict checks traverse all 510 frozen inputs. The EM tests
rebuild both 1,000-transition transcripts and compare independent
headers. The coupled tests verify all four published packets, their
pinned receipts and the chain links. The original coupled mutation
harness also killed all 15 of its edits after the dispatch change.

    python -m pytest -q \
        tests/test_ledger.py tests/test_forced_ledger.py \
        tests/test_tamper_vectors.py::test_committed_file_is_what_the_generator_builds \
        tests/test_tamper_vectors.py::test_file_is_well_formed_and_covers_every_kind_of_damage \
        tests/test_tamper_vectors.py::test_python_verify_tool_passes_every_case \
        tests/test_tamper_vectors.py::test_python_tool_command_line \
        tests/test_em_ledger.py tests/test_coupled_ledger.py tests/test_coupled_boundaries.py \
        tests/test_coupled_anchors.py tests/test_coupled_publication.py tests/test_coupled_audit.py \
        tests/test_rational_phase_walk.py tests/test_rational_phase_oracle.py \
        tests/test_walk_plasma3.py tests/test_rphase_*.py
    python experiments/coupled_ledger_mutants.py

The AC mutation harness compiled 28 distinct source edits in temporary
copies. All 15 named clean witnesses passed. Each mutant gave pytest
exit 1 at its own named test. The first development run stopped after
18 kills because the intended text comparison occurred twice in the
shared verifier. I qualified the edit by its branch, checked every
anchor for uniqueness and restarted the complete set. No ambiguous
edit received credit. The per-source hashes and witnesses are in
mutants.txt.

The broader regression run had 387 passes, three failures and one
setup error. All four problems were Go build invocations because the
system go command was unrelated software. With Go 1.24.11 all four
affected tests passed on rerun, including the 510 cases. C and Node
also passed the core vector file. These runs overlap the focused
suite. An initial unpinned mypy run found a NumPy
typing mismatch in unchanged fhp_closure.py. The pinned check passed
after I also annotated the new reference sampler's local list. No
existing physics source was changed to resolve either setup issue.

I compared three generation runs. The last added process CPU timing
on stderr alongside elapsed time. All three produced identical stdout
and identical genesis, chain and manifest bytes. There were no changes
to the registration, challenge inputs, thresholds or outcomes. The
standalone check was added after the packet hashes were known and has
no vote in the registered result. It uses the EN recurrence, infers WS
by reflection, uses twice the east weight deviation to recover current,
and reconstructs signed work directly from the conserved energy. Its
separate packet construction also reproduced all three file hashes.

## Packet integrity

| File | Bytes | SHA-256 |
|---|---:|---|
| base.chain | 144,035 | `98c6b65ec013a421150ee9c00f93c86e66690b9ab69f99358d145bfa3b092468` |
| base.hex | 41 | `543d7f68d6c61fed06e9121b56f96613c3c26f6e2b568d90f16ef01896a0fe4a` |
| mutants.txt | 3,510 | `a425b12ee4dd33819b4ba80dbaa4d9468a044eda9abf98015a18f1d0cd7f96da` |
| rows.hex | 65,000 | `16792e5968650626b432deaf2c7f3725afff8199bd4aac19d26134adcc5e395f` |
| stdout.txt | 1,778 | `4a38e86258c4ae96900487d7da30bc87a760ed4f67633092932cda0fe981c0b8` |
| timings.txt | 277 | `049098b77a232e3c2cb4d4fe46087e9637b72c19c95cce030bf52e6433eb9982` |
