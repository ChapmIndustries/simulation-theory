# ZC-1 | How much of a coupled chain can a verifier skip?

**PASS locally.** The local renderer agreed with every requested word.
The crossover fell on the predicted side at all 30 suffix depths. The
sampled audit accepted all 2,206 honest transitions. All 13 tamper rows
passed their exact binomial gates. A one-cell field error survived 962
of 1,024 checks at k=15 of 225. Sampled acceptance leaves real uncertainty.
Independent replication by Claude is pending.

The [brief](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7/handoff/briefs/BRIEF_ZC_CoupledLedger_LocalReplay_PoS_ChatGPT_2026-12-26.md)
selects base `cc755983685a16f9915fa4a287f4bc52e915da79`.
Use this handoff on that base. Replace `src/simtheory/coupled_cone.py`
in place, keeping its v0.1 API. All other supplied files are new.
No changes to existing registrations, transcripts, codecs or physics.

## What was fixed in advance

I wrote [the registration](2026-12-26_coupled_local_replay_REGISTRATION.md),
recorded SHA-256
`0b50ea50b83e290b5d8f49b48e6c42832a0d12ce933786b4b63b4964a4fd8ff6`
and made it read-only locally before the new tests and measurements.
Both runners check the bytes before work. This was a local freeze with
a digest in the session, without independent timestamping. The earlier
[YC results](2026-12-26_coupled_ledger.md) were available at design time.
The stdout files below are post-run regression evidence.

## A renderer with two nearest-neighbour stages

A cell owns the seven EM integers, the two positive link exponents, all
four complex amplitudes for each walk and, in v0.2, the fixed background.
The [v0.2](../docs/contracts/CONTRACT_CoupledBlock_v0.2.md) and
[v0.3](../docs/contracts/CONTRACT_CoupledBlock_v0.3.md) contracts reduce
under YC to identity streaming with zero temporal phase. Packet is the
K=0 control. Charged and sheet exercise feedback at K=1024. The random
7 by 5 publication has carriers and both signs at K=4. These are the
two YC ledger laws. The v0.4 recoil experiment has no YC ledger law.

1. Advance a positive link by subtracting old E/4 modulo four. On a
   reverse hop use the negative of the destination's positive link.
   A channel at time t+1 has a single predecessor one step away. Its
   weight is unchanged by the rotation. Thus the current can be read
   from the two old endpoints. The single walk uses K/2^m even for
   negative phase charge. Closed walks use their separate signed scales.
2. A face needs only its old forward neighbours for Faraday. A donor
   takes one old cross for signed kicks, nearest-even requests and
   E,N,W,S allocation. No arriving stock can be spent. The receiving
   owner gathers adjacent grants and uses the face here, west and south.
   Subtract the walk currents in the same wide Ampere sum, then range
   check. Testing the field before the final subtraction can reject an
   encodable update.

Each stage reads at most the adjacent cross of its input. A radius-two
Manhattan diamond therefore contains a complete predecessor stencil.
The donor test holds every radius-one input and even initial totals
fixed. Moving ion and electron stock two steps away changes the west
grant from 0 to 3 and changes the target Ex from 0 to -3. A sign flip
on an incoming amplitude changes the arrival across a periodic seam.
These establish sharp one-step radii of two for a complete cell and one
for the arriving walk. Link advancement alone is on-site. After d>=1
steps, induction gives safe radii 2d, 2d-1 and 2d-2 respectively. The
implementation shares the largest envelope. Complete phase histories
can depend on earlier fields. No claim of minimal multistep support.

`ReactiveCone(state).render(region, tick)` assumes a stable accepted
checkpoint. It reads only wrapped owners and retains two successive
value slices plus a geometric plan. `read_owner` itself takes canonical
in-range coordinates. For a committed interval use `replay_region` with
the endpoint snapshots, all interval headers, the pinned final header
hash, region and expected start height. It checks both flat roots, fixed
data and the requested final values. A nonzero start assumes an accepted
checkpoint. Hash linkage establishes membership. It cannot establish
the physics of an unexamined intermediate snapshot. A projection makes
no claim about arbitrary remote failure, an intermediate account, or
an unchecked output. Use YC full validation for ledger acceptance.

## Work at the crossover

Count each checkpoint read and each computed successor once per distinct
(time, owner) within a call. Four separate clients repeat overlapping
work. Shared means one call for the same four corners around the seam.
For depth d the cold full count is WH(d+1). The local count is the sum
of the distinct owners at wrapped L1 distance at most 2j from the query
over j=0..d. A separate distance enumeration checked every layer, donor
and face count. The [complete sweep](2026-12-26_coupled_local_replay/bench.txt)
includes the singleton, shared and separate intermediate counts.

