# YE-1 | The walker that changes its own odds

**PASS.** Switching on feedback changed which of two detectors had the
larger share. East went from 9/50 to 1/50. North went from 1/50 to 9/50.
The other 40/50 stayed elsewhere. The offline lesson asks for a prediction
before showing each result. Its second experiment lets the reader follow a
magnetic signal from a turning charge, one row at a time.

[Open the Explorer](../viewer/explorer.html) ·
[Pre-run plan](2026-12-26_explorer_lesson9_REGISTRATION.md) ·
[CoupledBlock v0.2](../docs/contracts/CONTRACT_CoupledBlock_v0.2.md) ·
[CoupledBlock v0.3](../docs/contracts/CONTRACT_CoupledBlock_v0.3.md)

## What changed the odds

Choose **Open walk lab** or **9. Walker feedback**. Pick east or north,
reveal, try the other mode, then select **2 Back** and switch modes.
The starting wave, phase charge and turns stay the same. The one-way
walker reads the field with q=+1 and injects no current (K=0). In the
two-way run K=8. A stationary background balances its initial charge.

| Mode | West and south link E at tick 1 | Return amplitudes at tick 2 | East and north weights at tick 3 | B at origin at tick 4 |
| --- | --- | --- | --- | --- |
| One-way | 0, 0 | 2, 1 | 9/50, 1/50 | 0 |
| Two-way | 32, 8 | 2, −1 | 1/50, 9/50 | −11 |

An outgoing current enters Ampère’s law now. The updated electric field
changes the next hop through −E/4 quarter turns. For 32 this gives two
full turns. For 8 it gives a half turn, reversing the sign of one
amplitude. The mixer sends the sum east and the difference north.
Squaring them gives the weights. The denominator doubles from 25 to 50
when the mixer doubles the raw norm. The per-unit charge halves.
Both the vacuum shown in the page and the full-density plasma check
gave the table exactly. These are position probabilities over the whole
grid. No random detection was sampled.

## Which front is shown

Select **2. Radiation front**, then **Turn −**. This uses the original
[XA-1](2026-12-25_closed_system.md) 33 × 33 torus with K=4^12. Two
oppositely charged packets start together at (13,16). The negative
packet reverses at (16,16) on the step from tick 3 to 4. On tick 4
Ex is −16,777,216 on both flanking links. Two columns of probes see the
same first arrivals. The page highlights x=16. The checks use x=15 too.

| Stored tick | North row | Turn −, B | Turn +, B | Both straight, B |
| ---: | ---: | ---: | ---: | ---: |
| 12 | 23 | 256 | −256 | 0 |
| 13 | 24 | 64 | −64 | 0 |
| 14 | 25 | 16 | −16 | 0 |
| 15 | 26 | 4 | −4 | 0 |
| 16 | 27 | 1 | −1 | 0 |

These are the **last five** of twelve first arrivals. With the turning
sign s and d = 0 through 11, the first north B at row 16+d is
−sK/4^(d+1) on tick 5+d. The tests also checked all earlier zeros, the
opposite sign on the south face and the opposite electric value one row
ahead in the north. B is stored on the staggered half-step slice.
Straight motion leaves both sources active and their currents cancel.
The slider stops at 16. An additional exact step rejected the terminal
nondivisible E, leaving the frozen parent intact.

Each reading follows a new probe. They give no decay rate at a fixed
point. The [WA-1](2026-12-25_walk_backreaction.md) single eastbound
packet happens to give the same five magnitudes on different ticks.
The viewer uses a two-packet turn for this panel. The walk is prescribed,
the field is classical and the results describe a lattice toy. The page
makes no claim to simulate real quantum electrodynamics or to measure
how much a reader learns.

## Reproduction and provenance

Read the YE brief at fb7433d and fetched the relevant source subset at
656009b4ee4cd12c35842ea6a2c74425df415f97. Checked Git blob identities.
The local registration was hashed and recorded in the task conversation
before running the contracts, generating fixtures or trying the JS.
The earlier predictions were already public. This is a reproduction.
A draft count was corrected before execution to include the one-step
precision witness. No post-run changes to the registration or gates.
The SHA-256 of the frozen file is
`d5be06ed45fb1265c6481e75b73a42e1abf27fe8584bb019fe9e4acf4cdf71dd`.

