# CE-2 | Why some light cannot get in

The slow beat left a weaker field on the far side of the ring. When we made the plasma denser, the fraction left fell from
about 82% to 54%. With the faster beat we could follow a crest from
one stripe to the next at either density. The faster experiment also
used two sources to favor that direction. A moving crest tells us
which way the pattern travels. Measuring signal speed or energy
transmission would take a different experiment.

[Local registration](2026-12-26_explorer_lesson13_REGISTRATION.md) ·
[Explorer](../viewer/explorer.html) ·
[Teacher guide](../docs/TEACHER_GUIDE_Explorer_v0.1.md) ·
[XB-5 results](2026-12-26_walk_light5.md) ·
[Sign symmetry](2026-12-26_sign_symmetry.md)

## Try it

Open the HTML file offline, choose **13. Light cutoff** and compare
the two rhythms over the same 80 ticks. Pick a density and a source
period. Decide whether the beat will fade or travel. Reveal the data,
move the stripe slider and step through time. Each new setting asks
for a new prediction. Questions 40–42 are on **14. Quiz**.

One snapshot can catch a strong rhythm at zero. Compare the dashed
amplitude at two stripes to judge fading. Hide the gray raw field to
follow the turquoise crest. Switching on the drive also starts other
oscillations that keep ringing on the 24-stripe periodic grid.

## Four driven histories

The cutoff frequencies are 0.111179189 and 0.167539123 rad/tick
at densities 4/64 and 9/64. The slow drive is π/40, the fast π/9.
The table compares the long-wave prediction with the fit. Length is
in cells and k is in radians per stripe. Below
cutoff the ratio is amplitude at 12 divided by amplitude at 6. Above
cutoff it is reverse divided by forward amplitude. RMS is the profile
residual relative to signal size. All gates use unrounded values.

| Density | Period | Quantity | Predicted | Fitted | Ratio | RMS | XB-5 driven gate |
|---|---:|---|---:|---:|---:|---:|---|
| 4/64 | 80 | Length | 6.421264 | 6.421392 | 0.815480 | 0.00192% | PASS |
| 9/64 | 80 | Length | 3.459932 | 3.460168 | 0.540544 | 0.01918% | PASS |
| 4/64 | 18 | k | 0.463518 | 0.463522 | 0.142622 | 0.08444% | PASS |
| 9/64 | 18 | k | 0.421518 | 0.421583 | 0.057912 | 0.23723% | PASS |

The [generator](../tests/fixtures/generate_walk_light_lab.py) uses
the production [XB-5 experiment](../experiments/walk_light5.py).
The first build ran its four driven jobs and separate launches for
the fixture. Each SHA-256 over the 129 raw state roots in time order
agreed between launches. The delivered generator checks those four
digests and every published driven row in one launch per case.
These per-case digests were recorded during reproduction. They are
distinct from the earlier XB-5 digest that includes standing waves.
This lesson covers 512 driven transitions and 516 slices. It does
not repeat the standing-wave experiment or change its verdict.

Below cutoff the fit includes both sides of the ring over stripes
6–18. At densities 4/64 and 9/64, the integer amplitude pairs at
6 and 12 were (8459281, 6898374) and (2130026, 1151373). Above
cutoff both fits on 10–18 have positive phase progression and a
reverse amplitude below one quarter of the forward amplitude.
Only the selected long-wave branch and tested diagonal are covered.
The classroom task measures no learning outcome.

## What the page recomputes

The [BigInt replay](../viewer/walk_light_lab.js) starts at rest
with density and 128 prescribed source sheets. It reuses the ternary
rotation and nearest-even arithmetic from lesson 12. It implements
the transverse r=x+y neighbor map, both y carrier signs, staggered
magnetic update, feedback and forcing. No fitted values enter it.
The optional worker receives only density and source. Leaving during
a check stops the worker. The raw snapshots are ready for instant
seeking even if the browser blocks local workers.

Python separates the forced beat over ticks 1–128 using the model's
free frequencies. It supplies the smoothed cosine and sine coefficients
and the fixed-point phase table. JS reconstructs the beat and amplitude
from these inputs. The fit at zero is extrapolated. The raw field
alone represents the initial condition. JS does not independently
estimate the frequencies or redo the regression. Both sides use the
registered integer readout. Only drawing and labels use floating point.
The two pre-vote sketches show periods, with no measured field samples.

## Verification

**CE-2 PASS.** The read-only check regenerated 885,505 identical
fixture bytes. The 1,030,821-byte HTML passed embed verification.
A second refresh in scratch produced identical bytes. Read-only
checks rejected changes to the module, quiz, embedded trial data and
one raw sample. They also rejected malformed sheets, noninteger
samples, malformed trig values, a missing channel entry, reordered or
duplicated jobs and a changed horizon. None rewrote the test page.

- All 102 Node tests passed with no skips. The 19 new tests include
  [integer parity](../tests/walk_light_lab.test.js) for 12,384 Q80
  field readings, 12,384 raw chart samples, 12,384 reconstructed
  samples and 96 amplitudes. They compare 80 explicit site records
  at ticks 0, 1, 2, 4 and 24 slice digests at ticks 0, 1, 2, 4, 16,
  128. A digest covers B and, per stripe, X, phase, probe, magnetic
  numerator and eight spinor integers. It uses signed hexadecimal
  strings in a compact JSON array with a final LF.
- All 11 short witnesses passed on the pristine module. The
  [mutation runner](../experiments/walk_light_lab_mutants.py) caught
  32/32 distinct edits by their named numerical assertions. Coverage
  includes the source, kick, each hop, current, both curls, feedback,
  rounding, drive phases, envelope and direction test. Crashes, skipped
  witnesses, timeouts and digest differences earn no credit.
