# ZE-1 | Where does the kick go?

**PASS, local verification on 2026-12-26.** At the first turn, the
packet loses 256 units of doubled x momentum. The free tag takes the
kick and enters cell 5. One tick later it turns the second packet.
The fixed body cannot reach that packet. Energy and both momentum
totals agree with their initial values at every registered tick.

[Open Explorer](../viewer/explorer.html) · [Registration](2026-12-26_explorer_lesson10_REGISTRATION.md) ·
[Mobile rule](../docs/contracts/CONTRACT_CoupledBlock_v0.4.md) ·
[Fixed support](../docs/contracts/CONTRACT_CoupledBlock_v0.3.md)

## Try it offline

Copy just the HTML file to an empty directory. Open it locally and
choose **Open recoil lab** or **10. Recoil**. Tick 2 pauses at contact.
Choose a cell, reveal the turn and use +1. At tick 4, toggle **Freeze
the body** to compare the two trajectories. Use **Add plasma** and
move the slider to tick 1 for a transfer in y. Open the energy details
for the exact starting total and the joint fingerprint. **New prediction**
resets this lab. **Try question 31** goes to the three new quiz items.

The frozen switch selects a separate v0.3 replay at the same time.
Its plus coin stays at cell 4 and its support accumulates impulse.
The free run uses v0.4. At the first turn, 256/(2 × 256) is half a
cell. Position 4½ belongs to cell 5 by the tie rule. After the second
turn the tag is at 5½ in cell 6, its doubled momentum is 512, and
its fuel is zero. Coasting takes it to 7½ in cell 8 at tick 6.
Fuel in G goes 1024 → 768 → 0 while kinetic energy goes 0 → 256 → 1024.

## How to read the chart

In each list the order is field, walkers, tag plus grains (or
support), plasma. Px and Py are doubled momenta. The final column
uses the displayed energy change since genesis in units of 2M.
Each row sums down those four accounts to Px=256, Py=0 and ΔH=0.
The comparison uses each model's own starting energy.

| Run | Tick | Tag cell | Px by account | Py by account | ΔH by account |
| --- | ---: | --- | --- | --- | --- |
| free | 2 | 4 | 0, 256, 0, 0 | 0, 0, 0, 0 | 0, 0, 0, 0 |
| free | 3 | 5 | 0, 0, 256, 0 | 0, 0, 0, 0 | 35184372088832, 0, -35184372088832, 0 |
| free | 4 | 6 | 0, -256, 512, 0 | 0, 0, 0, 0 | 43980465111040, 0, -43980465111040, 0 |
| frozen | 4 | 4 fixed | 0, 0, 256, 0 | 0, 0, 0, 0 | 70368744177664, -70368744177664, 0, 0 |
| free | 6 | 8 | -10752, -256, 11264, 0 | 0, 0, 0, 0 | 102804337197056, 0, -102804337197056, 0 |
| plasma | 1 | 4 | 0, 256, 0, 0 | 0, 0, 360, -360 | 0, 0, -1440, 1440 |
| plasma | 4 | 6 | 0, -256, 768, -256 | 0, 0, 1440, -1440 | 43980465111040, 0, -43980465133632, 22592 |
| frozenPlasma | 4 | 4 fixed | 0, 0, 512, -256 | 0, 0, 1440, -1440 | 70368744177664, -70368744177664, 0, 0 |

At tick 6 in free vacuum the field carries −10,752 in x. The tag carries
512 and the grains together carry 10,752. Adding the walkers' −256
leaves 256. The tag never receives a distant plasma impulse. At tick
1 with plasma, each of 45 grains takes +8 in y, balancing the carriers'
−360. The same amount goes into the v0.3 support in the fixed run.

The staggered field and plasma energy uses the contract's shadow formula.
The v0.4 walk has no independent energy term. Grains receive local work
and the tag converts internal energy to motion. The older model books
both walk work accounts and adds the carrier correction to plasma.
The chart divides the exact energy changes in 8G units by D=2^34
after checking divisibility. Small bars can be subpixel. Labels use
the full integers, and each column rescales about zero each tick.

## Evidence and scope

The brief at 3f079e7e5806d9d57c9b3c904bb3a618223df0fe specifies base
cc755983685a16f9915fa4a287f4bc52e915da79. The source files used locally
were checked against their GitHub blob IDs. AGENTS.md agreed at both
commits. The registration was written and hashed locally before
execution. It was held fixed throughout. There is no independent public
timestamp for this local registration.

- Registration SHA-256 `d3901a43729ccb13c2bcead7a5a5fbc78e912c04c70929a72d0f71c3b0ed68bc`.
- Fixture SHA-256 `770215d25f73aab076edcdbfcda88a03801439a7636a9167e5b1d5e0bc2a36e4` (87,083 bytes).
- Module SHA-256 `eb9bcaa2b511bf4e3f253be5a3e2767b69f06c1abd82a12e2900594f98717e3f`.
- Offline HTML SHA-256 `ab445d2af6b746cbbcf45c72c1e0ac3f43fdfafca7a2b3d14c821c7a21ac21ea`.

