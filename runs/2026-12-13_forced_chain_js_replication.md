# JavaScript ledger rebuilds the four published forced channel chains (ruleset 3)

Date: 2026-12-13. Script: `viewer/check_forced_chains.js`. Data: `2026-12-13_forced_chain_js_replication.json`.

## Question

`runs/2026-12-12_forced_channel_chain.md` published four 5,136-block Poiseuille chains (128 x 34 box, walls on the first
and last rows, body force in direction 0, threshold 5,951,424). The C and Go ledgers rebuild them to the published tip
hashes. The JavaScript ledger (`viewer/stledger.js`, the one the browser explorer runs) had the force rule but had only
been compared with Python on 12-block chains in small boxes. The white paper said so: "the JavaScript ledger has not
been run on those". Does it arrive at the same four chains?

## Method

`viewer/check_forced_chains.js` reads only the declared inputs of each published run (seed, box, density 1/4,
direction, threshold; walls built from the box), lets `stledger.js` compute all 5,135 ticks (collide, stream, force,
Merkle state root, header, hash), and compares the last header with the published identity: tip hash, cumulative
firings, force impulse, obstacle impulse, and the genesis commitment. The four published tip hashes are also pinned
inside the script, and a manifest that does not hold exactly those four is refused before anything is built
(tested with three edited manifests). No prediction was registered: this is a pass or fail comparison with numbers
published a day earlier.

## Result

| seed | blocks | tip hash equals published | firings; force impulse; obstacle impulse equal | time |
|---|---|---|---|---|
| 61..61 | 5,136 | yes (a1bf0b9a...00d5) | yes (4,942; (9884, 0); (9768, -22)) | 328 s |
| 62..62 | 5,136 | yes (0aceed09...ce68) | yes (4,902; (9804, 0); (9586, 24)) | 328 s |
| 63..63 | 5,136 | yes (0b37979f...9aba) | yes (4,845; (9690, 0); (9332, -66)) | 326 s |
| 64..64 | 5,136 | yes (b727760c...798d) | yes (4,932; (9864, 0); (9556, 18)) | 326 s |

All four match at the first full run. Nothing in `stledger.js` was changed for this run. Node v22.23.5, one
process per chain, 5.5 minutes of wall time on 4 cores (about 64 ms a block; C needs about 5 ms); 6.2 minutes with
the validator sample described below.

## What it shows, and what it does not

- All four ledger implementations (Python, C, Go, JavaScript) now agree on the 20,544 blocks of the published forced
  chains, not only on the golden vectors. Under collision resistance of the header and state commitments, equal tip
  hashes mean equal transitions at every block.
- It is reproducibility of these four workloads, in one box size, one force direction and one threshold. It is not
  universal equivalence and not new evidence about the physics.
- The JavaScript ledger was written by Claude, as were the Python and C ledgers; only the Go ledger has a different
  author (Grok, from the specification). The run was made on one machine.
- The JavaScript validator (`validateForced`) is run on a sample, not on every block: every 16th block and the last
  (321 per chain, 1,284 in all) are recomputed from the parent state, accepted, and rejected when one firing is added.
  This was added after Grok's review of the pull request and the four chains were built again: same tips. The other
  forgeries are tested on short chains in `tests/test_js_viewer.py`.

## Also in this change: the explorer shows a forced chain

`viewer/explorer.html` gains a world "Driven channel, 48 x 26" (ruleset 3: walls on the first and last rows, force in
direction 0, threshold 2^24, a firing chance of 1/256) and lesson 7, "Driven flow": the header's force fields, the
momentum book (gas momentum + wall impulse - force impulse, constant to the unit), a row-by-row speed profile averaged
over the last 400 blocks with a one-number parabola as a guide, and three header forgeries (hide the force, claim one
extra push, push harder than committed), each rejected by the validator. Checked by hand in headless Chromium: 600
validated blocks, 457 firings, book constant, centre speed about 0.07 cells per tick, no page errors. The profile in a
box that small is noisy and the page says so; it is an illustration, and the measurement is the 128 x 32 run above.
CI has no browser: it checks that the page's script parses, that every ledger function it calls exists, and that the
page's channel parameters give a valid chain whose three forgeries are rejected for the reasons the lesson states.

## Reproduce

```
node viewer/check_forced_chains.js runs/2026-12-12_forced_channel_chain.json          # ~6 min on 4 cores
node viewer/check_forced_chains.js runs/2026-12-12_forced_channel_chain.json --quick  # 300 blocks, ~20 s
```

## Review

Grok, 2026-12-13 (`docs/reviews/REVIEW_ForcedChainsJS_PR46_Grok.md`): pull request 9.0, no P0 or P1. Two P2 findings,
both fixed: the profile bars hid backward flow (now drawn in red, left of the zero line); a hung child process would
wait for ever (now killed after 45 minutes and counted as a failure). Its condition for 9.5, a validator pass over a
published chain in the same CI job, is met by sampling as described above.
