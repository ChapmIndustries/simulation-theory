# XB-8c | Signed drift errors from the slow part of the spectrum

**PASS on this sample.** All nine signed drift forecasts and all
18 component forecasts met the frozen absolute tolerance of 0.005.
The largest discrepancy in δ was 0.0033017, equivalent to
0.00041272 cell/tick. The largest misses in A and D were 0.0005873
and 0.0028182. The total absolute δ error fell from 4.046480 for the
zero-error forecast to 0.006278 for the central spectrum. All seven
physical contrasts passed. The earlier XB-8b result remains FAIL.

[Registration](2026-12-27_walk_crossed8c_REGISTRATION.md) ·
[Runner](../experiments/walk_crossed8c.py) ·
[Diagnosis of the original failure](2026-12-27_XB8b_DIAGNOSIS.md)

## What was predicted

The field would carry a continuum guiding centre south at 0.125
cell/tick. We forecast the discrepancy δ=1+8Vy and two signed pieces
of it, A (loss plus gradient) and D (finite sine endpoint). A forecast
of 1 means no net vertical motion. Each of the 27 discrepancies
between forecast and measurement must be at most 0.005 in these
units, with the registered inward guard. The seven direct inequalities
and the aggregate comparison with δ=0 are additional requirements.

The eight-tick symmetry makes a finite-field model possible.
In gauge B, the combination k+βY+εt means that advancing eight
ticks is equivalent to adding one to Y inside the phase. An x Fourier
sector of dimension 4L therefore needs one block of eight operators
and a vertical translation. The predictor decomposes the launch in
that block's eigenbasis, carries each mode through the eight phases
of the block and weights pairs by the known observation filter. It
retains only frequencies |ω| below 2π/w. Each frequency outside
that band is weakly transmitted, but their sum can still matter.

This is a reduced spectral calculation for the specified walk. It
uses its known rule, finite torus and launch coefficients. It does
not fit the nine currents or propagate the state for each requested
measurement horizon. The full integer walk supplies the observations.
There are six launches, with two windows on one and three on another.
The nine readings share data and supply no independent sample count.

| L | b | s% | w | Predicted δ | Observed δ | Observed Vy | Largest absolute miss of δ, A, D |
|---:|---:|---:|---:|---:|---:|---:|---:|
|4|64|90|10|+0.7701282977|0.76969734|-0.02878783|0.0004310|
|8|64|90|10|+1.1763087288|1.17594270|0.02199284|0.0003660|
|8|32|90|14|+0.4462481283|0.44660410|-0.06917449|0.0003560|
|8|32|90|28|+0.6978768259|0.69805992|-0.03774251|0.0003559|
|16|48|100|12|+0.8887742015|0.88907934|-0.01386508|0.0003051|
|16|16|90|16|-0.0099439303|-0.01015525|-0.12626941|0.0002113|
|16|16|90|20|+0.0295435684|0.03002389|-0.12124701|0.0004803|
|16|16|90|24|+0.0102960333|0.00699431|-0.12412571|0.0033017|
|32|8|90|28|+0.0192796283|0.01992319|-0.12250960|0.0006436|

The new field b=48 tested an interior point with a large error. The
prediction of 0.888774 and the measurement of 0.889079 both imply
slow southward motion. At b=64 changing L from 4 to 8 reverses the
sign of Vy. At L=b=16 changing w from 16 to 20 increases measured
δ by 0.040179, more than the predeclared minimum of 0.015.
The w=24 example at this field illustrates the cost of rejecting
side lobes. The model overestimates δ by 0.003302, including an
endpoint overestimate of 0.002818. An absolute tolerance in units
of target speed can still allow a large fraction of a small error.

## Freeze and execution record

The physics base is 4ea780eb4521ae047cc98f67e29d63a30f29d300.
The brief was read at 3ac7ed84a872bdd25e8d63cb95498bf8e434bd0d.
The following local commits document order. They have no independent
timestamp certification and were not pushed.

1. At 12:34:06 EST on 27 December, the registration alone was committed as
   30ac1d2e5ce6a610c2b221a463a1469dd2ab6f59. Its 6,709 bytes have
   SHA-256 068806c9f82875c4de6887860afe4a9f23cb3746fdfeda73a257393d26b188b5.
