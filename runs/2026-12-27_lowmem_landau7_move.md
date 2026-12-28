# HA | Low-memory execution and shared XB-7 launch

All 42 registered programs or argument sets matched the expected bytes on
the base and candidate. Each finished with exit 0 and zero stderr bytes.
All five low-memory runs also matched, as did two extra two-worker
mutation checks. There were no scientific threshold or verdict changes.

## Running on a small machine

Set ST_WORKERS=1 and run one script at a time. The process count for
each of the five runs was one. See docs/EXPERIMENT_WORKERS.md for
commands, defaults and limits. The measured XB-9 peak went from
1,406.0 to 507.7 MiB (63.9% lower). This is a process-tree observation on a shared
Linux host with about 9.8 GiB of RAM. It does not certify a 2 GiB limit.
Both mutation loops were already serial on the base. In those two rows
small differences reflect variation across separate serial invocations.

## Candidate measurements

| Runner | Default processes | Peak MiB | Wall s | Serial processes | Peak MiB | Wall s | RSS change |
|---|---:|---:|---:|---:|---:|---:|---:|
| XB9 | 5 | 1405.98 | 919.195 | 1 | 507.71 | 2777.918 | -63.9% |
| XB9m | 1 | 29.04 | 1.270 | 1 | 29.41 | 1.126 | +1.3% |
| FB | 5 | 498.84 | 285.439 | 1 | 279.54 | 849.178 | -44.0% |
| FBm | 1 | 66.45 | 68.696 | 1 | 65.07 | 40.763 | -2.1% |
| EA | 10 | 742.87 | 619.316 | 1 | 129.57 | 2945.084 | -82.6% |

The default column leaves ST_WORKERS unset. The serial column sets
it to 1. Peak is the largest simultaneous sum of observed resident
bytes over the root and all its descendants, divided by 1,048,576.
Counts include the parent. Negative RSS change means less memory.
Do not add peaks from different times. Linux RSS can double-count
shared pages. Sampling can miss short spikes. psutil 7.2.2 inspected
only each job's own tree. A monotonic timer surrounded Popen through
child exit, including interpreter startup and pool shutdown. stdout
and stderr went directly to separate binary files. The sampler was
outside the measured tree. XB9_PROGRESS used a separate scratch
directory per invocation. Independent jobs shared CPUs, including
during some measurements. These are single wall times with different
contention. They should not be used to infer a speedup.

Sampling procedure for a process launched as p, with psutil imported
and a monotonic start timestamp recorded immediately before launch

    job = psutil.Process(p.pid)
    peak = single = count = ns = 0
    while p.poll() is None:
        start = time.monotonic()
        try:
            tree = [job] + job.children(recursive=True)
            rss = []
            for proc in tree:
                try:
                    rss.append(proc.memory_info().rss)
                except psutil.NoSuchProcess:
                    pass
            peak = max(peak, sum(rss))
            single = max(single, max(rss, default=0))
            count = max(count, len(tree))
            ns += 1
        except psutil.NoSuchProcess:
            pass
        try:
            p.wait(timeout=max(0.0001, 0.04 - (time.monotonic() - start)))
        except subprocess.TimeoutExpired:
            pass

The next columns are label, phase, peak tree bytes, largest single
process bytes, maximum process count, samples and wall seconds.
The base is pre, the default candidate is post, and one means serial.

~~~text
label run       tree B   single B   N   samples   seconds
XB9   pre   1472479232  498458624   5  36760  1563.169
XB9   post  1474281472  492482560   5  22100   919.195
XB9   one    532369408  532369408   1  66319  2777.918
XB9m  pre     30539776   30539776   1     13     0.515
XB9m  post    30453760   30453760   1     30     1.270
XB9m  one     30834688   30834688   1     27     1.126
FB    pre    519778304  286384128   5   6114   251.630
FB    post   523067392  288915456   5   6920   285.439
FB    one    293113856  293113856   1  20330   849.178
FBm   pre     68694016   68694016   1    723    29.317
FBm   post    69681152   69681152   1   1605    68.696
FBm   one     68235264   68235264   1    910    40.763
EA    pre    761708544  128913408  10  24024   993.175
EA    post   778956800  128929792  10  15012   619.316
EA    one    135860224  135860224   1  70615  2945.084
~~~

## Scope and reproduction

Base 4ea780eb4521ae047cc98f67e29d63a30f29d300, Git tree
5713745c7610be2d0b3c4b29215dd16aea76ccb3. The brief came from
3ac7ed84a872bdd25e8d63cb95498bf8e434bd0d. The source, tests and
documentation were developed locally. There was no remote push.
A GitHub metadata read independently confirmed the commit and tree.
All 1,510 base files also matched a separate tar archive of that
revision. Of those files 1,500 stayed byte-identical. Ten changed.
All prior runs, registrations, JSON fixtures and contracts stayed intact.

