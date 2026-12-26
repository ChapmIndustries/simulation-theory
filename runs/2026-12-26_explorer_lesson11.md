# AE-1 | Can the walk make its own rhythm?

**XB-3 reproduction PASS. AE-1 predictions FAIL.** When the field first
passes through zero, the walk is still moving east. Its current pushes
the field below zero. Later the walk reverses and the field climbs
again. This happens at all three densities. Cutting either connection
leaves the field flat. The test missed two additional predictions
about a short measurement and a single velocity sample.

[Open Explorer](../viewer/explorer.html) · [Teacher guide](../docs/TEACHER_GUIDE_Explorer_v0.1.md) ·
[AE-1 registration](2026-12-26_explorer_lesson11_REGISTRATION.md) ·
[XB-3 data](2026-12-26_walk_plasma3.md) ·
[Rule](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.1.md)

## See it in a minute

Open the HTML file by itself, without a server. Choose **11. Walk plasma**
or **Open walk plasma lab**. Predict a direction and reveal the curves.
At 1/64 the white line starts on tick 28. Use **−1** to see the last
positive reading. The field falls from +0.044822 to −0.010836 in units
of its starting value. The mean velocity is still positive at both
ticks. The orange trace measures millionths of a cell per tick.

Move the density slider. The cursor stays at the same time in a
different run. **First crossing** jumps to the first sample on the
other side of zero. Compare the two off settings at a common tick.
With feedback off, the phase keeps turning and the walk moves, but
the current cannot change the field. With phase transport off the
east and west weights remain equal. The mean velocity stays at zero.
The field alone cannot distinguish these two controls.

Switch back to **Both on** and time consecutive downward crossings.
Use **Try question 34** for three checks or **New prediction** for a
fresh attempt. The quiz now occupies tab 12. The new key is C, A, B.

## Results

The graph covers ticks 0 through 256. The period buttons use the
longer XB-3 base histories. The table truncates exact mean intervals
to nine decimals. The UI rounds directly from rational values to a
tenth of a tick. Each downward crossing uses linear interpolation
after rescaling both field numerators to the same denominator.

| Density | Down in 256 | Mean in 256 | Down in 1,024 | Mean in 1,024 | Display, long run |
|---|---:|---:|---:|---:|---:|
| 1/64 | 3 | 113.354553131 | 9 | 113.342317561 | 113.3 |
| 4/64 | 5 | 56.493982635 | 18 | 56.510670160 | 56.5 |
| 9/64 | 7 | 37.477372570 | 28 | 37.499559854 | 37.5 |

The full periods decrease in order. With n=s²/64, multiplying each
period by s gives about 113.342, 113.021 and 112.499 ticks. Both
differences from the first value are below 1%. This supports the
approximate inverse square root comparison for these three settings.
All six controls have E/E₀=1 exactly at every tick, zero crossings
and no period. The two controls differ in velocity by tick 2.

| Density | First down sample | First up sample | v at first down / max absolute v, ticks 0–64 | 80% gate |
|---|---:|---:|---:|---|
| 1/64 | 28 | 85 | 95.20% | PASS |
| 4/64 | 14 | 42 | 89.56% | PASS |
| 9/64 | 9 | 28 | 72.87% | FAIL |

All three first downward samples lie within two ticks of T/4. Velocity
is positive at each and negative on the first upward return. The field
and the main velocity oscillation are about a quarter cycle apart.
The finer ripple in velocity matters when reading just one instant.

### Two misses, retained

1. At 1/64 the two visible gaps average just above the 113.35 rounding
   boundary. Eight gaps in the long run average just below it. The graph
   correctly gives **113.4** while the long record gives **113.3**.
   They sample the same history. The short-window prediction failed.
2. At 9/64 the first down sample is tick 9. The speed there is only
   72.87% of the peak magnitude through tick 64, which occurs at tick
   29. Inspect ticks 7, 9 and 11. The velocity display reads +10.053,
   +7.694 and +10.425 respectively. Nearby higher points cannot
   substitute for the registered tick.