2. At 12:35:12 EST, commit 3a03e94bec5f09ddbfeb07d4ee3d7af69af6e68a
   recorded the numerical forecasts in the commit message and the
   predictor in the tree. The first 170 lines of the delivered runner
   are those same 5,944 bytes, SHA-256
   0529f096c01e8804f08c893678ef16bc6786ea708c97304d6661182c960f221f.
   A short driver imported the module and called freeze() and forecasts().
   Its 894 stdout bytes have SHA-256
   c3d335d7b3837be02801bce74c496ef6840f6f9b8f474ecd113839067e98f8fd.
   The final --forecast-only command and the prefix of the scored
   command reproduce them exactly.
3. Only then did I run the measurement, diagnostics, mutants and tests.
   The scored command includes a fresh forecast. Each of 672 paired
   hops used the original Crossed.step in both gauges, 1,344 calls in
   total. The launch and the 672 evolved slices across the six histories
   give 678 paired states. The GD trajectory, centre and split routines
   supply the exact frame and trace checks, link loops, conditioning,
   physical norm, per-hop and integrated budget tests. The old GD
   acceptance flags have no vote in HC. The integer coefficient
   evolution uses the existing root enclosures and fixed-point readout
   with 2^100 units and 2^−70 guard. The complex128 forecasts use a
   separate 1e−8 margin and residual checks. They have no rigorous
   floating-point error enclosure.

All commands used one logical CPU (4) and single-threaded numerical
libraries. The scored process took 695.226 seconds elapsed
and 221.502 CPU seconds including prediction. The initial
premeasurement forecast took 9.834 seconds elapsed,
bringing their combined elapsed cost to 705.060
seconds, within 1,800. Shell timings are outside program output.
Other checks shared that same CPU during parts of the run. These
times describe one shared host.

## Checks and limits

The independent [mixed-coordinate calculation](../experiments/walk_crossed8c_diagnosis.py)
transforms x in gauge A, counts branch crossings in integer bins and
uses direct convolution on departure probabilities. In the original
experiment it matched 275 printed magnetic quantities. The pre-existing
GD checker separately verified 25 windows, eight rates and three
electric traces. The new transcript verifier checked the forecast prefix,
45 measurements (two velocities plus δ, A and D in each window)
and 27 residuals against the recorded forecasts and an independent
gauge A evolution. The largest discrepancy from a printed measurement
was 4.9870e-09.

All 36 [focused tests](../tests/test_walk_crossed8c.py) passed and
all 101 tests in the combined XB-8, XB-8b, XB-8c suite passed including
the optional GMP check. The tests include two complete blocks against
the integer rule, analytic single frequencies with aliasing, a direct
centre calculation, the forecast receipt, sign and guard boundaries,
and a deliberately failing scientific score. All 24 [mutants](../experiments/walk_crossed8c_mutants.py)
changed a forecast or a decision. Every clean probe passed. No exception
counted as a kill. The predictor mutations use the forecast receipt as
a regression reference. They check sensitivity, while the integer run
tests predictive accuracy. Ruff check passed on the four new Python files.

The result is confined to these finite histories and filters. A
different launch or omitted side lobes can change the error. No
claim about an asymptotic exponent, continuum accuracy of the coarse
walk or physical feedback follows. XB-8b remains FAIL.

### Preservation

The 1,510 original files matched their base Git blobs. In git ls-tree
-rz order, concatenating each relative path, one NUL and the raw
SHA-256 of its bytes gives manifest SHA-256
fdc196daa28432b14cc95ed170141c357b31c993d269517697f5db31a30f28c7.
The unchanged walk source has SHA-256
5a215de67c02f72b3d664a9ab1b2aa7d80323b2435ef29e520df6b5b35fcc827.
All delivered paths are new and none is imported by an old runner.

A separate static audit matched published lengths and hashes for
20 XB-3 through XB-9 and DB streams including supplements and mutants,
plus the XB-6 prefix. It checked the WE-AB-1 dry transcript and ten
bundle entries. Additional raw stdout came from the GD handoff for
XB-8b, EA for the two instability streams, GC for seven XB-9b
streams, and GA for both WE-AB-2 dry runs and the DB prediction prefix.
The two WE-AB-2 dry results are byte-identical. The preservation
output in the handoff reports hash comparisons of archived bytes.
I did not re-execute the entire historical suite. There was no IBM
network contact, hardware submission or remote repository change.