- [Offline Chromium](../viewer/check_lesson13_browser.js) received
  one HTML file. Both guesses at each setting worked. The test read
  all 37,152 plotted vertices, including the repeated envelope, and
  1,548 cursor values. Only SVG geometry allows 0.0001 viewBox unit
  for float32 storage. Data comparisons are exact. Keyboard, seeking,
  step and play boundaries, the 360-pixel layout, hiding the raw trace,
  reset, leaving during replay and quiz navigation passed. The worker
  matched 3,096 raw readings for the fast dense case. No page errors
  or external requests occurred. Lessons 8–12 passed offline too.
- The quiz browser test exercised all 168 choices. Alternating wrong
  and right scored 21/42. Restart restored zero answers. All six quiz
  tests passed, including the teacher key. The other 108 focused
  physics, spectral and earlier light tests passed. Three checks for
  cited paths, experiment coverage and handoff layout passed. Ruff
  passed. CI now includes regeneration, JS parity, mutations, the
  offline visit and the expanded quiz. The symmetry tests run under
  ordinary pytest discovery.
- Local environment used CPython 3.12.16, Node 24.24.0, Playwright
  1.62.1 and headless Chromium 158.0.8127.0. The system launcher
  lacked a browser binary. A scratch installation of packaged Chromium
  supplied it to Playwright. No dependency or machine path was added
  to the project. These are local checks, without a hosted CI run.

## Reproduce at repository root

Use Python 3.11+, Node, Playwright and Chromium. The generator and
embedder take --check for read-only verification. Without that option
they regenerate their respective outputs. The full symmetry test
runs two signs through tick 136 for all 12 preparations.

    python -m pytest -q tests/test_sign_symmetry.py tests/test_spectral_witness.py
    python tests/fixtures/generate_walk_light_lab.py --check
    python viewer/embed_explorer.py --check
    node --test --test-concurrency=1 tests/*.test.js
    python experiments/walk_light_lab_mutants.py
    for n in 8 9 10 11 12 13
    do
        node "viewer/check_lesson${n}_browser.js" || exit 1
    done
    node viewer/check_quiz_browser.js
    python -m pytest -q tests/test_explorer_quiz.py
    python -m pytest -q tests/test_spectral.py tests/test_walk_light.py tests/test_walk_light_oracle.py tests/test_walk_plasma4.py tests/test_wave_oracle.py tests/test_walk_waves.py tests/test_explorer_light.py
    ruff check src tests experiments viewer/embed_explorer.py

## Provenance and existing files edited

Brief 36ec8964078c90bcf5c051f17479006ccdca2b52.
Base 8f21374b8721f297a7c716db4b16cdb37585a63c.
All 1,300 files reproduced Git tree c77b2b0262e6f77250d3f5516afd3ce4c64d1508.
Both local registrations were hashed and made read-only before CE
execution. This records local ordering without a public timestamp.
The earlier XB-5 outcomes were known. No remote commit, IBM job,
contract edit, prior registration change or transcript edit.

| Artifact | SHA-256 |
|---|---|
| CE-2 plan | 9ad75fb167dfa5228141a4026745794a04267ecbf5bf949722c5913b233f0087 |
| XB-5 plan | 16f33bc642babcf6a574c71e23fb34caf39d2b4e76bd8bba5f1155a61abd650a |
| Fixture | 5ee081587288f7e9567c10265482858d40ee1c971893c4480faf04670ef2466c |
| JS replay | 336f7c6a853cae92f7e72494d20edd3f0c9df2b0eec099174f39062265a8a7fb |
| Mutation stdout | 5b454302f647ef2894ee6d2e56b81d5fdbcaaa91fe2b2e731274d27596ed5118 |
| Offline page | f5f42f720683bc89ec1e2e4c0494e1c484a7ef3e2238761d81d88f96d25bd64c |

Before editing, SHA-256 grep over the executable sources and available
notes found the historical HTML receipt in the lesson 12 note. A
second grep over the entire pinned tree confirmed that sole hit.
The following are all existing edits and their original SHA-256 values.
Earlier quiz payloads, modules and XB-3 and XB-4 data remain byte-identical.

    406a6ab567a899aaa52e8eb0e800b765c4fdc0911aaa5062313ba4cab259bba0  .github/workflows/tests.yml
    6271f9cdfc5438894033ab86bd2bf3808a879d4a6904b24934d8911b7a82ec4c  docs/TEACHER_GUIDE_Explorer_v0.1.md
    63f3bcf3f8973a8f1099bd50da02f2fd69c2fcf253b32563537cab5977d60cb4  tests/test_explorer_quiz.py
    f5cf0c6e99ca65a84a31a823b14008421d24c3474d60fc748a15e224b86c9f9a  viewer/check_lesson8_browser.js
    161f798452b076abd434d332a61eae56f85ec43eb68a7fdd099c11e5aa3b1871  viewer/check_lesson9_browser.js
    b566d141c416f25b62fb43c8d66b2013b2181f974a0900be8e24afeb8840e783  viewer/check_lesson10_browser.js
    a6f7affb282ecc6a41fd2134341052967462633f452010d648f152a6d86f5846  viewer/check_lesson11_browser.js
    9968f17ecc88b0c55efd14d7ac29183a9b666b7ce8b890fdc0221946a13a8c9f  viewer/check_lesson12_browser.js
    32d14a2c0cb018fc454a105e8038870b807335dbe12880a440a96d2539368199  viewer/check_quiz_browser.js
    aa369e61f1e6854ad98ec8bb4a02b3b9ab79c66d62c3fd06eaec8a06f07110dd  viewer/embed_explorer.py
    b1cfe2d16efab2673937289e53616b8ebc6b46e598501671708c0b92c0d99a30  viewer/explorer.html
