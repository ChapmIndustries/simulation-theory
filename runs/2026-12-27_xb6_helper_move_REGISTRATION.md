# GB | Prospective regression for the XB-6 helper move

2026-12-27. Base f86e8c2043e01327e27598da114368f10250e0ab.
Write this UTF-8 LF file and record its SHA-256 before executing any
experiment or test below, including on the base. These are predictions
of software equivalence using published results. No new physics gate.

## Required before and after comparisons

Run each of the first four scripts on an unmodified base and again on
the candidate. Require exit 0, zero stderr bytes and identical raw
stdout bytes including the last LF. Also require these lengths and
SHA-256 values on both sides. Never filter a line or round a value.

    XB6    5177 52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64
    XB6m   1123 6fa0934b233480872c4e51be73f98b587893dc6b80a6468175e8e65d4d56e9ab
    EA     6847 5479b3c8c2b6d256279329eb6d3396fedc720f9391d631721767bbb17ede75b2
    EAm    2462 49dd52ed466dfd1265753d25fec11419d07bfbc5c5ad5959a9877d480d6e231e

    XB6    walk_light6
    XB6m   walk_light6_mutants
    EA     walk_instability
    EAm    walk_instability_mutants

Use CPython 3.12.16, NumPy 2.3.5 and pytest 9.2.0. From each source
root run python -B experiments/<stem>.py with src and the root on
PYTHONPATH, PYTHONHASHSEED=0, PYTEST_DISABLE_PLUGIN_AUTOLOAD=1,
LC_ALL=C.UTF-8 and OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and
OMP_NUM_THREADS set to 1. Use the XB-6 and XB-9 run notes for the
published hashes. Require all clean probes to pass, every original
XB-6 edit to match exactly once in the moved source and all 34 XB-6
and 21 EA mutants to be killed. Preserve the tests cited by EAm.

## Other registered streams

Require preservation of the following stdout bytes. Replay the main
runners on the candidate against the base archives with the same
exit, stderr, length and digest requirements. Use --predict for DBp.
Also compare to the archived text where printed, removing only the
Markdown wrapper. Preserve the original XB-7 and XB-9 failed physics
conjunctions. A changed verdict fails the regression.

    XB3    2590 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce
    XB4    1089 e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057
    XB5    2575 ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c
    XB7    7447 67eb604492abb57aab829d82893641f7fa0023a28e912bbae552be7a7f1501c2
    XB7B    202 c571662de67e51d73cd7b1f9750e26c30b064bf7fa00c54c82192032756ff7ac
    XB8    6371 76a60722b685c4a940791f01f2ccd7aad9f72e1621269c347c74b43c43ca13db
    XB9    4888 e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b
    DBp    1487 86922324a470c14a617eb05d3c5f625047a64b0e364db5e9f269e62d212886f8
    DB     2976 3d5e7f1334224e04f4a9fa2282356788deabe9d2fd33a0582b30290b7891aec7

    XB3    walk_plasma3
    XB4    walk_plasma4
    XB5    walk_light5
    XB7    walk_landau7
    XB7B   walk_landau7_feedback
    XB8    walk_crossed8
    XB9    walk_radiate9
    DBp    walk_light_chiral --predict
    DB     walk_light_chiral

## Code and tests

Use simtheory.walk_light_xb6 for the common definitions. Keep the
runner entry points, the XB-6 freeze check in EA, all other registration
checks, arithmetic, order and verdicts. Never import an experiment
from EA or the shared helper. Test independent runner loading, shared
object identity, rejection of an altered plan and mutant targeting.
Require focused pytest on test_walk_light6.py, test_walk_instability.py
and the new helper tests to pass. No contract, prior registration or
stored run may change. Record failures without revising this plan.

## Separate portability diagnostic

Try full EA with Python 3.10, outside the project's supported range.
Compare with 3.12 using the same NumPy version where possible. Report
raw differences, check the reported 6847-byte ec69733b639fd36f prefix,
and isolate the calculation if reproduced. No particular cross-version
hash is required. Do not change code or acceptance criteria to force one.