From the repository root, with Python 3.11+ and a current Node release,
run the following. The first two commands are the new parity step in
`javascript-implementation`. No Python packages are needed for generation.

    python3 tests/fixtures/generate_walk_lab.py --check
    node --test tests/walk_lab.test.js
    python3 experiments/walk_lab_mutants.py
    python3 tests/fixtures/generate_lattice_em.py --check
    node --test

The [fixture generator](../tests/fixtures/generate_walk_lab.py) checks the
plan digest. Omit `--check` to regenerate after reviewing any reference
changes. After editing a viewer module, run `python3 viewer/embed_explorer.py`.
That command reproduced the page byte for byte. A reader can copy just
`viewer/explorer.html` and open it locally. The data file is only for tests.

The [JS module](../viewer/walk_lab.js) implements the zero-temporal-gauge
schedules above. It builds its own starts, applies local coins and oriented
hops, gathers currents from arrivals, and passes them to the existing
[EM step](../viewer/lattice_em.js). The complete electric sum uses wide
integers before signed storage checks. Each stage uses the site and incident
neighbours. The norm and audit reductions never choose a move. Presentation
math such as pixel radii and logarithmic colours cannot feed the rule.
Python also validates the v0.3 exchange accounts. JS covers the lesson
dynamics only and does not encode the joint ledger root or those accounts.

| Exact comparison | Histories | Transitions | Snapshots with starts |
| --- | ---: | ---: | ---: |
| Strips, two densities and two source settings | 4 | 16 | 20 |
| Two mobile signs, both turns and a straight control | 3 | 48 | 51 |
| Complex reverse hops across a 3 × 4 seam | 1 | 1 | 2 |
| Total | 8 | 65 | 73 |

All 73 canonical EM roots and every compared integer matched. Each
[Node trajectory](../tests/walk_lab.test.js) used its own preceding frozen
JS state. The tests expanded sparse decimal index/value pairs with implicit
zeros, x fastest. The comparison covered 56,063 site snapshots, seven EM
planes, two links, background, tick, units, all four complex channels per
walk, q, n0, mixes, signed scale and weight. Norm and joint Gauss errors
were zero. The precision witness sent −134217729i west and −1 south on
arrival, with Ex=72057595111669764 and Ey=4 on the seams. Converting the
squared weight to a JS Number loses a bit here.

Regeneration and read-only checking gave 145,088 bytes for
`tests/fixtures/walk_lab.json`, SHA-256
`526086413a2b6e3c8e1e665683e55199671553448f299f7fec17ab9c9d17a96d`.
In a scratch copy changing B at tick 16, index 907, from 1 to 2 failed
both the read-only check and the exact Node comparison. The checker left
the damaged copy untouched. A one-space change to the embedded walk
failed the source check. Changing the plan in scratch blocked generation.

## Browser and regression evidence

The existing `explorer-browser` job supplies Playwright and Chromium.
Run the browser checks with those installed. The last line uses pytest.

    node viewer/check_lesson9_browser.js
    node viewer/check_lesson8_browser.js
    node viewer/check_lesson7_browser.js
    node viewer/check_quiz_browser.js
    PYTHONPATH=src python3 experiments/walk_backreaction.py
    PYTHONPATH=src python3 experiments/closed_system.py
    python3 -m pytest -q tests/test_backreaction.py tests/test_backreaction_oracle.py tests/test_closed_system.py tests/test_closed_system_oracle.py tests/test_explorer_light.py tests/test_explorer_quiz.py

Local tool versions were Python 3.12.16, pytest 9.2.0, Node v24.24.0,
Playwright 1.62.1 and Chromium 158.0.8127.0. The local runner used a
temporary Chromium binary from @sparticuz/chromium. CI retains its own
Playwright install and Node 22 browser configuration. These were local
runs. No hosted CI or quantum hardware job was submitted.

- The new [smoke check](../viewer/check_lesson9_browser.js) copied only
  the HTML into an empty directory. Chromium made one file request and
  no external requests. There were zero page or console errors. The test
  checked hidden answers, a wrong and a correct prediction, keyboard
  reveal, both modes, field colours, sample locations, sign reversal,
  straight control, reset, paused light lab, quiz score and gas history.
  Desktop and 360 px checks passed. A further layout sweep of prediction,
  reveal and front at 15 widths from 320 to 2048 px found no overflow.
- The quiz moved from tab 9 to tab 10. Its data, answer key and scoring
  are unchanged. The quiz browser check exercised all 120 choices,
  scored 15 of 30 on the first pass, and reset to zero. Lessons 7 and 8
  passed their browser checks. Older documents referring to the quiz as
  tab 9 describe the previous layout.
