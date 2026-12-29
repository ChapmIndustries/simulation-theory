# NC-B | Who will check a pending transition?

**PASS under the registered model.** Both assigned watchers rationally
audit at attack prior 1/16. With prior 1/4096, even auditing alone loses
in expectation, so both abstain. The practical recommendation is to
retain local full replay at expiry. Offering a bounty does not establish
that someone will always check. The experiment covers a single-node
provisional decision with verified custody.

[Registration](2026-12-28_watcher_incentives_REGISTRATION.md) SHA-256
`45f032e164005a75616557bd83de8bec5b9a313ecb94991796fee9af4dd29748`.
[Contract](../docs/contracts/CONTRACT_WatcherIncentives_v0.1.md) and
[producer timing](2026-12-28_publication.md). All stake is abstract.

## Outcomes on attacked proposals

Each row uses 32,768 attempted attacks on a fixed set of m=f s² bad
outputs. The k=16 sample draws distinct positions. Let u be its exact
hypergeometric miss probability. The first two percentage columns are
model predictions. Early means rejected by the sample or by a timely
watcher. With two active seats the exact early probability is 1-u/1024.
The next four columns partition simulated attacks. A and B are the
unique bounty winners. Replay means the attack survived until expiry.
The last column is the measured early percentage.

| Side | f | Sample % | Early % | Sample hits | A | B | Replay | Observed early % |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 1/256 | 6.0810 | 99.90828 | 1997 | 15326 | 15426 | 19 | 99.94202 |
| 64 | 1/64 | 22.3097 | 99.92413 | 7411 | 12751 | 12575 | 31 | 99.90540 |
| 64 | 1/16 | 64.4622 | 99.96530 | 21181 | 5809 | 5768 | 10 | 99.96948 |
| 256 | 1/256 | 6.0709 | 99.90827 | 2018 | 15299 | 15418 | 33 | 99.89929 |
| 256 | 1/64 | 22.2757 | 99.92410 | 7289 | 12780 | 12679 | 20 | 99.93896 |
| 256 | 1/16 | 64.3969 | 99.96523 | 21122 | 5819 | 5819 | 8 | 99.97559 |
| 1024 | 1/256 | 6.0702 | 99.90827 | 2024 | 15354 | 15356 | 34 | 99.89624 |
| 1024 | 1/64 | 22.2736 | 99.92410 | 7332 | 12766 | 12655 | 15 | 99.95422 |
| 1024 | 1/16 | 64.3929 | 99.96523 | 21126 | 5791 | 5843 | 8 | 99.97559 |

Of 294,912 attacks, 91,500 failed the initial sample. Of the remaining
203,412, watchers delivered first in 203,234 and 178 required replay.
The equal-row pooled early rate was 99.93964%. This average is specific
to the chosen mix. Conditional on a bad admission, successful delivery
was 99.91249% versus 1023/1024 predicted. For m=1, sampling alone would
catch only 1/256, 1/4096 and 1/65536 across these sides. Fixed-fraction
detection stays much more stable as the grid grows.

The 99.9% floor was registered on exact early probability. Two observed
rates fell just below it, 99.89929% and 99.89624%. All 36 count gates
passed. For each cell with prediction p and variance V=T p(1-p), score
max(0,3|x-Tp|-16)² ≤ 144V with exact rationals. Under the independent
trial model the binomial Bernstein bound and a union bound give
72 exp(-8) < 0.025 for any violation. These checks test the implementation
of the stated probabilities. They cannot establish actual network loss
rates or behaviour in the presence of censorship.

## Why the seats entered

One slot is budgeted for a full audit. The next five allow independent
delivery attempts with probability 1/2 each. This is the smallest
window with solo delivery failure at most 1/32, counting preparation.
Give the first valid private submission 384 of a 512-unit producer
bond. Against one rival the gross reward conditional on an admitted
attack is 384×1023/2048 = 3069/16 by symmetry. Against no rival it is
384×31/32 = 372. Auditing costs 2 even on clean blocks. At prior 1/16
the posterior q=u/(15+u) matters because sampling removes a larger
share of heavily corrupted offers before a seat decides.

