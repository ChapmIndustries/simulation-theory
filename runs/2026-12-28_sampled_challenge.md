# LC | Sampled EM verification with full-replay finality

**Registered PASS.** Sampling buys an early provisional decision. In
the strongest single-error example it missed every fault, while the
mandatory replay gate kept the canonical state correct. All registered
detection, CPU and regression gates passed. For a node doing both
checks the measured paired CPU cost exceeded ordinary full verification
at k=16 on every side. Retain the full gate.

[Registration](2026-12-28_sampled_challenge_REGISTRATION.md) SHA-256
`3a568769e05bb616eefbf07e0526f0147d81e4556bfbe7404442502116f44db4`.
Base `d80a725f70b677b88fd145154842c205e461af36`.
[Contract](../docs/contracts/CONTRACT_SampledChallenge_v0.1.md).
Original streams, mutant diffs and file digests accompany the LC handoff.

## A. Escaping challenge and reaching finality

**PASS.** In the 256² one-error case, k=16 samples hit zero of 512
corrupt proposals. A reliable watcher removed all 512 on the final tick.
Without a watcher all 512 reached the local replay gate, which rejected
each one. A sample alone gives particularly little protection in this
regime. The exact chance of catching a single bad output in that grid
is 16/65536 = 1/4096.

The experiment uses W=3 and k=16. The producer took one audited step
of the ordinary EM drift recipe per side. It changed the low bit of Bz
at exactly m distinct owners before recommitting. Species totals and
Gauss residuals still agreed. Watchers received a framed sampled header
and compressed snapshot delta against an independent local genesis.
Two fresh full watchers per case each replayed, reconstructed the claim,
identified the first bad owner unaided and produced identical proof bytes.
A one-cell checker authenticated both snapshots and repeated the two
neighbour stages. The witness contains 13 inputs, one committed output,
the recomputation, binding metadata and the Merkle siblings.

For a fixed error set and a uniform draw without replacement the chance
of missing all bad owners is u=C(N−m,k)/C(N,k). A single watcher with
independent per-tick delivery p remains silent with probability (1−p)^W.
With h independent watchers sharing one sample, the pre-replay survival
forecast is u(1−p)^(Wh). The lossy model sets p=1/2, giving u/8 and
u/64. The reliable arm schedules a guaranteed delivery at the last
opportunity. It has the same zero survival as p=1, with later delivery.
The canonical error forecast is zero in all arms under correct local
full replay, including h=0. A delivery failure is distinct from a replay
failure.

Each table entry gives observed survivors out of 512 and the inclusive
registered acceptance interval. Forecasts follow from the u column.
All 18 nondegenerate counts met their exact binomial intervals with
CDF cutoffs 1/720 and 719/720. This bounds family rejection probability
by 0.05 under the model even though arms share draws. All six reliable
counts met the exact zero requirement.

| Side | m | u | h=0 | h=1 lossy | h=2 lossy | h=1 reliable |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 1 | .996093750 | 507 [505,512] | 76 [42,87] | 8 [1,17] | 0 |
| 64 | 16 | .939189913 | 475 [464,496] | 62 [39,83] | 9 [1,17] | 0 |
| 64 | 256 | .355377537 | 175 [150,215] | 19 [10,38] | 5 [0,9] | 0 |
| 256 | 1 | .999755859 | 512 [510,512] | 62 [43,87] | 7 [1,18] | 0 |
| 256 | 16 | .996100449 | 507 [505,512] | 58 [42,87] | 9 [1,17] | 0 |
| 256 | 4096 | .356030660 | 178 [150,215] | 21 [10,38] | 4 [0,9] | 0 |

| Arm | Sample reject | Proof tick 1 | Tick 2 | Tick 3 | Replay reject | Invalid final |
|---|---:|---:|---:|---:|---:|---:|
| No watcher | 718 | 0 | 0 | 0 | 2354 | 0 |
| One lossy | 718 | 1163 | 591 | 302 | 298 | 0 |
| Two lossy | 718 | 1744 | 450 | 118 | 42 | 0 |
| One reliable | 718 | 0 | 0 | 2354 | 0 | 0 |

