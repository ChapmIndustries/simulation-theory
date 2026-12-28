# IC | Clean-room replay of the radiating-walker ledger

27 December 2026 · Rule `0x52500008` · Base `0d8b73636689591cdb4a0afcdff2a8f570508d6d`

**FAIL under the registered reading.** All 203 genesis pairs agreed, then all
4,096 successors differed in both state root and block hash. Both validators
rejected all eight registered attacks. The test concerns deterministic
replay. The XB-9 damping failure stands.

## First disagreement

Every chain first diverged at height 1, coefficient 0 of `total` in
record 1. A changed header also changes the parent link for the next block.

| Input | Frozen total[0] | Repository total[0] | Support[0] |
| --- | ---: | ---: | ---: |
| 96×96, q=16 | −21452189773618660444212864 | −26070555985907241914719040 | −4618366212288581470506176 |
| 96×96, q=32 | −15040148778065571860909952 | −17401434168716642279411456 | −2361285390651070418501504 |
| 16×16 seam | 5122176 | 0 | −5122176 |

On the seam, K is zero, H is 5,122,176 and S is −5,122,176 in numerator
units. H + DK gives 5,122,176. H + DK + S gives zero. These are the
first state roots after the common genesis.

| Reading | Seam state root at height 1 |
| --- | --- |
| Frozen | `d6d1f50b3bcee58a9bd4f21ca8c93695366aaf1d6324ba884b27e279b473d77a` |
| Repository | `b079e152413a31cb233662a50fe1c07d77a66b9ed7a3fbb80e6b74597bc6fda8` |

The ledger contract's **Bytes** section orders five accounts without
defining the last one algebraically. Its **Acceptance and replay**
supplement says to hash K, H, S, H+DK. I used that literal fourth vector
for the frozen wire `total`. The named XB-9 law balances K, H and support.
`Radiator.audit` requires their sum in common units and `step` carries
the conserved numerator forward by a factor of 16. The repository matches
the named law. My frozen reference matches the worksheet's literal
expression. Identifying the worksheet's fourth vector with the wire
field was my interpretation. The worksheet is a retrospective check,
so that wording alone does not establish a repository consensus bug.

Write D′=4D, K′=4K+L, H′=16H−W and S′=16S+W−D′L. Then
H′+D′K′+S′=16(H+DK+S). Dropping S changes the reported quantity
by exactly −S. A separate prediction registered after inspecting the
code, before the first trajectory, adds the independently computed
support to the frozen total at serialization only. It builds a second
chain from its own genesis and own parent hashes. All 4,299 state roots, block
hashes and complete header bytes then matched. In the primary run there
were zero exceptions to the link between nonzero support and a different
state root.
The primary score remains FAIL.

**Recommended erratum.** Define the wire field as
`total = field + D*k + support` in units of 4D². For the published
four-vector check, hash `K,H,S,H+DK+S` in that order. Retain the
original registration and historical roots. If a reviewer wants the
conserved convention in a subsequent reference, change only the
successor total to `add(add(field, scale(D, k)), support)` and its
balance check to `total == scale(16, s.total)`, and update the docstring.
The frozen file supplied here keeps the original reading.

## Scope and counts

| Population | Chains | Transitions | Heights | Frozen state / block / header differences | Diagnostic state / block / header differences |
| --- | ---: | ---: | ---: | ---: | ---: |
| XB-9 q=16 | 1 | 32 | 33 | 32 / 32 / 32 | 0 / 0 / 0 |
| XB-9 q=32 | 1 | 32 | 33 | 32 / 32 / 32 | 0 / 0 / 0 |
| Seam | 1 | 32 | 33 | 32 / 32 / 32 | 0 / 0 / 0 |
| Random | 200 | 4,000 | 4,200 | 4,000 / 4,000 / 4,000 | 0 / 0 / 0 |
| All | 203 | 4,096 | 4,299 | 4,096 / 4,096 / 4,096 | 0 / 0 / 0 |

The contract requires a positive n divisible by q. The only valid pair
in the requested range of 8 through 24 is (q,n)=(16,16).
I used 200 distinct tokens there, 50 per gauge/feedback combination and
eight chains per length 8..32. Seed 2026122708 selects sparse through
dense signed Gaussian launches. Both implementations rejected the other
33 (q,n) combinations using nonzero tokens of the correct byte shape.
Rejections were checked at settings validation, before authentication.
The two 96-square inputs use gauge A with feedback on and the unchanged
XB-9 quantized launch. Only preparation of those fixtures uses the
project's numerical packet builder. The seam uses gauge B with feedback
on. Its anchor is the published `eefd8be4df8103f716deb63c3def4cbb44afbb5ce1f7d64b6bffb1d2dbed397e`.

Each mode hashes the raw 32-byte state root followed by its 32-byte
block hash in increasing height order, including height zero. The
handoff lists the per-chain SHA-256 traces, first differing fields,
fixture tips, token digests, controls and raw command streams.

### Four-vector cross-check

