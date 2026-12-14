# Rule-by-rule mutation matrix of the verify tool (2026-12-14)

**Question (ChatGPT ENG47 and Grok, reviews of PR 62):** the file of tampered chains had 476 cases (510 since version 0.2 of its generator, below), but does each
consensus rule have a case that fails when a validator breaks exactly that rule? Agreement between four
implementations does not show it, and a count of cases does not either.

**Method.** `experiments/validator_mutation_matrix.py` holds 81 one-line changes (44 written here, 20 proposed by Grok in its review of pull request 63, and 17 single-field faults R4 to R8, H7 to H13 and F8 to F12 written by Grok in its review of pull request 64, which split the composite faults R1, R3 and H3 into one field each) to `impl/c/stledger.c`, each
breaking one rule (collision, tie bit, streaming, obstacle impulse, body force, state root, header, genesis
commitment, chain text, command line, number parsing and argument ranges). Each broken tool is built and run through `impl/check_validator.py` against
`tests/golden/tampered_chains_v0_1.json`. "Cases that catch it" is the number of the 510 cases the broken tool
fails; "of which tampered" excludes the honest chains; "Chains" is how many of the five base chains (plus the
command-line group) catch it. "Other commands that catch it" counts seven
command lines outside the verify command (`--selftest`, `--force-draw`, `--book`, building a chain), which the file does not
exercise. The unbroken tool passes all 510 cases and the seven commands.

    python experiments/validator_mutation_matrix.py          # about 30 s on 4 cores; exit 1 on an unlisted survivor
    python -m pytest -q tests/test_validator_mutation_matrix.py

**Result (third run, 11 AM 2026-12-14, 81 tools): 77 are caught; of the four survivors two cannot be reached by any input (P5, P20) and two are equivalent programs, not faults (F11, F12). Second run (64 tools, file version 0.2): 62 caught, the same two unreachable. First run (44 tools, 476 cases): 43 caught, survivor F2, a real gap that version 0.2 closes.**

