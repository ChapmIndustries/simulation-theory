# Explorer 14 and 15 | Turning light and crossed fields

[Open Explorer offline](../viewer/explorer.html) · [FD plan](2026-12-27_explorer_fd_REGISTRATION.md) · [Teacher guide](../docs/TEACHER_GUIDE_Explorer_v0.1.md)

## A five-minute experiment

1. In **14. Turning light**, choose a prediction while feedback is off.
   Reveal the clocks. Go to tick 64. The hands line up. Turn the arrow
   and keep the time fixed. Try the other disconnected setting, then
   turn on **Walk plasma**. Now the southeast hand is ahead. The rate
   of a repeating pattern and the speed of a travelling pulse are
   different measurements.
2. In **15. Crossed fields**, leave E at +1 and B at +16. Predict where
   the centre goes. Press Play. The dot can head north for a few ticks
   while the gold squares head south over the whole run.
3. Press **Flip E**. The squares head north. The loops still turn the
   same way. Restore the fields, then press **Flip B**. The squares
   head north again, but now the loops turn the other way. The negative
   B preparation also starts with the opposite swirl.
4. Change just E to zero with B on. The dot still circles. With B off
   the launch changes to a symmetric point. A steady average can hide
   spreading. There is no prediction by division at B = 0.
5. Open **How the centre is measured** and choose **Rebuild this track**.
   This works offline. Try questions 43–48 in **16. Quiz**. The answer
   key for these six questions is B, D, C, A, C, B.

## What the numbers describe

[XB-6](2026-12-26_walk_light6.md) timed two mirrored standing waves.
Both disconnected controls give 0.432915316 radians per tick in both
directions. With both connections on the rates are 0.461620023 NE and
0.471044695 SE. The SE lead is 2.04%. The study subtracted the fitted
rates before rounding. Its measured gap is 0.009424671 radians per tick.
The animation uses the printed fits for the hands and a separate record
of the field for the traces.

[XB-8](2026-12-27_walk_crossed8.md) counts motion in cells per tick.
North is positive. E and B are the phase counts e and b from that study,
with 256 counts in a turn. In the Python field arrays Ex = 4e and Bz = b.
The calibrated forecast is −e/b when b is nonzero.

| E | B | Forecast | Measured northward drift | Signed crossings |
|---:|---:|---:|---:|---:|
| +1 | +16 | −0.0625 | −0.06115253 | +5 |
| +2 | +16 | −0.1250 | −0.12136230 | +5 |
| −1 | +16 | +0.0625 | +0.06142970 | +5 |
| +1 | −16 | +0.0625 | +0.06115308 | −5 |
| 0 | +16 | 0 | −0.00001563 | +5 |
| +1 | 0 | point control | 0.00000000 | — |
| 0 | 0 | point control | 0.00000000 | — |

These seven settings cover the original 16 × 16 runs. The independent
sliders also allow eight extra combinations, labelled **Exploration**.
The 32 × 32 experiments remain in the original report. This lesson
keeps the same grid when changing the fields. It measures a particular
prepared walk in fixed fields. A field reversal changes the direction
of drift here. Neither an exact law for its magnitude nor a universal
claim about charged particles follows.

The walk can cross a periodic boundary. The dot integrates the average
movement on each hop, retaining those crossings. It represents a whole
distribution. It does not locate a single particle. Gold squares mark
two successive width-20 averages at ticks 19, 59 and 99. Their weights
rise from 1 to 20 and fall back to 1, divided by 400. The speed uses
the first and last, 80 ticks apart. At E = +2 the final dot alone
would give about −0.13848, compared with −0.12136 for the centres.
The separate turn diagnostic subtracts a symmetric 21-point average
at ticks 10–110, then counts signed crossings of the east ray. These
crossings indicate rotation without requiring closed circles.

## Integration record

The FD brief is at 8f0c29a463bca2f8db3108327d9b746eb359176d. The requested
base is 2688319f0f1e4514d2fa229800e6a20cd03a5aea. The Explorer directory
there is viewer/. The earlier DD package came from 04_Research_Notes
with SHA-256 6366b2f9b51ad92f251a8485e854a9d2b172dd1c79d5259d7940f24ab4f96456.
All 21 files checked against their own hashes. A per-path comparison
from d8746ace1a3065a5291d0021350246760a7f8993 to the FD base found
no upstream changes on the delivered paths. The updated lesson 13
generator at tests/fixtures/generate_walk_light_lab.py stays untouched.
The [historical DD note](2026-12-26_explorer_lesson14.md) and its
registration are included verbatim. Its counts, base, page hash and
quiz tab apply to the DD snapshot. This note describes the combined page.