| Box | Depth | Full once | Single | Four independent | Four together |
|---|---:|---:|---:|---:|---:|
| 15 by 15 | 4 | 1125 | 281 | 1124 | 364 |
| 15 by 15 | 5 | 1350 | 466 | 1864 | 564 |
| 7 by 5 | 1 | 70 | 14 | 56 | 26 |
| 7 by 5 | 2 | 105 | 45 | 180 | 60 |

The switch comes from duplicating work. The shared query remained
smaller throughout. A singleton's first layer covers the entire torus
by depth seven or three, respectively. Far from a checkpoint only the
last few layers save cells.

| Publication | Steps | Full from genesis | Single from genesis | Saved |
|---|---:|---:|---:|---:|
| packet | 1000 | 225225 | 224329 | 896 |
| charged | 6 | 1575 | 679 | 896 |
| sheet | 1000 | 225225 | 224329 | 896 |
| random | 200 | 7035 | 6975 | 60 |

These are physics counts. Authentication adds two entire endpoint
snapshots per region call, 450 or 70 distinct endpoint owners, with
multiple validation and hashing passes and a header range of d+1.
The benchmark also does offline reference work. It checks the YC receipt,
genesis bytes, chain digest, every reconstructed header and the pinned
tip, then retains a full reference replay for comparison. The published
chain files carry roots, so a verifier still needs snapshot data.
No wall-clock speedup or sublinear end-to-end verification follows.

## Sampled verification

`coupled_audit.audit` checks one snapshot per header and k distinct
centres on every transition. The verifier fixes the initial height and
a final hash independently, then supplies a fresh 32-byte beacon after
commitment. For a full run it also needs a trusted genesis. The fixture
loader pins both ends. The sampler uses SHA-256 of ASCII ZC-1/cones
followed by one zero byte, the 32-byte tip hash, child hash, beacon and
a 32-byte little-endian counter from zero. Read a big-endian word, reject
the incomplete residue tail, select from a shrinking row-major pool and
fill the hole with the last index. A dense reference pool matched the
sparse implementation. Fixed test seeds are predictable and unsuitable
for an adversarial live challenge.

YC uses nested flat hashes. Each snapshot undergoes strict reconstruction
and root binding once within a valid range. The audit enforces fixed
metadata, ions, token totals, background or origin and the parent
divisibility sector. It merges k overlapping one-tick cones and compares
every word at the requested outputs. The halo supplies inputs only.

For v0.3 sum each sign's crossing work from the old outgoing channels
over the whole lattice. Reverse contributions use the edge at the
negative neighbour. This gives both signed work increments using old
and claimed new E. Fixed total energy then determines the plasma
account and fixed momenta determine both support values, conditional
on the claimed fields and walks. This checks balanced transfers without
computing all local successors. Combined account and unsampled field
fraud need not reduce to an account-only error.

| Publication | Accepted steps | k | Output centres | Distinct input owners summed over steps |
|---|---:|---:|---:|---:|
| packet | 1000 | 15 | 15000 | 135245 |
| charged | 6 | 15 | 90 | 830 |
| sheet | 1000 | 15 | 15000 | 136127 |
| random | 200 | 7 | 1400 | 6811 |
| Total | 2206 | | 31490 | 279013 |

The full per-tick input count would be 458350. In particular the small
random box required 6811 of 7000 input owners even before authentication.
There were zero false rejections on these four histories. The comparison
covers these fixtures only.

## Fixed-error trials

Each worker claim has the honest published parent, an edited final child,
a newly calculated state root and a matching header fixed before the test
beacon. The old published tip is deliberately absent from verification of
this alternate commitment. Corruption under an unchanged honest root
would fail authentication even outside the sample. Global rejection can
also precede sampling. A lone Ax edit breaks curl, a lone account edit
breaks totals, and two balanced transfers survive totals but fail work.
The face case compensates Ax with opposite Bz changes here and south.
The seam changes Ax along one column and leaves curl intact.

For d distinct wrong output owners passing all global checks, exactly
C(N-d,k) of the C(N,k) possible samples miss them all. Thus detection
is 1-C(N-d,k)/C(N,k), or k/N for one. In every such trial the wrong
outputs reported by the verifier equalled the independently enumerated
intersection, including empty intersections. This is a fixed-error,
honest-parent model. It does not cover withholding, predictable beacons,
adaptive changes, or a forged prefix. For the exact binomial gate assume
independent uniform challenges across trials. Each inclusive tail must
have probability at least 1/2600 for 13 rows and family error at most 1%.

| Edit | Detection probability | Hits in 1024 | Allowed hits |
|---|---:|---:|---:|
| sheet Bz +4 | 1/15 | 62 | 43–97 |
| one Ax | 1 | 1024 | 1024 |
| compensated Ax | 31/240 | 135 | 98–170 |
| entire Ax seam | 1−C(210,15)/C(225,15) | 654 | 621–723 |
| plus east phase | 1/5 | 222 | 163–249 |
| minus west phase | 1/5 | 196 | 163–249 |
| each of W+, W−, plasma, Sx, Sy separately | 1 | 1024 each | 1024 |
| W+ to W− offset (+1,−1) | 1 | 1024 | 1024 |
| W− to plasma offset (+1,−1) | 1 | 1024 | 1024 |

