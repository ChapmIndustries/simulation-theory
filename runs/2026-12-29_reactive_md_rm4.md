# RM-4 | Testing the eight-substep admission law

QA, 2026-12-29. [Registration](2026-12-29_reactive_md_rm4_REGISTRATION.md)
SHA-256 `eb7b46f01f213110801b12797e1e91105e9889bf31e618c33cd7d1a58f152082` was
recorded before the first v0.4 execution. Base `5c8f0ea85220430b4f74cada02fbdcf71232685d`.
[Contract](../docs/contracts/CONTRACT_ReactiveMD_v0.4.md) ·
[Runner](../experiments/reactive_md_rm4.py) ·
[`archived: tests/test_reactive_md_v04.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/tests/test_reactive_md_v04.py).

**RM-4 PASS.** The [RM-3](2026-12-28_reactive_md_rm3.md) substep works
as an atomic, locally computed eight-step block on these four inputs.
All 262144 blocks were admitted. The largest H span was 0.07746462 eV
(H11) and largest absolute shift was 0.00840079 eV (H0). H0 used 84.0%
of the shift allowance. The water shift had the opposite sign to the
point forecast. Its magnitude used 0.838% of the limit. RM-1 and
[RM-2](2026-12-28_reactive_md_rm2.md) remain **FAILED**.

## Fixed gates and results

Each run covered 65536 original ticks, about 5.21242 ps. The clock is
fixed at 8 subdivisions of every original tick. H0 uses the RM-2
seed-581 hot fixture. H5 and H11 rotate the synchronized momenta left
before staggering. All three have the same initial synchronized energy.
Water starts at the perturbed first RM-2 minimum. All four starting
frames matched separate construction from the base RM-2 fixtures.

G3 uses the cross-energy span and the signed difference of last and first
eighth means. The thresholds are inclusive. H requires span ≤0.10 eV
and absolute shift ≤0.010 eV. Water requires ≤10⁻⁵ and ≤10⁻⁶ eV.
The tick columns use the original 65536 observations and 8192-wide
windows. The substep columns use all 524288 starts and 65536-wide
windows. Time 524288 is audited and rooted but excluded from both grids.

| Case | Tick span eV | Tick shift eV | Substep span eV | Substep shift eV | Both |
|---|---:|---:|---:|---:|---|
| H0 | 0.0286280703 | -0.00840074758 | 0.0560085198 | -0.00840078815 | PASS |
| H5 | 0.0255881593 | -0.00371118027 | 0.0266331646 | -0.00371146767 | PASS |
| H11 | 0.0501735097 | 0.00487351919 | 0.0774646206 | 0.00487363497 | PASS |
| water | 1.35595799e-8 | -8.37768522e-9 | 1.35861572e-8 | -8.37768639e-9 | PASS |

The H0 substep span is nearly twice its tick-start value. Boundary-only
sampling would miss part of that excursion. Both schedules were fixed
before running. All eight decisions were recomputed from the raw integer
extrema and signed window sums using exact fractions. The common cross
denominator is 77366530088853397535981568. Printed decimals are for display.

The H substep forecasts came from the prior dt/8 ladder, so the main
new H evidence is successful admission and exact replay. Water extended
the earlier dt/4 ladder. The predicted (span, shift) was (1.2e−8,
+2e−9) eV and the observed pair was (1.3586e−8, −8.3777e−9) eV.
The forecast missed the direction and scale of the shift. It was a
point estimate outside the pass criterion. A small water span at this
resolution does not establish monotone convergence of long-time drift.

## Admission and reversibility

Every one of 2097152 increments passed exact cross subtraction and
the drift-rounding bound. Every snapshot including each final endpoint
passed the fixed reference policy and every step preserved ordered
species, total staggered momentum, box and clock evolution. The table
includes the last transition. The peak and maximum bound can occur at
different times. Departure is absolute distance from genesis.

| Case | Max departure eV | Peak jump eV | From substep | Max bound eV | CPU s |
|---|---:|---:|---:|---:|---:|
| H0 | 0.03237370 | 0.01220230 | 395046 | 0.01220237 | 235.90 |
| H5 | 0.01738197 | 0.008950711 | 16933 | 0.008950730 | 292.25 |
| H11 | 0.07091481 | 0.02340622 | 112042 | 0.02340633 | 270.88 |
| water | 9.562860e−9 | 6.047918e−11 | 218334 | 6.748320e−11 | 228.73 |

For each case, undoing 256 substeps and separately 256 blocks (2048
substeps) with the original reference inverse reproduced genesis exactly.
There were no discarded cases, retries, substitutions or changes to the
registered law or gates after execution began. The state root is in
domain 0x434D0004. The table entries are lowercase BLAKE2b-256 digests.

| Case | Genesis | Final |
|---|---|---|
| H0 | `cc4d8bfc2ed006ba124198f82aa0ada1f3bb1b144453c0bf07e1a91dd02fed1b` | `b85ad49ef149111d2576a0bb46447e66cde4bce04e560a27a6bc57dcf91132fe` |
| H5 | `1631e2cc0989a166ad35902ffd5a23128260680200fc4bcdf76e96368900ade0` | `4932e16de8298038a1c5a657992e1ac114451c4cc14a7e2d8031950c2f837ac1` |
| H11 | `445e72961c25bd3d08106779bd6646050bd6a537bff5bbc5a3043d7b3669854c` | `1beb0bbb39d295fff0bdccf27cec753ef5b9e3459c109b38ca9465a8d82fa4e2` |
| water | `aacd3640c83fe5c509b72e297c66be7236e93de030eb6276e2b1e5a3046f89e9` | `c213d1ee86b205b0920fb57e266e44b0e7258d7d519271381c229a8287dcd638` |

| Case | Final RM-3 projection | SHA-256 of concatenated raw v0.4 child roots in order |
|---|---|---|
| H0 | `8afb91d33bc832262f140c46fe79e1e3275970e3c0d17918a21deedb5b36a5a6` | `9f442cd5a81fdf0fb503a72a6d1c8185bde1bcbe365ff0b067341455151200d4` |
| H5 | `2447634fc07c15d24817f405719105e3f53f5fc7c1050be98f62de0444f3ecca` | `3f1d46f6fad7ae2bc180337e4845b1fbd979fbaf38d409e2c5569dfa66f959db` |
| H11 | `543bad33431cde236634a74790d48a6770268ebfcba1f2efe4e1fc7a492b1d42` | `29f8c9524253dbf6623518ffa71748cb74b21183140a609a3e09690e51239cb4` |
| water | `71224c68e9decac593bfde345674e4d33a6dd07bfac2042f0fe80be325a84f5c` | `a81dae1a1a99f8a151bcb96d49941500c6537a8fbbaab95fcb86cd7543875f54` |

All three H projections match the dt/8 base-domain genesis and terminal
roots in PB-handoff_ChatGPT_2026-12-28f.txt, as do the full spans,
shifts, peak jumps and indices. This extra historical cross-check was
performed after registration. A time-series digest is a reproduction
check. It does not supply missing intermediate frames.

## Fast kernel and QA

The v0.4 wrapper calls the existing sparse stencil on small tori or
sorted home-cell halos. The reference uses v0.2 local_evaluation. All
36 distinct starts agreed on initial evaluations. Four trajectory
prefixes of 32 blocks and 32 mixed H/O trajectories of 8 blocks agreed
on states, nine energy numerators, eight bounds and roots for all 384
block comparisons. The SHA-256 over raw genesis and successive child
roots in runner order was
`4ffc22daf3210b4d2e0e66aada23a6292a99108e65c27d0cb7db252416dffed4`.
The timed portions took 4.272 s fast and 6.440 s reference (1.51× in
this control). The paths share the integrator, potential primitives
and audit code. The comparison primarily tests sparse force evaluation
and its wiring. Large systems may see different costs.

A separate 64-snapshot check varied box size, seams, dense mixed clusters
and the OO cutoff. The fast, slow and whole-graph evaluations agreed on
all 64. The tests include a real excursion that re-enters the band,
a last-substep violation, a one-numerator-unit threshold change and a
neighborhood probe with a remote spectator. All 21 new tests and 72
existing ReactiveMD tests passed. All 22 isolated mutants failed the
complete new test file. The handoff includes each diff, command and
failure output. Ruff and mypy passed for the three new Python files.

The four long workers used 1027.75 CPU seconds combined, about 0.2855
CPU-hours, including inverse checks and root hashing. Parity timing
excludes fixture setup and comparisons. The worker figure excludes
tests, tool setup and reporting. No full-length slow water run was
required. These data test numerical resolution and exact ledger
accounting for selected cases. They establish neither a universal
step size nor molecular formation rates or realistic reaction yields.

## Reproduce at repository root

The commands below use the paths at [the pre-consolidation snapshot](https://github.com/ChapmIndustries/simulation-theory/tree/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db).
See the [current law and test paths](../docs/ARCHIVE.md#chemistry-laws-on-29-december-2026) for the same replay today.

Use Python 3.11+ with the existing dev and fast dependencies for the
tests. The runner itself uses the standard library and base modules.
The recorded Python was 3.12.16. Work from the pinned base plus the
six delivered files.

    export PYTHONPATH=src:.
    sha256sum runs/2026-12-29_reactive_md_rm4_REGISTRATION.md
    python experiments/reactive_md_rm4.py
    python -m pytest -q tests/test_reactive_md_v04.py tests/test_reactive_md.py tests/test_reactive_bend.py tests/test_reactive_subcycle.py tests/test_reactive_fast.py
    ruff check src/simtheory/contracts/reactive_md_v04.py experiments/reactive_md_rm4.py tests/test_reactive_md_v04.py
    MYPYPATH=src:. mypy --explicit-package-bases src/simtheory/contracts/reactive_md_v04.py experiments/reactive_md_rm4.py tests/test_reactive_md_v04.py

The raw runner stdout SHA-256 was
`948b4b9979b9e4ba0f3aa283c2a33f9258200723fccd989d96dd3842fa1731d2`.
CPU times affect this digest. Compare roots, counts and integer data on
replay. The handoff carries the original JSON and exact reduction.