The first generator halted on the short period at 1/64. After recording
that miss, the single-process and parallel checks also exposed the
velocity miss at 9/64. The final generator records both outcomes,
preserving the same formula, windows, threshold and registration.
Its read-only `--score` command returns 1 for the failed prediction
set. The separate `--check` command answers whether the bytes reproduce.
The Node regression checks explicitly retain the two misses. A green
software test cannot change the AE-1 verdict.

## What was compared

The generator calls production RationalPhaseWalk.start and step and
uses the XB-3 audit, crossing and mean-interval functions. It verifies
both registration hashes. JavaScript starts from its own four complex
amplitudes and evolves its own prior state. It uses the known
i^(x−y) factors of the four adjacent senders on the periodic 4 × 4
carrier. Every state number is a BigInt. The support identity
I=−j holds from genesis, so the two previous impulse terms cancel.
Velocity uses arriving east minus west weight divided by all four
weights. Neither a density fit nor any stored plot sample drives a step.

Node compares 9,225 frames, including nine starts, by streaming the
integer records into one SHA-256 per history. It also compares all 45
explicit snapshots directly and the three unreduced mean ratios by
digest. Each row is compact JSON with a final LF. Tick and incoming bin
are small JSON integers. L, B, U, V, W, I and the eight real and imaginary
amplitude components in E, N, W, S order are signed lowercase hexadecimal
strings without a prefix or padding. The ratio pair follows the same
hex format. The surrounding case identifies s and mode. Phase-off
histories share a dynamic record because their currents are zero.
These digests are parity checks, separate from canonical ledger roots.

The two graph coordinates are floor(10⁶ E/E₀) and floor(10⁹ v).
All 2,313 integer pairs must match directly. The page embeds the module,
quiz extension and the nine long-run summaries only. It calculates and
caches the plotted histories in the browser. Each control selects a
separate run from genesis. The browser check reads the rendered SVG
points and compares them to Python. Its tolerance of 0.0001 SVG units
applies only to drawing coordinates. Numeric readouts are exact strings.

This is a teaching implementation restricted to the base uniform sector,
with Q=2³⁰ and p=17. The shared denominator grows each step. There is
no traveling front, free choice of wave, new hardware result, learner
study or claim about the physical universe. The fine and half-pulse
experiments belong to XB-3 and are outside this lesson.

## Provenance and checks

Brief b2d3432091a336c635bd5caf11f795d4aa252cc3 specifies code base
fb12df0a005284cd353db5a992cd7148b448b2d1. Before executing simulations
or tests I recorded the registration digest and made local commit
c2da3dca057516316244fbcdef5afc262f8faaed on chatgpt/explorer-lesson11.
This is a local ordering record with no independent public timestamp.
The older registration, contract files and run transcripts are intact.
This handoff is for review. No remote branch, PR, hosted CI result or
IBM submission is claimed.

| Object | Bytes | SHA-256 |
|---|---:|---|
| `runs/2026-12-26_explorer_lesson11_REGISTRATION.md` | 4,387 | `0b3b32188f09aba63ebc988c7830056bfdbbdf93c78e955dcdebbc91e4f1e7e6` |
| `viewer/walk_plasma_lab.js` | 3,938 | `cb113aa9d123210fb8dea9cc03dee6b941ca6a20f5b21fbf19df20eeb31ded27` |
| `tests/fixtures/generate_walk_plasma_lab.py` | 6,924 | `4b2beabcb7c90890c32f7bf98953fcde5ea632bf997d3ad051698fd3b005f2c7` |
| `tests/fixtures/walk_plasma_lab.json` | 89,369 | `617c7b75539a8a39a46a80884992eda94fcbd0b666de1c5622df12210f174aba` |
| `tests/walk_plasma_lab.test.js` | 9,717 | `24889b98bafcac88847e7a7850fc237337a3ebda1bf4d2d438aafdf8a8f03f11` |
| `experiments/walk_plasma_lab_mutants.py` | 4,675 | `2da7b31b30184db608fe1942776a5b9c429f260562ff0318571cb5130e92d7d2` |
| `viewer/quiz_walk_plasma.json` | 2,762 | `65a4ce0705f375b591c72c72c4f58a99764225df37708f1577387f59a5f1ac3f` |
| `viewer/check_lesson11_browser.js` | 10,232 | `103ff7b9a60b86e52d7aed949812c6b300d9af1a1b6f37bcd048ae1694233e96` |
| `viewer/embed_explorer.py` | 2,669 | `5bb6ae99c3333e2170272b37274570cf1d9872dd2c2c4af25095ced215d90e03` |
| `viewer/explorer.html` | 271,515 | `5c69e02dce870ec6acb54eda57ad7c8a63dcec87d710f99f3dba45fc3c5967c6` |

