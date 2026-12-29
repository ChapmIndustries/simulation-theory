# RM-8 | Local substeps in a hot hydrogen–oxygen mixture

RB · 2026-12-29 · base `d17d6736d990cbc0e51366a867e35a068f46c80a`
[Registration](2026-12-29_reactive_md_rm8_REGISTRATION.md) SHA-256
`93e093f4e5a9ee9199687f68f4b72be7a3303208fbfcad1d0f2efd228dfcfdff`
was recorded locally before execution. [Contract](../docs/contracts/CONTRACT_ReactiveMD_v0.6.md) ·
[Runner](../experiments/reactive_md_rm8.py) · [RM-4](2026-12-29_reactive_md_rm4.md) ·
[Original mixture](2026-12-28_rm_h2o.md)

**RM-8 PASS.** All 278,528 blocks were admitted. The three hot H
trajectories and the single perturbed water reproduced the four prior
root streams exactly. The hot 384-atom mixture met the unscaled limits
on both energy grids. The optimized implementation took 12.455485 s
against 49.096238 s for repository v0.4 on 256 paired blocks, a
**3.9417×** aggregate speedup. This is a comparison of implementations.
The available controls do not establish a threefold gain from local
substeps alone. One of eight windows was below 3×.

## Energy and admission

Use the same seed-581 hot fixture and left rotations 0, 5 and 11 as
RM-4. The fourth case is its single perturbed water. Each used 65,536
original intervals. M384 started with the actual seed-281228 RM-H₂O
fixture in a 24 Å box, 256 H and 128 O atoms as 128 H₂ and 64 O₂,
lifted once to the eight-phase stagger. It ran 16,384 original intervals
without a bath. The old RM-H₂O trajectory used a different clock.
Its census is not a target here.

Span is maximum minus minimum. Signed shift is the last eighth mean
minus the first eighth mean. Tick uses every block start. Fine uses
all eight phase starts per block, including implicit free flight.
The final endpoint is checked for admission and excluded from both
sampling grids. Use denominator 77366530088853397535981568 and compare
integer differences and window sums by cross multiplication. The table
shows eV rounded for display. Hot limits are 0.100 and 0.010 eV for
the entire system. Single water limits are 0.000010 and 0.000001 eV.

| Case | Tick span | Tick shift | Fine span | Fine shift | Peak distance from genesis | Both grids |
|---|---:|---:|---:|---:|---:|---|
| H0 | 0.0286280703 | −0.00840074758 | 0.0560085198 | −0.00840078815 | 0.03237370 | PASS |
| H5 | 0.0255881593 | −0.00371118027 | 0.0266331646 | −0.00371146767 | 0.01738197 | PASS |
| H11 | 0.0501735097 | +0.00487351919 | 0.0774646206 | +0.00487363497 | 0.07091481 | PASS |
| water | 1.3559580e−8 | −8.3776852e−9 | 1.3586157e−8 | −8.3776864e−9 | 9.56286e−9 | PASS |
| M384 | 0.00587564305 | +0.00150741034 | 0.00651773157 | +0.00150616312 | 0.00347750 | PASS |

All 2,228,224 phase increments met the cross identity, drift bound and
absolute policy with fixed A0. The largest hot span was H11, 77.5%
of its allowance. H0 used 84.0% of the shift limit. The biggest M384
jump was 0.0028454924 eV from phase index 110947. An independent
Fraction reduction of the raw extrema and sums confirmed every grid.
No case was discarded, restarted or replaced. There was no change to
the rule, runner, registration or gates during the measurements.

## Schedule and equivalence

Each atom has one count for an entire block. Changes below count an
atom switching clocks between adjacent blocks. The first block does
not count as a change.

| Case | Count 1 | Count 8 | Fraction at 1 | All 8 blocks | All 1 blocks | Changes |
|---|---:|---:|---:|---:|---:|---:|
| H0 | 906424 | 142152 | 86.44% | 0 | 19751 | 7718 |
| H5 | 901449 | 147127 | 85.97% | 0 | 18839 | 7882 |
| H11 | 904213 | 144363 | 86.23% | 0 | 19265 | 7822 |
| water | 0 | 196608 | 0% | 65536 | 0 | 0 |
| M384 | 921161 | 5370295 | 14.64% | 34 | 0 | 8436 |

The mixture saved 6,448,127 of 50,331,648 nominal atom substeps
(12.81%). Expensive interactions stay on the fine clock. Water
exercises the all-eight case for the full 65,536 blocks. At each of
the five 16-block prefixes, the Python rule, native path and v0.4
agreed on physical state, all nine numerators and all eight bounds.
The adaptive paths agreed on postings. All 80 inverse checks returned
the exact parent. The four historical projections below match RM-4.
M384 has no prior v0.4 stream comparison outside the checked windows.

