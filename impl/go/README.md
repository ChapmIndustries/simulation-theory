# Go implementation of the core ledger (written by Grok)

`main.go` is a fourth implementation of SPEC_CoreLedger (rulesets 1 and 3). It exists to answer one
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

## Changes made to the received file

1. `gofmt` (the relay lost indentation).
2. A header comment.
3. Seven lines in `blake2bState.Write`: the buffer is compressed when more input arrives, not when
   it fills. Marked in the source.

## What it does not do

It generates chains for valid command lines. It has no validator and does not reject bad input
(spec section 10, items 4 and 6); it ignores parse errors in its arguments. Do not use it to check a
chain. Each tick hashes a tie bit for every fluid cell, so it is several times slower than the C tool.

## Run it

```
go build -o ledger impl/go/main.go
./ledger $(printf '%064x' 42) 8 8 1 2 10 "3,3"
./ledger --forced 0 1288490189 $(printf '%064x' 42) 10 8 1 4 12 "0,0;1,0;..."
```

Output: one line per block, the same fields as the C tool (8 for ruleset 1, 11 for ruleset 3).
Tests: `tests/test_go_impl.py` (`ST_GO_FULL=1` adds the four published chains, about a minute each).
