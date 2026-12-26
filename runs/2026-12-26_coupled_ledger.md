# YC-1 | Two-way coupled states on the ledger

**PASS locally.** All four predicted roots matched. The first and second
runs produced identical genesis bytes, chain text and 1,973 stdout bytes.
All 15 edited source copies were caught. Independent replication by Claude
remains open. The 1,000-step WA-1 packet is the published K=0 control.
The charged single packet has exactly six valid steps. A second, distinct
1,000-step sheet shows sustained feedback. The 200-step closed case has
two moving signs, evolving phases, plasma motion and separate work accounts.

The base is ChapmIndustries/simulation-theory at
`656009b4ee4cd12c35842ea6a2c74425df415f97`. This is a handoff for review.
No change to physics, old registrations, transcripts or hardware. The dates
on the files follow the requested 2026-12-26 relay. I ran locally during
the Dec 25 evening session, US Eastern time.

## Predictions and measurements

[Registration](2026-12-26_coupled_ledger_REGISTRATION.md) SHA-256
`966b2b4edc26a5e65be2d6823c93db66f67c0254e2f944e7577bf2f64a1bad3a`.
I set the formulas and gates first, evaluated the four endpoints without
stepping, then froze the literal predictions in the registration and
recorded its digest before generating the chains. This was a local freeze
with a digest in the conversation. It has no independent timestamp service.
The predictor uses the existing snapshot constructors and codecs. It tests
the dynamics independently of step-by-step evolution, while sharing the
root implementation. The measured [stdout](2026-12-26_coupled_ledger/stdout.txt)
SHA-256 is `bd3ea06ebc643b6852b794458402e0ef98474c4b6076f9bb0cab3cec0edbd5f4`.
This is a post-run regression fixture.

| Case | Successors | Joint state root predicted and observed |
|---|---:|---|
| WA-1 packet control | 1,000 | `e10314bae48af1d38351bd5adf07f5e434c7ed29eed9d8b1d9fa664f84e0d2b6` |
| WA-1 charged packet | 6 | `bdc8a4cdf05a080c3b3505c680514aac203001384f0ae98acdc46a36fd2473b7` |
| Charged sheet | 1,000 | `1d929107ab38fccef5da997d986e47d52f4da91f9aeb45bd383faa73c58ac2d9` |
| Seeded closed plasma | 200 | `fc9c64b779d4d65a18aec39c6a616fe9a9f2d742bdb206db14af7685ede926b1` |

Each chain also contains a tick-zero header, for 2,210 headers total.
See [WA-1 section B](2026-12-25_walk_backreaction_REGISTRATION.md).
It fixes K in {1024, 0} for the eastward 15 by 15 packet. With K=1024
the north front at (4,11) reaches Ex=-1 at tick 6. The exact connection
requires every old E to be divisible by 4 before any route or gauge
choice. Tick 7 therefore failed with the expected divisibility error and
left both the world and the six-successor ledger intact. A longer
charged single-packet chain would require a changed input or law.
The active sheet instead puts the same injection in every row. Its
longitudinal field builds up, with zero curl and fixed Z4 links.

The random input is one seeded draw in a separable family where both axes
remain integral. It does not measure survival of arbitrary random draws.
The two signed work values at tick 200 were -10395329523712262144 and
-10056669565716267008, each wider than signed 64 bits. Plasma work was
zero because grants equal the requested kicks. Support was
(-714167161978880, -748973576945664). Total energy and the two momenta
remained exactly (19102159106736128, -20787641712640, -41369124995072).
This tests the contract's accounting conventions, including its support.
The open v0.2 case checks the existing work identity and joint Gauss law.
Only v0.3 makes a closed-account conservation claim here.

## Protocol and trust

The 148-byte core header is unchanged. Draft ruleset 0x43420002 denotes
BackreactingBlock, 0x43420003 denotes ClosedBlock. Both prescribe one
identity layer per walker per tick and T=0. They admit no sender-controlled
schedule or gas seed. A separately authenticated checkpoint may have an
earlier mix count. The next tick streams without changing it. Arbitrary
programs would require their own authenticated schedule.

The header carries the unwrapped joint root from the selected contract.
The first parent field is H(st-cb-genesis, LE32(law) || joint_root_0)
with the existing ledger hash convention. Thereafter use the previous
header hash. Gas mass, momentum, obstacle impulse and producer are reserved
zero. Every input is checked for exact types and complete fields. Both EM
slices must agree. Reconstruct the parent, call the pinned local law and
compare the child commitment and any supplied state to that replay before
publishing anything. A transfer of one unit between work accounts preserves
totals but fails replay even when the sender rehashes the snapshot.