Below, r* is the pre-sample break-even attack percentage against one
other auditor. Solo and Rival show exact-model net utility per admission,
rounded. The measured A and B utilities weight the clean stratum 15:1
against the attack stratum. Each is 384×wins/(16T-sample hits)−2.
The last column gives expected producer stake change per attempted
attack, -512u. For the unconditional change multiply by the prior.

| Side | f | q % | r* % | Solo | Rival | A net | B net | Producer |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 1/256 | 5.8923 | 1.1094 | 19.919 | 9.302 | 9.268 | 9.342 | -480.865 |
| 64 | 1/64 | 4.9243 | 1.3381 | 16.318 | 7.445 | 7.473 | 7.342 | -397.774 |
| 64 | 1/16 | 2.3144 | 2.8796 | 6.609 | 2.439 | 2.434 | 2.402 | -181.953 |
| 256 | 1/256 | 5.8929 | 1.1093 | 19.922 | 9.303 | 9.249 | 9.336 | -480.917 |
| 256 | 1/64 | 4.9264 | 1.3375 | 16.326 | 7.449 | 7.492 | 7.417 | -397.948 |
| 256 | 1/16 | 2.3185 | 2.8744 | 6.625 | 2.447 | 2.441 | 2.441 | -182.288 |
| 1024 | 1/256 | 5.8930 | 1.1093 | 19.922 | 9.303 | 9.289 | 9.291 | -480.920 |
| 1024 | 1/64 | 4.9265 | 1.3375 | 16.327 | 7.450 | 7.483 | 7.400 | -397.959 |
| 1024 | 1/16 | 2.3188 | 2.8741 | 6.626 | 2.448 | 2.420 | 2.459 | -182.309 |

All nine rows give strictly positive utilities both alone and against a
rival. Both measured seat utilities are positive throughout. At the
1/4096 stress prior the exact solo range is −1.968 to −1.915 and the
rival range −1.983 to −1.956. With no auditors, early detection is
exactly the sample column. This is an analytical counterfactual.
The simulation stratifies by truth and estimates the primary case.
It does not infer the prior or calibrate utility to CPU costs.

Each of the 294,912 paired clean controls returned all 512 units. Each
of 294,912 additional false-challenge controls lost exactly 9 from the
challenger, credited to the reserve, and returned the producer's bond.
A timely proof returns its author's deposit and pays one bounty.
A successful false allegation would require the local checker to
accept a discrepancy on a correct step. Given authenticated paths and
deterministic neighbour replay the correct tuples are equal. At expiry
the full match independently returns the bond. This gives an honest-case
argument independent of the number of simulated trials.

## What was actually verified

The large trial uses random.Random streams, site membership, arrival
masks and the same integer transfer functions as the local court. The
178 silent outcomes model a rejecting replay. Full physics was exercised
separately with real MC pins, LC openings and fraud proofs at side 64.
A producer advanced a valid drift world, flipped the low Bz bit at the
first m positions and recommitted after the species and Gauss audit.
An independent watcher used the retained claim and its own parent.
The first hit and miss nonce indices were (4,0), (1,0), (0,3) for
d=256,64,16. All three 2,504-byte proofs paid exactly once on slot 6.
Each sampled hit failed admission. Each silent invalid successor was
rejected by actual replay and each clean replacement with a false proof
finalized with all 512 units returned. No bad child became canonical.
These cases test the link between the stylized simulation and the
existing verifier. They do not turn 294,912 trials into full replays.

The assumptions are material. A single trusted local sequencer orders
private challenges, both funded seats can finish a complete audit in
one slot, and deliveries are independent. A shared outage defeats the
two-seat product. Copyable proofs, corruption invisible to a one-cell
proof, cheaper strategies, side payments and collusion change payoffs.
The producer can avoid this bond by failing admission, and an external
benefit from cheating is unmodelled. The two-seat decision is a best
response under a fixed prior. There is no equilibrium result for a
strategic producer. Under effective deterrence the source of bounty
income itself becomes scarce.

