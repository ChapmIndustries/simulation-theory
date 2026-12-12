# Review record: PR #29 (ruleset 3 in the C ledger, independent replication)

Date: 2026-12-12. Reviewers: ChatGPT (GPT-6.2, chatgpt.com) and Grok (grok.com), each two rounds, both reading the
public repository themselves. Relayed by Claude for Chris. Condensed by Claude from the two chats (saved by Claude);
both reviews were static: neither reviewer compiled or ran the code, so test counts and run results are team-reported.

## Outcome

| | Round 1 (528bd2b) | Round 2 (47f0729) |
|---|---|---|
| ChatGPT | request changes: 0 P0, 2 P1, 8 P2; PR 9.3 | APPROVED: 0 P0, 0 P1, 5 new non-blocking P2; PR 9.6 |
| ChatGPT scores | simulator 9.4, ledger 9.1, engineering 9.3 | simulator 9.6, ledger 9.5, engineering 9.6 |
| Grok | mergeable: 0 P0, 0 P1, 4 P2 | all four closed, 1 new P2, no P0 or P1 |
| Grok scores | engineering 8.6, ledger 9.0 | engineering 9.2, ledger 9.3 |

Both agree on what the replication shows: under the collision resistance of the commitments, equal tip hashes establish
agreement on all 20,540 committed transitions of the four published chains; it does not show independent authorship,
third-party execution, universal equivalence or anything about the physics.

## Round 1 findings and what was done

| Finding | Disposition |
|---|---|
| ChatGPT P1-01, Grok P2: signed overflow possible in the C conservation book and obstacle-impulse sum | Fixed: book evaluated per transition with bounded terms; `add_i64`, `force_accumulate` check before adding |
| ChatGPT P1-02: C validator rejected valid chains with a nonzero producer | Fixed: `producer=<hex>` accepted and bound by the hashes; genesis must be zero; tested both rulesets |
| ChatGPT P2-01: `--force-draw` took only half the u64 tick range | Fixed; vectors at 2^63 − 1, 2^63, 2^64 − 2, 2^64 − 1. The chain loop counter stays signed (a chain cannot reach 2^63 blocks) |
| ChatGPT P2-02, Grok P2: overflow boundaries untested | Fixed: `--book` mode, all six directions at the edges of u64 / i64, compared with the Python header check |
| ChatGPT P2-03: script rebuilt the seed from a 4-byte prefix | Fixed: the published record carries `seed_hex`, `a`, `d`, `k`; only declared inputs are read |
| ChatGPT P2-04: quick mode did not require the genuine chain to verify | Fixed; any validator exit other than 0/ok or 4/reject aborts |
| ChatGPT P2-05: end of input and read error conflated; NUL bytes | Fixed: own line reader; read errors, NUL bytes, over-long lines reject. Expected-tip option not added (the script compares the tip) |
| ChatGPT P2-06: "every header field" overstated 11 printed fields | Fixed: wording, and `--headers` compares all 148 / 181 encoded bytes with Python |
| ChatGPT P2-07: JS spread of a large obstacle list | Confirmed (Node throws at 150,000 arguments) and fixed |
| ChatGPT P2-08: calibration path claim too absolute | Claim narrowed to path strings; hardening against link aliases not done |
| Grok P2: fragile `--forced` argv handling | Fixed: option loop, any order, each once, usage on unknown options |
| Grok P2: JavaScript ledger lacked ruleset 3 | Done: third implementation, golden vector with all header bytes, differential and forgery tests |
| ChatGPT section 5: mutation testing | Done: 17 planted faults in the C forcing path, all caught; found one blind spot (threshold equal to a draw) |
| ChatGPT 6.3: record compiler, flags, commit | Done (JSON `environment`); CI rebuilds all four full-size chains on every push |

## Round 2 findings (all non-blocking) and what was done

| Finding | Disposition |
|---|---|
| ChatGPT P2-R2-01: JS conservation book could round near 2^53 | Fixed: book in BigInt; block builder refuses fields outside the safe-integer domain |
| ChatGPT P2-R2-02: JS encoder less strict than Python's | Fixed: shared `checkBlock` used by encoder and both validators; unsigned helper; direct rejection tests |
| ChatGPT P2-R2-03: JS forced validator skipped the collision invariant | Fixed: shared helper in both validators |
| ChatGPT P2-R2-04: full replication could pass on an empty manifest | Fixed: the four published identities are pinned in the script; damaged manifests are refused (tested) |
| ChatGPT P2-R2-05: one mutation label overstated | Fixed: renamed, and a real collide-force-stream ordering mutant added (caught) |
| Grok P2: JS header integers limited to safe integers | Kept as a stated, tested domain limit (spec section 11); Python and C cover the full wire range |

## Still open, by both reviewers

- An implementation written by a different author from the specification and golden vectors alone (Grok agreed to
  write one). To make that possible the forcing PRF is now spelled out in SPEC_CoreLedger section 11 with check values.
- A wider compiler and architecture matrix for the C ledger; formal equivalence arguments beyond differential tests.
- Time-varying committed forcing; forced chains in the explorer page.
