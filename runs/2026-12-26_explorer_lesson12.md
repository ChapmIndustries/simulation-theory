# BE-1 | Do more ripples always beat faster?

One ripple took a little longer to repeat than a flat field. Two
ripples and three ripples each took less time. The amount of mobile
charge stayed the same in all four trials. What changed was where
the charge collected and how often the field rose and fell.

[Open Explorer](../viewer/explorer.html) · [Teacher guide](../docs/TEACHER_GUIDE_Explorer_v0.1.md) ·
[Lesson registration](2026-12-26_explorer_lesson12_REGISTRATION.md) ·
[XB-4 experiment](2026-12-26_walk_plasma4.md) ·
[Walk rule](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.2.md)

## Try it

Open the HTML file offline and choose **12. Walk waves**. Each
thumbnail shows the actual starting field. Pick one wave and predict
whether it takes longer or less time than the flat start. Reveal the
wave, then press **+1** twice. Site 8 has gained 0.02144 on the
density scale. Site 24 has lost 0.02144. One unit on that scale is
1/16,384 of a model charge. Zero means the site still has its
starting share of 9/64. A deficit leaves a positive density.

Press **Play**. The shape pulses in place. The white marks track one
site and the midpoint of its east link. Move the Site slider or tap
a curve to follow a different location. Change the wave number to try
another prediction. A flat start compares with one wave so there is
always a distinct reference. Every other start compares with flat.

With a flat start, every site receives exactly as much charge as it
sends. The field still reverses. The current can change direction
while the density at each site stays fixed. Use **Compare all four
periods** to check the original prediction. **Try question 37** opens
the three new questions on tab 13. The keys are D, B and A.

## Reproduction and scope

The registered predictions and checks below use the four fully
connected histories of the published XB-4 experiment. The earlier
measurements were known when this local registration was written.
This checks reproduction and behavior of the lesson. No student
learning outcomes were measured.

| Waves m | Timed peaks | Gaps | Mean gap in ticks | Shown | Relative to flat |
|---|---:|---:|---:|---:|---|
| 0 | 3 | 2 | 37.499979130 | 37.50 | Reference |
| 1 | 3 | 2 | 37.799956551 | 37.80 | Longer |
| 2 | 3 | 2 | 35.931893283 | 35.93 | Shorter |
| 3 | 4 | 3 | 28.960940977 | 28.96 | Shorter |

The table truncates the measured mean at nine decimal places.
The page rounds the exact fraction to hundredths. P₁ > P₀ > P₂ > P₃
and all four XB-4 restoration gates passed. A period describes the
time between repeats of the pattern. A pulse would have to move a
measured distance to establish a travel speed. The experiment has
only two or three measured gaps per case and a single diagonal
direction. The digits allow repeat checks on this finite model.

The timing code projects the field onto the initial shape, takes a
centered difference with a symmetric order-16 binomial filter, and
interpolates changes from positive to nonpositive slope. The field
itself can keep one sign. At m=3, site 0 stayed above zero for all
137 snapshots, yet the filter found four peaks of the pattern.
Neither the dispersion formula nor a fitted wave supplies plot data.

## Where the integers came from

1. The [generator](../tests/fixtures/generate_walk_waves_lab.py) checks
   both registrations. It calls the production
   [measure and observe functions](../experiments/walk_plasma4.py).
   The original measurements supply the outgoing x field and current.
   A second launch reads mobile density directly from the four channel
   weights in each Box. The two passes agreed on 548 state roots,
   548 field rows and 544 arrival current rows.
2. The [JavaScript module](../viewer/walk_waves_lab.js) starts with the
   carrier and the same integer launch constants. Each of 32 representatives
   stands for a diagonal r=(x−y) mod 32. Its adjacent senders have indices
   r−1 and r+1. The y link is the negative of the preceding x link. Curl
   and magnetic field vanish in this sector. This specialization applies
   only to the four selected histories.
3. With common denominator B, compute floor(2⁶² X/B),
   floor(2⁶²(ρ/B−9/64)) and floor(2⁶² J/B). The state is integer and
   the sample conversion floors negative values too. Each plotted unit
   corresponds to 2⁴⁸ sample counts. The page displays five decimal places
   and retains the exact signed sample for each readout.
4. Node matched **17,536 field, 17,536 density and 17,408 current**
   integers, four reduced period fractions, 80 raw site records and
   24 whole-slice digests. The latter use signed hex for B followed by
   X, V, J, ρ and the eight spinor components at each site, in order,
   as compact JSON plus LF. They are separate from the Python state roots.
   Local continuity, the phase and field updates, and the total mobile
   charge held exactly. Charge stayed uniform through tick 1. At tick 2
   each nonzero mode had both signs of density change. The flat run
   stayed uniform through tick 136.
5. The offline file embeds the two plotted arrays. It computes periods
   locally and can seek immediately. **Check this wave** passes only m
   into a background worker. It rebuilds every tick with BigInt, then
   the page compares all 8,768 returned samples for that run. Leaving
   the lab or changing modes stops outstanding work. The browser can
   still display the data if a local policy blocks workers.

## Local checks

