# RM-10 | What changed in the hydrogen–oxygen box?

SB · 2026-12-29 · base ffaf685384243d64abda939d0622c4246b387886
[Registration](2026-12-29_reactive_md_rm10_REGISTRATION.md) SHA-256
`5594b1590510d049596cdee714c892a4408d90abe724a19386505ddc5f40a15f`
[Contract and checked references](../docs/contracts/CONTRACT_ReactiveMD_v0.7.md) · [`archived: src/simtheory/contracts/reactive_md_v07.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/reactive_md_v07.py) · [Driver](../experiments/reactive_md_rm10.py) · [Molecular checks](../src/simtheory/rm10_minima.py)

**RM-10 FAIL.** M PASS for calibration, B PASS for the two paired box runs and P FAIL for the count forecast. Over the second half of Ignited, mean H2O was 6.828125 in both versions. Mean HO2 rose from 12.875 to 14. Fresh showed no H2O or HO2 at any sample. Hold quantitative kinetic claims pending a remedy for secondary OO minima outside the strict census.

## What the comparison measures

Each version used 256 H and 128 O in a periodic cube 24 Å on a side.
Fresh began as 128 H2 and 64 O2. Ignited began from the same hot v0.6
preparation for both versions. After 3,072 closed blocks the shared
snapshot held 112 H, 26 O, 59 H2, 37 O2, 9 OH, 2 H2O, 6 HO2 and
2 H2O2, plus three H and one O in other graphs. Initial water in that
comparison was already present. The preparation state root was
`6ca3f0f6578c9d4b34ad71b7bef069ffe40a099048276a78e09fb845dbe64b78`.
The checkpoint SHA-256 was
`43b87b3d5f19e7a257b282bace6cef1dd48180486a0b3ea84761911519e80765`.

The two arms in each comparison started with identical positions and
synchronized momenta. They then had 2,048 original intervals each,
eight fine phases per interval. The heat bath refreshed all velocities
at entry and at 64-block boundaries through 1,984. Each redraw used
the same counter, species and zero kick across versions. For the integer
draw p, staggered R = 16p − J gives identical R + J at a refresh, while
the cross energy still includes the actual force. The reference changes
only by the opposite of heat posted, preserving the cumulative error.
Each heat transfer uses pre minus post gas energy. Positive heat means
the bath gained energy. The recoil ledger stores momentum lost by gas.

We counted complete components using the same strict graph test for both
versions. When a sample coincided with a refresh, we sampled first. Samples are every 16th block,
128 per trajectory. The last 64 samples span blocks 1,040–2,048.
The target is 1,500 K. Actual synchronized temperatures fluctuate,
especially after the hot preparation. Quarter sums and exact numerators
appear in the handoff. Consecutive frames within an arm are correlated.
The treatment combines water and oxygen corrections. A difference cannot
be assigned to either one separately.

## P | Changes in complete molecules per box

| Last 64 samples | v0.6 | v0.7 | Difference | Registered range | Result |
|---|---:|---:|---:|---:|---:|
| Fresh H2O | 0 | 0 | 0 | -1 to +1 | PASS |
| Fresh HO2 | 0 | 0 | 0 | -1 to +1 | PASS |
| Fresh H2O2 | 0 | 0 | 0 | — | descriptive |
| Ignited H2O | 6.828125 | 6.828125 | 0 | +1 to +10 | FAIL |
| Ignited HO2 | 12.875 | 14 | 1.125 | -8 to -1 | FAIL |
| Ignited H2O2 | 2.609375 | 3 | 0.390625 | — | descriptive |

The point predictions in Ignited were +4 H2O and −3 HO2. Fresh required both changes within one molecule of zero. H2O2 was descriptive. The signed predictions were kept exactly as registered. A strict count records connectivity only at the observation time. Both ignited arms ended with seven waters and fourteen HO2 groups. The quarter means show why endpoint counts alone would miss the HO2 difference. The mean water gain over all samples was 19/128, entirely in the first half. Each reported comparison uses one paired seed.

| Arm and species | Q1 | Q2 | Q3 | Q4 | All 128 | Endpoint |
|---|---:|---:|---:|---:|---:|---:|
| Fresh v0.6 H2O | 0 | 0 | 0 | 0 | 0 | 0 |
| Fresh v0.6 HO2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fresh v0.6 H2O2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fresh v0.7 H2O | 0 | 0 | 0 | 0 | 0 | 0 |
| Fresh v0.7 HO2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fresh v0.7 H2O2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Ignited v0.6 H2O | 5.34375 | 5.90625 | 6.65625 | 7 | 6.226562 | 7 |
| Ignited v0.6 HO2 | 12.25 | 13.21875 | 12.875 | 12.875 | 12.804688 | 14 |
| Ignited v0.6 H2O2 | 2.75 | 2.4375 | 2.65625 | 2.5625 | 2.601562 | 3 |
| Ignited v0.7 H2O | 5.65625 | 6.1875 | 6.65625 | 7 | 6.375 | 7 |
| Ignited v0.7 HO2 | 12.21875 | 14.03125 | 14 | 14 | 13.5625 | 14 |
| Ignited v0.7 H2O2 | 2.71875 | 2.875 | 3 | 3 | 2.898438 | 3 |

## B | Temperature and admission

| Arm | Mean K | Min K | Max K | Heat to bath (eV) | Peak error (eV) | Coast assignments | Temperature |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fresh v0.6 | 1507.97 | 1353.53 | 1622.45 | -10.919338 | 4.49450161e-05 | 0 | PASS |
| Fresh v0.7 | 1507.97 | 1353.53 | 1622.45 | -10.922152 | 4.49450161e-05 | 0 | PASS |
| Ignited v0.6 | 1596.93 | 1387.32 | 2917.65 | +174.785286 | 0.00118120721 | 91916 | PASS |
| Ignited v0.7 | 1610.30 | 1393.73 | 3140.17 | +184.547107 | 0.00165068587 | 93940 | PASS |

All 8,192 comparison blocks and 65,536 fine increments completed. Every block used nine samples for admission and checked the cross-work identity. The absolute band was 0.1 eV relative to the heat-corrected genesis and temperature gate 1350–1650 K for the full mean in each arm. The peak reports the maximum absolute error in that corrected energy. A positive excursion need not imply a secular drift. No temperature condition was imposed on individual frames. A coast assignment counts one atom on the count-one schedule for one block.

### Exact replay identifiers

Each row includes the final state, the rolling SHA-256 of successive raw posting roots with each intermediate refreshed state root appended at the refresh, and SHA-256 of ordered count bytes followed by the signed kinetic numerator for each sample. Counts follow the order H, O, H2, O2, OH, H2O, HO2, H2O2, residual H atoms, residual O atoms. The integer energy denominator is 77366530088853397535981568.

**Fresh v0.6**

    state    051c5a925e9116bcf742d8e40f1991ca023b3914396d4f42076d3cf37f0b9c43
    postings 978645dee5ce3dec209783f57efe691e79840865e5dc67361aa8dc9ed05cc68a
    samples  01f88866ce4d816f1a46a1ea3421a907561bc947db4e2b3adc9d02e2371902a7

**Fresh v0.7**

    state    06c1f4202356d38716d02eb429a3b6d914b3a225c21cc9a2a20bc80e0b6b78d0
    postings 3d2201b62594b09a39174e08c72710070c7a53817a312f72669045641530abbe
    samples  07b09b18e09d87182fb092636f0f754283869f4ad530f807d0f806f10212f3ce

**Ignited v0.6**

    state    bf5f51a9b66d5f9f42e7855d16d7cf543752d8edf83ba5e9e7422881c91f71bd
    postings 82fbd26afe8f36a42e195da372395e07baad0c4c0c43d158623fb38653e16524
    samples  066fa40b425624c7b71c63919488bcf746b0c66da66a0ee356f21712d6ef0f77

**Ignited v0.7**

    state    8d598e7b447172b99d6481250fe37924d94ca51a4532373bb847b8eee7267f94
    postings c828feaec3649a954541f78a68e1e49f1114b334094aa2d360ce27ba62df1899
    samples  badde67a476363c0cb41b4271cbe73bc69f4270fbd8a29efbd35d302cb785d56

Preparation plus four arms used 1405.48 process CPU seconds by internal clocks. Through the independent scoring check, logged subprocesses including tests and diagnostics used 1501.0 CPU seconds (0.417 CPU-hours). Packaging and file transfers are separate. The budget was approximately 2.5 CPU-hours. No per-arm CPU stop fired.

## M | Isolated calibration passed

Both offset starts converged for all six species. Each retained the
intended chain and passed the centered positive-definiteness test using
integer energy differences. Both hands of peroxide agreed after reflection.
Every reported distance and angle was remeasured after lattice rounding.
Forces and the potential use integers. The search uses floating-point
trigonometry to propose off-ledger geometries. Successive search grids
include the target coordinates. This is a local consistency test with
fitted values, with no protection against distinct wells elsewhere.

| Species | Minimized geometry, Å and degrees | Model atomization (eV) | Reference (eV) |
|---|---|---:|---:|
| H2 | 0.741440 | 4.744600 | 4.748266 |
| OH | 0.969660 | 4.621000 | 4.640529 |
| O2 | 1.207520 | 5.213000 | 5.214347 |
| H2O | 0.957850 twice, 104.5000 | 10.087200 | 10.087305 |
| HO2 | OH 0.971000, OO 1.331000, 104.2900 | 7.580000 | 7.579929 |
| H2O2 | OH 0.962000 twice, OO 1.451800, 100.0000 twice, absolute torsion 113.7000 | 11.645000 | 11.644558 |

| Dissociation | Model De (eV) | Reference De (eV) | Signed error (eV) |
|---|---:|---:|---:|
| H2 → H + H | 4.744600 | 4.748266 | −0.003666 |
| OH → O + H | 4.621000 | 4.640529 | −0.019529 |
| O2 → O + O | 5.213000 | 5.214347 | −0.001347 |
| H2O → H + OH | 5.466200 | 5.446776 | +0.019424 |
| HO2 → H + O2 | 2.367000 | 2.365582 | +0.001418 |
| HO2 → OH + O | 2.959000 | 2.939400 | +0.019600 |
| H2O2 → OH + OH | 2.403000 | 2.363499 | +0.039501 |
| H2O2 → H + HO2 | 4.065000 | 4.064628 | +0.000372 |

The largest absolute errors were 0.039501 eV, 0.000151 Å rounded up
and 0.0224° for a bend. Torsion error was below 0.000001°. The much
smaller atomization error of H2O2 cannot fix the inherited OH error
twice in the 2 OH channel. De here removes zero-point energy from
0 K thermochemical thresholds. Adding the same ZPE difference back
is a change of convention, with no independent predictive content.

## Unregistered checks and limitations

**An incorrect prior.** I forecast fewer HOO groups partly because
I expected weaker capture of H by O2. A subsequent v0.6 distance
minimization with open 120° HOO angles and 150° peroxide torsion
contradicted that premise (handoff command 058). Its O-saturated OH
order was 0.675397. The isolated open HO2 geometry gave H–OO De
2.107923 eV, so the fitted v0.7 value is about 0.259 eV higher.
HO–OH rose from 0.186846 to 2.403 eV for this comparison. Water
atomization rose from 9.242 to 10.0872 eV. A 1° HOO perturbation
changed the old open structure's energy by less than 10^−15 eV.
The new law changes both well depth and angular freedom. This
diagnostic does not replace the signed forecast.

**A second basin outside the bond census.** I stretched one bond at
a time from each fitted structure out to 2.6 Å at 0.001 Å spacing,
leaving the other coordinates fixed (049). No lower point appeared
along those four cuts. On OO stretch the HO2 energy fell by about
0.070 eV from 1.766 to 1.790 Å. H2O2 fell by about 0.441 eV from
1.757 to 1.796 Å. These are cuts through the model, not measured
barriers. Tiny oscillations beyond cutoff reflect rounding of the
translated fragment. A second local search from 1.790 Å (053) with
all internal coordinates free and an independent Hessian evaluation
found positive curvature at both secondary minima.

| Structure | OO (Å) | Energy above primary (eV) | Strict graph there |
|---|---:|---:|---|
| HO2 | 1.790079 | 2.160211 | OH and O |
| H2O2 | 1.795689 | 1.599969 | OH and OH |

At these distances the OO switch remains active, but OO exceeds the
1.60 Å census cut. The OH order recovers toward one as the OO weight
drops. The emerging pair attraction competes with the fading OO
correction. The census could miss bound configurations. This calculation
does not measure how often the simulated gas visited either basin.
Keep this proposal experimental. Before interpreting kinetics, test
a separate interpolation in which the complete isolated fragment
energies blend consistently, with preregistered relaxed OO scans and
a residence-time diagnostic outside the strict bond cut.

**Curvature and torsion.** A Cartesian finite-difference calculation
(056) used masses M/1024 amu and steps 2^−13, 2^−14 and 2^−15 Å.
All three grids gave the same sorted internal wavenumbers to 0.001 cm⁻¹.
The comparison uses [Burgess Table 12](https://nvlpubs.nist.gov/nistpubs/jres/121/jres.121.005.pdf#page=15)
harmonic entries, including computed peroxide entries. These differ
from the reference set in RM-6. Sorted comparisons do not assign modes.

| Species | Model (cm⁻¹) | Reference (cm⁻¹) | Largest absolute relative error |
|---|---|---|---:|
| H2O | 1649.5, 3832.9, 3944.2 | 1648.5, 3832.2, 3942.5 | 0.060% |
| HO2 | 1030.6, 1216.7, 3745.3 | 1116, 1431, 3663 | 14.97% |
| H2O2 | 328.5, 940.3, 1117.5, 1218.8, 3744.8, 3745.5 | 380, 915, 1331, 1448, 3800, 3800 | 16.04% |

The fixed-geometry cis and trans elevations were about 1585 and
288 cm⁻¹. [Halpern and Glendening, DOI 10.1063/1.1756858](https://pubmed.ncbi.nlm.nih.gov/15260545/)
give 2495 and 364 cm⁻¹ along calculated intrinsic reaction paths.
These are different protocols. Even the rigid heights are low.
The model has no spin transitions, long-range attraction beyond
cutoff, quantum tunneling or verified transition-state barriers.
It cannot support a physical ignition time or equilibrium yield.

## Verification

The v0.7 tests passed 27/27. The ten test modules listed below passed
244/244 in the final combined run. Ruff and mypy passed all four
delivered Python files. The initial regression run passed 238 tests
before six additional coverage cases were added. All 22 single mutants
were killed. Each fresh process replaced exactly one expression in
memory, compiled successfully, collected the targeted test and returned
pytest exit 1 with a named behavioral failure. Commands 021–042 include
each replacement and raw test output.

| Commands | Detected changes |
|---|---|
| 021–027 | Radical length, peroxide depth, missing twist, missing OO replacement, missing bend, lost screening, reversed arm |
| 028–033 | Lost blockers, disabled water energy, halved water kick, radial-only axis, missing OH impulse, frozen switch |
| 034–038 | Wrong stagger, forced fine, omitted coasting energy, endpoint-only band, missed mixed contact |
| 039–042 | Unbound bounds, child-only replay, inverse half-kick, skipped genesis equality |

As a separate check (062), a complete graph evaluation on the 384-atom
ignited start used 247 geometric candidates and 1,482 signed energy
evaluations. All kicks agreed with the local implementation, as did
the energy and graph. The water correction contributed −3.428253 eV
and the OO terms +6.828133 eV on that frame. The first block in each
arm had 45 coasting atoms. Recomputing all eight steps for all atoms
gave the same states, nine numerators and eight bounds. Forward
verification and undo recovered the exact child and parent. These
controls share tables and potential formulas with the proposal.

## Reproduction

The commands below use the paths at [the pre-consolidation snapshot](https://github.com/ChapmIndustries/simulation-theory/tree/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db).
See the [current law and test paths](../docs/ARCHIVE.md#chemistry-laws-on-29-december-2026) for the same replay today.

Use the full pinned base with the delivered paths in a clean checkout.
Python 3.12.16, NumPy 2.3.5 (inherited mixture imports), pytest 9.2.0,
Ruff 0.17.8 and mypy 2.5.0 were used here. The existing optional v0.6
native kernel was built with g++ 14.2.0, CPython headers and GMP.
The v0.7 path is Python. No old potential, registration, native source
or registry entry changes. The commands below assume an empty output
directory in the sense that common.json does not already exist.

    export PYTHONPATH=src:. MYPYPATH=src:. OPENBLAS_NUM_THREADS=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    sha256sum runs/2026-12-29_reactive_md_rm10_REGISTRATION.md
    g++ -O3 -Wall -Wextra -Werror -std=c++17 -fPIC -shared $(python3-config --includes) src/simtheory/_rm8.cpp -lgmpxx -lgmp -o src/simtheory/_rm8$(python3-config --extension-suffix)
    python -u experiments/reactive_md_rm10.py prepare > prep.jsonl
    python -u experiments/reactive_md_rm10.py molecules > molecules.jsonl
    python -u experiments/reactive_md_rm10.py fresh --version 6 > fresh6.jsonl
    python -u experiments/reactive_md_rm10.py fresh --version 7 > fresh7.jsonl
    python -u experiments/reactive_md_rm10.py ignited --version 6 > ignited6.jsonl
    python -u experiments/reactive_md_rm10.py ignited --version 7 > ignited7.jsonl
    python experiments/reactive_md_rm10.py score fresh6.jsonl fresh7.jsonl ignited6.jsonl ignited7.jsonl
    python -m pytest -q --tb=short tests/test_reactive_bend.py tests/test_reactive_fast.py tests/test_reactive_md.py tests/test_reactive_md_v04.py tests/test_reactive_md_v06.py tests/test_reactive_md_v07.py tests/test_reactive_subcycle.py tests/test_reactive_water5.py tests/test_water_census.py tests/test_heat_bath2.py
    ruff check src/simtheory/contracts/reactive_md_v07.py experiments/rm10_minima.py tests/test_reactive_md_v07.py experiments/reactive_md_rm10.py
    mypy --explicit-package-bases src/simtheory/contracts/reactive_md_v07.py experiments/rm10_minima.py tests/test_reactive_md_v07.py experiments/reactive_md_rm10.py

The driver checks the registration before measuring. Preparation and
the isolated measurements were originally invoked through their Python
functions while the rest of the driver was being completed. The exact
invocations are logged in 004 and 008. There was no pilot, trajectory
restart, outcome-dependent stopping or refit. The score command checks
the paired summaries and repeats the fast molecular measurement. Its
JSON booleans determine the scientific verdict. Process success alone
does not mean the forecast passed. Treat the summary files as local
research outputs. For independent verification regenerate them from
the pinned fixture and compare roots, signed accounts and integer sums.
CPU times are observational and excluded from the digests.
