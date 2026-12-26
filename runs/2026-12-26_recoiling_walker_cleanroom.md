# ZB-1 | Does the text predict the same recoil history?

**PASS on the first registered execution and a fresh local replay.** The
independent model and the pinned implementation agreed on every decoded
snapshot and every joint root. All 256 seeded starts were distinct and
completed their prescribed depths. There were no retries, discarded inputs,
rejections or differences in the measured corpus. External replication by
Claude remains open.

## What ran

| History | Histories | Transitions | Snapshots including genesis | Differences |
|---|---:|---:|---:|---:|
| YA-1 heavy and light turns, both signs | 4 | 64 | 68 | 0 |
| YA-1 transparent H0 | 1 | 16 | 17 | 0 |
| YA-1 limited plasma E1 | 1 | 1 | 2 | 0 |
| Seeded vacuum | 64 | 256 | 320 | 0 |
| Seeded four-step plasma | 64 | 256 | 320 | 0 |
| Seeded charged, one-step rounding cases | 64 | 64 | 128 | 0 |
| Seeded braking | 32 | 128 | 160 | 0 |
| Seeded coincident grains | 32 | 64 | 96 | 0 |
| **Total** | **262** | **849** | **1,111** | **0** |

One cell observed at one tick counts once. The 137,053 cell observations
covered 959,371 distinct EM entries by location and component, each checked
in both stored copies. They also covered 1,096,424 Gaussian channels
(2,192,848 integer components), including empty channels, and 138,164
bodies including the tag. All eight words and kinetic energy were checked
per body, preserving ID order. The comparison resolved energy and both
doubled momentum coordinates for field, plasma, each walk, tag, grains
and total. The walks have no separate energy term in this contract.
The production decomposition uses its shadow, mechanical and total
reductions plus sums on its own decoded data. Zero total drift alone
would have missed local discrepancies.

Both Y-axis probe rows matched for all 88 first hits and all earlier
samples were zero. For the positive turn at (17,16), both masses first
registered a field at t=6. The north B values were -5,242,880 heavy and
-1,048,576 light. A moving tag changed the second packet's route and the
amplitude. The first arrival stayed fixed. In all 32 braking histories
the tag ran out of fuel, then recovered its full budget on the opposite
kick. In all 32 crowd histories the lower ID alone received the second
x impulse G at the shared cell.

The following are **post-run coverage counts** from test_observed_coverage,
outside the prospective gates. Of 256 random boxes, 210 were rectangular
with unequal sides. There were 187 selected contacts with nonzero impulse,
49 equal-weight exchanges with different east and west amplitudes, and
512 grain hops. In the two random plasma groups 1,059 link requests were
exact positive half ties and 1,138 exact negative half ties before rounding.
Of 13,203 positive donor demands after orienting and rounding, 9,727
exceeded the donor's remaining old stock. The test reconstructs these
demands with exact fractions. Each count is over the original histories,
with no replay inflation.

## Independence and evidence

The brief and agent rules were read at 3f079e7, with the rules also
checked at the requested code base cc755983685a16f9915fa4a287f4bc52e915da79.
I used the v0.4 contract and YA-1 registration there as the only behavior
sources for the reference. I finished the immutable row-major model,
including the v0.4 envelope, and recorded its SHA-256 before reading
production recoil code, earlier kernels, experiments, tests or results.
The reference file stayed byte-identical. It pulls each channel from its
unique sender, stages donor grants from old stock, assigns local exchanges
before movement and audits local shadow work and global conservation.
It imports only the standard library.

The two allowed texts leave two inner roots defined by reference. After
freezing the reference I read the inherited specifications and production
files. I implemented independent byte encoders in the runner for LatticeEM
v0.2 §3 and CoupledBlock v0.1 §4. The callback consumes only reference data.
No production transition, body, codec or root supplies an answer to that
side. Both histories start from the same immutable input description. Each
then advances from its own decoded state under the same temporal inputs.
Checks compare state before roots. The runner compares both stored EM
copies, each EM and intermediate joint digest, then the v0.4 digest.
The published YA-1 root digest was known when writing the runner.