## Reproduce

Use the pinned root plus the supplied files, with LF endings.
This run used CPython 3.12.16, NumPy 2.3.5, pytest 9.2.0 and
Ruff 0.17.8. The optional older test uses C++17 and GMP (GCC 14.2
here). CPU 4 may be replaced by one available logical CPU. For the
GD-only checks, put the raw 9,251-byte XB-8b stdout from the GD
handoff at ../GD.stdout. Preserve the final LF and omit fences.
The new predictor, measurement and focused pytest do not need it.

    export PYTHONPATH=src:. PYTHONHASHSEED=0 LC_ALL=C.UTF-8
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
    sha256sum runs/2026-12-27_walk_crossed8c_REGISTRATION.md
    taskset -c 4 python experiments/walk_crossed8c.py --forecast-only > HC.pred 2> HC.pred.err
    sha256sum HC.pred HC.pred.err
    time taskset -c 4 python experiments/walk_crossed8c.py > HC.stdout 2> HC.stderr
    head -c 894 HC.stdout | cmp - HC.pred
    taskset -c 4 python tests/test_walk_crossed8c.py HC.stdout
    taskset -c 4 python experiments/walk_crossed8c_mutants.py
    taskset -c 4 python -m pytest -q tests/test_walk_crossed8c.py
    GD_TEST_GMP=1 taskset -c 4 python -m pytest -q tests/test_walk_crossed8.py tests/test_walk_crossed8b.py tests/test_walk_crossed8c.py
    taskset -c 4 python experiments/walk_crossed8c_diagnosis.py ../GD.stdout
    taskset -c 4 python experiments/walk_crossed8c_diagnosis.py --bands ../GD.stdout
    taskset -c 4 python tests/test_walk_crossed8b.py ../GD.stdout
    RAYON_NUM_THREADS=1 taskset -c 4 python -m ruff check --no-cache experiments/walk_crossed8c*.py tests/test_walk_crossed8c.py

The runner exits zero after a complete record, including a scientific
miss. Read the conjunction in the last line and check the separate
tests and mutants. The transcript checker enforces the exact forecast
prefix observed here. Last digits of a spectral sum can depend on
the numerical libraries. Test durations vary.

## Recorded output

| Command output | Bytes | SHA-256 |
|---|---:|---|
|Numerical forecasts before measurement|894|c3d335d7b3837be02801bce74c496ef6840f6f9b8f474ecd113839067e98f8fd|
|XB-8c scored run including prediction|2878|356d6b2eb630de405507fa136a554cf412e1b784599c05ff82798095952f99da|
|Behavioural mutants|1145|b74be2184a169c729d1e09870799c31fc2f8290c1503177061916ee17cc643a9|
|Focused pytest|100|f270ef9ee158bbd0668bba7bb6b46d0ed5c3e81d45330f8c8c36a925d3806a02|
|XB-8, XB-8b and XB-8c pytest with GMP|192|0b344fdacaaa9a496e546f7c951218aff2ef5d686da703d247c2f89bad0a73b2|
|XB-8c transcript cross-check|97|ac9599f5b633478c7008a83d1988b77372ea0f524426ecaaf04422c6810b0752|
|XB-8b angle, window, width and mask diagnostics|4048|e9e7d8b9160d058bfb80845c0991f8c9a091b0ba659dbb644f240d3e41405e35|
|XB-8b retrospective frequency analysis|894|864fbc81208fcc1fa3ed47e4db9eccf495d4f1c0f9dd18d54bbe1a2f57df3fec|
|Original GD transcript checker|79|c42365750cca6222f3e155ae2c5be71afe6b96d9d79cb59fdbbbd7a5eabeb0c0|
|Final runner with --forecast-only|894|c3d335d7b3837be02801bce74c496ef6840f6f9b8f474ecd113839067e98f8fd|
|Ruff check|19|82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18|
|Static baseline and archive check|3462|73ac5ca7af8efe5bf7d83e5d616058264ad12838507478b42aa2a72d98695daf|