I searched tracked paths and prior content hashes before editing.
The previous HTML hash occurs in the lesson 10 historical run note,
which stays as written. No active validator pinned that HTML hash.
All three older quiz JSON files, both prior embedded quiz payloads
and the five earlier embedded modules match the specified base byte
for byte. The new quiz is a separate file. Each answer letter now
appears nine times.

Existing files edited, nine in all, are listed below. Every other file
in the handoff is new.

- `viewer/explorer.html` adds the lab and keeps tab buttons mounted while
  the gas runs. Before that adjustment the lesson 9 and 11 browser
  checks timed out when redraws repeatedly removed a tab during a click.
- `viewer/embed_explorer.py` refreshes and verifies the new sources.
- `viewer/check_lesson8_browser.js`, `viewer/check_lesson9_browser.js`
  and `viewer/check_lesson10_browser.js` follow the moved quiz tab.
  Lesson 10 also checks the new question count.
- `viewer/check_quiz_browser.js` and `tests/test_explorer_quiz.py`
  cover both extensions, the source and payload pins, grading and reset.
- `.github/workflows/tests.yml` adds fixture, parity, mutant and browser steps.
- `docs/TEACHER_GUIDE_Explorer_v0.1.md` adds a nine-minute activity,
  both missed predictions and the complete key.

## Reproduce from the repository root

Use Python 3.11+, Node with BigInt and node:test, and Playwright with
Chromium. The generator and mutation harness use the standard library.
The browser job installs Playwright. Locally I used Python 3.12.16,
Node 24.24.0, Playwright 1.62.1 and headless Chromium 158.0.8127.0.
The normal browser download returned HTTP 403, so I used the cached
@sparticuz/chromium 158.0.1 binary under a temporary
PLAYWRIGHT_BROWSERS_PATH. No browser bundle or workaround enters the repo.

    sha256sum runs/2026-12-26_explorer_lesson11_REGISTRATION.md
    python3 tests/fixtures/generate_walk_plasma_lab.py --check
    python3 viewer/embed_explorer.py --check
    node --test tests/walk_plasma_lab.test.js
    python3 experiments/walk_plasma_lab_mutants.py
    node viewer/check_lesson9_browser.js
    node viewer/check_lesson10_browser.js
    node viewer/check_lesson11_browser.js
    node viewer/check_quiz_browser.js

To check the frozen predictions independently, run the following
command separately. Expect status 1 and two misses. The command
also verifies that the checked-in fixture matches the production run.

    python tests/fixtures/generate_walk_plasma_lab.py --score

Without flags, the generator and embedder write their respective
outputs. Regenerate the fixture before embedding the HTML if a source
has changed. In a scratch copy I verified a byte-identical re-embed
and refusal of five stale inputs (the new module, each quiz source
and a long-run period). The checks left HTML bytes and modification
time intact. A module with a closing script tag was also rejected.
An in-memory mismatch of the AE-1 registration bytes stopped the
generator before the first history. On a fresh checkout of the pinned
base with the supplied changes, regenerating from production without
flags produced byte-identical fixture and HTML files.

The 14 new Node tests passed, including the independent 1,024-step
replays. All 51 earlier electromagnetic, walk and recoil Node tests
passed. The mutation run caught 20 distinct edits. The standalone
lesson 11 browser check inspected every plotted point of both curves
at every setting (4,626 coordinates) and 44 cursor readings. It
checked all three predictions, both display widths, arrow keys, play,
pause on leaving, return, reset, quiz navigation and gas preservation.
I also visually inspected desktop and 360 px layouts in Chromium.

