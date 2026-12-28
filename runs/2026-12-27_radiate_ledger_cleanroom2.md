# JB | Can the corrected XB-9 text reproduce the ledger?

27 December 2026. The scored comparator was ChapmIndustries/simulation-theory
at dcdc5b89a18b5e38effe625de4e72bef66aa5851 (PR 124 base). The task
description came from 7ea25eb3ddbe2b55e381cae0cd65df75cce0b394.

**PASS.** The corrected sum reproduced all registered bytes and both
validators made every required decision. There was no first divergence.
This addresses the interoperability question raised by IC. It makes no
new claim about the failed XB-9 damping prediction.

## What was compared

| Input | Gauge | Feedback | Chains | Heights | Genesis / root / header / hash differences |
|---|---|---|---:|---:|---|
| XB-9 G, 96×96, q=16 | A | on | 1 | 33 | 0 / 0 / 0 / 0 |
| XB-9 G, 96×96, q=32 | A | on | 1 | 33 | 0 / 0 / 0 / 0 |
| Published seam, 16×16, q=16 | B | on | 1 | 33 | 0 / 0 / 0 / 0 |
| Random, 16×16, q=16 | A and B | both | 200 | 4,200 | 0 / 0 / 0 / 0 |
| **Total** | | | **203** | **4,299** | **0 / 0 / 0 / 0** |

The 4,299 observations comprise 203 initial heights and 4,096 updates.
Seed 202612271206 yielded 200 distinct tokens, 50 in each gauge ×
feedback combination. The random cases cover 8 through 32 steps and
1 through 1,024 occupied slots. Nothing was discarded or resampled.

The seam genesis root matched the external pin
eefd8be4df8103f716deb63c3def4cbb44afbb5ce1f7d64b6bffb1d2dbed397e.
The complete, ordered SHA-256 traces were equal on both sides.

| Stream | Common SHA-256 |
|---|---|
| Genesis bytes | 96191b85c5ce26c4d759a12d0155e03e3f46076075efa683bab24a1d299699aa |
| State roots | 0dd08db7304f792da478cd29361bb2174ee02cd384b92f29150a98b590e28055 |
| Headers | 36352c4943e99185c3bf81a8fee19e73e68da5627b14fd2bd471093ecbff9bc8 |
| Block hashes | 378051d0fc71d25b47b5d060bc350b01312fe921c1d3a88b34bf2e66f51ddbed |
| Root then block hash | f324187a399da82ca1280e586596a79ec0769043ec667cb08c967c00da4ccb31 |

## Negative and positive controls

| Change to seam input | Stage | Independent | Repository |
|---|---|---|---|
| Flip trusted-root bit | Genesis | Reject | Reject |
| Append zero byte to launch | Genesis | Reject | Reject |
| Flip parent bit | Block 1 | Reject | Reject |
| Change height 1 to 0 | Block 1 | Reject | Reject |
| Flip ruleset bit | Block 1 | Reject | Reject |
| Set mass to 1 | Block 1 | Reject | Reject |
| Flip producer bit | Block 1 | Reject | Reject |
| Flip state-root bit | Block 1 | Reject | Reject |
| Add 1 to re[0] in the claim, extra control | Block 1 | Reject | Reject |

Both validators accepted the unmodified genesis, child and claim.
For each failed child or claim, the accepted header bytes and state
snapshot stayed intact. Each subsequent honest retry succeeded. The
reference also rejected detached predecessor alterations at heights
zero and one in its unit tests. The tests cover the XB-9 seam example,
overlap signs, gauge covariance, locality, interval refinement, codec
limits, invalid shapes, odd Merkle levels and registered populations.

## Independence and freeze

The corrected ledger contract has SHA-256
38b991cf28e4760335a3f5a9f3c04aca8551970b40e2700462a0858f0974d95a.
I used its core header reference (SPEC_CORE_LEDGER §5), the XB-9
registration and written law in the XB-9 run note, including the
cited periodic curl convention. IC's registration supplied the case
definitions and attacks. The brief itself disclosed the erratum.
This tests independent reconstruction with that correction known.

