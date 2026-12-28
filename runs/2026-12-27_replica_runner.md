# ID | Two-process replication of the coupled ledgers

**PASS on this host.** Both processes agreed on all 192 clean successors.
After accepting block 1, each of four fault sessions rejected its injected
proposal, kept the block-1 root and accepted blocks 2 and 3. A fresh process
replayed all ten transcripts. Each live session ended with an agreed tip,
a stop acknowledgement, EOF in both directions and a zero replica exit code.

Base `0d8b73636689591cdb4a0afcdff2a8f570508d6d`.
The plan [was frozen](2026-12-27_replica_runner_REGISTRATION.md) with SHA-256
`89ef7818d7fb6d69d65ced970cf532ef44db3b0d4cf7bd97a18aa5a506185792`
before fixture computation, tests and measurement. The runner checks this
pin before starting. The 16-square XB-9 genesis and tick-32 roots matched
the historical controls.

## Clean sweep

One observation per row, in execution order. Each row has 32 blocks, no
rejections and 45 reverse bytes per block. The forward column includes
framing. Time columns are means per block except for elapsed seconds.

| Law | Side | Elapsed s | Blocks/s | Forward B/block | Produce ms | Verify ms | Verify/produce |
|---|---:|---:|---:|---:|---:|---:|---:|
| radiate | 16 | 22.035 | 1.4522 | 83,105.94 | 408.439 | 274.678 | 0.6725 |
| radiate | 32 | 49.237 | 0.6499 | 221,598.50 | 842.172 | 690.122 | 0.8195 |
| radiate | 64 | 151.208 | 0.2116 | 338,858.88 | 2287.888 | 2425.965 | 1.0604 |
| em | 16 | 0.634 | 50.4882 | 1,020.97 | 5.239 | 7.319 | 1.3971 |
| em | 32 | 3.344 | 9.5706 | 1,293.22 | 55.373 | 40.912 | 0.7388 |
| em | 64 | 15.774 | 2.0286 | 1,970.72 | 243.085 | 235.805 | 0.9701 |

The producer sent 20,731,143 application bytes in the six measured loops.
The replicas returned 8,640 bytes. The radiating sessions accounted for
20,594,026 forward bytes and EM for 137,117. Radiating snapshots
contain many variable-length integer coefficients. The XOR encoding can
shift most bytes after a change in coefficient width. It makes no promise
of a small delta for a sparse physical change.

Each producer ran stop-and-wait with a separate Python interpreter on
127.0.0.1 and an ephemeral TCP port. Both built genesis locally from the
registered recipe. Radiate uses q=16 with feedback enabled. EM uses rule 2,
the two-species drift fixture with a central magnetic pulse. No law was
changed. The underlying local steps and audits are those of the two ledger
adapters. Snapshot encoding, global audits and root computation are separate
from the physical update. No timing values are part of a ledger state.

Elapsed time uses perf_counter_ns from preparation of the first proposal
through checking the last response. It includes socket I/O and the in-memory
recording between blocks. Setup, the initial snapshot, termination, writing
the file and replay are outside the timer. The producer timer covers advance,
snapshot, delta and framing. The replica timer covers header and link checks,
full ledger validation, snapshot, bounded inflation, reconstruction, byte
comparison and decision. V/P divides total verifier time by total producer
time. Byte counts omit setup, shutdown, timing diagnostics and TCP/IP
overhead. Fault session totals include the extra proposal and response and
are excluded from this table.

## Fault injections at side 16

| Transcript | Rejection | Recovered root at 3 (prefix) |
|---|---|---|
| radiate-corrupt.rr | delta mismatch | a786d6a25937705c |
| radiate-reorder.rr | height mismatch | a786d6a25937705c |
| em-corrupt.rr | delta mismatch | e7fe900aa61b9964 |
| em-reorder.rr | height mismatch | e7fe900aa61b9964 |

For corruption, the producer inverted the low bit of the final XOR byte
for block 2, then compressed a valid stream under the authentic header.
For reordering it sent the actual third proposal before the second. Replay
also checks the rejected payload against its later honest counterpart.
In both cases the rejection carries the height-1 root. Each recovered
height-3 root also matches that prefix of its law's clean 32-block chain.

## What crossed the socket

Each message has a four-byte big-endian length (1 byte through 8 MiB) followed
by a one-byte tag and payload. The replica starts with G plus its 148-byte
genesis header. B carries the exact ledger.Block encoding, a big-endian
four-byte successor length and a level-1 zlib stream. The stream contains
the old snapshot XOR the new one, truncating or zero-extending the old
snapshot on the right to the new length. Radiate uses snapshot_bytes.
EM uses the four little-endian uint64 metadata values followed by all
five grids in row-major signed little-endian int64 form.

The replica rejects bad ordering or linkage, then calls ledger.validate
on its own accepted predecessor. It bounds decompression by the locally
computed successor size and requires exact snapshot equality. Only that
local successor can be installed. Replies carry A or R, little-endian
uint64 accepted height, 32 root bytes and any ASCII rejection reason.
S requests shutdown. D carries the final acceptance receipt. A separate
eight-byte timing trailer follows D and is omitted from replay.