There were 3,072 distinct paired draws, 12,288 arm outcomes and six
fixed erroneous transitions. Each outcome ran a real sample check.
The harness reused full watcher proofs and the trusted gate's deterministic
successor for the identical parent. It checked every decision against
intersection and delivery, including replay for all 2,694 survivors.
These are conditional repeats, not 12,288 independent full replays.
Sampling and proof processing use framed in-memory bytes. Delivery
opportunities are simulated. Shared outages, censorship, unavailable
states and adaptive or retried commitments can invalidate the model.

For each of the six cases a separate control used the first missed
proposal (zero-based j=0 except j=5 at 256², m=4096). It added a real
descendant of the wrong state, removed both pending entries on tick 3,
rejected the stale proof against a clean replacement and matured that
replacement with matching flat and sampled receipts. No control enters
the table.

### Watcher and dispute costs

Bytes include a four-byte frame. CPU ranges cover two watchers per fork
and are descriptive only. Watcher CPU includes delta restoration, claim
tree, audited replay, expected tree, discrepancy search and proof creation.
Local check excludes delivery. Forward cost is per full watcher.

| Side | m | First owner | Forward B | Dispute B | Watcher ms | Check µs |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 1 | 0 | 927 | 2508 | 83.30–94.21 | 405–413 |
| 64 | 16 | 97 | 935 | 2252 | 96.14–100.10 | 375–465 |
| 64 | 256 | 194 | 942 | 2060 | 95.82–98.19 | 415–515 |
| 256 | 1 | 0 | 12353 | 3276 | 1563.43–1597.02 | 525–567 |
| 256 | 16 | 97 | 12359 | 2828 | 1559.11–1576.93 | 420–437 |
| 256 | 4096 | 194 | 12406 | 2732 | 1669.25–1718.87 | 562–604 |

A dispute costs one output's physics and the paths for that cone.
Depth increases with area and sibling sharing depends on the cell.
The one-cell check is bounded here by 20 levels. Finding the fault and
guaranteeing finality still take whole-grid work.

## B. CPU, producer work and bandwidth

**PASS.** All 12 paired ratios were inside their inclusive factor-two
bands and below 0.05. Each wide row reached beyond owner 65,535.
Every full receipt, incremental tree, clean admission and canonical
checkpoint matched. At 1024², k=16 provisional verification took
3.899 ms median CPU over 25 draws. The separate mandatory local
gate took 14.762 seconds median CPU over five heights. A fast
provisional decision does not remove that finality cost.

For each side use five successive clean heights, one ordinary full
decision per height, and five independent post-commit nonces for each
k at each height. Rotate k order across repeats. Process CPU includes
application framing and decision work. Full uses the ordinary
Replica.decide, including restoration and comparison. Sampling includes
header decode, draw, challenge framing, proof handling, authentication,
local replay, queue admission and response framing. Exclude setup,
producer, network and later replay from the sampled clock. The ratio
is the median across heights of median sampled CPU at that height
divided by the corresponding full CPU. Gain is its reciprocal. The
standalone CPU columns use 25-draw medians, so dividing them by the
five-height full median can give different values.

| Side | k | Forecast | Ratio | Gain | Sample ms | Serve ms | Mean forward B |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 256 | 8 | .002200 | .00216013 | 462.94× | 1.044 | .429 | 18704.48 |
| 256 | 16 | .004200 | .00403761 | 247.67× | 1.997 | .840 | 35498.72 |
| 256 | 32 | .007900 | .00834291 | 119.86× | 3.721 | 1.479 | 66430.24 |
| 256 | 64 | .015000 | .01624392 | 61.56× | 7.170 | 2.562 | 122683.04 |
| 512 | 8 | .000620 | .00055033 | 1817.09× | 1.723 | .770 | 20826.72 |
| 512 | 16 | .001180 | .00111100 | 900.09× | 3.426 | 1.350 | 40138.08 |
| 512 | 32 | .002220 | .00202263 | 494.40× | 6.663 | 2.455 | 76798.56 |
| 512 | 64 | .004220 | .00400739 | 249.54× | 12.661 | 4.690 | 145179.68 |
| 1024 | 8 | .000172 | .00012957 | 7717.86× | 2.066 | 1.302 | 22978.40 |
| 1024 | 16 | .000328 | .00027420 | 3646.92× | 3.899 | 2.567 | 44417.12 |
| 1024 | 32 | .000617 | .00048471 | 2063.10× | 7.697 | 4.578 | 86810.72 |
| 1024 | 64 | .001172 | .00106820 | 936.15× | 15.175 | 8.295 | 165616.48 |