The quiz browser test exercised all 144 choices and verified the
answers, explanations, score, locks and restart. The first pass mixed
wrong and right answers, so 18/36 is the intended test score. The
checker now collects each group of displayed values in a single read
to limit call overhead. It still clicks every choice and Next button.
The first unbatched run under load took about 125 seconds.

The selected Python suite passed 64 tests. The seven documentation
tests also passed after fetching the missing historical snapshot
0315e2546d1b20243378f26db353bfbd2b9b391d for the archive check.
Before that fetch one archive check skipped. A separate rerun of the
six quiz tests with the final browser checker passed. Browser checks
for lessons 7 through 11 all passed. After extracting the handoff onto
the pinned base I reran the lesson 11 check and obtained identical
output.

I also checked the workflow as YAML, compared its run steps to the base
and checked the new shell commands and paths. All previous run steps
remain. Ruff passed on the changed Python files. Mypy passed on the
generator, embedder and mutation harness. These are local checks only.

    node --test tests/lattice_em.test.js tests/walk_lab.test.js tests/recoil_lab.test.js
    node viewer/check_lesson7_browser.js
    node viewer/check_lesson8_browser.js
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_explorer_light.py tests/test_explorer_quiz.py tests/test_js_viewer.py tests/test_rational_phase_walk.py tests/test_rational_phase_oracle.py tests/test_walk_plasma3.py
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_docs_match.py

### Generator output

    AE-1 short s=1 crossings=3 mean=113.354553131 tenths=1134 expected=1133 prediction=FAIL
    AE-1 full s=1 crossings=9 mean=113.342317561 first_down=28 first_up=85 tenths=1133 down_over_peak_ppm=952009 expected_min=800000 prediction=PASS
    AE-1 short s=2 crossings=5 mean=56.493982635 tenths=565 expected=565 prediction=PASS
    AE-1 full s=2 crossings=18 mean=56.510670160 first_down=14 first_up=42 tenths=565 down_over_peak_ppm=895625 expected_min=800000 prediction=PASS
    AE-1 short s=3 crossings=7 mean=37.477372570 tenths=375 expected=375 prediction=PASS
    AE-1 full s=3 crossings=28 mean=37.499559854 first_down=9 first_up=28 tenths=375 down_over_peak_ppm=728699 expected_min=800000 prediction=FAIL
    AE-1 predictions=FAIL misses=2 (separate from file verification)
    walk_plasma_lab.json  89369 bytes  SHA-256 617c7b75539a8a39a46a80884992eda94fcbd0b666de1c5622df12210f174aba

### Browser checks

    browser7 {"failures":[]}
    browser8 {"offline":true,"requests":1,"errors":[],"peakCells":[32,64],"signals":["1.40% at cell 24","100.01% at cell 24"],"finalRootsChecked":4,"controls":"ok","narrow":"ok"}
    browser9 {"offline":true,"requests":1,"errors":[],"one":["9/50","1/50","40/50"],"two":["1/50","9/50","40/50"],"first":["256","64","16","4","1"],"turnSignAndControl":true,"predictions":true,"reset":true,"narrow":true,"navigation":true}
    browser10 {"offline":true,"requests":1,"errors":[],"frames":34,"bars":408,"predictions":true,"narrow":true,"navigation":true,"keyboard":true,"reset":true}
    browser11 {"offline":true,"requests":1,"errors":[],"histories":9,"points":4626,"readings":44,"predictions":true,"keyboard":true,"narrow":true,"navigation":true,"reset":true}
    quiz {"ok":true,"questions":36,"choicesChecked":144,"score":"Score 18 of 36 answered (36 questions)","after":"Score 0 of 0 answered (36 questions)","errs":[]}

### Mutation evidence

