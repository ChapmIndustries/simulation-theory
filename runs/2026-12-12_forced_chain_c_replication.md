# C ledger independently rebuilds the four published forced channel chains (ruleset 3)

Date: 2026-12-12. Script: `experiments/forced_chain_c_replication.py`. Data: `2026-12-12_forced_chain_c_replication.json`.

## Question

`runs/2026-12-12_forced_channel_chain.md` published four 5,136-block Poiseuille chains (128 x 34 box, walls on the first
and last rows, body force in direction 0, threshold 5,951,424) built by the NumPy engines and replayed by the Python
reference. Both share one author and one language. Does a program that shares no code with them, given only the public
parameters, arrive at the same chains?

## Method

`impl/c/stledger.c --forced K THRESHOLD` is the second implementation of SPEC_CoreLedger section 11: its own BLAKE2b
(RFC 7693), collision rule written from the rule text, force key (8-byte digest) and SplitMix64 draw, Merkle state root,
header layout and conservation book. For each published run it received the seed, box, density 1/4, wall list, direction
and threshold, computed 5,135 ticks, and printed every header. The script compared the last line with the published
identity, then asked the C validator (`--verify --forced`) to replay the chain it had printed, and four copies with one
field of block 2,567 raised by one.

## Result

| seed | blocks | C tip hash equals published tip hash | firings, force impulse, obstacle impulse equal | C build | C replay | 4 tampered copies |
|---|---|---|---|---|---|---|
| 61..61 | 5,136 | yes (a1bf0b9a...00d5) | yes | 25.1 s | ok, 26.7 s | all rejected at 2,567 |
| 62..62 | 5,136 | yes (0aceed09...ce68) | yes | 24.6 s | ok, 24.1 s | all rejected at 2,567 |
| 63..63 | 5,136 | yes (0b37979f...9aba) | yes | 24.6 s | ok, 23.7 s | all rejected at 2,567 |
| 64..64 | 5,136 | yes (b727760c...798d) | yes | 24.8 s | ok, 26.5 s | all rejected at 2,567 |

Tampered fields: cumulative firings, force impulse (first component), momentum (first component), mass.

Each tip hash commits to its parent hash and so to every earlier header, and each header commits to the state root of
its 4,352 cells. Under the collision resistance of those commitments, equal tip hashes establish agreement on all
4 x 5,135 = 20,540 committed state transitions (89,390,080 cell updates, 19,621 force firings). This is
cross-implementation deterministic reproducibility for these workloads. It says nothing about transient buffers
inside either program, other initial conditions, or the physics.

Timing, one core of the cloud container, for context only: C builds or replays a chain in about 24 s; the pure-Python
reference replay took about 128 s per chain in the original run. Both hash every cell every block.

## What this does and does not show

- Shows: ruleset 3 as written in the spec is implementable twice with identical bytes; the published chains are
  reproducible by a stranger with a C compiler and no Python.
- Does not show: independence of authorship (all implementations were written by Claude from the same spec, so a
  shared misreading of the spec would pass; an implementation by another author is the open step), independent
  execution by a third party, universal equivalence of the programs, or anything new about the physics (same
  chains, same viscosity).
- The script uses only the inputs the published record declares (`seed_hex`, box, `a`, `d`, `k`, `threshold`), and
  treats any validator exit other than 0 with "ok" or 4 with "reject" as a failure of the script.
- CI, on every push: the quick mode (one 61-block chain compared hash by hash with the Python engine, replayed, and a
  tampered copy rejected) and `--tips` (all four published chains rebuilt at full size in C, identities compared,
  about 2 minutes). The replay and tampering of the full chains (about 6 minutes in total) is rerun by hand.

## After review (ChatGPT and Grok, same day)

Neither found a P0. Fixed in the same pull request, none of which changes a byte of any chain (the table above is
from the rerun on the fixed code):
- C conservation book evaluated per transition (bounded terms) and cumulative obstacle impulse accumulated with
  checked arithmetic, so no signed overflow can be evaluated even at the edge of i64; direct boundary tests of the
  cumulative books through `--book`, compared with the reference's header check.
- The C validator accepts any producer (`producer=<hex>` on a line), as the reference does, and binds it.
- `--force-draw` takes the whole u64 tick range; `--headers` prints the encoded header for byte-level comparison;
  options in any order; NUL bytes, over-long lines and read errors reject instead of ending the input.
- Mutation testing: 17 deliberate faults planted in the C forcing path (digest size, tick index, swapped
  coordinates, comparator, source channel, obstacle exemption, draw bits, impulse sign, non-cumulative firings, book
  sign, genesis commitment and domain tag, header field, skipped ticks, force before streaming); the differential
  checks catch all 17
  (`tests/test_c_impl.py`). One needed a new boundary case: a threshold equal to an eligible cell's draw.
- The JSON records compiler, flags, the SHA-256 of `stledger.c` and the commit for the full run.
- Ruleset 3 added to the JavaScript ledger as a third implementation (golden vector with all 181 header bytes, six
  fresh chains equal to Python block for block, each forgery rejected by name).
- Round 2 (ChatGPT approved, Grok closed its findings; record in `docs/reviews/REVIEW_CReplication_PR29_ChatGPT_Grok.md`):
  JavaScript book in exact integers, one strict header check shared by its encoder and validators, collision
  invariant in its forced validator, a stated and tested integer domain (|x| < 2^53); the four published identities
  are pinned in the replication script so a damaged manifest cannot pass; the forcing PRF is written out in the spec
  with check values in the golden file.