Producer and replay CPU medians in milliseconds. Advance includes
flat-ledger audits. Prep is snapshot, compressed delta and full framing.
Incremental and fresh measure the two alternative tree builds, including
validation and packing. Serve above includes request decoding, resampling,
opening assembly and framing. The gate column times the first maturity
decision including a fresh local full replay and its sampled tree. The
other 19 sessions at that height shared the deterministic local successor.
Only the first decision enters this column.

| Side | Advance | Prep | Incremental | Fresh | Full verifier | Gate | Full fwd B | Watcher fwd B |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 256 | 482.340 | 19.008 | 76.942 | 135.471 | 447.928 | 553.895 | 12187.0 | 12122.0 |
| 512 | 3029.015 | 143.554 | 313.929 | 1005.015 | 3084.123 | 3261.940 | 47442.8 | 47377.8 |
| 1024 | 14166.425 | 987.447 | 1853.522 | 4547.598 | 15867.790 | 14761.973 | 186765.6 | 186700.6 |

The first two heights changed every owner and the incremental build was
slower than fresh at both on all three sides. Heights 3–5 changed only
21, 36 and 49 owners respectively. The median number of leaf and pair
hashes recomputed was 205, 223 and 241. Full scans and owner storage
remain linear. A five-height median is sensitive to this mix. No dense
height was dropped.

Forward bytes are arithmetic means per decision. Sampled forward is
92 bytes plus proof (84-byte header, two length prefixes). Reverse
traffic was 81 bytes sampled and 45 full. A watcher receives a sampled
header plus the compressed delta per watcher, separately from each
sampling observer. Setup, IP headers, retries and the occasional
dispute are excluded. At k=16 sampled forward was 2.913, 0.846 and
0.238 times ordinary full forward in side order. This bandwidth crossover
depends on sparsity and compression. One extra full watcher on 1024²
adds 186,700.6 mean forward bytes.

**Supplementary arithmetic, outside the gates.** Add each height's
median k=16 sample CPU to its first gate CPU and divide by that
height's ordinary full CPU. The median ratios were 1.101, 1.061 and
1.059. At 1024² the combined median was 14.766 s and the paired ratio
was above one. This difference is possible because medians of ratios
compare matched heights. These figures describe a single node doing
both jobs. They omit watcher CPU, producer work and waiting. There is
no measured end-to-end throughput gain or WAN latency result here.

**Independent accounting.** Command 049 used only the standard library
to rebuild the three cost genesis commitments, reconstruct 300 draws
from the recorded headers and nonces, and check index maxima, proof
sizes, framing and paired scores. It also reconstructed all detection
histograms from the registered trial stream, used the equivalent
C(N−16,m)/C(N,m) formula and summed binomial masses from the high end.
Every count, interval and disposition agreed. This checks recorded
accounting. It is not a second physical trajectory or an independent
measurement of time.

## C. Regression and mutation evidence

**PASS.** CPython 3.12.16, Linux x86-64, pytest 9.2.0, NumPy 2.3.5
for legacy tests. The final suite passed 265 tests including the 38 new
cases. They cover fields, wrap, one-cell read counts without whole-grid
methods, honest openings, header and path binding, truncation, stale
proofs, replay failure, challenge consumption, W=1, consecutive clean
finalizations, outstanding responses, rollback with a good prefix and a
framed socket pair with an independently initialized watcher. A separate
codec checks 32-bit draws. The new flag dispatches before the old runner's
plan checks and verifies its own frozen plan. Existing sessions retain
their original limits and plan checks.

