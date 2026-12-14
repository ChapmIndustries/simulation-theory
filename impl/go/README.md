# Go implementation of the core ledger (written by Grok)

`main.go` is a fourth implementation of SPEC_CoreLedger (rulesets 1 and 3), generator and validator. It exists to answer one
question: is the written specification complete enough that someone who has never seen the code can
build the same chain from it?

## How it was made

On 2026-12-12 Grok (xAI) was given only these documents, pinned at commit `1e86054`, and told not to
open any source code in the repository:

- `docs/SPEC_CORE_LEDGER.md`
- `docs/contracts/CONTRACT_LatticeGas_v0.1.md`
- `tests/golden/ledger_v0_2.json`, `forced_v0_1.json`, `xmachine_1000.json`

It returned one Go file (standard library only, its own BLAKE2b from RFC 7693) and reported that it
had compiled it and matched the three golden vectors. The first commit of this file is that text
exactly as received. Claude then compiled it with Go 1.24.7 and tested it against the C and Python
implementations.

## What the test found

| Check | As received | After the one correction |
|---|---|---|
| Compiles, `go vet` clean | yes | yes |
| Three golden vector files | match | match |
| 300 random chains against C (6,348 blocks, rulesets 1 and 3) | 5 differ | 0 differ |
| Obstacle lists of 8, 16, 24 cells | wrong genesis commitment | match |
| Four published 5,136-block channel chains | would differ at block 0 (256 wall cells) | all four tip hashes equal the published ones; C validator accepts each chain |

Every ledger rule (genesis draw, collision table, streaming with wrap, bounce-back and impulse, the
forcing PRF and its strict comparison, cumulative books, the 148- and 181-byte headers, the Merkle
root) was right from the text alone. The single fault was in the hash function: when a message is an
exact non-zero multiple of 128 bytes, the as-received code compressed the last full block as an
ordinary block and then an extra empty block as the final one. RFC 7693 says the last block of the
message carries the final flag. The only ledger input that can have such a length is the obstacle
list (16 bytes per cell), so only boxes with 8, 16, 24, ... obstacles were affected.

The golden files Grok was allowed to read had 1, 5 and 20 obstacles, so its own check could not see
this. That is a gap in the published vectors, now closed by
`tests/golden/obstacle_block_boundary.json`, which all four implementations must match.

## The validator (second file from Grok)

Grok then added a `--verify` mode, again from the specification alone, and returned the whole file
again. That file is what `main.go` is now; it replaced the generator-only version, and the hash
correction in it is Grok's own.

| Check against the C validator | First version | Second version (in the repo) |
|---|---|---|
| Generation, 300 random chains | 0 differ | 0 differ |
| Accept or reject, 1,620 comparisons (honest chains; each header field changed by one unit; wrong seed, box, direction, threshold; changed producer; missing and truncated blocks; malformed lines) | same decision on every well-formed chain; 455 differ in how the result is reported | same verdict and exit status in all 1,620 |
| 24 unusable-argument cases | 23 exit with status 2 | 24 |

The 455 differences were not faults in Grok's reading. The specification had never said which number
to print for a block with the wrong height, or whether malformed chain text is a rejection or a usage
error, and Claude's own task text to Grok chose differently from the C tool. Spec section 10 now
defines the verify tool, and the second version follows it.

Stricter cases added after that, and the Codex review of the pull request, found four more
differences in the line parser: it accepted extra white space between fields, upper-case hex and
fields after the producer field, and an over-long line ended in a usage error instead of a
rejection. Grok sent a replacement `parseLine` (with a new `isLowerHex`), which is in the file as its
change. One detail of the relay: the page text had collapsed the two-space string in its first
check to one space, which would reject every line; it was restored to two spaces, the only reading
that makes sense. The over-long line is handled by a small change by Claude, marked in the source.

On 2026-12-13 the file of tampered chains (`tests/golden/tampered_chains_v0_1.json`, 412 cases with the
verdict every validator must give) was run against this tool for the first time: 404 passed. The 8
failures were chains with carriage returns at line ends, which Go's default line scanner drops and
the C tool also accepted, so the C-against-Go comparison had not seen them. A ten-line split
function by Claude, marked in the source, makes lines end at the newline byte only. That is the permanent rule (spec section 10): one chain has
one text, and a system that translates line ends must translate before the tool. Grok reviewed and
accepted the change (`docs/reviews/REVIEW_TamperedChains_PR47_Grok.md`). The file now has 476 cases
and this tool passes all of them.
All of these cases are now ordinary tests. Its conservation book uses wrapping 64-bit arithmetic;
the 64-bit edge cases are tested only in C and Python.

## Changes made to the received files

First file (generator, commits 237c67f and c594acd):

1. `gofmt` (the relay lost indentation).
2. A header comment.
3. Seven lines in `blake2bState.Write`, described above.

Second file (generator and validator): `gofmt`, the header comment, and the over-long-line change in
verify mode. Its as-received text is its own commit; Grok's replacement parser is a later commit.

## Limits

Each tick hashes a tie bit for every fluid cell, so it is several times slower than the C tool.
Grok reports running its code; the results in this file were measured in this repository's tests.

## Run it

```
go build -o ledger impl/go/main.go
./ledger $(printf '%064x' 42) 8 8 1 2 10 "3,3"
./ledger $(printf '%064x' 42) 8 8 1 2 10 "3,3" | ./ledger --verify $(printf '%064x' 42) 8 8 1 2 "3,3"
```

Output of generate mode: one line per block, the same fields as the C tool (8 for ruleset 1, 11 for
ruleset 3). Verify mode prints `ok N` or `reject N` (spec section 10).
Tests: `tests/test_go_impl.py` (`ST_GO_FULL=1` adds the four published chains, about a minute each).