| Id | Area | Rule the validator must enforce | Broken tool | Cases that catch it | of which tampered | Other commands that catch it | Chains | One case that catches it |
|---|---|---|---|---:|---:|---:|---:|---|
| C1 | collision | A head-on pair turns by the side its tie bit names | the two turns swapped | 356 | 329 | 0 | 9 | `r3-long/honest/whole` |
| C2 | collision | A head-on pair always turns | head-on pairs pass through each other | 356 | 329 | 0 | 9 | `r3-long/honest/whole` |
| C3 | collision | Three particles at 120 degrees {0,2,4} reverse | that triple left unchanged | 118 | 98 | 0 | 8 | `r3-long/honest/whole` |
| C4 | collision | Three particles at 120 degrees {1,3,5} reverse | that triple left unchanged | 205 | 186 | 0 | 6 | `r3-long/honest/whole` |
| C5 | collision | An obstacle cell sends every particle back (i to i+3) | obstacle cells let particles through | 171 | 157 | 0 | 4 | `r3-long/honest/whole` |
| T1 | tie bit | The tie bit of block n+1 is drawn at tick n (the parent height) | tick n+1 used | 274 | 252 | 0 | 8 | `r3-long/honest/whole` |
| T2 | tie bit | The tie bit is the lowest bit of the digest's first byte | the second-lowest bit used | 279 | 254 | 0 | 8 | `r3-long/honest/whole` |
| T3 | tie bit | The tie bit hashes the cell as (q, r) | hashed as (r, q) | 344 | 317 | 0 | 9 | `r3-long/honest/whole` |
| S1 | streaming | A particle in channel i moves one cell along direction i | moved against its direction | 356 | 329 | 0 | 9 | `r3-long/honest/whole` |
| S2 | streaming | The box is periodic in both directions | particles stop at the box edge | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| S3 | streaming | The obstacle flag stays on its cell | the flag is lost after one tick | 180 | 166 | 0 | 4 | `r3-long/honest/whole` |
| I1 | obstacle impulse | Momentum absorbed by obstacles is added to the impulse fields | impulse never booked | 180 | 166 | 0 | 4 | `r3-long/honest/whole` |
| I2 | obstacle impulse | The impulse fields are cumulative from genesis | per-block impulse written | 166 | 152 | 0 | 4 | `r3-long/honest/whole` |
| F1 | force | The force draw of block n+1 uses tick n | tick n+1 used | 100 | 91 | 0 | 4 | `r3-long/honest/whole` |
| F2 | force | A cell fires only when draw < threshold (strict) | fires when draw <= threshold | 2 | 1 | 0 | 1 | `r3-draw-equals-threshold/boundary/draw-equals-threshold` |
| F3 | force | Obstacle cells are never forced | obstacle cells forced like fluid | 6 | 4 | 0 | 2 | `r3-long/honest/whole` |
| F4 | force | The force draw hashes the cell as (q, r) | hashed as (r, q) | 100 | 91 | 0 | 4 | `r3-long/honest/whole` |
| F5 | force | The firing count is cumulative from genesis | per-block count written | 178 | 163 | 0 | 6 | `r3-long/honest/whole` |
| F6 | force | Force impulse is 2 x firings x direction | 1 x firings written | 101 | 91 | 0 | 5 | `r3-long/honest/whole` |
| F7 | force | The force key is derived from the chain's seed | a fixed key used | 100 | 91 | 0 | 4 | `r3-long/honest/whole` |
| R1 | state root | Each leaf binds the cell's coordinates | leaf is the cell byte alone | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| R2 | state root | An odd node is promoted, never duplicated | odd node hashed with itself | 306 | 283 | 0 | 6 | `r3-channel/honest/whole` |
| R3 | state root | The root binds the box width and height | box size left out of the root | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| H1 | header | Each block's parent field is the hash of the previous header | genesis commitment copied forward | 356 | 329 | 0 | 9 | `r3-long/honest/whole` |
| H2 | header | The block hash binds the producer field | producer hashed as zero | 8 | 4 | 0 | 4 | `r3-channel/producer/set-and-bound` |
| H3 | header | The whole claimed line equals the recomputed line | line not compared | 398 | 398 | 0 | 6 | `r3-long/field/mass@43` |
| H4 | header | The whole claimed line equals the recomputed line | only the first 70 characters compared | 139 | 139 | 0 | 5 | `r3-long/field/mass@43` |
| H5 | header | Genesis has the zero producer | genesis may name a producer | 4 | 4 | 0 | 4 | `r3-channel/producer/genesis-nonzero` |
| H6 | header | The producer is lower-case hex | upper case accepted | 8 | 8 | 0 | 4 | `r3-channel/producer/mixed-case` |
| G1 | genesis | The commitment binds the density denominator | denominator left out | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| G2 | genesis | The commitment binds the obstacle list | obstacle hash left out | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| G3 | genesis | The commitment binds width then height | height then width | 306 | 283 | 0 | 6 | `r3-channel/honest/whole` |
| G4 | genesis | Obstacles are a set: duplicates do not change the chain | duplicates kept | 2 | 0 | 0 | 2 | `r3-channel/honest/obstacle-order` |
| G5 | genesis | Obstacles are a set: order does not change the chain | list hashed in the order given | 2 | 0 | 0 | 2 | `r3-channel/honest/obstacle-order` |
| G6 | genesis | A channel is filled when draw mod D < A (strict) | filled when draw mod D <= A | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| G7 | genesis | Obstacle cells start empty | obstacle cells seeded like fluid | 204 | 188 | 0 | 4 | `r3-long/honest/whole` |
| G8 | genesis | Ruleset 3 commits the force threshold | threshold left out of the commitment | 219 | 202 | 0 | 6 | `r3-long/honest/whole` |
| G9 | genesis | Ruleset 3 commits the force direction | direction left out of the commitment | 109 | 102 | 0 | 2 | `r3-long/honest/whole` |
| G10 | genesis | A forced chain has its own commitment (not ruleset 1's) | ruleset-1 commitment used | 219 | 202 | 0 | 6 | `r3-long/honest/whole` |
| X1 | chain text | An empty chain is rejected | empty input accepted | 4 | 4 | 0 | 4 | `r3-channel/structure/empty` |
| X2 | chain text | A zero byte in a line is rejected | text after a zero byte ignored | 4 | 4 | 0 | 4 | `r3-channel/malformed/nul-then-valid@4` |
| X3 | chain text | An over-long line is rejected | over-long line skipped, next line read | 5 | 5 | 0 | 5 | `r3-channel/malformed/long-line@1` |
| X4 | chain text | Lines end with a newline only | carriage return before the newline dropped | 8 | 8 | 0 | 4 | `r3-channel/malformed/carriage-return@0` |
| U1 | command line | --verify comes before --forced | either order accepted | 1 | 1 | 0 | 1 | `usage/forced-before-verify` |
| P1 | arguments | The seed argument may be written in upper-case hex | upper-case digits refused | 1 | 0 | 0 | 1 | `r1-upper-case-seed/boundary/upper-case-seed` |
| P2 | selftest | The self-test compares with the RFC 7693 digest | last digit of the expected digest changed | 0 | 0 | 1 | 0 | `command: selftest` |
| P3 | numbers | A signed decimal has no leading zero and is never -0 | leading zeros and -0 accepted | 2 | 2 | 0 | 1 | `usage/a-minus-zero` |
| P4 | chain text | The verdict ok N names the last height | ok N+1 printed | 31 | 0 | 0 | 9 | `r3-long/honest/whole` |
| P5 | numbers | A cumulative impulse that leaves 64 bits is an error | first component added unchecked | 0 | 0 | 0 | 0 | none (survives) |
| P6 | arguments | An obstacle with a negative coordinate is refused | negative coordinates accepted | 1 | 1 | 0 | 1 | `usage/obstacle-negative` |
| P7 | arguments | A box side is at most 65536 | sides up to 100000 accepted | 1 | 1 | 0 | 1 | `usage/box-too-large` |
| P8 | arguments | d is at most 2^32 - 1 | d up to 2^33 - 1 accepted | 2 | 2 | 0 | 1 | `usage/d-too-large` |
| P9 | arguments | a is at most d | a = d + 1 accepted | 1 | 1 | 0 | 1 | `usage/a-above-d` |
| P10 | arguments | The force threshold is at most 2^32 | thresholds up to 2^33 accepted | 1 | 1 | 0 | 1 | `usage/force-threshold-too-large` |
| P11 | arguments | The force direction is 0 to 5 | direction 6 accepted | 1 | 1 | 0 | 1 | `usage/force-direction-6` |
| P12 | numbers | A hash is exactly 64 hex digits | longer strings accepted | 9 | 9 | 0 | 5 | `usage/seed-long` |
| P13 | numbers | A character that is not a hex digit is refused | such characters read as a digit | 3 | 3 | 0 | 1 | `usage/seed-plus` |
| P14 | arguments | Every obstacle entry is q,r | the check for the comma removed | 2 | 2 | 0 | 1 | `usage/obstacle-empty-entry` |
| P15 | numbers | An unsigned decimal has no leading zero | leading zeros accepted | 0 | 0 | 1 | 0 | `command: force-draw tick 00` |
| P16 | numbers | A signed decimal outside 64 bits is refused | the value saturates instead | 0 | 0 | 1 | 0 | `command: force-draw q 2^63` |
| P17 | numbers | An unsigned decimal outside 64 bits is refused | the value saturates instead | 0 | 0 | 1 | 0 | `command: force-draw tick 2^64` |
| P18 | arguments | A negative number of ticks is refused | negative tick counts accepted | 0 | 0 | 1 | 0 | `command: build a chain of -1 ticks` |
| P19 | arguments | A box side is at least 4 | smaller boxes accepted | 1 | 1 | 0 | 1 | `usage/box-too-small` |
| P20 | selftest | The self-test fails when the digest differs | the self-test always succeeds | 0 | 0 | 0 | 0 | none (survives) |
| R4 | state root | Each leaf binds the cell's q coordinate | leaf ignores q | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| R5 | state root | Each leaf binds the cell's r coordinate | leaf ignores r | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| R6 | state root | The root binds the box width | width left out of the root | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| R7 | state root | The root binds the box height | height left out of the root | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| R8 | state root | Left and right children are ordered in the tree | left and right child swapped | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| H7 | header | The claimed mass equals the recomputed mass | mass printed as 0 in the recomputed line | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| H8 | header | The claimed momentum along e1 equals the recomputed one | that momentum printed as 0 | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| H9 | header | The claimed momentum along e2 equals the recomputed one | that momentum printed as 0 | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| H10 | header | The claimed obstacle impulse along e1 equals the recomputed one | that impulse printed as 0 | 171 | 157 | 0 | 4 | `r3-long/honest/whole` |
| H11 | header | The claimed obstacle impulse along e2 equals the recomputed one | that impulse printed as 0 | 171 | 157 | 0 | 4 | `r3-long/honest/whole` |
| H12 | header | The claimed height equals the recomputed height | height printed as 0 | 356 | 329 | 0 | 9 | `r3-long/honest/whole` |
| H13 | header | The claimed state root equals the recomputed one | state root printed as zeros | 404 | 373 | 0 | 9 | `r3-long/honest/whole` |
| F8 | force | A force needs the source channel occupied | that check removed | 219 | 202 | 0 | 6 | `r3-long/honest/whole` |
| F9 | force | A force needs the target channel empty | that check removed | 219 | 202 | 0 | 6 | `r3-long/honest/whole` |
| F10 | force | A firing count that leaves its wire range is an error | the range check removed | 0 | 0 | 1 | 0 | `command: book: firing count past the wire range` |
| F11 | force | Force impulse along e1 is computed by the checked routine | computed inline as 2 x firings x direction | 0 | 0 | 0 | 0 | none (survives) |
| F12 | force | Force impulse along e2 is computed by the checked routine | computed inline as 2 x firings x direction | 0 | 0 | 0 | 0 | none (survives) |

## Reading it honestly

- **Physics and hashing rules (C, T, S, I, F, R, G1 to G3, G6 to G10, H1)** are caught because the broken tool can
  no longer rebuild an honest chain, so every case built on that chain fails. That is real coverage of the rule (a
  validator with the fault cannot pass the file), but it is coverage by the honest chains, not by a forgery made
  for that rule. Forgeries made for single physical steps (one wrong collision before streaming, a moved obstacle,
  an impulse changed with the firing count kept) are still to be added, as ChatGPT's P2-ENG62-04 asks.
- **Rules about what must be refused (H2 to H6, X1 to X4, U1)** can only be caught by a tampered case, and each is.
- **Thin coverage.** G4 and G5 (obstacles are a set) are caught by the 2 `honest/obstacle-order` cases; U1, P1, P6,
  P7, P9, P10, P11 and P19 by 1 case each. F3 (obstacle cells are never forced) was caught on one chain; since
  version 0.2 on two (`r3-obstacles-full-force` was added for it).
- **F2, the survivor of the first run, is now caught.** Version 0.2 adds two chains with the same seed whose
  threshold is the 32-bit draw of a cell eligible at tick 0, and that draw plus one. With draw = threshold the cell
  must not fire; with draw = threshold - 1 it must. A tool that fires on equality fails the first chain and accepts
  the forged block 1 of the third case. ChatGPT (P1-ENG63-01) was right that the earlier sentence here, which said
  the `--force-draw` vectors and the threshold 2^32 chain covered this rule, was wrong: neither tests the comparison.
- **Grok's 20 additional faults (P1 to P20).** Grok reported 13 caught and 7 survivors against the 476 cases. Rerun
  here: 12 of its 13 are caught as it said. P5 as Grok wrote it left a variable unset (caught by accident, 156
  cases); rewritten as a wrapping addition it survives, and it is listed as a known survivor because the check is
  unreachable from genesis. Of Grok's seven survivors, P1 (upper-case seed) is now caught by a new case; P2, P15,
  P16, P17 and P18 sit outside the verify command and are caught by the six command lines added to this script, not
  by the file; P20 (a self-test that cannot fail) is unkillable on a machine whose BLAKE2b is right.
- **Two known survivors, both stated in the script with the reason:** P5 and P20.
- **Composite faults (ChatGPT P2-ENG63-03).** H3, H4, R1, R3 and G10 each disable more than one check; the
  field-by-field versions ChatGPT lists (R4 to R8, H7 to H13, F8 to F12) and a matrix for the checkpoint rules
  (CP1 to CP7) are not written yet. The 64 are fault injections chosen by hand, some single and some composite.
- **H2 (ChatGPT P2-ENG63-02)** is a hashing fault as well as a refusal fault: an honest chain with a producer can
  catch it. Only H3 to H6, X1 to X4 and U1 need a tampered case.
- **Not a mutation score of the whole tool.** The 64 changes were chosen by hand, one per rule in the specification;
  they are not an automatic sweep of every operator in the source, and they were run on the C tool only. The Go and
  Python tools have their own, smaller planted-fault tests in `tests/test_tamper_vectors.py`.
- One first-draft mutant (over-long line cut short and read on) was behaviourally equivalent, because a cut line can
  never equal a recomputed line; it was replaced by "over-long line skipped", which the file catches.

## Third run: single-field faults (11 AM run, 2026-12-14)

Grok wrote 17 faults that each touch one field (leaf q, leaf r, root width, root height, child order; each of the
seven header fields; the two occupancy checks of the force; the firing-count range check; the two force-impulse
computations) and ran them in its own sandbox: 81 tools, 77 caught, survivors P5, P20, F11, F12. Rerun here with the
same result. F10 (firing count past its wire range) is caught only by the new `--book` command line, not by any chain.
F11 and F12 replace the checked impulse routine by `2 x firings x direction` inline; because F10's check already
bounds the firing count, the two forms print the same number for every input, so these are equivalent programs and
are listed with that reason in KNOWN_SURVIVORS. Grok's attempt at a chain that reaches the overflow (a forged parent
with 2^62 - 1 firings) is rejected by the unbroken tool and the broken ones alike at the parent, as it must be.