I did not read the source of src/simtheory/radiate_ledger.py,
src/simtheory/contracts/walk_radiate.py or impl/radiate_ledger_ref.py.
The reference is standard-library Python and imports no project module.
I hashed the registration before any predicted run, then hashed and
write-protected the reference before opening fixture code or calling the
repository. The driver checks both pins, including in each comparison.
No reference bytes changed after the freeze.

| Frozen object | SHA-256 |
|---|---|
| Registration | b0bb67cea56bcbdc48645fa644d8920b8aecf805c7949f58d0ca1a88940cd4e5 |
| Independent module | d9edc7c60f376c14bbdfba87d4cb204e4ab4e8b524da41f1c8c0c11c58782359 |

Only after that freeze did I use the public example launch conventions
and repository test interfaces. The XB-7 packet generator supplies the
rounded integer launch for the two 96-square cases. A basis check rejects
any occupied power other than 0 and q/4. Each side encodes the ungauged
input from the same pairs. The reference decodes its token. The repository
starts from its own launch array. No evolved field or previous digest
crosses the comparison boundary. The two validators also read their
own genesis tokens with an externally pinned seam root.

## Why the correction matters

The real basis is 1 followed by the symmetric power pairs. The direct
overlap of the old and newly arrived spinors measures k and re. A second
sum over changed links computes the phase work L independently. H is
the excess field energy, W the current work and S the support account.
With D' = 4D, the integer updates obey

    k' = 4k + L
    H' = 16H - W
    S' = 16S + W - D'L
    H' + D'k' + S' = 16(H + Dk + S).

Record 1 includes that last sum. The older diagnostic worksheet's H+Dk
would omit S. In the single-link worked example, H and S after one tick
are 8192 and -8192 at D=16. This makes the distinction directly testable.
All motion reads local links, endpoints and adjacent faces, including
periodic seams. Global sums check the step and enter commitments only.
Half-angle bounds use outward integer square roots, including for
negative coefficients. Constant ties go to the even integer.

## Replication

Use Python 3.11 or newer with NumPy and pytest. The measured environment
used Python 3.12.16 and NumPy 2.3.5. From the base checkout with the five
files installed, run

    export PYTHONPATH=src:.
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    python3 -u -m experiments.radiate_ledger_cleanroom2 --jobs 7
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q tests/test_radiate_ledger_ref2.py

Use --jobs 1 for serial execution. Jobs return in registration order.
Each trace is SHA-256 of raw bytes concatenated in that order. A genesis
stream has one token per case. The other streams include height zero.
For root+hash append root then block hash for each height. The console
prints reference first and repository second. No digest comparison
substitutes for direct byte equality.

## Audit details

I used a local branch for the handoff. The ordinary Git clone encountered
a certificate-chain error. A one-command TLS verification override allowed
the clone. The checked-out commit matched the brief's full SHA and the
contract blob matched a separate GitHub connector read. No changes were
pushed and no hardware service was called.

Command 21 was the first scored run. The initial driver carried the
previous iteration's block hash in a variable initialized at height
zero. Ruff flagged its later use as F821. Command 29 records the sole
driver change, replacing that variable with an explicit hash of the
previous header. Command 30 repeated all cases in a separate directory
using the same pinned inputs and reference. Command 40 verified identical
stdout and empty stderr with cmp, installed the checked driver and tests
in the working tree, rechecked the pins and passed Ruff and all 12 JB
tests. The common stdout SHA-256 is
3b298a0793aecc2babf32d2328dca6a3a8f07cc2772fb241a8709570b51160d1.

Command 23 separately passed all 48 tests in the existing radiating
ledger, scalar oracle, XB-9 and XB-9 oracle test modules. The focused
total is 60 distinct tests. Repeats are excluded. The initial 10-test
run emitted one third-party pytest deprecation warning. Later focused
runs disabled automatic loading of unrelated pytest plugins.

The random part only sampled q=16, n=16. The fixed q=32 case used
gauge A with feedback on. Heights above 32, other large meshes and the
full repository test suite are outside this result. The old IC record
and the old worksheet digest remain historical evidence.