Each stderr stream is empty with SHA-256
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.
The handoff includes separate raw streams. Below is the complete
scored stdout with four Markdown indentation spaces per line.

    XB-8c registration_sha256=068806c9f82875c4de6887860afe4a9f23cb3746fdfeda73a257393d26b188b5 target=-0.12500000
    Central lines only |omega|<2pi/w. Signed forecasts in target-speed units.
    L=4 b=64 e=8 s%=90 w=10 delta=+0.7701282977 A=+1.1924740452 D=+0.0106391006
    L=8 b=64 e=8 s%=90 w=10 delta=+1.1763087288 A=+1.6328095435 D=+0.0001765318
    L=8 b=32 e=4 s%=90 w=14 delta=+0.4462481283 A=+0.4456391133 D=-0.0086932923
    L=8 b=32 e=4 s%=90 w=28 delta=+0.6978768259 A=+0.7397540751 D=-0.0067312288
    L=16 b=48 e=6 s%=100 w=12 delta=+0.8887742015 A=+1.0778080949 D=-0.0274292523
    L=16 b=16 e=2 s%=90 w=16 delta=-0.0099439303 A=+0.0059694225 D=-0.0175918069
    L=16 b=16 e=2 s%=90 w=20 delta=+0.0295435684 A=+0.0163149119 D=+0.0136641638
    L=16 b=16 e=2 s%=90 w=24 delta=+0.0102960333 A=+0.0101027305 D=-0.0010437223
    L=32 b=8 e=1 s%=90 w=28 delta=+0.0192796283 A=+0.0041307822 D=+0.0127808986
    spectral checks PASS
    L=4 b=64 e=8 s%=90 w=10 V=(-0.00659759,-0.02878783) delta,A,D=(0.76969734,1.19226719,0.01034019) obs-pred=(-0.0004309591,-0.0002068592,-0.0002989073) PASS
     hops/frame=60 links,frame,trace,norm,identity=PASS
    L=8 b=64 e=8 s%=90 w=10 V=(-0.00070267,0.02199284) delta,A,D=(1.17594270,1.63275307,-0.00016771) obs-pred=(-0.0003660293,-0.0000564771,-0.0003442368) PASS
     hops/frame=60 links,frame,trace,norm,identity=PASS
    L=8 b=32 e=4 s%=90 w=14 V=(-0.01561911,-0.06917449) delta,A,D=(0.44660410,0.44582080,-0.00851758) obs-pred=(+0.0003559753,+0.0001816891,+0.0001757076) PASS
    L=8 b=32 e=4 s%=90 w=28 V=(-0.00255657,-0.03774251) delta,A,D=(0.69805992,0.73956295,-0.00637535) obs-pred=(+0.0001830925,-0.0001911245,+0.0003558822) PASS
     hops/frame=168 links,frame,trace,norm,identity=PASS
    L=16 b=48 e=6 s%=100 w=12 V=(0.00000621,-0.01386508) delta,A,D=(0.88907934,1.07793171,-0.02712982) obs-pred=(+0.0003051372,+0.0001236177,+0.0002994372) PASS
     hops/frame=72 links,frame,trace,norm,identity=PASS
    L=16 b=16 e=2 s%=90 w=16 V=(0.00212185,-0.12626941) delta,A,D=(-0.01015525,0.00592575,-0.01774115) obs-pred=(-0.0002113216,-0.0000436681,-0.0001493443) PASS
    L=16 b=16 e=2 s%=90 w=20 V=(0.00214040,-0.12124701) delta,A,D=(0.03002389,0.01635153,0.01410425) obs-pred=(+0.0004803183,+0.0000366218,+0.0004400877) PASS
    L=16 b=16 e=2 s%=90 w=24 V=(0.00075157,-0.12412571) delta,A,D=(0.00699431,0.00951544,-0.00386191) obs-pred=(-0.0033017235,-0.0005872865,-0.0028181906) PASS
     hops/frame=144 links,frame,trace,norm,identity=PASS
    L=32 b=8 e=1 s%=90 w=28 V=(0.00079340,-0.12250960) delta,A,D=(0.01992319,0.00416131,0.01339548) obs-pred=(+0.0006435603,+0.0000305293,+0.0006145860) PASS
     hops/frame=168 links,frame,trace,norm,identity=PASS
    max_abs(delta,A,D)=0.0033017235,0.0005872865,0.0028181906 sum_abs_delta_error=0.0062781170 zero_model=4.0464800360
    L4_interval=PASS L8_reversal=PASS b32_w14=PASS b32_w28=PASS fine16=PASS fine32=PASS window=PASS improvement=PASS
    XB-8c predictions=27/27 scientific=PASS