Each row hashes 132 LF-terminated lines (four vectors at each of 33
heights). The targets come from `experiments/radiate_ledger_check.py`.
For both packets the frozen fourth vector missed the target. The
support-inclusive reference and the repository independently matched it.

| q | Frozen SHA-256 | Diagnostic, repository and published SHA-256 |
| --- | --- | --- |
| 16 | `ecd85da5f1e310106dc23cbb43557c73944c2a7a44c6a0db5f27bd9c5a3d3710` | `215e0a96473e221be16ae2d1569c93bc5253bf33effddc05cb02120b511a7d65` |
| 32 | `e54c6a36a36db068f6a375669c58857e4f3d4cd6c4b2667a464c2b20ca8e281a` | `7f575d7b1863eb5e235266d5b66e78b47efd6c4a4474154518ff693de8d2527f` |

### Adversarial checks

The anchor, a trailing byte, parent, height, ruleset, reserved mass,
producer and state root were attacked separately. Each side first accepted
its own honest block and snapshot. The header edits flip the same bit
positions in the respective valid headers. The code checks rejection
reasons and verifies that the accepted genesis and history remain intact.
A changed canonical claim and a changed detached parent were also refused.

To rule out a rejection caused by the known difference, I separately
tested the two-line change above on an in-memory copy. This was an
unscored follow-up. Its plan SHA-256 was
`3bf25517454a1a6cbb8c992c5a0737eb34f66dc8dff8199d5198ee6d8dd4cda9`.
All 33 seam headers and canonical snapshots matched byte for byte.
Both validators accepted the same honest first child and rejected all
eight identical attacks plus the two extra cases. The reference also
verified pinned replay and rejected a valid short prefix under each pin.
The shared block hash at height 32 was
`6d785844e09a43b6455b9de1641a6debdb02bf4dfef3acba50d03c6931e1ac02`.

## Provenance and reproduction

The clone was made with no initial checkout. The brief at
`998ddf05acc92555a1eda3f2083db583de2e8bdc` names the earlier base above.
I read AGENTS.md first and consulted the project orientation documents.
The implementation used the v0.1 ledger text, the core header spec,
the XB-9 rule text, its XB-7 and CoupledBlock conventions and the cited
rule contract's prose on basis and units. Before freezing I extracted
only documentation strings from the XB-9 rule module via AST, without
printing its implementation. Neither the repository ledger nor its tests
were opened before the hash was printed. The reference imports only the
standard library. It uses signed polynomial rotations, exact integer
products, dyadic half-angle bounds with tie-to-even refinement, local
edge scatter, pointwise continuity, Gauss and curl checks, and independent
overlap and field work checks. Global reductions audit or commit the
slice. They do not steer a hop. Trusted headers and optional tip/length
pins remain external trust inputs.

| Frozen input | SHA-256 |
| --- | --- |
| Primary registration | `e73acf4f9e4f7e16a862281de8ef31dddd3760e2bc35e1b24fe503cbe0ec902e` |
| Reference before ledger inspection | `1c1987551abddf5e991edffe0450dca9bd071850c347490179c147d05b45b0b1` |
| Secondary diagnostic plan | `bd5b2d114c48c6d3ba6c0ac2e2ea0cdd1441fe504f86b451decca4ce3f0fcb0f` |

Place the five delivered files at their indicated paths in the base
checkout. Run from its root with Python 3.12.16 and NumPy 2.3.5.

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    python3 -u -m experiments.radiate_ledger_differential --workers 7

(Retired 2026-12-28 after the erratum: run this from a worktree of `619e31e92b0d99883e39e80b979e3bb9572bd4d0`; the driver [`archived: experiments/radiate_ledger_differential.py`](https://github.com/ChapmIndustries/simulation-theory/blob/619e31e92b0d99883e39e80b979e3bb9572bd4d0/experiments/radiate_ledger_differential.py) and reference [`archived: impl/radiate_ledger_ref.py`](https://github.com/ChapmIndustries/simulation-theory/blob/619e31e92b0d99883e39e80b979e3bb9572bd4d0/impl/radiate_ledger_ref.py) are listed in docs/ARCHIVE.md.)
    python3 -m pytest -q tests/test_radiate_ledger.py tests/test_radiate_ledger_oracle.py tests/test_walk_radiate9.py tests/test_walk_radiate9_oracle.py

The driver exits 1 on a primary failure even if the secondary comparison
passes. A failure of an invariant or an unexpected rejection raises an
error. The first and final driver runs gave identical per-chain
counts and traces. The final run used the staged driver with SHA-256
`5618e01f2c7897277347ce61cb5aabfcbcf2f0079dfe2821634b49171f14f515`.
Its stdout SHA-256 was
`c20b7973c0ecf7c6cab08c89cda5d184e624924a6e35ed06b9a4ffde22d3f79a`.
I fixed four loop variable bindings flagged by Ruff and expanded
diagnostics and target checks. Both delivered Python files passed Ruff.
The four existing test modules passed 47 tests
with one pytest plugin deprecation warning. No live hardware, IBM
service, protected quantum file or existing registration was changed.
