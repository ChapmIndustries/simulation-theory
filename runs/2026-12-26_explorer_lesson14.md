# DD | Turning light · Explorer lesson 14

PASS. Both vacuum controls kept the same beat in the two mirror directions. In the walk plasma the SE beat was 2.04% faster than NE. The offline lesson matched all 390 recorded field readings. All 34 deliberate errors were caught, all 180 quiz choices passed, and the XB-3 through XB-6 outputs stayed byte-identical.

[Lesson](../viewer/explorer.html) · [Lesson registration](2026-12-26_explorer_lesson14_REGISTRATION.md) · [XB-6 data](2026-12-26_walk_light6.md) · [Teacher guide](../docs/TEACHER_GUIDE_Explorer_v0.1.md)

## Try it offline

Open the single HTML file and choose **14. Turning light**. Tap the
drawing or choose NE and SE. The two arrow positions mark the only
two orientations in this comparison. They have equal wavelength.
Choose a connection, make a prediction and press **Show results**.
Move to tick 64. Turn the arrow and compare the clocks at that same
tick. Try cutting the other connection and then switch to **Walk
plasma**. The prediction resets when you change the connection.

| Setting | NE in rad/tick | SE in rad/tick | Faster fitted beat |
|---|---:|---:|---|
| Vacuum · feedback off | 0.432915316 | 0.432915316 | Tie |
| Vacuum · phase off | 0.432915316 | 0.432915316 | Tie |
| Walk plasma | 0.461620023 | 0.471044695 | SE |

The printed XB-6 measurement for SE minus NE is **0.009424671 rad/tick**.
The experiment subtracted the fits before rounding. Subtracting the
two printed entries gives 0.009424672. The predicted pole difference
was 0.009516729. The clocks use the measured rates. They start together
and show one fitted rhythm each, so the SE clock gains about 0.096 of
a cycle in 64 ticks. The curves show the measured transverse field
projection, which includes other rhythms. A taller crest cannot tell us
which rhythm is faster.

Both controls leave the same field history for a given orientation.
With feedback off, the walk carries current but the field ignores it.
With phase off, this preparation produces no current. With both links
on, the walk pairs east with north and west with south. A mirror turn
changes the alignment of the wave with those pairs. This comparison
concerns two standing patterns at one wavelength and mean density
4/64. Pulse speeds along NE and SE remain open.

Questions 43–45 on **15. Quiz** ask about angle per tick, what the
controls isolate and how to measure pulse speed. Each includes a
misconception and an explanation. The teacher key is B, D, C.

## What is independent

The [fixture generator](../tests/fixtures/generate_walk_light_turn.py)
checks the registration and the archived XB-6 stdout digest. It reads
the six F_actual strings and the separately printed measured and
predicted differences from that capture. It also runs the production
Python law on the whole 8 × 16 mesh, projects every slice and fits
each 65-point record with the XB-6 matrix pencil. It checks the
spectral gates and split on unrounded numbers and requires the same
printed rates, split and prediction. The chart integers use Q24 with
ties rounded to even. Neither fitting nor observation affects a tick.

The [JS module](../viewer/walk_light_turn.js) uses the existing
ternary link and rounding helpers. For these inputs the plaquette
pattern depends only on r = (2x + σy) mod 16, with σ = +1 or −1.
Removing the site factor i^(x−y) leaves the same four initial channel
values at every site. A step to the right adds two to r. A step up
adds σ. The sender-to-receiver carrier ratios on east, north, west
and south arrivals are −i, +i, +i and −i. These constant factors and
the neighboring field differences preserve the 16 classes at every
step. Each class represents eight sites. The common factor cancels
in the normalized projection.

The browser can immediately seek through the traces from Python.
**Check both curves** sends only the connection setting to an offline
worker. The worker uses BigInt to reconstruct both histories, starting
from a rounded Q32 plaquette cosine. For observation it uses a Q48
cosine and the registered dot product. The Node comparison tests
whether rounding this readout to Q24 agrees with Python's independent
Fourier projection for these records. JS does not redo the spectral
fit or generate new rates for intermediate angles.

## Verification

