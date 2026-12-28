# EB | Prospective software equivalence check for the XB-5 helper move

2026-12-27. Base 9adeaa0a17b1d5ea05676b248ac9ef6a8f6e7bc0.
Save and hash this UTF-8 LF plan before executing any row or test.
The results of the original experiments are known. This plan tests
software equivalence only. It sets no new physics threshold.

## Full transcripts

For every row require exit 0, empty stderr, and byte equality of the
entire stdout with its reference, including spaces and the last LF.
Check the length and SHA-256 separately. No line filtering, rounding
tolerance, reordered rows or exclusions for source declarations.

    Row     Bytes SHA-256
    XB3      2590 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce
    XB4      1089 e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057
    XB5      2575 ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c
    XB6      5177 52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64
    XB7      7447 67eb604492abb57aab829d82893641f7fa0023a28e912bbae552be7a7f1501c2
    XB7B      202 c571662de67e51d73cd7b1f9750e26c30b064bf7fa00c54c82192032756ff7ac
    DBpred   1487 86922324a470c14a617eb05d3c5f625047a64b0e364db5e9f269e62d212886f8
    DB       2976 3d5e7f1334224e04f4a9fa2282356788deabe9d2fd33a0582b30290b7891aec7
    LAB       649 0bad238bae2f648e2ed38120bb1429c5cf1d0480f7eb1fac4718855015198785
    CB       2578 ee6c97cc534e433db1a10ac257626144cbbbd0ee6d758002d5264435504d926f

Run from the repository root with Python 3.12, NumPy 2.3.5, PYTHONPATH=src,
PYTHONHASHSEED=0 and OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and OMP_NUM_THREADS
all set to 1. Use python -B followed by the indicated path and arguments.

    XB3     experiments/walk_plasma3.py
    XB4     experiments/walk_plasma4.py
    XB5     experiments/walk_light5.py
    XB6     experiments/walk_light6.py
    XB7     experiments/walk_landau7.py
    XB7B    experiments/walk_landau7_feedback.py
    DBpred  experiments/walk_light_chiral.py --predict
    DB      experiments/walk_light_chiral.py
    LAB     tests/fixtures/generate_walk_light_lab.py --check
    CB      experiments/walk_light_differential.py

Use the complete captured output in runs/2026-12-26_<stem>.md at the
base, stripping only Markdown fences or the four-space code indent.
Use walk_landau7 for both XB7 rows, the first 15 DB lines for DBpred
and walk_light_cleanroom for CB. XB7 must still report
`XB-7 original_conjunction=FAIL`. A changed verdict fails this check.

For LAB, derive the four summary lines from s, omega, measured, ratio
and rootsSha256 in the original JSON in case order, and the final line
from its filename, byte count and hash using the base generator's print
format. Also run --check in an untouched base worktree and compare
the two actual streams. Require byte equality of the regenerated JSON
with tests/fixtures/walk_light_lab.json (885505 bytes, SHA-256
5ee081587288f7e9567c10265482858d40ee1c971893c4480faf04670ef2466c).
Keep both the lesson and XB-5 registration checks.

## Source and integrity gates

Move the fixed-point calculations, schedules, preparation, observations
and fits into simtheory.walk_light_xb5. Keep the runner's entry points
and helper names. Keep exact integer operations, rounding, Q80 scale,
tick order, gates and hash order. The generator and CB must use package
helpers without importing the experiment. Change no contract, frozen
registration, reference implementation, fixture or recorded transcript.

Before CB execution, freeze runs/2026-12-27_cb_pin_addendum.md. Bind the
old XB-5 pin to exactly one replacement runner AND its helper. Require
the hashed addendum, both current files, the CB plan and its other six
inputs. Reject one-byte drift for each. Check imported module origins,
the schedule, and integrity in workers and again before reporting.
CB's eight printed lines identify the frozen registration and its
original input manifest. Report current source checks separately.
Require 278 histories, 3488 transitions, 3766 pairs, zero differences
and both published XB-5 digests. Keep the full CB prefix in the comparison.

Require ruff check src tests experiments, mypy src and focused pytest
on shared helpers, walk light including CB, XB-3, XB-4, XB-7 and the
experiment import checks. All gates are conjunctive. Record any failure
without changing this plan or the reference bytes.