Binary genesis is little endian with no padding. A 36-byte header
`<IqqQQ` holds law, K, first phase charge, width and height. For v0.3
the first charge is +1 and the second is implicitly -1. Per cell in y,x
order use `<7qBB8q` or `<7qBB16q`. The seven signed fields are Ex, Ey, Bz,
ions, electrons, px, py, followed by Ax, Ay as two bytes. Then come
real/imaginary signed pairs in E,N,W,S order, plus before minus.
All clocks and mix counts start at zero. Rebuild norms, background,
initial accounts and origin by the original constructors. Require exact
length before allocating and verify the resulting joint genesis root
against the independently supplied lowercase anchor.

The CLI follows the EM eight-field grammar, with exit 0 for ok N, 4 for
reject N and 2 for unusable genesis or options. N denotes height. A valid
prefix passes as a shorter chain. For publication check the intended length
and pin the final header hash or whole-stream digest independently too.
The digest of the entire chain and terminal header hash for each case
are in the stdout fixture. A sender supplying both the data and its only
trust anchor provides no authentication.

## Reproduce

From the repository root on Linux or WSL with LF files, Python 3.11+
and the repo's test dependencies, use a fresh output directory.
The runner refuses to overwrite it. Stdout is deterministic. Timing and
public post-commit beacon draws go to stderr.

    export PYTHONPATH=src
    d=runs/2026-12-26_coupled_ledger
    sha256sum "${d}_REGISTRATION.md"
    tmp_pred=$(mktemp)
    python experiments/predict_coupled_ledger.py > "$tmp_pred"
    tail -n 4 "${d}_REGISTRATION.md" | cmp - "$tmp_pred"
    python experiments/coupled_ledger_chain.py --output yc-replay > yc.out 2> yc.audit
    sha256sum yc.out
    cmp yc.out "$d/stdout.txt"
    for name in packet charged sheet random
    do
        cmp "$d/$name.chain" "yc-replay/$name.chain" || exit 1
    done

For direct verification without regenerating the chains, the publication
includes exact hex of each binary genesis and uncompressed ASCII chain
text. Use these anchors after independently authenticating the note.

    export PYTHONPATH=src
    d=runs/2026-12-26_coupled_ledger
    tmp_yc=$(mktemp -d)
    verify_published_yc() {
        python -c 'import pathlib,sys; sys.stdout.buffer.write(bytes.fromhex(pathlib.Path(sys.argv[1]).read_text()))' "$d/$1.hex" > "$tmp_yc/$1.bin"
        python -m simtheory.verify_tool --verify --coupled "$tmp_yc/$1.bin" "$2" < "$d/$1.chain"
    }
    verify_published_yc packet d20b0af58a549c93cc430084958d3c5138bca1c92393046943a75467b1a11a79
    verify_published_yc charged b8697a25ac6e3c9d2dd339b3bd92752f02fd73b909abed0b8e30af2ab6bdaddd
    verify_published_yc sheet 86ef04df2fa99ffac70eb64822dd23068cd1640c3d250a298899e5ed4dc9c3e7
    verify_published_yc random 64498a91aa575128379c370b8a41427e5f189c9d782984837514c9362bcb519e

Expect ok 1000, ok 6, ok 1000 and ok 200. Each runner invocation also
checks a rehashed false root on the first successor of all four cases.
In a separate check I replaced the final root with 32 zero bytes and
recomputed its header hash. The CLI rejected each at its exact last height.

## What one spot check costs

First commit the tip. Obtain a fresh 32-byte public beacon independent
of the worker. `coupled_pos.pick_height` derives a challenge from the
committed tip and its height, then samples 1..N by rejection sampling.
The demo draws only after chain generation. The beacon is verifier input,
never a source of contract randomness. The demo host retains snapshots
for retrieval. The verifier receives only one parent state.

With an authenticated pair of headers, `recheck` validates one parent and
computes one successor. With only a trusted tip, `spot_check` also binds
that pair to the tip by following the supplied header suffix. It reads
no state for any other tick. At height h it uses N-h+2 headers including
both endpoints, and one full-box tick. Every physical substep uses local
links, adjacent hops or neighbouring donors. Intermediate passes propagate
dependencies beyond one hop. Norms, accounts and flat roots require scans
or reductions over the box. Time and scratch for the transition scale
with W times H. Authenticating the suffix adds linear work in its length.
No per-cell opening or sublinear state check is claimed. One uniformly
sampled height catches d fixed invalid transitions with probability d/N
given an honest anchor and available data. Other heights remain unchecked.

