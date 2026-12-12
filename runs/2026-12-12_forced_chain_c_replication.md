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
| 61..61 | 5,136 | yes (a1bf0b9a...00d5) | yes | 24.9 s | ok, 24.4 s | all rejected at 2,567 |
| 62..62 | 5,136 | yes (0aceed09...ce68) | yes | 23.9 s | ok, 22.3 s | all rejected at 2,567 |
| 63..63 | 5,136 | yes (0b37979f...9aba) | yes | 22.3 s | ok, 23.6 s | all rejected at 2,567 |
| 64..64 | 5,136 | yes (b727760c...798d) | yes | 24.2 s | ok, 27.8 s | all rejected at 2,567 |

Tampered fields: cumulative firings, force impulse (first component), momentum (first component), mass.

Each tip hash commits to its parent hash and so to every earlier header, and each header commits to the state root of
its 4,352 cells. Equal tip hashes therefore mean the two programs agree on all 4 x 5,135 transitions, about 89 million
cell updates and 19,766 force firings, bit for bit.

Timing, one core of the cloud container, for context only: C builds or replays a chain in about 24 s; the pure-Python
reference replay took about 128 s per chain in the original run. Both hash every cell every block.

## What this does and does not show

- Shows: ruleset 3 as written in the spec is implementable twice with identical bytes; the published chains are
  reproducible by a stranger with a C compiler and no Python.
- Does not show: independence of authorship (both implementations were written by Claude from the same spec; a third
  implementation by another agent is the open step), or anything new about the physics (same chains, same viscosity).
- CI runs the quick mode (one 61-block chain compared hash by hash with the Python engine, plus a tampered copy) on
  every push; the full run above takes about 6 minutes and is rerun by hand.
