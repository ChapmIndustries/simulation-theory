# Explorer lesson 8 | Light and plasma | 2026-12-25

**PASS.** All 900 state roots agreed. The vacuum peak advanced 64 cells in 128 ticks.
At a detector 24 cells into the plasma the slow beat had 1.40% of its height at the source.
The fast beat reached the detector at about full height (100.01%).

## Reproduce the lesson

Open [explorer.html](../viewer/explorer.html) by itself in a recent browser and choose
**8. Light & plasma**. Press **Launch pulse** or use **+32 ticks** twice to stop at 64.
Use **Finish** to reach 128. Select **2. Two sources**, then **Start sources**.
At tick 320 compare the two readings. **Check the two state roots** displays the current
fingerprints. The [teacher guide](../docs/TEACHER_GUIDE_Explorer_v0.1.md) includes a
nine-minute classroom option. The original recap is folded into lesson 8. The quiz remains lesson 9.

## What was fixed in advance

Base commit `e9f3389335d52cd0e3cafaf5909933750868ab3e`. The
[local registration](2026-12-25_explorer_lesson8_REGISTRATION.md) was written and hashed
before running the trajectories. Its SHA-256 was
`e63911ca62e508e7d21f189ecd52d4e7932eab1c3b841175de06dce97cb10660`.
The parity fixture checks that digest. No gate or input was changed after the run.
This is a local pre-run record, without a third-party timestamp.

| Run | Steps | Roots including tick 0 | Test and result |
|---|---:|---:|---|
| v0.1 vacuum pulse | 128 | 129 | Peak displacements 32 and 64 at ticks 64 and 128. Targets 32 and 64, tolerance 2 cells. |
| v0.2 plasma pulse | 128 | 129 | Exact replay. The peak-speed prediction applies only to the vacuum. |
| v0.3 sheet, period 32 | 320 | 321 | Amplitude ratio 0.014001437, below 0.05. |
| v0.3 sheet, period 16 | 320 | 321 | Amplitude ratio 1.000071056, within [0.80, 1.20]. |

## What the comparison checks

Each trial uses a periodic 224 × 3 lattice. The page evolves all rows. The plots show
part of one row because the transverse initial conditions and sheet have no y variation.
A broad pulse starts at x = 24. The dot follows the first maximum of absolute electric
field in row zero. The moving guide uses tick / 2 independently. This is a test of a
broad vacuum peak, separate from the dependency radius or a universal propagation speed.

For the driven pair only the beat changes. The same cold plasma has 2^28 ions and
electrons per cell and electron mass 2^32. The [v0.3 law](../docs/contracts/CONTRACT_LatticeEM_v0.3.md)
gives a cutoff of 2 asin(1/8) radians per tick. One drive falls below that cutoff.
The other lies in the propagating band. Both start from zero fields and ramp up for 96 ticks.
The sheet drives both directions on a ring. The path around the other way to the detector
is 200 cells, beyond the distance a packet travelling half a cell per tick would cover here.

The percentages use the magnitude of the windowed coefficient at the drive frequency
in the measured field at x = 24 divided by that at x = 0, using pre-step ticks 128–319.
The shaded band uses both quadratures with the same normalization. Its size measures
field amplitude. A snapshot could catch a strong signal at zero. The finite window
and startup waves can leave a small response below cutoff and a ratio slightly above
one for the faster beat. These numbers establish neither energy gain nor a reflection
coefficient. This is a short classroom comparison, separate from the earlier
[longer plasma experiment](2026-12-25_light_in_plasma.md).

The [JavaScript port](../viewer/lattice_em.js) reads neighbours in synchronous stages,
preserves donor priority and rounds signed ties to even. BigInt intermediates stay wide
until the final state check. Each state uses the existing five- or seven-plane codec.
The hash is the project's personalized BLAKE2b-256 over four unsigned little-endian
64-bit header words and signed little-endian 64-bit planes, x fastest. A v0.3 drive
is an external input to v0.2. Replaying it also requires the schedule. The
[lab](../viewer/light_lab.js) keeps the source table and ramp integral. Floating-point
plotting and signal extraction have no path back into the transition.

[The parity test](../tests/test_explorer_light.py) reconstructs the inputs in Python,
uses the unmodified scalar EMState.step, checks both species totals and the whole Gauss
residual at each tick, and compares each canonical root against the JavaScript run.
It also checks the embedded scripts byte for byte, both readings, a capped 2D donor,
a value above 2^53, invalid sheets and a v0.1 tie at a periodic seam.
The [browser check](../viewer/check_lesson8_browser.js) copies only the HTML into an
empty directory, disables the network and checks both plots, the answer, controls,
four final roots, a 360-pixel layout and the return to the paused gas and quiz.
The one request is for the local HTML itself. Both tests are in the existing
`explorer-browser` job. After editing a module, refresh the page with
`python viewer/embed_explorer.py`.