The harness loads each distinct single-edit module in a fresh process
and runs all 11 short behavioral witnesses. Each edit must fail its
named witness with ERR_ASSERTION. The clean copy must pass all 11.
The full trace and embedded-source checks are outside this matrix.
A parse error, a runtime guard, a timeout or a skipped test cannot count.

    PASS pristine | 11 witnesses | SHA-256 cb113aa9d123210fb8dea9cc03dee6b941ca6a20f5b21fbf19df20eeb31ded27
    KILL M01 ties to odd | AE rounding | ERR_ASSERTION | SHA-256 c567c579ba670acbf791a027b1cd7d4a77773af797e58f8bda8f55e4ff9df4b0
    KILL M02 reverse link | AE link | ERR_ASSERTION | SHA-256 741cf0245141f532626fc2c8942e107e6a847bf721b73927967b7427b168d6a0
    KILL M03 remove phase memory | AE samples | ERR_ASSERTION | SHA-256 597c380ee477281652bd360b2cd729d2e71dd9f35ffd06f8341b229eb732a214
    KILL M04 wrong coupling | AE first hop | ERR_ASSERTION | SHA-256 57e2336978946279d173d4487917a79c8ceec60f77519f799d85dbb38301ef64
    KILL M05 conjugate east | AE first hop | ERR_ASSERTION | SHA-256 00312ca4bfb6fe3b6a7bcb3b92bc46936229181b7799546b347d861a35fefd65
    KILL M06 unconjugated west | AE first hop | ERR_ASSERTION | SHA-256 da1ca1d6730c89153d60d6247cb7c342dddae1fa40f805a2bda8436a61eddf73
    KILL M07 linear density | AE second hop | ERR_ASSERTION | SHA-256 709ab9ba1c47a125510c07ea123f0c45d7f404e969ec3623f7de8d04d82516eb
    KILL M08 reverse field response | AE second hop | ERR_ASSERTION | SHA-256 7c3c7e6c1369848f931a4b19e6ec3352923927b72e569902566f7e954cb7674e
    KILL M09 disable full feedback | AE controls | ERR_ASSERTION | SHA-256 6bd4f4e6dabb98dda7e4bbeb0a217f1b9666bd2f7b82cd67c42b01e6a7b6ae28
    KILL M10 reconnect probe | AE controls | ERR_ASSERTION | SHA-256 aa5ff9fce22b440830a5f1b880550eca80cd09ef5a8f0d60bac426921ac8636b
    KILL M11 reconnect phase | AE controls | ERR_ASSERTION | SHA-256 dd60bcc3ea08671f3ee62332aa3f11163c0f72696a426c6a5346d350adcd21b8
    KILL M12 old field work | AE accounts | ERR_ASSERTION | SHA-256 cf79177d59d46365c2a1e939d23d5dc028fe62ac1d307f31b42dc6413d1c3ba6
    KILL M13 drop probe impulse | AE controls | ERR_ASSERTION | SHA-256 6cbeb66524bd868e935c09cbe9aafe7006551025ab30ee945c50f40ccdd28ea3
    KILL M14 swap velocity sign | AE second hop | ERR_ASSERTION | SHA-256 ae8d8023371768418d7c4bf90be64daa33b55769444b893c3e7c341c00710a74
    KILL M15 skip exact landing | AE interpolation | ERR_ASSERTION | SHA-256 c13992aa344aa4bbad56bdf7fba94d8bca7697eab2c5f90615153a96e5998947
    KILL M16 unscaled crossing | AE interpolation | ERR_ASSERTION | SHA-256 ed2dad48b9adc219e09ecddfa43bff043b1d728b9dd8982809cf44ca0337182e
    KILL M17 divide by crossing count | AE mean | ERR_ASSERTION | SHA-256 fb8b4a1d24404e776e241470f150e6046c341a4ec7ac1bcd17eb4107b5f1dba0
    KILL M18 truncate period | AE mean | ERR_ASSERTION | SHA-256 c96e94f58cf4217c02234be6481cb9981685d1c48e1f5dcc1c643e6256169bab
    KILL M19 truncate negative samples | AE samples | ERR_ASSERTION | SHA-256 cd3d529c88eed2481eb99515bf10faf92b2ad64090bc901dea32fc2e66c21780
    KILL M20 omit final tick | AE preview | ERR_ASSERTION | SHA-256 84232b79c4d38f6184fc49d2c3157bc84f3a1400c71f857acf0943c684aaa007
    PASS 20/20 distinct mutants killed