The Python generator calls RecoilBlock and ClosedBlock directly.
Node constructs its own starts and advances only its own prior state.
All 40 complete frames matched exactly, including both complex walks,
seven EM planes, links, EM and joint roots, selector and body words or
support accounts, origins, totals and chart rows. The fixture omits
unchanged grains relative to genesis by immutable ID. A grain's return
to its original state needs no entry. Roots always cover all grains.

| Case | Frames | Last tick | Last joint root |
| --- | ---: | ---: | --- |
| free | 7 | 6 | `96c6b2fb2625a0fbb13808f1ad2a1e2b00f6703309c0790aaa49ec56ca9ab49e` |
| frozen | 7 | 6 | `141a99c642d903b4dd07a76b77687cc5d5e2b4fab9c8235d5dce81269a6465c5` |
| plasma | 7 | 6 | `de4e21cd5c8599ce46273d3d9cf119bbee1c9f8f296914644e17877b17902938` |
| frozenPlasma | 7 | 6 | `ea8b33c87c36176f398d31d1b4b8c4d8b3ae4e09def334c7e3ad8c030ee8d719` |
| worked | 4 | 3 | `621bde9da19dec5d743e38bf5c58fa3c7a4709805be4a11bc4f22919c383ec26` |
| west | 4 | 3 | `a6e6b556a3565a5f1b936eb6108788bca0e3050cf649f757faeb71a3e7bb6d0b` |
| dense | 4 | 3 | `376716882e56459d615ca9571b66913a329bb80cb186ddef8d7404a3f1febe2e` |

The JS port is limited to the registered unmixed, zero-temporal-phase
lesson inputs. It uses WalkLab for link phases and edge currents and
LatticeEM for donor grants and the field step. Each site recovers actual
total current from its own Ampère update and adjacent faces. Local
checks cover continuity, kicks, work, Gauss and link curl. Box sums
are diagnostics and rejection checks only. Integer indexing and
serialization stay exact. Plot geometry uses ordinary display numbers.
The existing Python contracts and frozen records remain unchanged.

The worked example rejected a fourth step because a link would
require fractional E/4. The state before rejection stayed intact.
The west case kept the negative half tie in cell 0 before wrapping.
The dense case exercised directed seam phases and carrier transport.

**Additional check after registration.** The dense case has ample
donor stock. To test a shortage, repeat the plasma start with uniform
Ey=7M/4. Each donor requests two electrons and can give only one.
After one step Ey=7M/4−1 and each cell still has one electron.
The direct Python and JS joint roots both gave
`dfb5f8e6f0442b84beeb45773abafbf21c5f6e48b6cb9c60a1fee1b854eba01a`.
The Node plasma test includes that root and the work calculation.
This check is separate from the seven registered histories.

## Reproduction

Run from the repository root with Python 3.11+, Node, pytest and
Playwright with Chromium installed. The existing browser CI job installs
its own Playwright and browser. The local run used Python 3.12.16,
Node v24.24.0, Playwright 1.62.1 and headless Chromium 152.0.7977.0.
The default local browser binary was absent. A temporary Chromium
installation supplied the browser through PLAYWRIGHT_BROWSERS_PATH.

    python tests/fixtures/generate_recoil_lab.py --check
    python viewer/embed_explorer.py --check
    node --test tests/recoil_lab.test.js
    python experiments/recoil_lab_mutants.py
    node viewer/check_lesson10_browser.js
    node viewer/check_quiz_browser.js

Regenerate only after reviewing an intended source change. Omit
`--check` for the fixture generator or the embedder to write the output.
A scratch test rejected stale copies of each quiz source and the recoil
module without changing the HTML. Re-embedding clean sources was
byte-identical. The original quiz file and its embedded payload stayed
byte-identical to base. The added questions use key B, D, C.

Node passed all 17 lesson tests. The full local set passed 51/51 with
zero skips including earlier walk and electromagnetic tests. The browser
checked 28 distinct lab frames and six repeat inspections, for 34 views
and 408 signed bars. It compared positions, actual bar geometry, values
and displayed joint roots to the Python observations. It also covered
both prediction outcomes, pause, reset, keyboard control and 360 px
width. The first browser harness counted 33 views in its closing
assertion. The extra inspection after replay made 34. Correcting the
harness count left the model, fixture and registered gates unchanged.
The narrow layout was adjusted to align columns for long numbers.

    {"offline":true,"requests":1,"errors":[],"frames":34,"bars":408,"predictions":true,"narrow":true,"navigation":true,"keyboard":true,"reset":true}
    {"ok":true,"questions":33,"choicesChecked":132,"score":"Score 16 of 33 answered (33 questions)","after":"Score 0 of 0 answered (33 questions)","errs":[]}