The account cases repeat a fixed claim with different beacons. There
are 13,312 trials, including 5,120 single-account trials. For rows with
certain rejection the verifier can stop before drawing sites. Each
[trial digest](2026-12-26_coupled_local_replay/audit.txt) hashes the
concatenated committed hashes, beacons and reference centre indices
(one byte each in these boxes), in trial order. I independently checked
the runner's mass recurrence with direct integer binomial coefficients
and checked both sides of each acceptance boundary.

## Reproduce from the repository root

Use Linux or WSL, Python 3.11+ and LF checkout. Use the supplied code
on the indicated base with the original YC directory intact. The
experiments use only the standard library and repository code. Install
pytest for the tests and mutations, and NumPy for the wider EM suite.
These commands use Bash.

    set -eu
    export PYTHONPATH=src
    export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    d=runs/2026-12-26_coupled_local_replay
    o=$(mktemp -d)
    sha256sum "${d}_REGISTRATION.md"
    PYTHONHASHSEED=0 python experiments/coupled_cone2_bench.py > "$o/bench.txt"
    PYTHONHASHSEED=0 python experiments/coupled_audit_trials.py > "$o/audit.txt"
    python experiments/coupled_audit_mutants.py > "$o/mutants.txt"
    for name in bench audit mutants
    do
        sha256sum "$o/$name.txt"
        cmp "$o/$name.txt" "$d/$name.txt"
    done
    python -m pytest -q tests/test_{coupled_anchors,reactive_stencil,coupled_audit}.py
    python -m pytest -q tests/test_{backreaction,closed_system,coupled_block,coupled_boundaries,coupled_cone,coupled_ledger,coupled_publication,em_cone,lattice_em,quantum_walk_gauge}.py
    files=(src/simtheory/coupled_{audit,cone,publication}.py)
    files+=(experiments/{coupled_cone2_bench,coupled_audit_trials,coupled_audit_mutants}.py)
    files+=(tests/test_{coupled_anchors,reactive_stencil,coupled_audit}.py)
    ruff check "${files[@]}"
    MYPYPATH=src mypy --explicit-package-bases "${files[@]}"

| LF stdout | Bytes | SHA-256 |
|---|---:|---|
| bench.txt | 2233 | `556cc7785096aaa8c3502023783d2f88ae3d63f83bcf5c8b4970781569cd9852` |
| audit.txt | 1950 | `1ca836bb3b9f19aaadadbae85f91cb28fdefdf44e30cdd10c43697fb83444d6c` |
| mutants.txt | 3025 | `b59eef7a77e8f3c4e0e9874738350ef7c650294acf2dd7f02099b17b20b3a3a8` |

The [mutation log](2026-12-26_coupled_local_replay/mutants.txt) includes
the SHA-256 of each edited module and exact pytest node. All 19 distinct
target nodes passed first. All 21 unique edits were killed. Each used a
fresh temporary source tree, one exact replacement, a compile check and
a fresh interpreter. The harness requires one collected failing test,
exit 1 and no errors or skips in JUnit XML. It rejects timeouts. The edits
cover grants, feedback sign, link transport, scale, curl, overreading,
the sector, start height, target equality, origin, signed work, snapshot
binding, minus amplitudes, link comparisons, beacon use, rejection
sampling, tip and parent links and the exact interval test.

## Scope and development record

I read AGENTS.md at the brief and code revisions, checked the project
specs and changelog, then used the pinned repository contracts. I fetched
the required GitHub files with Git blob checks after the clone route
failed certificate validation. The working set was a dependency subset.
The 413 passes cover the 13 listed test modules including 54 new cases.
I used Python 3.12.16, pytest 9.2.0, NumPy 2.3.5, Ruff 0.17.8 and mypy
2.5.0. No live repository or hardware submission was made.

After the first local runs I required the verifier to specify a nonzero
start height explicitly, added a truncation test and rejected unwrapped
coordinates in the low-level owner reader. The region API retains torus
wrapping. I also deferred a CLI import and resolved static typing issues
with deliberately invalid inputs and a list annotation. No registered
gate, seed, formula, fixture or reported count changed.

On the final sources I ran each experiment normally with PYTHONHASHSEED=0
and again under python -O with PYTHONHASHSEED=421. Both byte comparisons
passed, including comparison with the respective first runs. Ruff and
mypy passed. The registration digest was unchanged throughout. These
are local repeats on one host. The remaining acceptance step is an
independent comparison of both stdout digests by Claude.