Registered before either side ran in local commit
7260e1c3f34f5912de8245c124ced6a469cbc97c. This is an ordering record,
not an independent timestamp. SHA-256 of the registration is
69dde78b817c9aecb02f7e2ba1b4cfcd3e0e61341c6cebf380c276e4b11c164a.
The candidate source and usage note are in the local tree at
364e2ef66ed0782b66cce1d8754414d7be3fc009.

Follow the 42 commands in the registration from separate source roots.
CPython 3.12.16 and NumPy 2.3.5 were used for the actual runs. Use
pytest 9.2.0 in the environment, including for subprocesses. Set
PYTHONPATH=src:., PYTHONDONTWRITEBYTECODE=1, PYTHONHASHSEED=0,
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, LC_ALL=C.UTF-8, QISKIT_PARALLEL=FALSE
and QISKIT_NUM_PROCS, RAYON_NUM_THREADS, OMP_NUM_THREADS,
OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and NUMEXPR_NUM_THREADS to 1.
Run each script with python -B. Keep the working directory at the
corresponding checkout root. All XB-9b record directories started
empty. Run both captures, the B measurements, the four reference
cases and the controls before the verdict. The two inputs to XB9b
are the unedited report and controls streams from that same checkout.
The replay report used the original four computed tuples. No old
pickle was read. The direct XB-9 runs independently evolved all cases.

Use qiskit 2.6.3, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1 and
qiskit-qasm3-import 0.6.0 for the two offline dry runs. Both used
fresh directories and isolated homes, with a Python audit hook
rejecting socket connections, address resolution and datagram sends.
All six fake-device JSON files matched across checkouts. No IBM
network access, credentials, hardware submission or collection.

The comparison uses direct byte equality and SHA-256. The references
were the prior GC and FB handoffs, GD's main and mutation captures,
GA's local run, the WE-AB-1 archive and DD's expected print line
derived from the tracked JSON. All 42 reference byte strings matched
the registered digests. The fixture generator also compared its
regenerated 69,489 bytes directly to the JSON using --check.

## Code review and controls

The XB-7 runner re-exports the live shared functions. XB-9 imports
the packet and angles from the same module. All five moved function
bodies are unchanged. A small adapter passes scalar NumPy comparisons
to the contract as Python bools. DD calls the XB-6 library directly.
Two XB-7 mutations target the shared Harper seam. The X fingerprints
refer to a whole historical compilation unit, so the harness assembles
it from both live files, checks the original clean hash, then hashes
and executes each actual single substitution. A changed helper
fails that check. No stored mutant hash replaces an execution.

The in-process map is lazy and ordered. The three pooled runners
retain their original default widths. FB schedules large grids first
and restores case order before scoring. Both serial mutation loops
accept explicitly requested parallelism, and the parent prints each
result in edit order. The XB-9b reader patches the new pool factory.
The actual cache report and direct XB-9 stream matched on each side.

The 12 registered mutation streams killed 314 of 314 faults. Counts
were XB3 18, XB4 24, XB5 25, XB6 34, XB7 27, XB8 31, XB8b 31, XB9 35,
XB9b 14, FB 24, DB 30 and EA 21. FB checked 576,454,656 coefficients
and 1,185 gauge pairs with zero differences. XB-7, XB-8b and XB-9
retain their original failed conjunctions. XB-9b retains its separate
energy-attribution pass. No new physical claim follows.

The focused run passed 234 tests with the optional GMP test skipped.
The separate enabled GMP test passed. A further 21 closure tests
passed. Node 24.24.0 passed 16 tests and killed 34 of 34 additional
Explorer edits. Ruff check src tests experiments and mypy src passed
with requirements/ci.lock (Ruff 0.16.9, mypy 2.4.1, NumPy 2.4.6 for
that isolated static-check environment). mypy 2.4.1 was also checked
against the simulation interpreter. Ruff 0.17.8 and mypy 2.5.0 passed
with NumPy 2.3.5. All 89 package sources were checked.

## Attempts and limitations

The XB-3 and XB-4 mutation subprocesses reset PYTHONPATH. Their first
base launches could not import pytest from the added dependency path.
Those were setup errors before the clean probes. Both were rerun
unchanged in a virtual environment that exposed the same pytest and
NumPy to subprocesses. The handoff includes the failed attempts.
Early static checks flagged NumPy predicates in the new module, fixed
by the adapter. The unpinned mypy 2.5.0 also flagged an index in
fhp_closure.py on the clean base and the candidate. A type comment
clarifies the integral array for that version without a suppression.
The complete marshalled code objects before and after matched at
optimization levels 0, 1 and 2. No closure dynamics changed.