The following additional commands passed locally. The Python selection
passed 37 tests with one installed anyio plugin deprecation warning.
The CI file retains the earlier jobs and adds the new checks. This
handoff records local results only. Hosted CI and the relay's rerun
are pending. No hardware submission or learner study was performed.

    python tests/fixtures/generate_lattice_em.py --check
    python tests/fixtures/generate_walk_lab.py --check
    node --test tests/lattice_em.test.js tests/walk_lab.test.js tests/recoil_lab.test.js
    node viewer/check_lesson7_browser.js
    node viewer/check_lesson8_browser.js
    node viewer/check_lesson9_browser.js
    python -m pytest -q tests/test_recoiling_walker.py tests/test_recoiling_walker_oracle.py tests/test_explorer_light.py tests/test_explorer_quiz.py tests/test_js_viewer.py::test_explorer_page_script_parses_and_uses_only_exported_ledger_functions
    ruff check --no-cache tests/fixtures/generate_recoil_lab.py viewer/embed_explorer.py experiments/recoil_lab_mutants.py tests/test_explorer_quiz.py

## Actual single-edit runs

Each isolated module had to load and run the same 16 behavioral tests
as the pristine copy. The source-embedding test stays outside this
matrix. A named assertion had to catch each change. No syntax errors,
runtime guards, missing tests or skips counted. No survivors.

    PASS pristine | 16 behavioral tests | SHA-256 eb9bcaa2b511bf4e3f253be5a3e2767b69f06c1abd82a12e2900594f98717e3f
    KILL M01 fixed contact site | ZE contact and coast | ERR_ASSERTION | SHA-256 84c64ff450160902be4f3af87bb7670d793a7d0ec1a42a75c95d0690b8d9b125
    KILL M02 retain selector | ZE contact and coast | ERR_ASSERTION | SHA-256 1e5eab3e76b429b667634a5e7df46db73bffd05f68974c5949a2716432026faa
    KILL M03 wrong west sign | ZE west seam | ERR_ASSERTION | SHA-256 54743a0c63477de59dc67fcc0f1be98f3585849534d1e115ea470b7f82301321
    KILL M04 reverse hop | ZE drift and refund | ERR_ASSERTION | SHA-256 6584e35d613eff2b72e4c84510433fc95bffd2b08e8ef5fac087d4ae63f0440c
    KILL M05 forget remainder | ZE drift and refund | ERR_ASSERTION | SHA-256 b73a8f47e3d0da9a14bf4827d782b6dcf17c270121e4f9a332037497d6a542bb
    KILL M06 extra tag fuel | ZE worked reversal and rejection | ERR_ASSERTION | SHA-256 d19c82624505ab897c2ebb993d42af248ef9ca18f90853b662a0553f7a86e4bf
    KILL M07 allow fuel debt | ZE body rejection | ERR_ASSERTION | SHA-256 cf35592fc98a42c244ca6d1648cf976c161363345137d8257665389a3e4b57c8
    KILL M08 permit x overspeed | ZE body rejection | ERR_ASSERTION | SHA-256 d0a3ce5a0a83af3b1ce631b158dcfe0c0b8b4bfb5188015b0c23fedaa5c31f1d
    KILL M09 permit y overspeed | ZE body rejection | ERR_ASSERTION | SHA-256 c77eee279b7ee12508b30016d94bea5818c91c738b8c268d109359fed767bb46
    KILL M10 pay last grain | ZE local recipients | ERR_ASSERTION | SHA-256 d86cd5b73532875cb55623fb8819375224698c3aaf6d5f403b8690ee44e57969
    KILL M11 unsigned phase | ZE dense transport | ERR_ASSERTION | SHA-256 73bc7d10c9a4d9d3f6a5652dd6cd562775375caa9f8c70fa8fa6e42fff71c23f
    KILL M12 forward south phase | ZE dense transport | ERR_ASSERTION | SHA-256 046a13fe5415b17eb3a047bb1f2bccfe3d0267c39c8bc8a697e97964bd106a12
    KILL M13 reverse plasma bias | ZE plasma transfer | ERR_ASSERTION | SHA-256 ee310b9258e7746545b726f8d9662bc4348a3486ff84166601d0ccb4064113c1
    KILL M14 wrong frozen species | ZE parity frozen | ERR_ASSERTION | SHA-256 f2de525f54afbef02c093f965b3cfd37883b04a361b39e58ec798db626e87636
    KILL M15 omit support Px | ZE contact and coast | ERR_ASSERTION | SHA-256 754268c9103a58a92c0f7e7ad1b99f726190080359e3e94765cad17fc190109e
    KILL M16 reverse chart Py | ZE plasma transfer | ERR_ASSERTION | SHA-256 f1ce09066bfd94eab4f310c0ae27981618cf1ad983fa48c4828d8133cbeb692b
    KILL M17 absolute energy | ZE parity free | ERR_ASSERTION | SHA-256 c3eb7cb564546a6af90392eb923d4e3ea4e5146c47b30b3ccf851fbf12be36fa
    KILL M18 drop subcell coordinates | ZE parity worked | ERR_ASSERTION | SHA-256 c73f6219dfe44103a6d681a5ce1e0c3967ca31de0317fbf643118db955b0a2fe
    PASS 18/18 distinct mutants killed
