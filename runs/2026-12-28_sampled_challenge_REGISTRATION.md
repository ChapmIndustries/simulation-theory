# LC | Sampled challenge and CPU scaling | Registration 2026-12-28b

Base d80a725f70b677b88fd145154842c205e461af36. Freeze these choices before
executing the law, sampler, tests, timing or mutations. One measured series.
Report any aborted attempt, preserve its streams and diagnose it. A scored
miss stays a miss. No reselecting seeds, rows, clocks or limits. A code fault
that changes a scored observation requires a separately labelled replication.

## A. Detection and disposition

Use the existing replica_runner EM drift genesis (ruleset 2) at sides 64
and 256. Use one producer advance and three recommitted height-one forks
per side. For row r=0,1,2 use spot_trials.corrupt(clean,r,m) flipping only
Bz at m=1,16,N/16 owners, N=side squared. Keep the true parent. Fix the
fork before drawing k=16 distinct outputs. Use W=3 logical ticks. Tick 3
includes challenges, then closes. Each independent full watcher starts
from its own local genesis and executes the full audited transition.
Construct a real one-cell proof for each wrong commitment from replay
and available data. The challenger must locate the discrepancy without
the error list. Check discovery, both commitments, and proof locally.

For each side and m, run 512 conditional repetitions per arm on the fixed
fork. Pair draws across the four arms within a repetition. Derive 32 bytes
by SHA256 of ASCII LC-b/side/r/j/kind with decimal numbers (j=0..511,
kind=sample, w0 or w1). Use sample as the verifier nonce. For each watcher,
bit t-1 of its first digest byte gives delivery on tick t, 1 meaning
delivered. Use the first success only. The reliable arm always delivers
on the last tick. These are public deterministic simulation streams,
unsuitable for live challenges. Exercise actual admission, proof checking,
expiry and rollback per arm. Reuse identical full replay results and
evidence across repeats. This measures nonce and delivery variability,
not independent trajectories or packet loss in a real network.

For a fixed fault set and uniform sample without replacement, let
u=C(N-m,16)/C(N,16). With h honest full replicas and independent delivery
opportunities of probability p per watcher per tick, forecast survival
through the challenge deadline BEFORE the mandatory local replay as

    s = u (1-p)^(3h).

The four arms are h=0 (s=u), h=1 and h=2 with p=1/2 (u/8 and u/64),
and h=1 with p=1 (zero). Forecast zero invalid canonical promotions
in every arm, even without timely delivery. Sample rejects must agree
exactly with intersection, delivered challenges must remove every missed
fault before expiry and all survivors must fail local replay. Require all
outcome counts to reconcile and identical paired sample decisions. Check
each of 18 non-degenerate survivor counts against the inclusive exact
binomial quantiles at 1/720 and 719/720 (smallest integer with CDF at
least target, 5% family bound by union). Require exact zero in six reliable
rows. Correlation between arms is allowed. Probabilities assume available
data, correct replicas, commitment binding and independent uniform draws.

At each side and m also run a deterministic miss with a real descendant
on the corrupt fork, last-tick proof, entire suffix removal, stale proof
rejection and clean resubmission through maturity. Use the first miss in
the registered sample stream for that row. Require no early promotion
and matching full and sampled canonical receipts on recovery. Exclude
these controls from the counts. Test honest evidence, unavailable or
malformed evidence, linkage, boundary ticks and rollback scope separately.

## B. CPU and bytes

Sides 256, 512, 1024. Same genesis, five consecutive clean transitions per
side. Use k=8,16,32,64 and five fresh sample decisions per k and height,
with a locally generated nonce after commitment. Record nonces. Legacy
draws through side 256, eight little-endian u32 words per digest and
a distinct domain for the larger power-of-two populations. Use real
framed application bytes in memory. Exclude network, setup, genesis,
diagnostics and producer work from verifier clocks. Use process_time_ns,
one interpreter, no concurrent experiment threads. No warmup exclusions.
Time one full Replica.decide (including delta restoration) per height,
and for sampling include frame decode, link check, nonce, selection,
request framing, proof decode, both roots, cone and pending admission
with reply framing. Exclude the later canonical audit from sample cost.
Report that audit independently. Require matching full/producer receipts,
exact incremental vs fresh trees, clean admissions and full replay matches.
Require at least one index above 65535 per large side and k across draws.

Primary ratio is median across heights of the within-height median
sample CPU divided by the corresponding full CPU. Forecasts below use
KC side-256 CPU as scale, slower growth with depth than full area.
Report every ratio against its own inclusive [0.5,2] times forecast
band. Separately require every ratio <=0.05 (at least 20x).

| side | k=8 | k=16 | k=32 | k=64 |
| ---: | ---: | ---: | ---: | ---: |
| 256 | .0022 | .0042 | .0079 | .0150 |
| 512 | .00062 | .00118 | .00222 | .00422 |
| 1024 | .000172 | .000328 | .000617 | .001172 |

Track producer audited advance, full snapshot/delta preparation,
incremental and fresh validated tree builds, proof service CPU and
forward bytes separately. Report per-height producer medians by side,
mean application forward bytes per arm including framing, reverse bytes,
and full watcher/fallback costs separately. No wall time, network,
producer or byte threshold. No inference of global throughput or consensus.

## C. Tests and verdict

Require the new targeted pytest suite to pass, plus EM spot, replica
spot, replica runner and spot crossover regressions. Require at least
ten distinct compiling behavioural edits killed by failing assertions
in tests passing on the baseline. Record their diffs and failures.
Overall PASS iff A, B (including all 12 forecast bands and minimum gains)
and C pass. Distinguish statistical, performance and safety results.
