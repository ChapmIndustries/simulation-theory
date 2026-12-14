# Rule-by-rule mutation matrix of the verify tool (2026-12-14)

**Question (ChatGPT ENG47 and Grok, reviews of PR 62):** the file of tampered chains has 476 cases, but does each
consensus rule have a case that fails when a validator breaks exactly that rule? Agreement between four
implementations does not show it, and a count of cases does not either.

**Method.** `experiments/validator_mutation_matrix.py` holds 44 one-line changes to `impl/c/stledger.c`, each
breaking one rule (collision, tie bit, streaming, obstacle impulse, body force, state root, header, genesis
commitment, chain text, command line). Each broken tool is built and run through `impl/check_validator.py` against
`tests/golden/tampered_chains_v0_1.json`. "Cases that catch it" is the number of the 476 cases the broken tool
fails; "of which tampered" excludes the honest chains; "Chains" is how many of the five base chains (plus the
command-line group) catch it. The unbroken tool passes all 476.

    python experiments/validator_mutation_matrix.py          # about 15 s on 4 cores; exit 1 on an unlisted survivor
    python -m pytest -q tests/test_validator_mutation_matrix.py

**Result: 43 of 44 broken tools are caught; one survives and is a real gap in the file.**

| Id | Area | Rule the validator must enforce | Broken tool | Cases that catch it | of which tampered | Chains | One case that catches it |
|---|---|---|---|---:|---:|---:|---|
| C1 | collision | A head-on pair turns by the side its tie bit names | the two turns swapped | 324 | 301 | 5 | `r3-long/honest/whole` |
| C2 | collision | A head-on pair always turns | head-on pairs pass through each other | 324 | 301 | 5 | `r3-long/honest/whole` |
| C3 | collision | Three particles at 120 degrees {0,2,4} reverse | that triple left unchanged | 110 | 94 | 4 | `r3-long/honest/whole` |
| C4 | collision | Three particles at 120 degrees {1,3,5} reverse | that triple left unchanged | 183 | 166 | 4 | `r3-long/honest/whole` |
| C5 | collision | An obstacle cell sends every particle back (i to i+3) | obstacle cells let particles through | 156 | 143 | 3 | `r3-long/honest/whole` |
| T1 | tie bit | The tie bit of block n+1 is drawn at tick n (the parent height) | tick n+1 used | 246 | 228 | 4 | `r3-long/honest/whole` |
| T2 | tie bit | The tie bit is the lowest bit of the digest's first byte | the second-lowest bit used | 252 | 230 | 5 | `r3-long/honest/whole` |
| T3 | tie bit | The tie bit hashes the cell as (q, r) | hashed as (r, q) | 312 | 289 | 5 | `r3-long/honest/whole` |
| S1 | streaming | A particle in channel i moves one cell along direction i | moved against its direction | 324 | 301 | 5 | `r3-long/honest/whole` |
| S2 | streaming | The box is periodic in both directions | particles stop at the box edge | 370 | 343 | 5 | `r3-long/honest/whole` |
| S3 | streaming | The obstacle flag stays on its cell | the flag is lost after one tick | 165 | 152 | 3 | `r3-long/honest/whole` |
| I1 | obstacle impulse | Momentum absorbed by obstacles is added to the impulse fields | impulse never booked | 165 | 152 | 3 | `r3-long/honest/whole` |
| I2 | obstacle impulse | The impulse fields are cumulative from genesis | per-block impulse written | 151 | 138 | 3 | `r3-long/honest/whole` |
| F1 | force | The force draw of block n+1 uses tick n | tick n+1 used | 88 | 81 | 2 | `r3-long/honest/whole` |
| F2 | force | A cell fires only when draw < threshold (strict) | fires when draw <= threshold | 0 | 0 | 0 | none (survives) |
| F3 | force | Obstacle cells are never forced | obstacle cells forced like fluid | 5 | 4 | 1 | `r3-long/honest/whole` |
| F4 | force | The force draw hashes the cell as (q, r) | hashed as (r, q) | 88 | 81 | 2 | `r3-long/honest/whole` |
| F5 | force | The firing count is cumulative from genesis | per-block count written | 155 | 143 | 3 | `r3-long/honest/whole` |
| F6 | force | Force impulse is 2 x firings x direction | 1 x firings written | 88 | 81 | 2 | `r3-long/honest/whole` |
| F7 | force | The force key is derived from the chain's seed | a fixed key used | 88 | 81 | 2 | `r3-long/honest/whole` |
| R1 | state root | Each leaf binds the cell's coordinates | leaf is the cell byte alone | 370 | 343 | 5 | `r3-long/honest/whole` |
| R2 | state root | An odd node is promoted, never duplicated | odd node hashed with itself | 278 | 258 | 3 | `r3-channel/honest/whole` |
| R3 | state root | The root binds the box width and height | box size left out of the root | 370 | 343 | 5 | `r3-long/honest/whole` |
| H1 | header | Each block's parent field is the hash of the previous header | genesis commitment copied forward | 324 | 301 | 5 | `r3-long/honest/whole` |
| H2 | header | The block hash binds the producer field | producer hashed as zero | 8 | 4 | 4 | `r3-channel/producer/set-and-bound` |
| H3 | header | The whole claimed line equals the recomputed line | line not compared | 369 | 369 | 5 | `r3-long/field/mass@43` |
| H4 | header | The whole claimed line equals the recomputed line | only the first 70 characters compared | 111 | 111 | 5 | `r3-long/field/mass@43` |
| H5 | header | Genesis has the zero producer | genesis may name a producer | 4 | 4 | 4 | `r3-channel/producer/genesis-nonzero` |
| H6 | header | The producer is lower-case hex | upper case accepted | 8 | 8 | 4 | `r3-channel/producer/mixed-case` |
| G1 | genesis | The commitment binds the density denominator | denominator left out | 370 | 343 | 5 | `r3-long/honest/whole` |
| G2 | genesis | The commitment binds the obstacle list | obstacle hash left out | 370 | 343 | 5 | `r3-long/honest/whole` |
| G3 | genesis | The commitment binds width then height | height then width | 278 | 258 | 3 | `r3-channel/honest/whole` |
| G4 | genesis | Obstacles are a set: duplicates do not change the chain | duplicates kept | 2 | 0 | 2 | `r3-channel/honest/obstacle-order` |
| G5 | genesis | Obstacles are a set: order does not change the chain | list hashed in the order given | 2 | 0 | 2 | `r3-channel/honest/obstacle-order` |
| G6 | genesis | A channel is filled when draw mod D < A (strict) | filled when draw mod D <= A | 370 | 343 | 5 | `r3-long/honest/whole` |
| G7 | genesis | Obstacle cells start empty | obstacle cells seeded like fluid | 189 | 174 | 3 | `r3-long/honest/whole` |
| G8 | genesis | Ruleset 3 commits the force threshold | threshold left out of the commitment | 195 | 181 | 3 | `r3-long/honest/whole` |
| G9 | genesis | Ruleset 3 commits the force direction | direction left out of the commitment | 99 | 92 | 2 | `r3-long/honest/whole` |
| G10 | genesis | A forced chain has its own commitment (not ruleset 1's) | ruleset-1 commitment used | 195 | 181 | 3 | `r3-long/honest/whole` |
| X1 | chain text | An empty chain is rejected | empty input accepted | 4 | 4 | 4 | `r3-channel/structure/empty` |
| X2 | chain text | A zero byte in a line is rejected | text after a zero byte ignored | 4 | 4 | 4 | `r3-channel/malformed/nul-then-valid@4` |
| X3 | chain text | An over-long line is rejected | over-long line skipped, next line read | 4 | 4 | 4 | `r3-channel/malformed/long-line@1` |
| X4 | chain text | Lines end with a newline only | carriage return before the newline dropped | 8 | 8 | 4 | `r3-channel/malformed/carriage-return@0` |
| U1 | command line | --verify comes before --forced | either order accepted | 1 | 1 | 1 | `usage/forced-before-verify` |

## Reading it honestly

- **Physics and hashing rules (C, T, S, I, F, R, G1 to G3, G6 to G10, H1)** are caught because the broken tool can
  no longer rebuild an honest chain, so every case built on that chain fails. That is real coverage of the rule (a
  validator with the fault cannot pass the file), but it is coverage by the honest chains, not by a forgery made
  for that rule. Forgeries made for single physical steps (one wrong collision before streaming, a moved obstacle,
  an impulse changed with the firing count kept) are still to be added, as ChatGPT's P2-ENG62-04 asks.
- **Rules about what must be refused (H2 to H6, X1 to X4, U1)** can only be caught by a tampered case, and each is.
- **Thin coverage.** F3 (obstacle cells are never forced) is caught on one chain only, by 5 cases; G4 and G5
  (obstacles are a set) by the 2 `honest/obstacle-order` cases; U1 by 1 case.
- **Survivor F2: a cell must not fire when its draw equals the threshold.** No committed chain has an eligible cell
  whose 32-bit draw equals the threshold, so a tool that fires on equality passes all 476 cases. The fix is a chain
  whose threshold is set to the draw of one of its own eligible cells; it goes into version 0.2 of the file together
  with the 1,048,576-character line and the field-by-field overflow cases. Until then this rule rests on the
  `--force-draw` golden vectors only.
- **Not a mutation score of the whole tool.** The 44 changes were chosen by hand, one per rule in the specification;
  they are not an automatic sweep of every operator in the source, and they were run on the C tool only. The Go and
  Python tools have their own, smaller planted-fault tests in `tests/test_tamper_vectors.py`.
- One first-draft mutant (over-long line cut short and read on) was behaviourally equivalent, because a cut line can
  never equal a recomputed line; it was replaced by "over-long line skipped", which the file catches.