- All 19 new and 15 existing Node tests passed with no skips. The
  focused Python suites passed 123 contract and 12 Explorer tests.
  Ruff passed on the touched Python files. The earlier EM mutation
  harness still killed all 16 of its edits.
- The untouched WA-1 runner replayed 20 histories and 88 blocks. Its
  stdout SHA-256 was
  `117391df6d7d301df9d8e5dc0f54161ed186ee7020aa5307660d13d71f28cda5`.
  XA-1 replayed four histories and 49 transitions. Its stdout SHA-256 was
  `56c66f2e43b9ab0eeb24fb28ba4a2e7c26f934f1bed7af8e984b5d6fea5e83e9`.

## Deliberate edits

The [runner](../experiments/walk_lab_mutants.py) used a fresh directory
for every source edit. It mirrored each changed module into the offline
page, so the equality test could not kill an edit. It required the same
complete TAP test list, exit status 1 and ERR_ASSERTION inside the named
test. No survivors, skips or timeouts. The transcript gives each edited
module’s SHA-256.

    PASS pristine control | 19 tests | viewer/walk_lab.js SHA-256 22170d3480b148278095b981a1a1f984c5f383af646ee1879a6956f34588705d
    KILL M01 west phase | oriented seams | ERR_ASSERTION | SHA-256 64532173206d7127a95b784b773c346bdd26a5f1c688b9128c5d1cc4511df47e
    KILL M02 south phase | oriented seams | ERR_ASSERTION | SHA-256 dde99da30bded7e47456809948b908809165f7d487d71f88d6d90c059339d2d1
    KILL M03 south destination | oriented seams | ERR_ASSERTION | SHA-256 e0ecdb386667f46845d96d39fdc4ed3b3feef18d9ccdba6414c16f1302c294de
    KILL M04 link sign | link lag | ERR_ASSERTION | SHA-256 e385e805608f79ebc4eeb40d4ac7f9397a0481d87a20241cc11e4977e8359b12
    KILL M05 truncate link | link lag | ERR_ASSERTION | SHA-256 fd7d34102fc1c99a5a49d5361e85946caec585d1d26647c710d2aebecc7bcab5
    KILL M06 stale phase | detector swap | ERR_ASSERTION | SHA-256 5c60a0a6aa7d6002e79d14f9738da417240857c3d8dc20ae723cd9bec965e608
    KILL M07 reverse x current | edge currents | ERR_ASSERTION | SHA-256 8903456d813854a20f5803842f63f350e0be4d3c7f4107748d6ce0955cf53ddd
    KILL M08 north endpoint | edge currents | ERR_ASSERTION | SHA-256 b7f2f2fedd75820dcd59c5f48e30feb8af4f8141604dc0192ad4580fd2bdce11
    KILL M09 narrow square | edge currents | ERR_ASSERTION | SHA-256 389d54fe7c85ad6dfaa5f68481c319b7e6ca713d080926f56f3049e1132433f3
    KILL M10 skip second pair | mix and scale | ERR_ASSERTION | SHA-256 1017f073d02845bc956ba974cf96fd344339ad33b3d56f5c9d6a27dc189f049b
    KILL M11 imaginary difference | mix and scale | ERR_ASSERTION | SHA-256 2b8a4f85585fdfdd6ef8475d2ff25b5d64eff300380c17ebf65fccbbd5709cc0
    KILL M12 pre-mix charge | mix and scale | ERR_ASSERTION | SHA-256 40e79a7d89d4b922212a4ffaf2cd74459f4ad2208c5daa852c1b6fae5cb1e11c
    KILL M13 late reversal | strip reversal | ERR_ASSERTION | SHA-256 11c16a8ba9fa38df441ecf719f24b20d631e587f1e42ae102cbd49c42cf2cfac
    KILL M14 shift turn | turn routing | ERR_ASSERTION | SHA-256 67de75c6717bc78ec0c3b55f00e7aa283c8e583b7ff2f7b717390f996c50d368
    KILL M15 unsigned charge | signed scale | ERR_ASSERTION | SHA-256 d4f3a41193b28f1c511d703d3955f845007b1b115a450fc72abb2f040ab51704
    KILL M16 packet strength | first arrivals | ERR_ASSERTION | SHA-256 6d786f350ea578f9b9c615357e587a8058b0e10c3d91d14082b4d927af0a281f
    PASS 16/16 distinct mutants killed