An early candidate serial XB-9 job had loaded the preparation before
the scalar adapter was added. It is reported separately, as are the
two initial XB-7 and XB-9 mutation checks. The main tables use fresh
runs of all three with the final helper. The research record below
uses the stated software checks regardless of elapsed time.

## Direct before and after measurements

The two lengths and digests on each line were read from independent
stdout files. The full handoff contains the actual outputs, their
separate stderr streams, and the serial and supplemental digests.

~~~text
label   B pre  SHA-256 pre                                                       B post SHA-256 post
XB3        2590 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce   2590 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce
XB3m       1870 a92f1e793a22f8e21d846b48252ea2875e0bf50e17f7803085774b4f6da750de   1870 a92f1e793a22f8e21d846b48252ea2875e0bf50e17f7803085774b4f6da750de
XB4        1089 e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057   1089 e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057
XB4m       2291 1647cc5dd5cadf0657d4d7223230415b43da4a7124052eda32997c111fae84d5   2291 1647cc5dd5cadf0657d4d7223230415b43da4a7124052eda32997c111fae84d5
XB5        2575 ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c   2575 ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c
XB5m       1078 7879020067083efa036fcbaeb03a85ced5c70b5149d11efb6b5f536e226451a4   1078 7879020067083efa036fcbaeb03a85ced5c70b5149d11efb6b5f536e226451a4
XB6        5177 52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64   5177 52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64
XB6m       1123 6fa0934b233480872c4e51be73f98b587893dc6b80a6468175e8e65d4d56e9ab   1123 6fa0934b233480872c4e51be73f98b587893dc6b80a6468175e8e65d4d56e9ab
XB7        7447 67eb604492abb57aab829d82893641f7fa0023a28e912bbae552be7a7f1501c2   7447 67eb604492abb57aab829d82893641f7fa0023a28e912bbae552be7a7f1501c2
XB7m       2600 4b28f0dce54d9481f9e6cf98f1e1a6c21c8c2cb448877889fdc49a02818ce1aa   2600 4b28f0dce54d9481f9e6cf98f1e1a6c21c8c2cb448877889fdc49a02818ce1aa
XB8        6371 76a60722b685c4a940791f01f2ccd7aad9f72e1621269c347c74b43c43ca13db   6371 76a60722b685c4a940791f01f2ccd7aad9f72e1621269c347c74b43c43ca13db
XB8m       2793 42391311d3629039b48b78fa77af2fccc05d94cb85e500f252223088fc75c486   2793 42391311d3629039b48b78fa77af2fccc05d94cb85e500f252223088fc75c486
XB9        4888 e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b   4888 e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b
XB9m       1463 47de5f31347394edae6b62fe553a93e2d4abbfa133148797607bc6b130cab556   1463 47de5f31347394edae6b62fe553a93e2d4abbfa133148797607bc6b130cab556
DB         2976 3d5e7f1334224e04f4a9fa2282356788deabe9d2fd33a0582b30290b7891aec7   2976 3d5e7f1334224e04f4a9fa2282356788deabe9d2fd33a0582b30290b7891aec7
DBm         889 e9ede38c1fae70e7c85e6c4f4ae9b26a9f9404dc6084613c00a9d3093a325c47    889 e9ede38c1fae70e7c85e6c4f4ae9b26a9f9404dc6084613c00a9d3093a325c47
EA         6847 5479b3c8c2b6d256279329eb6d3396fedc720f9391d631721767bbb17ede75b2   6847 5479b3c8c2b6d256279329eb6d3396fedc720f9391d631721767bbb17ede75b2
EAm        2462 49dd52ed466dfd1265753d25fec11419d07bfbc5c5ad5959a9877d480d6e231e   2462 49dd52ed466dfd1265753d25fec11419d07bfbc5c5ad5959a9877d480d6e231e
XB3b         42 47da99ba2def8f2bc53977a49025a4c48ed9d6fc8cf5669dcf809f7e49dc438a     42 47da99ba2def8f2bc53977a49025a4c48ed9d6fc8cf5669dcf809f7e49dc438a
XB7w        248 723b47821c0978f9edc0df857880b612064c455af539c1a4fc903023207226b3    248 723b47821c0978f9edc0df857880b612064c455af539c1a4fc903023207226b3
XB7B        202 c571662de67e51d73cd7b1f9750e26c30b064bf7fa00c54c82192032756ff7ac    202 c571662de67e51d73cd7b1f9750e26c30b064bf7fa00c54c82192032756ff7ac
DBp        1487 86922324a470c14a617eb05d3c5f625047a64b0e364db5e9f269e62d212886f8   1487 86922324a470c14a617eb05d3c5f625047a64b0e364db5e9f269e62d212886f8
FB         2461 df23e2e4b737bcd8762ee42de6d9699ab81fc184175a4311a5db91cbde09ebcc   2461 df23e2e4b737bcd8762ee42de6d9699ab81fc184175a4311a5db91cbde09ebcc
FBm        4173 8395eae9d92d7733181ca8aded2856316f55e19725e22d278b6ec803e10d640e   4173 8395eae9d92d7733181ca8aded2856316f55e19725e22d278b6ec803e10d640e
XB8b       9251 069035a44153d88a6e63d5fd1ddd153301c8affdc891c6af01fb51581dc238a5   9251 069035a44153d88a6e63d5fd1ddd153301c8affdc891c6af01fb51581dc238a5
XB8bm      2730 6003920aaf4a5838cd7c44660196077fd66f81f3c773af2c852eee5b838f9d11   2730 6003920aaf4a5838cd7c44660196077fd66f81f3c773af2c852eee5b838f9d11
DD          113 a39b3f07cca0cbbcc2d469b8a47312a24553c8bdf5be0e16856d86e39f82692c    113 a39b3f07cca0cbbcc2d469b8a47312a24553c8bdf5be0e16856d86e39f82692c
WE1        1308 32f2d18f85356a95c0fd05c9925876a46d2685bf7d1d7117575ddf58c76858cb   1308 32f2d18f85356a95c0fd05c9925876a46d2685bf7d1d7117575ddf58c76858cb
WE2        3220 3b6f0d2b45cde9a02162155f58662117c591cefa03db6c1d545f815c764a284a   3220 3b6f0d2b45cde9a02162155f58662117c591cefa03db6c1d545f815c764a284a
A16          51 f1660cb5adaf3cf0d5db208957c5e9ada9f7082e6f170341eed756a37b74fddd     51 f1660cb5adaf3cf0d5db208957c5e9ada9f7082e6f170341eed756a37b74fddd
R16on       103 2688c350035f446ff65454b96cf2ee94707b3af1a8935fdc153a0b5020fd7622    103 2688c350035f446ff65454b96cf2ee94707b3af1a8935fdc153a0b5020fd7622
R16off      104 3307c70bf00d47e6476cd37fcaff1f82051b5d8186c249fbd69201ac8d4850cb    104 3307c70bf00d47e6476cd37fcaff1f82051b5d8186c249fbd69201ac8d4850cb
A32          51 11df0a44b9bf4e018de2295996d0e7994ba1102445740b0f9dfa635da4606951     51 11df0a44b9bf4e018de2295996d0e7994ba1102445740b0f9dfa635da4606951
R32on       103 16ab50da0050b2a968e981b8d5434740841359d898c88c3b9e56230e7594bcdc    103 16ab50da0050b2a968e981b8d5434740841359d898c88c3b9e56230e7594bcdc
R32off      104 5eca9d6d62576a633d40cfa26fce60e5baf42861053ae49baca1b56aedb4e1d5    104 5eca9d6d62576a633d40cfa26fce60e5baf42861053ae49baca1b56aedb4e1d5
B          1407 14d47d3c1973019dcc0ed4e631c4a8269026101baafc156bb3d0630aa22cfb6a   1407 14d47d3c1973019dcc0ed4e631c4a8269026101baafc156bb3d0630aa22cfb6a
report     4888 e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b   4888 e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b
XB9bm      1040 53607ba933c2c0e6b268ac7538b30975f02515e12e0614c9cceb8b6f25ffd19d   1040 53607ba933c2c0e6b268ac7538b30975f02515e12e0614c9cceb8b6f25ffd19d
XB9b       5375 cbdad9a872005dd3fd681fd36658358174079f785ba51e477660230bcc94f696   5375 cbdad9a872005dd3fd681fd36658358174079f785ba51e477660230bcc94f696
ticks     27032 d459d2f7dced480b8688cd97dac250d2bbacf5c6e092048312f27a5091ada2fd  27032 d459d2f7dced480b8688cd97dac250d2bbacf5c6e092048312f27a5091ada2fd
exact    429847 c9015c657306fa96132a745b9d42cc8f3235f79394e0fabe52654eb71d4f459e 429847 c9015c657306fa96132a745b9d42cc8f3235f79394e0fabe52654eb71d4f459e
neutral     465 5108fa2392be81f083c2655d3ed2529364f897c1d3b35b166ebe01e5070f32f3    465 5108fa2392be81f083c2655d3ed2529364f897c1d3b35b166ebe01e5070f32f3
~~~
