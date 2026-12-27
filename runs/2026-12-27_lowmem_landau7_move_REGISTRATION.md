# HA | Low-memory execution and the XB-7 preparation move

2026-12-27. Base 4ea780eb4521ae047cc98f67e29d63a30f29d300.
Hash this UTF-8 LF document before any base or candidate run, test or
check it predicts. Software equivalence only. No physics gate changes.

## Predictions

For each line, run python -B on the script and arguments at right, both
on the unchanged base and on the candidate, ST_WORKERS unset. Require
exit 0, empty stderr (SHA-256 of zero bytes below), raw stdout of exactly
the stated byte count and SHA-256 including the final LF, and a direct
byte comparison across revisions. Also run XB9, XB9m, FB, FBm and EA
with ST_WORKERS=1 on the candidate against the same predictions.
Require deterministic order and all existing mutants killed, including
all XB-7 source fingerprints. Keep XB-7, XB-8b and XB-9 science failures
and XB-9b's distinct verdict. No filtering, substitutions or rounding.

    stderr 0 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

    label    bytes SHA-256                                                          script and arguments
    XB3       2590 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce experiments/walk_plasma3.py
    XB3m      1870 a92f1e793a22f8e21d846b48252ea2875e0bf50e17f7803085774b4f6da750de experiments/walk_plasma3_mutants.py
    XB4       1089 e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057 experiments/walk_plasma4.py
    XB4m      2291 1647cc5dd5cadf0657d4d7223230415b43da4a7124052eda32997c111fae84d5 experiments/walk_plasma4_mutants.py
    XB5       2575 ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c experiments/walk_light5.py
    XB5m      1078 7879020067083efa036fcbaeb03a85ced5c70b5149d11efb6b5f536e226451a4 experiments/walk_light5_mutants.py
    XB6       5177 52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64 experiments/walk_light6.py
    XB6m      1123 6fa0934b233480872c4e51be73f98b587893dc6b80a6468175e8e65d4d56e9ab experiments/walk_light6_mutants.py
    XB7       7447 67eb604492abb57aab829d82893641f7fa0023a28e912bbae552be7a7f1501c2 experiments/walk_landau7.py
    XB7m      2600 4b28f0dce54d9481f9e6cf98f1e1a6c21c8c2cb448877889fdc49a02818ce1aa experiments/walk_landau7_mutants.py
    XB8       6371 76a60722b685c4a940791f01f2ccd7aad9f72e1621269c347c74b43c43ca13db experiments/walk_crossed8.py
    XB8m      2793 42391311d3629039b48b78fa77af2fccc05d94cb85e500f252223088fc75c486 experiments/walk_crossed8_mutants.py
    XB9       4888 e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b experiments/walk_radiate9.py
    XB9m      1463 47de5f31347394edae6b62fe553a93e2d4abbfa133148797607bc6b130cab556 experiments/walk_radiate9_mutants.py
    DB        2976 3d5e7f1334224e04f4a9fa2282356788deabe9d2fd33a0582b30290b7891aec7 experiments/walk_light_chiral.py
    DBm        889 e9ede38c1fae70e7c85e6c4f4ae9b26a9f9404dc6084613c00a9d3093a325c47 experiments/walk_light_chiral_mutants.py
    EA        6847 5479b3c8c2b6d256279329eb6d3396fedc720f9391d631721767bbb17ede75b2 experiments/walk_instability.py
    EAm       2462 49dd52ed466dfd1265753d25fec11419d07bfbc5c5ad5959a9877d480d6e231e experiments/walk_instability_mutants.py
    XB3b        42 47da99ba2def8f2bc53977a49025a4c48ed9d6fc8cf5669dcf809f7e49dc438a tests/test_walk_plasma3.py
    XB7w       248 723b47821c0978f9edc0df857880b612064c455af539c1a4fc903023207226b3 tests/test_walk_landau7.py
    XB7B       202 c571662de67e51d73cd7b1f9750e26c30b064bf7fa00c54c82192032756ff7ac experiments/walk_landau7_feedback.py
    DBp       1487 86922324a470c14a617eb05d3c5f625047a64b0e364db5e9f269e62d212886f8 experiments/walk_light_chiral.py --predict
    FB        2461 df23e2e4b737bcd8762ee42de6d9699ab81fc184175a4311a5db91cbde09ebcc experiments/walk_crossed_differential.py
    FBm       4173 8395eae9d92d7733181ca8aded2856316f55e19725e22d278b6ec803e10d640e experiments/walk_crossed_ref_mutants.py
    XB8b      9251 069035a44153d88a6e63d5fd1ddd153301c8affdc891c6af01fb51581dc238a5 experiments/walk_crossed8b.py
    XB8bm     2730 6003920aaf4a5838cd7c44660196077fd66f81f3c773af2c852eee5b838f9d11 experiments/walk_crossed8b_mutants.py
    DD         113 a39b3f07cca0cbbcc2d469b8a47312a24553c8bdf5be0e16856d86e39f82692c tests/fixtures/generate_walk_light_turn.py --check
    WE1       1308 32f2d18f85356a95c0fd05c9925876a46d2685bf7d1d7117575ddf58c76858cb experiments/walk_gauge_hardware.py --dry-run NEW1
    WE2       3220 3b6f0d2b45cde9a02162155f58662117c591cefa03db6c1d545f815c764a284a experiments/walk_gauge_hardware2.py --dry-run NEW2
    A16         51 f1660cb5adaf3cf0d5db208957c5e9ada9f7082e6f170341eed756a37b74fddd experiments/walk_radiate9b_capture.py 16
    R16on      103 2688c350035f446ff65454b96cf2ee94707b3af1a8935fdc153a0b5020fd7622 experiments/walk_radiate9b_replay.py 16 on
    R16off     104 3307c70bf00d47e6476cd37fcaff1f82051b5d8186c249fbd69201ac8d4850cb experiments/walk_radiate9b_replay.py 16 off
    A32         51 11df0a44b9bf4e018de2295996d0e7994ba1102445740b0f9dfa635da4606951 experiments/walk_radiate9b_capture.py 32
    R32on      103 16ab50da0050b2a968e981b8d5434740841359d898c88c3b9e56230e7594bcdc experiments/walk_radiate9b_replay.py 32 on
    R32off     104 5eca9d6d62576a633d40cfa26fce60e5baf42861053ae49baca1b56aedb4e1d5 experiments/walk_radiate9b_replay.py 32 off
    B         1407 14d47d3c1973019dcc0ed4e631c4a8269026101baafc156bb3d0630aa22cfb6a experiments/walk_radiate9b_metrics.py 32 16
    report    4888 e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b experiments/walk_radiate9b_replay.py report
    XB9bm     1040 53607ba933c2c0e6b268ac7538b30975f02515e12e0614c9cceb8b6f25ffd19d experiments/walk_radiate9b_controls.py
    XB9b      5375 cbdad9a872005dd3fd681fd36658358174079f785ba51e477660230bcc94f696 experiments/walk_radiate9b.py reference.out controls.out
    ticks    27032 d459d2f7dced480b8688cd97dac250d2bbacf5c6e092048312f27a5091ada2fd experiments/walk_radiate9b.py --ticks
    exact   429847 c9015c657306fa96132a745b9d42cc8f3235f79394e0fabe52654eb71d4f459e experiments/walk_radiate9b.py --exact
    neutral    465 5108fa2392be81f083c2655d3ed2529364f897c1d3b35b166ebe01e5070f32f3 experiments/walk_radiate9_neutral.py