I wrote and hashed the FD plan before execution and committed it alone
on a local branch as d1d84dfc94cff68ad379bcc351788cf3345ecfca. Its
SHA-256 is d50c3a45b4e350e8cb005ddd2a1fe544bdc7947de4202a1b6c67e0549e09d06b.
This establishes local ordering. It has no independent timestamp.
The source results were already known. No existing contract, experiment,
registration or transcript was changed. There was no remote push,
hardware submission or external service dependency in the page.

## Checking the independent implementations

* Lesson 14 reuses DD's 16 repeating classes for the simulated grid.
  The Python fixture uses the full 8 × 16 mesh. See the DD note for
  how the class reduction and readout work. The pytest comparison
  also goes to tick three at three sites, outside DD's saved checkpoints.
* [The JS walk](../viewer/walk_crossed_lab.js) uses 128 whole-number
  coefficients per port with a sign change after half a turn. It fuses
  the four-way reflection and reversing hop. The phase is taken at
  departure. Gauge A and gauge B are two ways of assigning phases to
  links while representing the same fields. The constant vacuum is
  stored as two scalars. No full electromagnetic grid is needed because
  the differences of uniform fields vanish.
* [The generator](../tests/fixtures/generate_walk_crossed_lab.py) calls
  the original Python contract, preparation, integer root bounds, current
  and centre estimator. The readout uses the same 160-bit root scale,
  floor division, and displacement units of 2^−100 cell in both languages.
  Checkpoint hashes cover every signed base-10 coefficient in port, row,
  column, power order, separated by commas without a trailing newline.
  Python integers travel in JSON as strings. Plotting converts to screen
  coordinates only after the exact calculations.
* The page embeds just settings, provenance labels and raw paths for
  immediate seeking. JS calculates the centres, speeds and directions.
  The optional worker takes only E and B. It launches a fresh state and
  runs 120 hops. The page checks both coordinates at all 121 ticks before
  adopting its track. Changing either field or leaving stops a running
  check. Negative zero is suppressed in short display values only.
* [Node](../tests/walk_crossed_lab.test.js) also checks time and space
  loops, signed wrapping, large coefficients and both gauges. The full
  comparison uses 60 gauge A checkpoints and three gauge B checkpoints.
  [Pytest](../tests/test_explorer_fd.py) compares fresh dense 4 × 4
  states through the clock wrap in each gauge. It independently checks
  all displayed centre calculations, immutable earlier lesson content
  and malformed embedded data. A deliberate change earns a detection
  only when a named numerical comparison fails after its clean run.

## How to reproduce the checks

Run in a fresh checkout with LF endings. The local runs used CPython
3.12.16, NumPy 2.3.5, Node 24.24.0, Playwright 1.62.1 and headless
Chromium 158.0.8127.0. The system Chromium launcher lacked a binary.
A scratch installation of packaged Chromium supplied one. Use a
Playwright installation with Chromium available to run the browser
checks below. CI uses the project's own pinned dependencies.

    export PYTHONPATH=src:. PYTHONHASHSEED=0 LC_ALL=C.UTF-8
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    sha256sum runs/2026-12-27_explorer_fd_REGISTRATION.md
    python tests/fixtures/generate_walk_light_turn.py --check
    python tests/fixtures/generate_walk_crossed_lab.py --check
    python viewer/embed_explorer.py --check
    node --test tests/walk_light_turn.test.js
    node --test tests/walk_crossed_lab.test.js
    python experiments/walk_light_turn_mutants.py
    node experiments/walk_crossed_lab_mutants.js
    for n in 7 8 9 10 11 12 13 14 15
    do
        node "viewer/check_lesson${n}_browser.js" || exit 1
    done
    node viewer/check_quiz_browser.js
    python -m pytest -q -rs tests/test_explorer_fd.py tests/test_explorer_quiz.py tests/test_explorer_light.py tests/test_js_viewer.py

For each of the next commands, keep stdout and stderr separate and
retain all line endings. The scripts are unmodified.

    for name in walk_plasma3 walk_plasma4 walk_light5 walk_light6 walk_landau7 walk_crossed8 walk_light_chiral walk_instability
    do
        python "experiments/$name.py" || exit 1
        python "experiments/${name}_mutants.py" || exit 1
    done
    python experiments/walk_landau7_feedback.py
    python tests/test_walk_landau7.py
    python tests/test_walk_plasma3.py
    python experiments/walk_light_chiral.py --predict

