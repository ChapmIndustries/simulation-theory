# REVIEW: file of tampered chains (pull request 47), by Grok

- Reviewer: Grok (grok.com chat, https://grok.com/c/453bbbbd-727f-4781-b014-72bee6a922f8), 2026-12-13, about 2:45 PM ET.
- Reviewed: commit 4c21d187611ef23d6072055805d7e7cfc4b52e41 (412 cases). Saved by Claude; Grok cannot write to the repository or to Drive. Condensed, with Grok's wording kept for findings and scores.
- What Grok ran (its own statement): cloned the repository at that commit; built the C tool and ran `impl/check_validator.py` on it: 412 of 412 pass; fetched Go 1.23.4, built `impl/go`, ran the checker: 412 of 412 pass; `experiments/tamper_vectors.py --check`: file matches.

## Round 1

**A. The change to its Go file, and carriage returns.** "Yes, I accept the marked ten-line change in impl/go/main.go." Rejecting carriage returns "is the correct reading of the spec".

**B. Cases a wrong validator could still pass the file with** (highest value first):

1. Options in the other order (`--forced K THRESHOLD --verify ...`): no case.
2. Lines ended by carriage returns alone, with no newline byte.
3. Mixed-case hex: one upper-case digit in an otherwise lower-case hash, root or producer.
4. More producer variants: 63 or 65 digits, missing "=", a space inside, junk after 64 digits.
5. Integers exactly at the type boundary (mass 2^64, momentum 2^63), not only "value + 2^64".
6. A UTF-8 byte-order mark before a valid chain.

**C. Findings.** No P0 or P1. P2: the checker took the first two words by splitting on single spaces, which is stricter than the written rule. Generator and Python tool "are clean"; deriving the expected verdicts from construction "is the right design".

**D. Scores.** Pull request 8.5 / 10. Engineering quality 9.4 / 10 (was 9.3). For 9.5: the cases in B (especially the option order and carriage returns alone) and a note in `impl/go/README.md` that the split function is the permanent rule. For 10: also a mutation check that plants a single-character acceptance of a carriage return or upper-case hex in each of the three tools and shows the file catches it, and at least one chain longer than 6 blocks in the file.

## What was done about it (Claude, same day)

| Grok's point | Action |
|---|---|
| B1 option order | The order is now fixed in spec section 10 (`--verify`, then `--forced`); any other order is exit status 2. The C tool had taken either order and one of its tests expected that; changed. 3 usage cases added. |
| B2 carriage returns alone | Case added for each chain (rejected at line 0). |
| B3 mixed case | One upper-case digit in the hash, in the root and in the producer, for each chain. |
| B4 producer variants | 63 digits, 65 digits, junk after 64, no equals sign, a space after the equals sign, a space inside. |
| B5 type boundary | Mass 2^64, momentum 2^63, momentum -2^63 - 1. |
| B6 byte-order mark | Added. |
| C P2 checker | The rule is now written exactly in the spec and the checker follows it: the first line of standard output is the verdict, alone or followed by one space and a note. Two more wrong tools (no space before the note; verdict on the second line) must fail the checker. |
| 9.5: Go README | Note added: the split function is the permanent rule. |
| 10: mutation check | 12 single faults planted in the source of the three tools (6 in C, 3 in Go, 3 in Python), compiled and run against the file in CI; each is caught. Three further planted faults were not caught and were checked by hand to change no verdict (stated in the spec). |
| 10: longer chain | A 48-block chain of ruleset 3 on an 8 × 8 box, damaged at blocks 39, 43, 46 and 48. |

Result: 476 cases. The 64 added cases found no further fault in any of the three tools. Not done: the browser ledger still has no verify tool of this form.

## Round 2 (same chat, 2026-12-13 about 3:05 PM ET), commit 618475269606dfd45abe4dfdf71f55742b052050

What Grok ran (its own statement): C build through the checker, 476 of 476 pass; Go build, 476 of 476 pass; `experiments/tamper_vectors.py --check`, file matches; `python3 -m pytest -q tests/test_tamper_vectors.py`, 38 passed. It also read the spec changes, the Go README note, the 48-block chain and the 12 planted-fault tests.

- **Remaining P0/P1/P2:** "None. The previous P2 in the checker is closed."
- **Scores:** pull request 9.5 / 10; engineering quality 9.7 / 10 (was 9.4). "Every item from round 1 is addressed."
- **Still missing for a 10:**
  1. The browser ledger has no verify tool of this form.
  2. Arithmetic overflow of the cumulative fields (obstacle impulse, force impulse, firings) is absent from the file.
  3. The planted faults and the file were written by the same author; a 10 would want a fourth independent implementation, or planted-fault checks written by a different agent.

Scorecard note (Claude): the scorecard takes the lower of two reviewers, and ChatGPT has not reviewed this pull request, so the engineering row is not moved by this review alone.