**BE-1 PASS.** Local execution used CPython 3.12.16, Node 24.24.0,
Playwright 1.63.0 and headless Chromium 158.0.8127.0. The preinstalled
Chromium launcher had no binary. I used the packaged Chromium 158
executable with Playwright in scratch. The CI job uses Playwright’s
browser installation. These are local results.

- The generator verified both registration hashes before replay.
  The read-only run reproduced the fixture. The offline embedding
  check passed. In throwaway copies it refused a changed JS embed,
  changed quiz payload, one-unit sample error, noninteger density
  and a script end tag without rewriting the page. Refreshing a
  clean copy produced identical bytes.
- All 83 Node tests passed without skips, including six new full
  suite checks and 12 short numerical witnesses for lesson 12.
- The [mutation runner](../experiments/walk_waves_lab_mutants.py)
  killed 31 of 31 distinct single edits. The clean module passed all
  12 short witnesses. Every mutant loaded and completed the same
  suite. Each failed its designated assertion. No skip, timeout,
  exception from the model, stale copy or digest counted. The edits
  cover phase bins, channel routing, current, density, feedback,
  floor division, filtering, peak interpolation, ordering and display.
  A draft north-channel sum edit also tripped a range guard and was
  excluded. The final witness reverses that channel’s difference.
  The mutation stdout SHA-256 was
  269866643e92f87f5268f06a585c3a7ffa3a2ced99f9672bda10574f3db0062b.
- Chromium passed lessons 8 through 12 offline. The lesson 12
  [browser check](../viewer/check_lesson12_browser.js) tried both
  answers at every wave number and compared all 35,072 plotted
  vertices plus 1,096 cursor readings with Python. SVG coordinates
  allow 0.0001 viewBox unit for browser storage. Sample integers
  require exact equality. The check covered keyboard use, both
  sliders, graph clicks, playback boundaries, the 360-pixel layout,
  reset, leaving during play, stopping a replay and returning via the
  quiz. The m=3 worker matched 8,768 samples. There were no page
  errors or external requests.
- All 156 choices on 39 questions produced the intended score and
  explanation. The first alternating pass scored 19 of 39 and restart
  cleared all answers. During overlapping test runs the Python wrapper
  hit its 120-second quiz subprocess timeout. The other 47 cases
  passed. All six quiz tests passed separately in 37.40 seconds with
  the original timeout and assertions. A second run of the combined
  set passed all 48 tests in 70.83 seconds. The installed AnyIO plugin
  emitted a pytest deprecation warning.
- Ruff passed over src, tests, experiments and the embedder.

## Repeat from the repository root

Use Python 3.11 or newer, Node and Playwright with Chromium installed.
The first command is read-only. Omit its flag only for a deliberate
regeneration. Run the embedder without its flag to refresh the page.

    python3 tests/fixtures/generate_walk_waves_lab.py --check
    python3 viewer/embed_explorer.py --check
    node --test tests/*.test.js
    python3 experiments/walk_waves_lab_mutants.py
    for n in 8 9 10 11 12
    do
        node "viewer/check_lesson${n}_browser.js" || exit 1
    done
    node viewer/check_quiz_browser.js
    python3 -m pytest -q tests/test_explorer_quiz.py tests/test_explorer_light.py tests/test_walk_plasma4.py tests/test_walk_waves.py tests/test_wave_oracle.py
    ruff check src tests experiments viewer/embed_explorer.py

## Provenance

Brief 8437c89ee19085b954f6c43b6bc7fe2aa03603f6.
Code base cf13eee70c63ff080d4a11c98630e65344330bac.
The registration was written and its SHA-256 recorded before running
the model or tests. Read-only fixture regeneration matched byte for byte.

| File | Bytes | SHA-256 |
|---|---:|---|
| Lesson registration | 4,714 | bc7eb91a02e8939c3eb5a4542245c6dab6d66b92bb3c17f40963bad382974fb9 |
| Python fixture | 1,035,798 | 1620530b066747101d616ef8b58a1f2ed1aad3db1dcb5efe4f0d5d2cf6beeae3 |
| JS module | 5,484 | 02b5fc801012b846321bda03834a7fe386f5afce6f85171cc42e1a9aed4051aa |
| Offline page | 791,064 | b1cfe2d16efab2673937289e53616b8ebc6b46e598501671708c0b92c0d99a30 |

### Existing files edited

Before editing, a path and SHA-256 search found historical lesson
receipts and no executable whole-file pins on the ten files below.
All six pre-existing JS embeds, the XB-3 summary and all three earlier
quiz payloads match the base bytes. No prior registration, contract,
transcript or quiz source was edited. No hardware work was performed.

- viewer/explorer.html
- viewer/embed_explorer.py
- viewer/check_lesson8_browser.js
- viewer/check_lesson9_browser.js
- viewer/check_lesson10_browser.js
- viewer/check_lesson11_browser.js
- viewer/check_quiz_browser.js
- tests/test_explorer_quiz.py
- docs/TEACHER_GUIDE_Explorer_v0.1.md
- .github/workflows/tests.yml

The older lab checks now target quiz tab 13 and the new total where
applicable. CI checks regeneration, Node parity, the mutation matrix,
the lesson 12 browser run and the 39-question quiz.
