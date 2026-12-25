# A TCP runner for the FHP-I box ledger

Brief SB · base `6626aeae6beb12c686ccef7bd9632056cb232e69`

The coordinator owns the accepted world and the ledger. Independent worker
programs compute disjoint horizontal strips. Each commits a Merkle root, then
opens sampled cells and returns its strip. A successful block uses those
strips. A detected fault costs a full scalar tick on the coordinator.

## Run a local control

Start in the repository root with these files applied. Use Python 3.11 or
newer in a virtual environment. The existing `fast` extra supplies NumPy and
`dev` supplies pytest. The transport uses only the Python standard library.

    python -m pip install -e ".[fast,dev]"
    python -m pytest -q tests/test_pos_tcp.py
    python -m experiments.pos_tcp local --workers 3 --blocks 20 --width 64 --height 64 --checks 16

The local launcher starts a coordinator subprocess on an OS-assigned loopback
port, then three worker subprocesses. It relays JSON lines to stdout. The
physics seed is the byte sequence 0 through 31, density is 1/4, boundaries
are periodic and there are no obstacles. Block 1 uses tick 0. The expected
20-block control has `recomputed=0` in its summary and the following tip.

| Field | Expected hex |
|---|---|
| State root | `9c3424a973e84c63d26354d66a51767261dc68e4e3102f0ed3b4e7ee4a0eab3c` |
| Block hash | `a32ba868a37ceedbd5cad3f61fbf27358b4a5607d1db010f768742c0fcba5a97` |

The pytest control checks every header against `ledger.Chain.advance()`,
each of the 60 region roots against the corresponding scalar output, the
challenge draws and the absence of fallback. Matching the tip alone could
hide a coordinator that did every tick itself.

## Run on a PC and a cloud container

Use the same checkout and SB files on both machines. Run the install command
above on both. The commands below assume `python` selects the virtual
environment in each terminal. They use one PC worker and two cloud workers.
The cloud processes must share a network namespace with the remote SSH
listener. Use an existing SSH host alias `sim-cloud` for that endpoint,
with its host key verified, remote port forwarding enabled and remote
listeners restricted to loopback. Substitute your configured alias if needed.
The experiment has no built-in authentication or encryption. Keep both
ports private and use machines you control.

**1. PC, tunnel terminal.** Leave this running. Port 18765 on the cloud
side forwards to port 8765 on the PC. The SSH server must be reachable from
the PC. The PC does not need a public inbound port.

    ssh -NT -o ExitOnForwardFailure=yes -R 127.0.0.1:18765:127.0.0.1:8765 sim-cloud

**2. PC, coordinator terminal.** Run in the repository root. The example
uses PowerShell to display and save the log. Wait for `event=listening`.

    python -m experiments.pos_tcp coordinator --host 127.0.0.1 --port 8765 --workers 3 --blocks 20 --width 64 --height 64 --checks 16 --join-timeout 120 --timeout 15 | Tee-Object -FilePath sb-pc.jsonl

**3. PC, worker terminal.** Start this and the two cloud workers within
120 seconds of the listening event. The order of connections does not matter.

    python -m experiments.pos_tcp worker --host 127.0.0.1 --port 8765 --worker-id 0 --timeout 240

**4. Cloud, two terminals.** Run one command per terminal in the repository root.

    python -m experiments.pos_tcp worker --host 127.0.0.1 --port 18765 --worker-id 1 --timeout 240
    python -m experiments.pos_tcp worker --host 127.0.0.1 --port 18765 --worker-id 2 --timeout 240

**5. PC, after completion.** Close the tunnel with Ctrl+C. In PowerShell,
check for 20 blocks, zero recomputations and the two expected tip values.
Inspect any failed regions before using timings. A worker ID labels a slot
and gives no evidence of physical location.

    $events = Get-Content sb-pc.jsonl | ForEach-Object { $_ | ConvertFrom-Json }
    $blocks = @($events | Where-Object { $_.event -eq 'block' })
    $blocks.Count
    $events[-1] | Format-List
    $blocks | Where-Object { $_.recomputed } | ConvertTo-Json -Depth 6
    $blocks | Measure-Object -Property wire_bytes,check_ns,wall_ns -Average -Minimum -Maximum

For a private routed network the same roles accept IPv4 addresses via
`--host`. With a direct connection, bind the coordinator to its private
interface and use that same address and port on every worker. Do not expose
a plaintext listener to the public Internet.

## What happens in a tick

1. Sort active IDs. Slot at rank `i` of `m` gets rows from `floor(i H / m)`
   up to, but excluding, `floor((i + 1) H / m)`. On 64 rows this gives
   21, 21 and 22. Send full-width parent rows with one extra row above
   and below. The two boundary rows wrap on the global lattice.