Measured second run, one sample per chain. Times below are integer ns.
The bound column is a second call including selection and header binding.
The CLI mean includes process startup. The machine also ran other tests,
so these figures are descriptive. See [the exact draws](2026-12-26_coupled_ledger/audit.txt).

| Case | Height | Sites | Headers | Recheck | Bound | Build / step | Replay / step | CLI / step |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| packet | 700 | 225 | 302 | 5638730 | 6127872 | 4943705 | 6077207 | 6216658 |
| charged | 6 | 225 | 2 | 4561648 | 4218842 | 4777088 | 4922594 | 18114467 |
| sheet | 398 | 225 | 604 | 5283624 | 9270994 | 7074219 | 7417725 | 7157584 |
| random | 72 | 35 | 130 | 4925766 | 6132158 | 4806664 | 4645766 | 5231702 |

## Verification and corrections

Python 3.12.16, pytest 9.2.0, Ruff 0.17.8, mypy 2.5.0, NumPy 2.3.5.
No new runtime dependencies. The new tests collected 127 passes,
including 24 header cases, 14 EM-plane cases, five individual account
edits, 14 walk and link cases, and 44 two-sided representation cases.
They cover a balanced work forgery, phase-only edits, flat holonomies,
a malformed second EM copy, overflow, stale parents, binary layout,
late faults, replay and sampling. The single-tick spy checked each of
seven selected heights with unusable headers before the selected parent.

    python -m pytest -q tests/test_coupled_{boundaries,ledger,publication}.py
    python experiments/coupled_ledger_mutants.py
    files=(src/simtheory/{ledger,verify_tool,coupled_ledger,coupled_pos}.py)
    files+=(experiments/{predict_coupled_ledger,coupled_ledger_chain,coupled_ledger_mutants}.py)
    files+=(tests/test_coupled_{boundaries,ledger,publication}.py)
    ruff check "${files[@]}"
    MYPYPATH=src mypy --explicit-package-bases "${files[@]}"

Use Bash for the command groups. Each mutation starts from clean source
in a temporary tree, compiles exactly one unique edit and runs a targeted
test in a fresh interpreter. Collection errors, syntax failures and
timeouts do not earn kills. [Kill log](2026-12-26_coupled_ledger/mutants.txt)
records the baseline and all 15 test IDs. The edits drop the parent link,
height, law, producer, checkpoint root, genesis link, child root, snapshot
comparison, second field comparison, origin check, external anchor,
random selector, suffix binding, text comparison or gas-seed rejection.

I fetched the pinned files needed by this task through GitHub and checked
the Git blob IDs. This workspace used a dependency subset. The wider run
covers backreaction, closed_system, coupled_block, EM ledger and lattice,
quantum_walk_gauge, ledger, fast, forced_ledger, forcing, pos, rollback,
tamper_vectors and the three new test files. 470 tests passed in 115.63 seconds.
The existing Python and C
validator suites include the 510 legacy vectors. A Go compiler was absent.
The local executable named go was a board game, so four unrelated Go-only
tests were excluded after the baseline exposed that mismatch.

    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q \
      tests/test_{backreaction,closed_system,coupled_block,em_ledger,lattice_em,quantum_walk_gauge}.py \
      tests/test_{ledger,fast,forced_ledger,forcing,pos,rollback,tamper_vectors}.py \
      tests/test_coupled_{boundaries,ledger,publication}.py \
      -k 'not test_go_validator_passes_every_case and not test_file_catches_a_fault_planted_in_the_go_tool'

### Development record

* Baseline collection initially lacked the coupled runner and fast module
  in the local subset. The incomplete baseline gave 25 failures and one
  error, including the four Go cases. I retrieved the missing pinned
  files and reran the affected Python tests. No old source was edited to
  make tests pass. A plain combined mypy invocation saw the experiments
  namespace twice. Explicit package bases resolve that layout.
* Both ion-tamper fixtures originally added four to a cell already at
  MASS. That failed during fixture serialization. Subtracting four
  instead gives a real encodable false claim and tests the intended gate.
* Four additional tests first demonstrated three boundary issues. A
  missing stored origin was silently reconstructed at genesis, the direct
  spot hook admitted plain EM headers, and a caller could retain a header
  alias and alter the chain by bypassing the frozen dataclass. The adapter
  now requires the stored tuple, checks the coupled header family and
  detaches accepted headers. The tests pass after these changes.
* The first mutation harness stopped after 13 kills because its text edit
  matched two paths. I narrowed the source context, reran the baseline
  and the complete matrix, and counted only the final run.
* The four predictions matched on the first chain run. The repeat after
  the boundary fixes used PYTHONHASHSEED=234. Neither the registered
  bytes nor the chain outputs changed. No gates were adjusted.