RR01 records the law index (radiate 0, EM 1), side, block count and fault
index (none 0, corrupt 1, reorder 2) in one byte each after the four magic
bytes. It preserves G, each framed request and reply, S and D in order,
followed by SHA-256 of the preceding file bytes. Replay verifies the recipe,
all decisions, stop and exact end. The checksum detects damage. It does
not authenticate a sender. PIDs, clocks and ports are absent. Compressed
bytes may differ across zlib versions even when states agree.

## Reproduce from the repository root

Use Python 3.11+ with the project source on PYTHONPATH. Networking,
process control, compression and file I/O use the standard library.
The existing radiating ledger requires NumPy. EM can run without it.
This host used Linux x86-64, CPython 3.12.16, NumPy 2.3.5, zlib 1.4
and pytest 9.2.0. Use a new output directory.

    export PYTHONPATH=src:.
    sha256sum runs/2026-12-27_replica_runner_REGISTRATION.md
    PYTHONHASHSEED=0 python -m experiments.replica_runner --sweep id-rr
    PYTHONHASHSEED=914 python -m experiments.replica_runner --replay id-rr/*.rr
    python -m pytest -q tests/test_replica_runner.py

All 16 runner tests passed in 42.78 s with one warning on the first
invocation and in 33.56 s with pytest plugin autoload disabled and no
warnings. A follow-up with warnings displayed showed a deprecated pytest
alias in the installed AnyIO plugin. All 100 regression tests covering the
core, EM and radiating ledgers and the radiating oracle passed in 242.09 s.
A separate byte audit rebuilt the 204 accepted
snapshot commitments from genesis and the wire deltas, checked the parent
hashes, counted both directions and compared all four fault retries. It
reused the initial recipes. It did not implement a second physical law.
The preliminary radiate corruption and EM reorder captures were byte-identical
to the corresponding sweep captures.

## Transcript identities

| File | Final state root | SHA-256 of complete RR01 file |
|---|---|---|
| radiate-16.rr | `957239a2f1eb55ac8f7bbe322e21ec56fd899478b1753d873f783a3495d588f4` | `a015df0b898a768010ba8fb506996c5e3ce24aac81b51156e0d11a63c3fd5d87` |
| radiate-32.rr | `66816158227845a93d0bd99c8dd1633d466a99be96cd1de19d7ba245549b6f57` | `78665100da4da72e01f78e2d7b8bd39b213b73448b61422ddff2b7b5f8f0b9df` |
| radiate-64.rr | `184fa2ff5b0ff38f76125b56c92e6f2d924052723ae56d363d581f25747b2152` | `2fcfb3756fa41ba68420f5263eaed68af8bdc73bfa54d28a135948c0986c0b26` |
| em-16.rr | `0de4cbad786e770c6006a7efc37a38466f58ef6b46c997b54725d82ddb2facaf` | `a2ebe33e168d680eba004ce0aa05fb78d245d1675f88c1718493ed0733481080` |
| em-32.rr | `f27051fd01d2d30d0250021a37b9c4ff6aac5ff0965f9837d92f20cb85947dfe` | `0d6c7bbecf80631b3ce47edb36dd6042a63354c8c45501529f3dbc502f798154` |
| em-64.rr | `4535681dff16b3a6e721986eb3a53913a26dfcc4e230f1ebbe278173fda04302` | `b05ee179601b83fcd53094d596300e6fc939a66dd5722e1c04e77a44ea9ba10d` |
| radiate-corrupt.rr | `a786d6a25937705cc030a0e1204e6fda8fd58c0eb79610ea3e255235355618da` | `facf6917c87bba3b589c2b0099cad941d59729a52644ca6f55b54fc72f2505d0` |
| radiate-reorder.rr | `a786d6a25937705cc030a0e1204e6fda8fd58c0eb79610ea3e255235355618da` | `bddfbe30e76585526229ea3bc7ad90146bc397ef81cc3f32a31be0ab8b11ec74` |
| em-corrupt.rr | `e7fe900aa61b99641fe736c9141403033947f9774f717e6ad2f1cc4579607fc8` | `834849488713c9fe89034ca20ce00c4d44a06f0dd01562f8ddba31dba2855921` |
| em-reorder.rr | `e7fe900aa61b99641fe736c9141403033947f9774f717e6ad2f1cc4579607fc8` | `d8faf8d7153d7911921588c0f41765e21554164b9ef60000a8bda3decf76f34c` |

## Limits

This is a single-host test over loopback with a shared implementation,
no adversarial network and no consensus. Full validation repeats the work.
It measures neither cheaper spot checks nor independent implementations,
worker incentives, remote performance or resistance to a hostile peer.
This shared host was not isolated. Tests overlapped part of the sweep.
Single elapsed times support no general scaling or speedup claim.