The local registration was hashed before either dynamics run. One setup
check found the placeholder text twice because the verifier also quotes
it. I targeted the assignment line alone, verified the normalized runner
digest and then ran the experiment. No prediction, input, code body or
threshold was repaired after seeing results. The post-run tests include
first-run replay fixtures. This is a local ordering record with no external
time attestation.

| Artifact | SHA-256 |
|---|---|
| Frozen reference | `10a116c0e3fe571e03950a3a9d18bb910525bd050e0644bcbd3f35548b4c60e1` |
| ZB-1 registration | `3c028f72f40476c90779a22337b4788271b64fb0ff2acfff1bc1f2fa0262d394` |
| Runner with REG_SHA assignment normalized to UNSET | `39f9b561dbcf624fee4ffff455173d22371a39e579cba7055e236a6538d08873` |
| Delivered runner | `6ce3afdec0bc51005478ad5a9838eff82e52b7944274a13b35e748c5ab97cb0a` |
| Production recoil module | `8bd0b0165f8f22d2027d6a8bfcffad79aeebf8d8784fd13644afbad1ce214301` |
| ZB stdout, 1,126 bytes on both runs | `4d15feccab213019c3a66450db7672cd05e4794d57f1cb4124b4793c22423d22` |
| Original YA-1 stdout, 850 bytes | `34b462a96660827e3fced015d736602f846762fff09c52e7dc67cab45a7cfdec` |

## Contract clarifications for the next draft

The first two items are scope and fixture issues. The rest specify the
choices used by this implementation, including rules spread across the
draft and its inherited contracts. No measured mismatch needed a waiver.

1. **History count, brief and YA-1.** Specify “Four turn cases H+, H−,
   L+, L−. For the complete fixture insert H0 after H− and append E1.
   Include t=0 for each case. Hash the 87 raw 32-byte digests in that
   order with increasing time.” This distinguishes 68 from 87 snapshots.
2. **Opposite signs and unchanged components, YA-1.** Specify “Both east
   channels start at (1,0). The charges are +1 and −1. For E1, K=4
   locally and m=256. Only Ex and px change among the seven EM planes.
   Both clocks advance, both packets stream and grain states change.”
   Negating an initial amplitude instead would change the committed gauge
   representative even if weights agreed.
3. **Default lift, §2.** Curl fixes neither the gauge nor the two cycle
   phases. Specify “Require sum B = 0 modulo four. Without explicit links,
   take Ay(0,y)=0 and Ay(x,y)=sum of B(i,y) for i<x. Set Ax=0 except
   in the last column, where Ax(W−1,y) is minus the sum of B in rows
   below y (indices 0 through y−1). Reduce all phases modulo four.
   Keep any valid explicitly supplied links unchanged.” A different
   flat connection can change both amplitudes and roots.
4. **Contact and oriented phases, §3.1–2.** Replace “Elsewhere stream”
   with “At the old site swap the two selected complex E and W entries,
   even for zero impulse. Then stream every channel at every site for
   both signs. Flip the selector only for nonzero Q.” For an outgoing
   channel at z the exponent is sign times T(z) plus the signed link
   contribution, equivalently sign times the sum of T(z) and one of
   Ax'(z), Ay'(z), −Ax'(z−xhat), −Ay'(z−yhat) in E,N,W,S order.
   Use the updated connection even on inactive carrier edges.
5. **Exact domain, §2 and §3.2–3.** Specify “Only the input electric
   components of a step must be multiples of four. Validate every output
   in the codec domain. A valid output may have no successor.” Thus E1
   may end at Ex=5. Use unbounded intermediate arithmetic and reject
   unencodable final grids. No extra rounding of the Faraday term.
6. **Directed allocation, §3.3.** Spell out the positive parts of
   (request_x, request_y, −request_x at L, −request_y at Dn), in order,
   spending only remaining old neg. A reverse grant is negative on the
   preceding positive edge. Zero N forces old and new p to zero.
   Round the signed fraction once, nearest with even ties. Demand is
   distinct from granted electron flux, and J includes minus that flux.