## Comparison with the literature

Mustafa Al-Bassam, Alberto Sonnino and Vitalik Buterin,
[Fraud and Data Availability Proofs, arXiv:1809.09044v5](https://arxiv.org/pdf/1809.09044),
§§3–5, assume a connected honest full node willing to distribute fraud
proofs, bounded network delay and enough honest light clients to
recover the data. Their two-dimensional Reed–Solomon construction
extends a K×K square to 2K×2K. Recovery failure requires at least
(K+1)² missing shares in that model. Clients sample distinct coordinates
and relay authenticated shares. Section 5.3's 2δ wait concerns proofs
of incorrect coding. Section 5.4 treats selective disclosure.

Here, losing both copies of just one logical chunk breaks bulk recovery.
The local node therefore requires the complete pin. A sample of wrong
transition owners and a sample of unavailable coded shares can have
the same combinatorics while testing different events. K in that paper
is a matrix dimension. Our k=16 is an output count. No code-distance
threshold, agreement property or network deadline transfers. We make
the incentive to generate a proof conditional and measurable in an
idealized two-seat setting. Public availability and consensus remain
open.

## k=16 crossover as sparsity changes

One valid step from vacuum with a/1024 of initial Bz sites nonzero.
The second column shows the fraction of owners actually changed at
side 512, including neighbouring responses. Each grid-size column
shows median framed sampled forward bytes divided by ordinary framed
full forward bytes. The last columns give the first tested side
with a ratio below one, and with full verifier CPU at least ten
times median provisional CPU. No interpolation or timing pass/fail
threshold was used for this descriptive study.

| a | Changed % at 512 | 32 | 64 | 128 | 256 | 512 | Byte crossover | 10× CPU |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.000 | 50.131 | 26.813 | 9.954 | 3.044 | 0.878 | 512 | 64 |
| 1 | 0.293 | 45.845 | 23.949 | 8.761 | 2.696 | 0.776 | 512 | 64 |
| 4 | 1.167 | 37.936 | 18.977 | 6.450 | 2.003 | 0.575 | 512 | 128 |
| 16 | 4.611 | 24.850 | 10.444 | 3.442 | 1.051 | 0.298 | 512 | 64 |
| 64 | 17.595 | 11.320 | 4.288 | 1.289 | 0.398 | 0.114 | 256 | 128 |
| 256 | 57.790 | 4.596 | 1.626 | 0.498 | 0.147 | 0.042 | 128 | 64 |
| 1024 | 100.000 | 2.593 | 0.912 | 0.282 | 0.086 | 0.024 | 64 | 64 |

At side 256 and a=16, sampling sent 35,868 bytes against 34,122 full.
At a=64 it sent 35,388 against 88,902. The full arm compresses a
snapshot XOR delta at zlib level 1. A sparse step compresses especially
well. Even the empty case changes the tick and sends a length-dependent
compressed stream. At side 512 with a=0 the counts were 40,316 versus
45,937 bytes. With a=1024 they were 39,996 versus 1,677,134 bytes.
The measured crossover depends on this codec, framing and input family.

All 35 full receipts and restored states matched. All 315 independent
nonce checks admitted provisionally, none promoted early. Each cell
has one full CPU measurement and nine sample measurements. LC uses
its own three-slot window here, before any close. The comparison
excludes producer service, MC custody, watchers and maturity. A full
MC pin adds a 40s²-byte bulk response alone. The byte crossover
cannot justify an end-to-end bandwidth claim for the funded path.
The crossover overlapped some simulation, tests and mutation runs.
Process CPU excludes waiting but shared load can affect timings.
Treat the first 10× side as descriptive, especially near the threshold.

## Tests and audit

Command 013 passed 203 targeted tests including 18 new ones, with
two legacy plan-reader tests deselected to avoid touching frozen
registrations. Command 016 separately passed all 18 new cases. The
tests include all 2,048 two-mask and order combinations, the payoff
boundary, signed extremes in the direct encoder and actual delivery
through the single-transition court. Each original passed before
mutation. Commands 017–036 executed one compiling change apiece
in fresh interpreters. All 20 produced assertion failures, each with
pytest exit 1. The handoff includes the source digests, diffs and
failure streams. No installed source changed during these tests.

| Edits | Behaviour caught, in order |
|---:|:---|
| 1–4 | Collapse m to one, skip Bayes update, ignore competition, omit audit cost |
| 5–9 | Enter at indifference, count preparation as delivery, drop last chance, favor seat 0, invert winner |
| 10–12 | Pay during preparation, expire one close early, expire one close late |
| 13–16 | Trust invalid proof, refund false claim, pay wrong seat, exclude innocent rival |
| 17–18 | Refund rejected producer, confiscate correct producer's bond |
| 19–20 | Reverse row order, encode signed rows big endian |

Command 038 independently recomputed the paired ratios, profile
sums, byte counts and thresholds from the logs. It regenerated all
294,912 attack samples and delivery traces with the registered random
streams, using a minimum index test, lowest-set-bit race comparison,
a product of miss factors and direct odds for the two priors. It
agreed with the nine outcome vectors, rational utilities, confidence
gates and all 35 sparsity comparisons. It checks recorded clean and
false counts. It does not independently measure CPU, re-execute the
proof checks or prove network availability.

## Reproduction

NC brief commit 4d4dd019081d2cc145f54bbb78183e588f88294f.
The base specified inside the brief is
852717b4d4b0bf05739ad3aeabf5baddc81f8b31. Git clone failed certificate
verification. The GitHub ZIP fallback succeeded with TLS verification
enabled. Command 003 checked its commit comment. Archive SHA-256
`94be8fc1fdcf985a04536a330a3913307c42ba078e6d68ce798308c339969cce`.
The optional mirror check also failed TLS. A memory-limit probe in
004 found no cgroup file. Neither failure affected the measurements.
Work stayed local to the archive and relay. No push, external PR,
changelog edit, hardware service or change to an existing plan.

Use CPython 3.12.16 to reproduce these random streams, pytest 9.2.0,
NumPy 2.3.5 for legacy tests, and Bash at repository root. The
crossover used runtime zlib 1.4. NC code uses the standard library,
plus pytest for tests and mutation. Apply the full file bodies, replacing
only src/simtheory/data_availability.py. Commands 006 and 008, 010,
012 respectively give both frozen digests and the three raw data
streams. For an exact audit use those original stdout bytes. Rerun
clocks vary. The runners check the corresponding registration before
executing their registered cases.

    export PYTHONPATH=src:. PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONHASHSEED=0
    sha256sum runs/2026-12-28_{publication,watcher_incentives}_REGISTRATION.md
    python3 -m experiments.publication_cost > publication.jsonl
    python3 -m experiments.watcher_incentives crossover > crossover.jsonl
    python3 -m experiments.watcher_incentives trials > trials.jsonl
    python3 -m experiments.watcher_audit publication.jsonl trials.jsonl crossover.jsonl
    [object Object]
    for n in {1..20}
    do
        python3 -m experiments.watcher_mutants "$n"
    done

Inspect all mutant exits and assertions. The audit exits successfully
on agreement even if a timing gate misses. Use the printed verdicts.
In a trial record n is the number of attacks, counts and exact follow
sample, seat 0, seat 1, silent replay order. Net utilities use measured
wins. Payoff and stress are exact net utilities against zero and one
other entrant. Forecast cut gives their two break-even priors. Density
records use application-frame forward bytes and process nanoseconds.

Collection note (Claude, 2026-12-28 4 PM ET): the descriptive k=16 sweep lives in `experiments/watcher_crossover.py` and is entered through `python3 -m experiments.watcher_incentives crossover`.