- Fixture generation and a separate --check produced identical 69,489-byte
  output. The page is 1,063,150 bytes against a strict 1,300,000-byte
  limit. A second embed in scratch produced identical HTML. All 16 named
  earlier script and data blocks stayed byte-identical. A read-only check
  rejected 14 scratch corruptions, including a bad script marker, altered
  embedded quiz or data, the exact size ceiling, wrong duration or split,
  missing and reordered cases, a pole substituted for a fit, a short
  trace, boolean and unsafe integer samples, disagreeing controls and a
  one-sample change. Each rejection left the test page unchanged.
- [Node parity](../tests/walk_light_turn.test.js) covers all six histories.
  The 16 DD tests compare 390 signed Q24 projections, 24 explicit site
  records and 30 slice digests at ticks 0, 1, 2, 4 and 64. A digest
  covers B and all 16 representatives in order, using signed hexadecimal
  strings in a compact JSON array with a final LF. Per site the order is
  E, v, J, b and eight spinor integers. The tests also check total charge,
  Gauss, magnetic sum, phase circulation, bounds and both control fields.
- All 11 numerical probes passed on the pristine module. The
  [mutation runner](../experiments/walk_light_turn_mutants.py) rejected
  34/34 distinct single changes by their assigned assertion. Examples
  include flipping the mirror direction, using a neighbor's wrong link,
  suppressing the kick memory, reversing the current, losing one
  projection component and subtracting the two rounded frequencies.
  No exception, timeout or hash mismatch alone counted as a detection.
- The [browser test](../viewer/check_lesson14_browser.js) opened only an
  isolated HTML copy. It covered all nine combinations of connection and
  answer, both arrow positions, keyboard control, 320 and 360 px widths,
  all 390 plotted vertices, values, cursor positions and clock readings,
  stopping and restarting, leaving while playing, worker cancellation
  and quiz navigation. The worker matched all 390 readings. Numeric
  display samples were exact. SVG coordinates used 0.0001 viewBox unit
  and hand angles used 0.0002 degree tolerance for browser storage.
  No page errors or external requests occurred. Lessons 8–13 passed
  their offline browser checks too.
- All six quiz pytest tests passed, including the checked key and the
  guide. Chromium exercised 180 choices across 45 items. Alternating
  wrong and right scored 22/45 and restart cleared all answers.
  The [workflow](../.github/workflows/tests.yml) includes registration
  verification via the generator, stale data checks, Node parity, mutation
  testing, the browser exercise and quiz.
- The wider Node sweep passed all 118 tests with no skips. It
  began before the selector fix. All 16 DD
  tests, the browser runs, the quiz, mutation checks and offline
  embedding checks ran again on the corrected page. A separate pytest
  run passed 29 more checks covering the light and JS viewers, experiment
  imports and documentation. The two archive checks that need historical
  Git commits were deselected in this source snapshot. Ruff passed.
- Local runs used CPython 3.12.16, NumPy 2.3.5, Node 24.24.0,
  Playwright 1.62.1 and headless Chromium 158.0.8127.0. The system
  launcher had no binary. A scratch installation of packaged Chromium
  supplied one for Playwright without any project path or dependency
  changes. No hosted CI or full repository pytest run is claimed.

The first regression sweep caught a selector shared by lessons 11 and
14. Chromium matched two buttons for the same connection. Lesson 14
now uses its own data attributes, leaving lesson 11's connection checks
intact. The registration and physics inputs stayed fixed.

## Reproduce from the repository root