Match each capture block by its published byte count and SHA-256, then
compare the bytes directly. In runs/ use 2026-12-26_walk_plasma3.md,
2026-12-26_walk_plasma4.md, 2026-12-26_walk_light5.md,
2026-12-26_walk_light6.md, 2026-12-26_walk_landau7.md,
2026-12-27_walk_crossed8.md and 2026-12-26_walk_light_chiral.md.
Strip four leading spaces from each indented line for XB-3, XB-4,
XB-7 and XB-8. Take the contents of the tilde fences for XB-5,
XB-6 and DB. The DB prediction block is the first 15 lines of DB.
EA's repository note omits the full EA streams. Use the EA and EA
behavioral mutations stdout blocks from the original Drive handoff
EA-handoff_ChatGPT_2026-12-27a.txt, whose SHA-256 is
1281a8b0242001db78af417e3d8176bfb5c51f4b3c07d61b1b83375a087a9906.
The handoff gives the actual outputs and separate hashes for this run.
The lesson tests and the 20 replays are local checks. No full-project
test or hosted CI run is claimed.

## Local verification and limits

The combined page is 1,187,051 bytes. The original 16 embedded code and
data payloads match the pinned base byte for byte, as do the existing
lesson bodies, lab markup and controllers in the recorded comparison
ranges. Navigation gains two labs. Quiz indexing and totals change.
The old questions keep their answers. The [new tests](../tests/test_explorer_fd.py)
also reject stale markers, bad ordering, non-integer data, mislabelled
cases, wrong lengths and out-of-bounds positions. File generation is
separate from the checks that refuse stale files.

| Check | Local outcome |
|---|---|
| Lesson 14 fixture | 69,489 bytes regenerated identically |
| Lesson 15 fixture | 101,916 bytes generated and regenerated identically |
| Lesson 14 Node | 16 passed, 390 field samples and 30 state hashes |
| Lesson 15 Node | 19 law and readout tests plus one offline payload test passed |
| Mutation tests | 34/34 for turning light, 27/27 for crossed fields |
| Turning light in Chromium | Nine predictions, 390 vertices, readings and worker matches |
| Crossed fields in Chromium | 15 settings, 1,815 readings, 3,630 vertices, 90 centre markers, 121 worker matches |
| Quiz in Chromium | All 192 choices, 24/48 on alternating responses, then zero on restart |
| Regression browsers | Lessons 7–13 passed, including keyboard, playback and navigation checks where present |

Both new lessons opened from isolated HTML copies with no page errors
or outside requests. Desktop and narrow views were checked, including
320 and 360 pixels. The crossed-fields browser run compared all slider
paths and recomputed the default path in a worker. The complete Node
matrix separately regenerated every trajectory and verified all stored
checkpoints. To overlap checks, the Node run selected the 19 calculations
by name and ran the offline payload test separately after embedding.

During concurrent replays one Chromium page crashed while rebuilding
the default track. The same test passed on a staggered rerun. Lesson 8
timed out at 30 seconds while playing the 320-tick sequence. The
browser check now allows 240 seconds. The quiz subprocess allowance
is 900 seconds for the longer browser exercise. Lesson 7 hit its
120-second wait on a heavily loaded host. A scratch rerun with longer waits passed. Once the load eased,
the original lesson 7 script also passed with its original waits.
The recorded output comes from that unmodified check. All numerical and interaction assertions stayed
in place. The handoff records the successful runs with streams kept
separate. Wall-clock timings vary.

The four focused pytest files passed all 35 tests. Ruff passed for
the Python generators, embedder, quiz and parity tests and the DD
mutation runner. The per-path audit uses git diff and git ls-tree
at both base commits for each delivered file. It also checks all DD
file paths are represented, verifies the old payloads and source ranges
against 2688319, and checks UTF-8, LF endings and page size. The old
quiz items retain exact bytes. The workflow in
.github/workflows/tests.yml runs both new fixture checks, Node tests,
mutation tests and browser checks. The combined HTML SHA-256 is
ef14ea59e5615539196795acc9be85d3f221da244eaa41f25d926d22dd41400f.

All 20 archived commands exited zero with empty stderr, and all 52,157
bytes of stdout matched the captures. XB-7 still reports its original
failed conjunction. Reproducing that outcome is a preservation check.
XB-8 still passes its nine registered cases. The eight extra slider
settings do not enter that verdict. The FD handoff contains 12 edited
files and 19 additions. The four dated notes include the two plans.