7. **Spatial and time indices, §3.4.** Specify “Rx Jy at z means
   Jy(z)+Jy(z+xhat) on positive links, with analogous Ry Jx. Use old
   rho including both walks, the newly computed face b and the total
   conventional current of this step. Credit D W once per site.” This
   prevents replacing the shifted link by one sharing its head or using
   the old B. No box-wide residual is distributed.
8. **Grain identity and empty sites, §3.4–5.** Specify “ID is the
   original tuple index forever. Bin by old integer cell, ignoring
   remainder. The minimum resident ID takes the complete credit and both
   impulse components. All others coast. A vacant site accepts exactly
   (0,0,0), even when the tag is present. New arrivals cannot pay.”
   The tag is a separate recipient. Ties in drift choose the larger
   unwrapped coordinate, so −m stays in the cell while +m moves right.
9. **Import boundary, §§2 and 7.** Specify “The tag site is exactly two
   plain integers. At t=0 also enforce rest, centered remainders,
   row-major grain placement and per-site neutral walks. Derive a missing
   origin only there. At later ticks require an explicit matching origin.
   A matching origin alone cannot authenticate a history.” This harness
   validates the site pair before calling the frozen reference. The
   low-level reference alone assumes a well-shaped site argument.
10. **Inherited commitment and ranges, §7.** Add normative links to
    [EM §3](../docs/contracts/CONTRACT_LatticeEM_v0.2.md) and
    [joint §4](../docs/contracts/CONTRACT_CoupledBlock_v0.1.md).
    Specify ruleset 0x454D0002, uint64 dimensions, tick and n0, signed
    int64 planes, 0 <= pos <= M, neg >= 0 and absolute amplitude
    components below 2^63. Encode empty sites, both walk headers
    including zero mixes, and raw inner roots in +,− order. The outer
    sign/length format applies only to origin and body words. Zero
    consumes nine zero bytes. T belongs to replay inputs. Keep the
    following nonzero-flux test vector beside the rule.

For seed 0x5A4220261226 + 129 at t=0 the default lift has W=4, H=5 and
n0=23. The test named test_nontrivial_commitment_vector regenerates this
post-run fixture with negative origin momenta.

    EM    21724806771837a9e5926a6b0f3fc07b7f0df1e4556fdc6b01e50130841b23a1
    plus  d91f4a9a77c8f532edf626c28bc784aed2ecaf7d330875780ec37f79758c0f4c
    minus b2381f5b544fb4c77044875f8a213e03b01025c8759a03f3016d3937790b8801
    v0.4  db01e73524459a43389f9520ca0d3c211662a5632c3cf632a8966e66e3702bad

## Reproduction

Apply the five files at the pinned base with UTF-8 and LF endings, keeping
the final LF of each file. From the repository root on CPython 3.12.16
(Linux x86-64 here), use the following commands. No connections, special
hardware or third-party runtime packages are needed for the two runners.
Use pytest for tests, Ruff and mypy for the static checks.

    sha256sum runs/2026-12-26_recoiling_walker_cleanroom_REGISTRATION.md
    PYTHONPATH=src:. python experiments/recoiling_walker_differential.py > /tmp/zb.first
    PYTHONPATH=src:. python experiments/recoiling_walker_differential.py > /tmp/zb.replay
    cmp /tmp/zb.first /tmp/zb.replay
    sha256sum /tmp/zb.first
    PYTHONPATH=src python experiments/recoiling_walker.py > /tmp/zb.ya
    sha256sum /tmp/zb.ya
    python -m pytest -q tests/test_recoiling_walker_differential.py tests/test_recoiling_walker.py tests/test_recoiling_walker_oracle.py
    ruff check impl/recoiling_walker_ref.py experiments/recoiling_walker_differential.py tests/test_recoiling_walker_differential.py
    MYPYPATH=src mypy --explicit-package-bases impl/recoiling_walker_ref.py experiments/recoiling_walker_differential.py tests/test_recoiling_walker_differential.py