Use UTF-8 with LF, Python 3.11+ with NumPy and pytest, Node, Playwright
and Chromium. The scripts accept the normal project layout. Running
the generator and embedder without --check refreshes the files.

    export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    sha256sum runs/2026-12-26_explorer_lesson14_REGISTRATION.md
    python experiments/walk_plasma3.py > XB3.stdout
    python experiments/walk_plasma4.py > XB4.stdout
    python experiments/walk_light5.py > XB5.stdout
    python experiments/walk_light6.py > XB6.stdout
    sha256sum XB{3,4,5,6}.stdout
    python tests/fixtures/generate_walk_light_turn.py --check
    python viewer/embed_explorer.py --check
    node --test tests/walk_light_turn.test.js
    node --test --test-concurrency=1 tests/*.test.js
    python experiments/walk_light_turn_mutants.py
    for n in 8 9 10 11 12 13 14
    do
        node "viewer/check_lesson${n}_browser.js" || exit 1
    done
    node viewer/check_quiz_browser.js
    python -m pytest -q -rs tests/test_explorer_quiz.py

## Receipts

Brief 10f42a6e81f01ea65521d201e42962f9cca1fcdc. Base
d8746ace1a3065a5291d0021350246760a7f8993. Each of 1,343 base files
matched the blob ID in the pinned GitHub tree. The lesson plan was
hashed, made read-only and committed to a local snapshot branch before
running. That records local ordering only. XB-6 results were known.
All four streams below matched the published SHA-256 values and the
captured text byte for byte after removing Markdown indentation from
the XB-3 and XB-4 captures.

| Item | Bytes | SHA-256 |
|---|---:|---|
| Lesson plan | 4,807 | f4aecd77bd7c116a5b8adf9b6331d8d5a231daab98f4410a01cd35d4914b0056 |
| Generated fixture | 69,489 | cdac7e3604c5c3bcbb2d999795c7566d06d163643992ba7284ed00067a2cea36 |
| JS replay | 4,904 | 84fda2f49363b1991c7d8be326f1afe816d945ffc72be9330bd925b7147d56e0 |
| Offline HTML | 1,063,150 | 6db9677f8da965626847a253d588d5b9454d4cf66a7fc1535998debaca8eccaf |
| Mutation stdout | 4,376 | 79541d048518a2a22a5229d8fdaa34d23f1a19756a4236880fc74907991981c3 |
| XB-3 stdout | 2,590 | 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce |
| XB-4 stdout | 1,089 | e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057 |
| XB-5 stdout | 2,575 | ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c |
| XB-6 stdout | 5,177 | 52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64 |

No previous registration, run note, experiment or contract changed.
No external job, remote commit or pull request was made. Before any
edits, git grep over the pinned snapshot found one occurrence of an
old digest, the historical HTML receipt in the lesson 13 run note at
line 170. That record is unchanged. All 12 edited existing files follow,
with their pre-edit SHA-256 values.

    3920b02eb42be6e75eb4755565bba2cbf72b2740caf3cbf9da3aa7586b9500d3  .github/workflows/tests.yml
    28e7aa10d5ee2823e1a9a59edd604bb7647b5fd2da60046c6934a2c57f145e1b  docs/TEACHER_GUIDE_Explorer_v0.1.md
    369ecd2a38625644cb9b7844b3df0fce10481d3ad8d3c3444272423f8635d8cb  tests/test_explorer_quiz.py
    b45cab384f3752590b60925e18b5858280b36b8b7bb3eac01612a3050261d737  viewer/check_lesson10_browser.js
    40649c90dca4e25be40978a8c4a59e97119ce538fc2adc55f98cde5682206a19  viewer/check_lesson11_browser.js
    6a0cc6eef78a08d4d672ab4fd748cc01ff247b96751329bf0f00292aee4aa044  viewer/check_lesson12_browser.js
    85ae3439a4b5f67db47056d1202804cba3dd89d17bb4cea2f3016d9a0d4f92ba  viewer/check_lesson13_browser.js
    3fe606723cb440e4099aec3e8f2c5cf549a012972e8a3572fec8fac98a60771d  viewer/check_lesson8_browser.js
    564e8d226da982196c5546bdba33b4a9cecc25116a61f91ade21eeabea7cd6bd  viewer/check_lesson9_browser.js
    5514863374ce1789658ab61a8658c667be9819484e4b5d2714481c5d228d6492  viewer/check_quiz_browser.js
    ef02d78092019ece5ce8b4ce7264ba7881f1bc7ee75a4de56440c3205ada81ab  viewer/embed_explorer.py
    f5f42f720683bc89ec1e2e4c0494e1c484a7ef3e2238761d81d88f96d25bd64c  viewer/explorer.html

Nine new files include this note, the local registration, generator,
fixture, JS module, Node tests, mutation runner, browser check and quiz
extension. The JS replay and the Python generator agree on all displayed field samples.
