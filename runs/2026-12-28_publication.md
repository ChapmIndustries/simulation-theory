# NC-A | What a publication costs

**PASS on the new paired gates.** At side 1024 the direct construction
used 20.05% less process CPU at the median of nine matched ratios.
The new path won six of those nine comparisons. The old
[MC result](2026-12-28_data_availability.md) remains **FAIL** at
711.511 ms against its own 650 ms ceiling. NC does not rescore it.

[NC-A registration](2026-12-28_publication_REGISTRATION.md) SHA-256
`1efd15572616ece5c0dda12c9ad3c71cb7d7b007fa2d67121b4debf2f101b786`.

## Where the time went

The table gives independent component medians in ms of process CPU,
with all nine observations retained. Old means the staged reconstruction
of the snapshot path. Direct packs the rows once and joins two copies
of their references. Both materialize the full two-copy codeword.
Hash includes chunk slicing, both physical leaf sets, internal nodes
and offer encoding. At all three sizes this was the largest component
on both paths. At 1024 the old copy stage alone used 136.745 ms,
more than twice the packing time. These measurements cannot assign
a cause to a previous run on a different schedule.

| Side | Construction | Pack | Copy | Hash | Profile total | Copy writes B |
|---:|:---|---:|---:|---:|---:|---:|
| 256 | Old | 3.980 | 1.362 | 13.008 | 18.862 | 13,107,232 |
| 256 | Direct | 3.667 | 1.011 | 12.780 | 17.450 | 5,242,880 |
| 512 | Old | 22.143 | 11.498 | 65.213 | 100.435 | 52,428,832 |
| 512 | Direct | 14.988 | 5.161 | 58.899 | 82.223 | 20,971,520 |
| 1024 | Old | 67.353 | 136.745 | 200.278 | 407.056 | 209,715,232 |
| 1024 | Direct | 65.691 | 48.360 | 188.240 | 315.920 | 83,886,080 |

For L=40s² payload bytes the old copy phase writes L, L+32, L and 2L
bytes to successive destinations. The direct join writes only 2L.
At 1024 this removes 125,829,152 bytes of logical writes, leaving
both 40 MiB halves intact. Counts come from the construction and
observed string lengths. They exclude internal memory traffic and
do not measure resident memory. A list of packed rows exposes the old
join boundaries. The production snapshot uses a generator. The staged
old path releases the slab before hashing, whereas the original
constructor may retain it longer. Child encoding is charged to packing
in the profiles. Neither profile is the timed public call.

## Whole calls and gates

Each entry under Old and Direct is a median of nine whole calls in ms.
Ratios are medians of within-pair direct/old ratios. Absolute medians
need not divide to the ratio shown. Within each staged observation
the three times sum exactly to its total. Their marginal medians need
not sum, and the whole calls form a separate series.

| Side | Old ms | Direct ms | Copy ratio ≤0.75 | Whole ratio | Whole limit | Result |
|---:|---:|---:|---:|---:|---:|:---|
| 256 | 18.791 | 17.841 | 0.53785 | 0.99977 | 1.10 | PASS |
| 512 | 136.815 | 136.436 | 0.40479 | 0.98799 | 1.10 | PASS |
| 1024 | 750.598 | 640.494 | 0.34084 | 0.79949 | 0.95 | PASS |

Across 27 whole-call pairs the median ratio was 0.98178, below one.
Each side had six direct wins. Variability was substantial. At 1024
individual ratios ranged from 0.228 to 2.889. The old arm reached
1,675.505 ms and the direct arm 1,234.585 ms. The data support a
paired result under these conditions. They give no latency guarantee
or demonstrated throughput gain. In particular, the large gap between
the staged and actual series cautions against attributing all timing
differences to the number of copies.

## Correctness and reproduction

For each fixed first audited drift successor, all 36 constructions
per side matched the reference payload, every level of the position-bound
tree and the complete 120-byte offer. With every primary unavailable,
the final direct publication at each side passed the eight-chunk
light check and full backup pin, including the independent JC rebuild
and byte-for-byte snapshot equality. Chunk format, custody, proof
checking and maturity replay remain unchanged. See the
[producer addendum](../docs/contracts/CONTRACT_WatcherIncentives_v0.1.md).

Command 008 was the only timing run. Linux x86-64, glibc 2.41,
CPython 3.12.16, one process using process_time_ns, no other scheduled
project experiment during this run. Every pair includes the first
observation. The reference, tree construction, advance, comparisons,
backup recovery, pinning, serving and replay were outside the whole
publication clocks. Rows and hashes were rebuilt each time.

Reproduce from the base with the complete NC files applied. Environment,
test and audit commands are in the [NC-B note](2026-12-28_watcher_incentives.md).
Set PYTHONPATH=src:. and run from the repository root.

    sha256sum runs/2026-12-28_publication_REGISTRATION.md
    python3 -m experiments.publication_cost > publication.jsonl

The runner exits 1 on a timing miss. Each score record stores stages
and totals in old, direct order. Stage vectors contain pack, copy,
hash, total in ns and copy destination bytes. The three gate flags
check hash versus pack, copy ratio and whole ratio. The pooled gate
is in the timing record. The handoff preserves original stdout and
stderr separately.