Each edit compiled in a separate interpreter without modifying disk.
The original selected tests passed in command 019. Each mutant then
failed its designated assertion with pytest exit 1. The command records
include the exact unified diffs, compiled-source digests and failure
streams. No import or syntax failure counts as a kill.

| Edit | Command | Behaviour caught |
|---:|---:|---|
| 1 | 022 | Honest output accepted as fraud |
| 2 | 023 | Incorrect claimed recomputation |
| 3 | 025 | Ignored dispute hash |
| 4 | 026 | Ignored dispute height |
| 5 | 027 | Unverified post erases queue |
| 6 | 028 | Challenged entry retained |
| 7 | 029 | Good pending prefix erased |
| 8 | 030 | Orphaned descendants retained |
| 9 | 031 | Deadline one tick early |
| 10 | 032 | Deadline one tick late |
| 11 | 033 | Mismatched root at maturity ignored |
| 12 | 034 | Failed sample admitted |
| 13 | 035 | Second draw allowed |
| 14 | 036 | Unbound watcher snapshot |
| 15 | 037 | Replay failure removes only the parent |
| 16 | 039 | Large-grid sampler truncated to 16 bits |
| 17 | 040 | Trailing proof bytes accepted |
| 18 | 041 | Merkle root checks skipped |

## Execution history and reproduction

The clone failed certificate validation. TLS verification remained on.
The downloaded archive's commit comment matched the specified base.
The extracted subset initially lacked the legacy reference implementation,
so command 017 stopped at collection. Restoring the original impl files
from the same archive resolved that dependency. The three existing plan
files used by regression tests were read unchanged. The quantum hardware
paths were excluded. No IBM service was used.

The first cost invocation (011) completed all five side-256 observations,
then its reporting loop zipped k against the three side keys instead of
the four forecasts for the current side. The resulting exception occurred
after the last measurement and before any score was emitted. The fix
indexes FORECAST[side] and exposes the same summary routine as report.
No timing, state, sampler, seed, band or decision code changed. Command
012 recomputed the four scores from the preserved original stdout after
checking its SHA-256. Command 013 continued only the two unmeasured
sides in a fresh interpreter. All timing rows are first observations.
Each cost sweep used a single interpreter thread. Some separate tests
and detection ran while the larger sweep was active. Process CPU
excludes waiting but cannot remove machine contention. The initial
setup failures and reporting exception remain in the command appendix.

The detection mode lives in [experiments/challenge_detection.py](../experiments/challenge_detection.py). After review, Claude moved its shared wire helpers to [src/simtheory/challenge_wire.py](../src/simtheory/challenge_wire.py). The detection outcomes were unchanged by the move.

From the pinned base, apply all complete bodies. Use Python 3.11+ with
pytest and NumPy installed. Preserve the existing plans. Run from root.

    export PYTHONPATH=src:. PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    sha256sum runs/2026-12-28_sampled_challenge_REGISTRATION.md
    python3 -m experiments.replica_runner --sampled-challenge detection > detection.txt
    python3 -m experiments.replica_runner --sampled-challenge cost > cost.txt
    python3 -m experiments.challenge_audit detection.txt cost.txt
    python3 -m pytest -q --tb=short --color=no -p no:cacheprovider tests/test_{sampled_challenge,em_spot,replica_spot,replica_runner,spot_crossover,em_ledger,em_cone,ledger,lattice_em,incremental_root,fast_root}.py
    for n in {1..18}
    do
        python3 -m experiments.challenge_mutants "$n"
    done

Use Bash for brace expansion. Each mutant should print a diff and a
failed assertion. Inspect the verdict lines even if the timing driver
exits normally. New cost draws and timings will vary. For the original
independent accounting pass the four raw stdout streams from commands
011, 012, 013 and 042 as separate files to experiments.challenge_audit.

Cost observations use ns and bytes. Each draw holds verifier CPU,
proof service CPU, forward bytes, reverse bytes, largest selected index
and nonce hex. The full and audit fields time the ordinary full replica
and the local replay gate. Detection histograms are [sample rejection,
first successful proof on ticks 1, 2, 3, replay rejection]. The digest
binds the proposed header and framed dispute followed by the nonce,
two delivery bytes, arm and outcome for every repetition.