## Local execution record

The following is captured stdout. The first three commands used Python 3.12.16,
pytest 9.2.0, Node v22.24.0 and Playwright 1.63.0 with Chromium 158.0.8127.0.
The Playwright browser download was unavailable here. A local npm-supplied
Chromium headless shell (@sparticuz/chromium 158.0.1) ran the checks.
The project workflow retains its own browser installation. No hosted CI run
or hardware job was submitted.

    $ python -m pytest -q -s tests/test_explorer_light.py
    .vacuum: 129 roots matched, final=3fbc8bc713c8c1b6c7ffd304852b20f8dba117d74bcca2a256a8c2a51e481d45 peak distances=[32, 64]
    .plasma: 129 roots matched, final=8ee5ff5482af0c2af6350a826f5bbebc4bc9b45021b65f5563be5716cf6878a6
    .low: 321 roots matched, final=708148d5b0aa8a693125bf78c91bc1b72a3478646703275fbc36838aef110f9b A24/A0=0.014001437
    .high: 321 roots matched, final=c5a4a0b3883f20ff48e797a1b70092d18a8d4ac8ca260b5739b384ac718d98b1 A24/A0=1.000071056
    ..
    6 passed in 9.54s

    $ node viewer/check_lesson8_browser.js
    {"offline":true,"requests":1,"errors":[],"peakCells":[32,64],"signals":["1.40% at cell 24","100.01% at cell 24"],"finalRootsChecked":4,"controls":"ok","narrow":"ok"}

    $ node viewer/check_quiz_browser.js
    {"ok":true,"questions":30,"choicesChecked":120,"score":"Score 15 of 30 answered (30 questions)","after":"Score 0 of 0 answered (30 questions)","errs":[]}

Regression checks below used Python 3.12.16, NumPy 2.3.5, Node v24.24.0 and,
for browser checks, Playwright 1.62.1 with the same Chromium build.

    $ python -m pytest -q tests/test_lattice_em.py tests/test_lattice_em_differential.py tests/test_lattice_em_light_in_plasma.py
    ........................................................................ [ 85%]
    ............                                                             [100%]
    84 passed in 17.59s

    $ python -m pytest -q tests/test_js_viewer.py
    .................                                                        [100%]
    17 passed in 115.06s (0:01:55)

    $ node viewer/check_lesson7_browser.js
    {"failures":[]}

    $ python -m pytest -q tests/test_explorer_quiz.py
    ......                                                                   [100%]
    6 passed in 40.63s

The following checks verified the plan, unchanged Python law and gas ledger,
idempotent page embedding, lint and syntax, and the frequency ordering.

    $ echo 'e63911ca62e508e7d21f189ecd52d4e7932eab1c3b841175de06dce97cb10660  runs/2026-12-25_explorer_lesson8_REGISTRATION.md' | sha256sum -c -
    $ sha256sum src/simtheory/contracts/lattice_em.py viewer/stledger.js
    $ sha256sum viewer/explorer.html
    $ python viewer/embed_explorer.py
    $ sha256sum viewer/explorer.html
    $ ruff check tests/test_explorer_light.py viewer/embed_explorer.py
    $ node --check viewer/lattice_em.js && node --check viewer/light_lab.js && node --check viewer/check_lesson8_browser.js && echo 'JavaScript syntax OK'
    $ python -c 'import math; print("low, cutoff, high (rad/tick):", *(round(x,9) for x in (math.tau/32, 2*math.asin(1/8), math.tau/16)))'
    runs/2026-12-25_explorer_lesson8_REGISTRATION.md: OK
    645779b1a2010eab7728a46823d470638be3a4753a2848a5940fa871f3a6d942  src/simtheory/contracts/lattice_em.py
    fdab4a5ac92a587e01c16c7d4bdec7dad003640c4d9959d51ecfb46fb310d690  viewer/stledger.js
    4a5cc09ddde528b5b5afd982a844cf77d5acf07434d186fa09541d7cc554557c  viewer/explorer.html
    4a5cc09ddde528b5b5afd982a844cf77d5acf07434d186fa09541d7cc554557c  viewer/explorer.html
    All checks passed!
    JavaScript syntax OK
    low, cutoff, high (rad/tick): 0.196349541 0.250655662 0.392699082