| Case | SHA-256 over v0.4 children | SHA-256 over schedules and v0.6 posting roots |
|---|---|---|
| H0 | `9f442cd5a81fdf0fb503a72a6d1c8185bde1bcbe365ff0b067341455151200d4` | `f2434e962df04911fc2f0f744e05f498545b0adef62d178d520c7228d75b2698` |
| H5 | `3f1d46f6fad7ae2bc180337e4845b1fbd979fbaf38d409e2c5569dfa66f959db` | `6747ca2f7ef125b0593e1af5e8a6cea6d2bf2efc56250b47304440eeb694cfbe` |
| H11 | `29f8c9524253dbf6623518ffa71748cb74b21183140a609a3e09690e51239cb4` | `f742a735bb9e053996a6932f98afef054ad4961ae9ba812fb0d7c265172c52a1` |
| water | `a81dae1a1a99f8a151bcb96d49941500c6537a8fbbaab95fcb86cd7543875f54` | `62461863c22654dcb76f3b8e67ed09e9decc141e212eae20f8c60ba73a946c12` |
| M384 | `d6622e96ea409f3db744f4745c0cc32fa54b849489713349df629cfd83cddf8a` | `7ee6a62b6b0ce85185c822a1a44ed4c75294e888b73f54a2722efaff29f5cc64` |

M384 v0.4 projection starts at
`074c7280b3a8917fbfb06e2bf6a2b921c985a3a6ef251b2e6e42f2c098bade15`
and ends at
`833f018337fd0d8a270358f4bd2daa38ad10129b4ec7f77750a373f783cc0dec`.

## Registered timing comparison

After the mixture trajectory, the same process replayed 32 blocks
from each saved start. v0.4 fast and adaptive ran sequentially, with
v0.4 first at zero and alternating first place thereafter. Each call
included admission, generation of its receipt and appending the receipt.
Subsequent comparisons and report hashing were outside the timer.
The all-eight native control was timed after the primary comparisons.
All 256 paired receipts and all 256 control receipts matched physically.
Each paired segment reproduced the original adaptive segment endpoint.

| Start | v0.4 fast s | v0.6 native s | Native forced 8 s | v0.4 / v0.6 |
|---:|---:|---:|---:|---:|
| 0 | 3.201830 | 0.607938 | 1.272715 | 5.267 |
| 2048 | 5.225583 | 1.072588 | 2.208051 | 4.872 |
| 4096 | 8.397862 | 2.381461 | 2.296301 | 3.526 |
| 6144 | 4.767669 | 1.065831 | 2.119606 | 4.473 |
| 8192 | 5.076440 | 1.212719 | 2.577791 | 4.186 |
| 10240 | 5.247052 | 1.226518 | 2.502804 | 4.278 |
| 12288 | 7.611119 | 2.595814 | 2.632516 | 2.932 |
| 14336 | 9.568682 | 2.292617 | 2.362228 | 4.174 |
| **All 256** | **49.096238** | **12.455485** | **17.972011** | **3.942** |

The gate compares 49,096,237,675 ns with 3 × 12,455,484,603 ns.
All segments were retained. The native forced-eight time was
17,972,011,066 ns, or 1.443× the adaptive time. Treat that ratio with
care. An extra schedule check found all 384 atoms already on eight
steps for the entire first window. The same nominal work there took
0.608 s and 1.273 s at different times. The controls show substantial
timing variability. A stronger attribution experiment would interleave
both native modes repeatedly on identical starts with CPU affinity.
The registered 3.942× measures the combined scheduling, neighbor-list
reuse and compiled exact arithmetic on this sample. It is neither a
whole-trajectory timing nor a benchmark of Python verifier replay.

The five case processes used 1,204.855 CPU s, about 0.335 CPU-hours,
including fixtures, prefix, rolling hashes and timed replays. M384 used
894.424 CPU s through its trajectory and 974.072 CPU s including timing.
Test, build and analysis commands are separate from those process
clocks. The earlier cases finished before the paired timing phase.

## Tests and negative controls