First execution stdout follows. Group columns are histories / transitions /
snapshots. Each root checksum uses concatenated raw 32-byte roots in run
order. Stdout itself is hashed as UTF-8 with LF.

    ZB-1 registration SHA-256 3c028f72f40476c90779a22337b4788271b64fb0ff2acfff1bc1f2fa0262d394
    Base cc755983685a16f9915fa4a287f4bc52e915da79 | source pins OK
    YA-1: 4 turns / 64 steps / 68 snapshots; incl. H0 and E1: 6 / 81 / 87
    YA-1 SHA-256 0bd09035eb1a99672ac1a512b1f1ca3baadfbae3a7e6eacb48425aac4c72e4c1
    vacuum 64 / 256 / 320 SHA-256 f1d1fa552c2590e0b210ea2fdddf98750188fd0799445d37fd859af694f62196
    plasma 64 / 256 / 320 SHA-256 14d521765c05f960ba4cd68540a799e96c60d7308b51813002b692959f8d8f0b
    ties 64 / 64 / 128 SHA-256 0685205729d66f7291b301b88464c2e757b71623d8879e0f5570f0ee734e7059
    brake 32 / 128 / 160 SHA-256 5e487c6822005af41d05ad3e16e53c304bd7c0418a1686882415057255d4b88d
    crowd 32 / 64 / 96 SHA-256 ff05ef8a3a96f89838c0b5e0907fbde34f28ea23a9ba019beab492653840a16a
    Seeded: 256 / 768 / 1024 SHA-256 a99653b47c61daf492fb78f386d68f5f3af854fdf69a893ada88fcb48680ea12
    All roots SHA-256 3f33102ecd1b89cc0327efca467dc7ce4ce71d89846ce3ec49173978b56e70c8
    site-snapshots 137053 | EM values 959371 | Gaussian channels 1096424 | bodies 138164
    PASS ZB-1 | 262 histories | 849 transitions | 1111 snapshots | 0 differences | 0 rejected

## Regression checks and limits

The original YA-1 experiment independently reproduced its 87-root fixture
and stdout digest, including the 51 heavy comparisons with v0.3. All 51
targeted tests passed (27 new, 24 existing) with pytest 9.2.0. An installed
AnyIO plugin emitted one pytest deprecation warning. Ruff 0.17.8 and
mypy 2.5.0 passed on all three new Python files. The runner verified
its pins before constructing any cases. The tests also exercised changed
registration, reference, helper and runner bytes in memory.

Eight isolated observation faults were each detected. They changed the
selector, tag remainder, offsetting grain fuels, negative EM copy, a
norm-preserving channel phase, total account, inner root or outer root.
For the first six, even substituting the clean final root did not hide the
fault. Other tests cover the 7 by 7 worked example, scarce donor order,
no same-step regrant, phase covariance, zero-impulse swaps, both half
ties, the vacant-cell failure and atomic budget and speed rejection.

The finite corpus covers valid histories to depths 1 through 16. The
seeded families deliberately preserve divisibility where several steps
are required. They do not estimate a failure probability on arbitrary
inputs. The frozen reference is a model for these valid inputs. Use it
with the adapter for inherited codec checks, which run at every compared
snapshot. It is not a standalone production parser for malformed states.
The review covers the scalar recoil path and the three named test files.
No repository-wide test result, hardware experiment or continuum
interpretation follows from these comparisons.

## Claude acceptance rerun (2026-12-26, 4 AM ET)

Claude re-ran the frozen runner unchanged: first run and replay both gave stdout `4d15fecc...3d22`, and YA-1 gave `34b462a9...dfec`, matching this note. The ZD documentation pass had added a weight-growth note box to the v0.4 contract and a comment line to `closed_system.py`; both would break this runner's source pins, so Claude kept the pinned v0.4 text and module unchanged. The same bound (`n0 << m`, and m = 0 in v0.4) is stated in the v0.3 contract, the roadmap and the white paper.