The prior targets come from GB's registration, the XB-8b and XB-9
notes, GC, FB and GA raw handoff streams and the WE-AB-1 run archive.
DD follows the fixture and the generator's literal print format. Its
69,489 bytes must retain SHA-256
cdac7e3604c5c3bcbb2d999795c7566d06d163643992ba7284ed00067a2cea36.

## Execution and measurements

Use Linux CPython 3.12.16, NumPy 2.3.5, src and the checkout root on
PYTHONPATH, LC_ALL=C.UTF-8, PYTHONHASHSEED=0, pytest 9.2.0 with plugin
autoload disabled and one thread each for OpenBLAS, MKL and OpenMP.
Use only local Aer and fake devices for WE-AB-1/2 with the WE-AB-2
SDK pins and separate nonexistent NEW1 and NEW2 paths per run.
Never use credentials, contact IBM, submit or collect a job.
For XB-9b use private fresh records per revision. Compute A16, A32, B
and the four R cases independently. Use report's actual stdout as
reference.out and XB9bm's as controls.out. No foreign cache or saved
transcript as input in place of a computation. Independent jobs may
overlap. Retry interruptions unchanged and disclose deviations.

Measure elapsed monotonic time and peak sampled simultaneous RSS of
each of XB9, XB9m, FB, FBm and EA including descendants, separately
at candidate default and one worker. Target a 50 ms or finer sample
interval. Report observed maxima, process counts and timing, with
shared-page and scheduling caveats. No performance threshold. Preserve
defaults (4, serial, 4, serial and min(9, cpu_count or 1), respectively).
At one worker require in-process execution without creating a pool.
Document positive worker counts and reject malformed values.

## Scope and checks

Share the preparation, including its dependencies, between XB-7 and
XB-9 via simtheory.walk_landau7. Use simtheory.walk_light_xb6 in DD.
Exercise all existing XB-7 edits against live code. For hashes that
cover the full old compilation unit, restore its source order from the
current definitions and verify the clean unit before substitutions.
Do not print stored digests in place of hashing the actual edits.
Keep all plans, contracts and recorded results unchanged. Require
focused pytest including tests/test_landau7_helpers.py, worker selection,
ordered execution, import isolation, freeze failures and mutant targeting,
plus ruff check src tests experiments and mypy src. These tool logs
and timings are observations, not byte targets. Record any failure
without revising this registration after execution.