2. On the worker, compute tie bits only for `fast.TIE_STATES`, using the
   global wrapped coordinates. Strip-local row numbers would change the
   collision decisions. Run `fast.step` and drop the two extra rows.
   The strip tree uses `pos.Tree` with global coordinates in row-major order.
3. Freeze one root per slot. If any commitment is missing or invalid, skip
   sampling entirely. Otherwise derive `pos.challenge(parent_hash, roots,
   beacon)` in slot order. Draw `min(checks, strip_size)` distinct indices
   per strip with `pos.pick_cells`, using the worker ID as region ID.
   The standalone coordinator draws 32 fresh bytes after the barrier and
   logs them with the block. For repeatable tests, `--audit-seed` takes
   64 lowercase hex digits. Local defaults to 64 zeros. In that mode the
   beacon is `ledger.H(b"tcp-beacon", audit_seed + ledger.u64(tick))`.
   Predictable test draws are unsuitable for measuring adversarial behavior.
   The independent `--seed` option changes physics using the same hex format.
4. Verify exactly the requested indices in order, proof depth and sibling
   encoding, path to the committed root and agreement with the returned
   bytes. Recompute each sampled value using `pos.recompute_cell` on the
   accepted parent and its six source neighbors. Rebuild the entire strip
   tree to catch substitution of even an unsampled byte after commitment.
   Only the sampled physics is recomputed on the normal path.
5. Concatenate in row order, compute `ledger.block_for` and check mass and
   momentum. Append once. A failure discards the candidate and calls
   `Chain.advance()` once on the unchanged parent. The next job always
   carries fresh parent rows, including after recovery.

The coordinator accepts 1–64 workers, at most one per row, 1–256 samples
per worker, sides 4–65,536 and at most 262,144 cells. These experiment
limits bound the messages and memory cost of materializing Merkle trees.
The module docstring specifies the JSON fields, frame limits and deadlines.

## Reading failures and costs

Each `block` line includes the encoded canonical `header`, its hash, the
parent hash, state root, beacon, challenge, region records and measurements.
The ledger header format stays unchanged. Diagnostic fields live alongside
the header in the JSON record and are outside its hash. The chain lives in
memory. Save stdout to retain this run log.

| Signal | Interpretation |
|---|---|
| `ok` | This region passed every requested check. A peer can still force whole-block fallback. |
| `committed` | The root arrived, but another slot failed before sampling. |
| `timeout` | Missing registration, expired deadline, EOF or a socket error. `reason` separates them. A killed process can produce immediate EOF. |
| `bad_commit` / `bad_opening` | Invalid frame, assignment, commitment, proof or data. `reason` identifies the failed check. |
| `wrong_cell` | An opened value matched the commitment but disagreed with scalar physics. |
| `recomputed` | The coordinator replaced the whole tick. `fallback` identifies commit, open, conservation or no_workers. |
| `wire_bytes` | Sum of `sent_bytes` and `received_bytes` at the coordinator for this block, including JSON, hex and LF. Counts partial I/O, excludes registration, stop, TCP/IP headers, retransmissions, SSH overhead and stdout. |
| `check_ns` | Coordinator elapsed time for checking collected replies, including paths, sample recomputation, full strip rehash and assembly. Excludes network waits, draws, whole-world header construction and scalar fallback. Zero if no challenge. |
| `wall_ns` | Coordinator elapsed time from assigning the block through append and preparing its record. Includes both network phases, waiting, checks and any fallback. Excludes startup, registration and printing. |

A faulty slot is closed. Surviving IDs divide the full box next tick.
If none remain, the coordinator records `no_workers` and advances locally.
Restart the run to admit replacements. A local launcher reports a nonzero
child exit even if the coordinator recovered. To reproduce failures, the
standalone worker accepts `--fault bad-opening` or `--fault stall` on tick 0.
The kill test waits for the stall signal after commitment and then kills
that subprocess. A separate test leaves it alive until the deadline.

## Loopback observation and limits

One 20-block local control on Linux with Python 3.12.16 and NumPy 2.3.5
used 1,086,673 application bytes total. Per-block medians were 54,334.5
bytes, 9.41 ms checking and 29.03 ms wall time. All 60 regions passed, covering
960 sampled openings. Timing depends on the machine, scheduler and audit budget.
These are single-host observations. The PC-to-cloud instructions have
not been exercised across two machines.

For an ideal uniform sample of 16 cells, one precommitted wrong cell in
a 1,344-cell strip is sampled with probability 16/1,344, about 1.19%.
The totals check can catch some additional errors. A consistent error
that preserves totals and misses the sample can propagate to later ticks.
Rehashing binds the bytes to the commitment without proving their physics.
The coordinator still transfers all output, hashes every cell and is trusted
for parent inputs, sampling and ordering. This experiment does not test
independent duplicate assignments, collusion, signed identities, consensus,
rollback, incentives, end-to-end network security or a speedup over scalar
execution. It carries no currency and makes no claim about a 44-tick gate.