[`archived: tests/test_reactive_md_v06.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/tests/test_reactive_md_v06.py) passed 30/30. With the five
earlier ReactiveMD test modules the result was 123 passed. The same 30
new tests passed on a separate undefined-behavior sanitizer build.
Ruff 0.17.8 and mypy 2.5.0 passed all three new Python files. GCC also
built the native implementation with warnings treated as errors.

All 23 independent mutants failed their targeted behavioural test. Each
trial used one changed implementation in a fresh interpreter. A kill
required pytest exit 1 with a named failed test. There were no import,
collection or compile failures counted as kills. The handoff includes
the replacements, test selectors and output for each trial.

| Commands | Changes detected |
|---|---|
| 053–057 | Halved skin allowance, omitted unit margin, broken wrap, one-sided promotion, global promotion |
| 058–062 | Inclusive speed tie, component norm, floor drift, missing coasting energy, shortened flight |
| 063–067 | Missed interior or final contact, strict stencil tie, endpoint-only band, wrong genesis reference |
| 068–071 | Unbound counts, child-only comparison, bool accepted as int, inverse kick halved |
| 077–080 | Dropped angular work, lost screening, ties away from zero, missing terminal cross term |

An extra, unregistered independent check used seed 912279 on 128 frames
of 2–7 atoms. Box sides were 7Q, 24Q+2, 56Q and 2^63−2. A quadratic
minimum-image schedule oracle matched every count. The native certificate
path returned a result in all 96 all-fine, 31 mixed and one all-free
case. The full v0.2 force reference with the v0.3 step and v0.4 audit
matched the resulting positions, momenta, nine numerators and eight
bounds. This comparison was before applying a policy band. SHA-256 of
the ordered terminal frame digests was
`6310217806c3fd83a9e0ba49ab234c660fead632606007f8c9404cfd2015b1c8`.
It shares the potential tables and audit definitions. It is additional
implementation evidence, not an independent physical model.

## Scope, software and reproduction

The commands below use the paths at [the pre-consolidation snapshot](https://github.com/ChapmIndustries/simulation-theory/tree/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db).
See the [current law and test paths](../docs/ARCHIVE.md#chemistry-laws-on-29-december-2026) for the same replay today.

The new block is a conservative specialization of v0.4. Any possible
interaction in the initial safety margin uses all eight kicks. An isolated
atom below the speed threshold uses one drift, exactly eight times the
rounded fine displacement. Its constant kinetic energy enters every
sample. A mixed block with an actual unprotected contact rejects. This
does not bound the error of dt/8 for an arbitrarily energetic collision.
Nothing in this experiment measures water yield, a temperature or an
experimental reaction rate.

[`archived: src/simtheory/contracts/reactive_md_v06.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/reactive_md_v06.py) runs without a
native library. The registered speed test uses the optional
[CPython kernel](../src/simtheory/_rm8.cpp) and the inherited v0.2 knots.
The accelerator rechecks current distances at all nine snapshots and
recomputes affected energy terms at both signs. It drops the cached
candidate list if a displacement certificate expires. Python then uses
current local neighborhoods on the same count schedule. Verification
replays in Python. No profiling switch or backend choice enters a root.

The build here used CPython 3.12.16, NumPy 2.3.5 for the inherited fixture
imports, g++ 14.2.0, LP64, GMP 6.3.0 and an Intel Xeon Platinum 8370C.
The optional build needs CPython headers and python3-config for the
running interpreter, C++17 with signed 128-bit integers and the GMP C
and C++ development libraries. Storage uses checked signed 64-bit
momenta. Minimum-image components have magnitude below 2^62, so the
three squared components fit in signed 128 bits. Compare with the
floored squared cutoff before any rescaling. Even a precheck drift
coordinate is at most 2^63/(128·1032) rounded up. Products for the
potential, audit and momentum sums use GMP integers. Wrap arithmetic
widens before adding the box.

At the pinned base with these seven additions, install the repository
dev and fast dependencies and build locally. No shared object travels
in the handoff. From the repository root use

    export PYTHONPATH=src:.
    export OPENBLAS_NUM_THREADS=1
    sha256sum runs/2026-12-29_reactive_md_rm8_REGISTRATION.md
    g++ -O3 -Wall -Wextra -Werror -std=c++17 -fPIC -shared $(python3-config --includes) src/simtheory/_rm8.cpp -lgmpxx -lgmp -o src/simtheory/_rm8$(python3-config --extension-suffix)
    for c in H0 H5 H11 water M384
    do
        python -u experiments/reactive_md_rm8.py "$c" > "$c.jsonl"
    done
    python experiments/reactive_md_rm8.py combine H0.jsonl H5.jsonl H11.jsonl water.jsonl M384.jsonl
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q --tb=short tests/test_reactive_md_v06.py tests/test_reactive_md_v04.py tests/test_reactive_md.py tests/test_reactive_bend.py tests/test_reactive_subcycle.py tests/test_reactive_fast.py
    ruff check src/simtheory/contracts/reactive_md_v06.py experiments/reactive_md_rm8.py tests/test_reactive_md_v06.py
    MYPYPATH=src:. mypy --explicit-package-bases src/simtheory/contracts/reactive_md_v06.py experiments/reactive_md_rm8.py tests/test_reactive_md_v06.py

A failed gate produces a nonzero exit. Compare the integer summaries and
digests. Wall and CPU times depend on the machine. The runner checks
the registration before generating a fixture. It hashes each child
state as raw v0.4 digest bytes in time order. The other rolling digest
receives each count vector as bytes followed by the raw v0.6 posting
digest. These digests allow replay checks. They cannot reconstruct
missing blocks. Full command streams are in the RB handoff.
