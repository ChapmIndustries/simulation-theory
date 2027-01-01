# HB | Independent replay of ZELDOVICH_SURFACES

[Registration](2026-12-31_hb_clean_room_REGISTRATION.md) SHA-256
`087f57af2a1a44c04192342da45a8c5ad41d6b601794f6c21f925cdd17bed543`.

**PASS.** The reference agreed with production on all 1,088 labelled
local cases and all 64 RM-34 round trips. Both engines accepted every
one of 66,624 blocks. All 599,616 receipt energy entries matched exactly,
including repeated endpoints. No comparison failed or needed a rerun.
All 24 law 22 mutants were killed at the first attempt. Both GF changes
to law 21 preserve the exact result at their respective ties.

## Independence and scope

The source reader used the implementation at
`ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c` and the law 21 specification
to write the [law 22 contract](../docs/contracts/CONTRACT_ZeldovichSurfaces_v0.1.md).
A separate author began in a fresh context after the text was hashed.
The only repository inputs to that author were AGENTS.md and the frozen
contract. The author did not read production, previous references,
tests, the trajectory archive or any comparison output. A third context
designed and ran the mutations. The integration driver reused the GC
comparison logic and existing RM-34 input sampler. The public RM-34
result was known to the designers.

The sequence in the local command record was contract freeze (008),
independent text read (ref001), registration freeze (009), initial
mutation controls (m007), static reference checks (ref002), reference
freeze (014) and first registered comparison (017). These are local
pins without external timestamps. The mutation campaign used separate
copies of the sources. Neither law in the repository changed. A static
typing error in the shared reflection helper was fixed before running the
comparison. No contract, registration or reference edits followed their
freezes.

| Item | SHA-256 |
| --- | --- |
| Contract | `2c39304ca18a73fbd8c173460eedb61518b2d8444a7e255ad11ce04a08edd488` |
| [Reference](../impl/zeldovich_surfaces_ref.py) | `61d1d568611f2a3dfcbb1e34b01420ab1c5f0c39b4a92bad5f0a32e615970be0` |
| [Production](../src/simtheory/contracts/reactive_md/zeldovich_surfaces.py) | `78e98c8d8b28ca41c83d2c1cac4a8b480474932b3567ae7f951f811773d1d2c2` |
| [Shared law 21](../src/simtheory/contracts/reactive_md/zeldovich_saddle.py) | `e8164f0c6af60652ad3e4e12090fb41e89bad9c60d04b2753e4bd923922bf6d3` |
| [Input archive](2026-12-31_rm34_mirror.tsv) | `66c8b2d44d679164fa3a3dabc2cfd1d96c05ed22cfc9abfd72b74af3a178187d` |
| [Driver](../experiments/zeldovich.py) | `fdae67594138c7f97b6da39cb743fb074b67c706414cd83da27c002b07637ab6` |
| [Summary](2026-12-31_hb_clean_room_summary.tsv) | `11be156f4b369f3d83ac89a25339db765f73a9dcbdf2504abbf5ed799f1b4143` |

The reference derives its own Decimal knot tables, stores cubic coefficients
and recomputes the fixed-point amplitudes with rational arithmetic. It uses
the fact that every two edges in a triad share a vertex. All retained
edges have the same saturation norm. Closed channels keep only the original
target edge in that norm. Identical neighbor sets can share an evaluation
while retaining global site numbers and charging each owner once.
The 7 Å cell width exceeds the three-edge read bound. No evolving ledger
field is floating point. The reference computes the energy numerator
directly and independently encodes all three commitment layers.

## What was compared

For local geometry i, `Random(220034000+i)` generates one integer
configuration. Panel number is i mod 6. Each electronic outcome has
its own first matching address in [4096i, 4096(i+1)). Every candidate
draw was compared. Temperature tags cycle through 0, 2000, 2500 and
3000. The edge panels retain exact radii under periodic translation and
axis permutation. Both windows cover all 15 combinations of the lower
edge, midpoint and upper edge with offsets −1024, −1, 0, 1 and 1024
in Q32 units. There is no dynamics-dependent filter. Each local
preparation attempts one eight-tick block at 1/10 eV.

All 384 distinct randomized geometries passed. In the first five panels,
each geometry was prepared on both connected surfaces and its closed
channel. Controls used triplet and spectator. This yielded 320 doublets,
320 quartets, 64 triplets and 384 closed cases. At 256 of the 320 paired
geometries changing doublet to quartet changed the potential. The other
64 came from the edge panels, where a window can be off or round to
zero. Genesis roots distinguished all valid alternatives. Each engine
also rejected all 1,088 attempts to change just the sheet while keeping
the address fixed. This is a check of preparation and label persistence,
with no transition between sheets during integration.

| Local panel | Geometries | Accepted / tried | Draws compared | Different doublet and quartet V | V above law 15 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 64 | 192 / 192 | 471 | 64 | 192 |
| Reverse | 64 | 192 / 192 | 1,269 | 64 | 192 |
| N–O edges | 64 | 192 / 192 | 733 | 21 | 95 |
| O–O edges | 64 | 192 / 192 | 965 | 43 | 140 |
| Two arms | 64 | 192 / 192 | 1,001 | 64 | 192 |
| Controls | 64 | 128 / 128 | 307 | — | 64 |
| **Total** | **384** | **1,088 / 1,088** | **4,746** | **256** | **875** |

For [RM-34](2026-12-31_rm34.md) the shared sampler generates the unmarked
integer triad at the original seed and proposal temperature. The driver
checks the production nonce schedule against the archived nonce and
sheet, then checks the independent draw at that address and uses the
2500 K tag. Thus the archived address is checked separately from the
reference's electronic draw. The continuous launch sampler and the
search schedule themselves are outside the independent implementation.

Each engine prepares its own state, uses a 1/100 eV band, advances 512
blocks, reflects about tick 4096 and advances 512 more. The reflection
uses each engine's own kick and sets the clock to 8192 minus its old
value. The history is used solely to check every reflected boundary and
each reversed energy vector. The start and reflected return roots must
agree with the archived pair. At every block the driver checks the
decision, parent, counts, all nine exact numerators, carried mark, box,
ordered species, positions, momenta, clock, policy, height, potential,
kicks, bonds, total energy and frame, boundary and receipt digests.
The same state comparisons cover the initial boundary and the turn.

All 65,536 mirror blocks were accepted. In each engine 32,832 reflected
boundaries and 32,768 reversed energy vectors agreed exactly. Archived
starts, returns, nonces, labels, status and lengths all matched. The
case 7 positive-excess flags agree with the archive. Eight active
trajectories reached a positive correction at a sampled boundary,
one doublet and three quartets per direction. Eleven closed trajectories
also had positive excess. Seven of those are case 6 spectators.

| Case | Labels and counts | Exact returns | Positive excess by label |
| --- | --- | ---: | --- |
| +6 | 8 triplet, 8 spectator | 16 / 16 | 5 spectator |
| +7 | 6 doublet, 5 quartet, 5 sextet | 16 / 16 | 1 doublet, 3 quartet, 1 sextet |
| −6 | 8 triplet, 8 spectator | 16 / 16 | 2 spectator |
| −7 | 6 doublet, 5 quartet, 5 spectator | 16 / 16 | 1 doublet, 3 quartet, 3 spectator |

### Reading the summary

The first six rows aggregate local cases. The remaining rows each cover
one labelled trajectory. Positive excess means potential above law 15 at
the initial local state or at any outbound block endpoint, counting a
trajectory once. This diagnostic includes repulsion on closed sheets.
It cannot see excursions confined to block interiors. For mirrors the
driver also checks case 6 for this diagnostic, whereas the archived
peak column was evaluated only for case 7. The draw count for a mirror
is the single independent draw at the accepted address.

The SHA-256 transcript for a panel appends each raw genesis root, then
ASCII A plus its raw receipt root on acceptance, or ASCII R on rejection,
in index order and sheet order (2, 4, closed) or (3, 0). Each mirror
transcript hashes the raw start root, outbound receipt roots, reflected
turn state root, return receipt roots and reflected final state root, in
that order. These digests summarize already compared data. Equality was
checked before hashing.

## Reproduction and checks

I used the GitHub archive after the Git clone failed certificate
verification. TLS verification stayed on. The ZIP comment identified the
full base commit. Archive SHA-256
`a3cdbfda9b3496c3e9a4c9d76a09580d9a50b42f46d5254ba4efdad5795f918d`.
Use Linux and Python 3.12.16, pytest 9.2.0, Ruff 0.17.8, mypy 2.5.0
and coverage.py 7.18.1. Run at the root of the base with the nine files
in this handoff overlaid. Use a fresh prefix for each output. The default
prefix points at the published results and the writer uses exclusive creation.

    export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src:.
    work=$(mktemp -d)
    PYTHONPATH=src python3 experiments/zeldovich.py rm34-clean --prefix "$work/hb" --workers 1
    cmp "$work/hb_summary.tsv" runs/2026-12-31_hb_clean_room_summary.tsv
    PYTHONPATH=src python3 experiments/zeldovich.py rm31-clean --prefix "$work/gc" --workers 1
    cmp "$work/gc_summary.tsv" runs/2026-12-31_gc_clean_room_summary.tsv
    ruff check experiments/zeldovich.py impl/zeldovich_surfaces_ref.py tests/test_zeldovich_{surfaces,saddle,surfaces_ref}.py
    python3 -m mypy --explicit-package-bases experiments/zeldovich.py impl/zeldovich_surfaces_ref.py tests/test_zeldovich_{surfaces,saddle,surfaces_ref,saddle_ref}.py
    python3 -m pytest -q -rs tests/test_zeldovich*.py tests/test_{rm28,rm30,rm31,rm34,air_statistics,docs_match}.py
    python3 -m coverage run --branch -m pytest -q tests/test_zeldovich_surfaces{,_ref}.py
    python3 -m coverage report -m impl/zeldovich_surfaces_ref.py src/simtheory/contracts/reactive_md/zeldovich_surfaces.py

The independent implementation also ran under Python -I -S -B with
only the standard library, including forward audit and checked inverse.
The tests compare all three radial tables near every knot, each electronic
bin boundary and the two one-path examples. In separate negative controls
the driver rejected a one-unit change to energy sample 5 of 9 with no
endpoint change, an admission disagreement and a false archived nonce.

Ruff and mypy passed. The final scoped Python-only suite had 219 passes
and 30 skips. The archive lacks five historical Git snapshots. The other
25 checks require the optional native kernel. A separate scratch tree
with that kernel passed all 105 tests across test_rm30, test_rm31,
test_rm34, test_zeldovich and test_air_statistics, including those 25.
Those suites overlap. The registered driver ran without the kernel.
The separate build used g++ 14.2.0 with C++17, -O3, -Wall, -Wextra,
-Werror, -fPIC and -shared on experiments/zeldovich.cpp. I did not run
unrelated repository tests.

The first focused coverage run measured 97% on the reference. Five
additional tests cover unequal halos, rejected words, malformed fields
and exact drift limits. With these tests, 71 passed and branch-enabled
coverage reached 99% on the reference and 98% on production. The report
retains three uncovered statements in the reference and two in production.
No source law or reference code was modified for coverage.

The shared comparison functions also passed the earlier law 21 regression
of 320 locals and 64 mirrors. All 65,856 blocks agreed. The regenerated
[GC summary](2026-12-31_gc_clean_room_summary.tsv) matched the archive
byte for byte, SHA-256
`4420cef01b139b9e8aecb3198987a06578a4bba75912fdeee937d80ad88f0d5c`.

### Interpretation

The comparison tests implementation fidelity and traceability at fixed
inputs. The specification itself could preserve a production error.
Exact reversal can also hold on an inaccurate potential. No rate,
barrier, slope or equilibrium estimate was fitted or newly validated here.
The label remains fixed for one encounter. Neither this comparison nor
a high mutation score establishes multi-encounter kinetics or physical
surface hopping.

## GF review of law 21

Both substitutions are equivalent for integer inputs. Write Q = 2^32,
F = 2^40 and M(a,b) = round-even(ab/F). Each diff below is a separate
change to `src/simtheory/contracts/reactive_md/zeldovich_saddle.py`.

```diff
@@ -30 +30 @@ GF01
-    if not 3 * Q // 2 < r < 2 * Q or s >= 2 * Q:
+    if not 3 * Q // 2 <= r < 2 * Q or s >= 2 * Q:
@@ -44 +44 @@ GF02
-    w = F - tail if t <= F // 2 else tail
+    w = F - tail if t < F // 2 else tail
```

* GF01 changes the branch only at r = 3Q/2 with s < 2Q. Then
  u = (4r − 7Q)·256 = −F and M(u,u) = F exactly. Both a and its
  rounded square vanish, giving v = dr = 0 for every integer height.
  Below the taper the result is (0,0,0). In the taper the multipliers
  of w and dw are all zero, so the result is still (0,0,0).
* GF02 can differ only at t = F/2 (s = 7Q/4). There x = F/2,
  x² in Q40 is F/4 and x³ is F/8. The polynomial factor is
  (10 − 15/2 + 6/4)F = 4F. Its product with the cube is F/2 in
  Q40. All divisions are exact. Thus tail = F − tail. The derivative
  dw = −15F/4 is independent of this branch. All three outputs agree
  even when the final multiplications have half-even ties.

Hence neither edit alters an energy, kick, bond, step or receipt. A test
forcing different branch traces would test control flow instead of the
law. The new native-free regression tests both equalities with several
heights, including odd ones. The GF mutants are separate controls.

## Mutation procedure

Use a clean temporary copy of `src`, the project configuration and the
two updated tests. Exclude caches, native extensions and the two excluded
quantum modules. For each row restore both originals from ee0b5fa, then
apply just its one hunk. In that copy use PYTHONPATH=src:.,
PYTHONDONTWRITEBYTECODE=1 and PYTEST_DISABLE_PLUGIN_AUTOLOAD=1.
Run the matching command in a new interpreter each time, with no
implementation under `impl` on the search path. Only new tests match
`-k hb`. The 00 rows are the corresponding unmodified controls.

```sh
python3 -m pytest -q tests/test_zeldovich_saddle.py -k hb --tb=short -x -r f
python3 -m pytest -q tests/test_zeldovich_surfaces.py -k hb --tb=short -x -r f
```

| Edit | Log | First failing test | Final pytest line |
| --- | --- | --- | --- |
| GF00 | m010 | `none` | 1 passed, 7 deselected in 0.30s |
| GF01 | m011 | `none` | 1 passed, 7 deselected in 0.31s |
| GF02 | m012 | `none` | 1 passed, 7 deselected in 0.28s |
| S00 | m013 | `none` | 11 passed, 36 deselected in 0.33s |
| S01 | m014 | `test_hb_exact_counters_and_partitions` | 1 failed, 36 deselected in 0.34s |
| S02 | m015 | `test_hb_exact_counters_and_partitions` | 1 failed, 36 deselected in 0.31s |
| S03 | m016 | `test_hb_exact_counters_and_partitions` | 1 failed, 36 deselected in 0.27s |
| S04 | m017 | `test_hb_exact_counters_and_partitions` | 1 failed, 36 deselected in 0.28s |
| S05 | m018 | `test_hb_exact_counters_and_partitions` | 1 failed, 36 deselected in 0.25s |
| S06 | m019 | `test_hb_exact_counters_and_partitions` | 1 failed, 36 deselected in 0.29s |
| S07 | m020 | `test_hb_quantized_amplitude[4-15.01]` | 1 failed, 7 passed, 36 deselected in 0.63s |
| S08 | m021 | `test_hb_quantized_amplitude[2-8.07]` | 1 failed, 6 passed, 36 deselected in 0.46s |
| S09 | m022 | `test_hb_closed_triangle[sp0-6]` | 1 failed, 2 passed, 36 deselected in 0.31s |
| S10 | m023 | `test_hb_closed_triangle[sp0-6]` | 1 failed, 2 passed, 36 deselected in 0.43s |
| S11 | m024 | `test_hb_closed_triangle[sp0-6]` | 1 failed, 2 passed, 36 deselected in 0.34s |
| S12 | m025 | `test_hb_closed_triangle[sp0-6]` | 1 failed, 2 passed, 36 deselected in 0.39s |
| S13 | m026 | `test_hb_seam_distance_and_mark_bytes` | 1 failed, 1 passed, 36 deselected in 0.26s |
| S14 | m027 | `test_hb_seam_distance_and_mark_bytes` | 1 failed, 1 passed, 36 deselected in 0.32s |
| S15 | m028 | `test_hb_seam_distance_and_mark_bytes` | 1 failed, 1 passed, 36 deselected in 0.33s |
| S16 | m029 | `test_hb_seam_distance_and_mark_bytes` | 1 failed, 1 passed, 36 deselected in 0.58s |
| S17 | m030 | `test_hb_quantized_amplitude[4-15.01]` | 1 failed, 7 passed, 36 deselected in 0.37s |
| S18 | m031 | `test_hb_kick_then_tied_drift[2]` | 1 failed, 8 passed, 36 deselected in 0.39s |
| S19 | m032 | `test_hb_kick_then_tied_drift[2]` | 1 failed, 8 passed, 36 deselected in 0.54s |
| S20 | m033 | `test_hb_kick_then_tied_drift[2]` | 1 failed, 8 passed, 36 deselected in 0.46s |
| S21 | m034 | `test_hb_seam_distance_and_mark_bytes` | 1 failed, 1 passed, 36 deselected in 0.32s |
| S22 | m035 | `test_hb_seam_distance_and_mark_bytes` | 1 failed, 1 passed, 36 deselected in 0.30s |
| S23 | m036 | `test_hb_seam_distance_and_mark_bytes` | 1 failed, 1 passed, 36 deselected in 0.23s |
| S24 | m037 | `test_hb_kick_then_tied_drift[2]` | 1 failed, 8 passed, 36 deselected in 0.34s |

Individual hunks in `src/simtheory/contracts/reactive_md/zeldovich_surfaces.py`
follow. IDs after the line numbers refer to the table above.

```diff
@@ -45 +45 @@ S01
-        p = 3 / (o if species == air.ONN else 4 * no)
+        p = 3 / (o if species == air.ONN else 3 * no)
@@ -51 +51 @@ S02
-    return {2: 2 / (o * no), 4: 4 / (o * no), 0: 1 - 6 / (o * no)}
+    return {2: 2 / (o * no), 4: 4 / (o * no), 0: 1 - 4 / (o * no)}
@@ -67 +67 @@ S03
-    if word >= (1 << 128) - (1 << 128) % n:
+    if word > (1 << 128) - (1 << 128) % n:
@@ -71 +71 @@ S04
-        if r < width:
+        if r <= width:
@@ -79 +79 @@ S05
-    data = bytes(species) + temperature.to_bytes(2, "little") + nonce.to_bytes(8, "little")
+    data = bytes(species) + temperature.to_bytes(2, "little") + nonce.to_bytes(8, "big")
@@ -82 +82 @@ S06
-        sheet = label(species, temperature, int.from_bytes(h.digest(), "little"))
+        sheet = label(species, temperature, int.from_bytes(h.digest(), "big"))
@@ -103 +103 @@ S07
-    target = {2: air.DOUBLE[1], 4: air.QUARTET[1]}[sheet]
+    target = {2: air.DOUBLE[1], 4: air.DOUBLE[1]}[sheet]
@@ -108 +108 @@ S08
-    return round(air.F * (target - Fraction(bare, b.U)))
+    return 1 + round(air.F * (target - Fraction(bare, b.U)))
@@ -124 +124 @@ S09
-            v += rep
+            v += 2 * rep
@@ -127 +127 @@ S10
-                z = b.nearest(-dr * x, r << 12)
+                z = b.nearest(dr * x, r << 12)
@@ -129 +129 @@ S11
-                kicks[j][k] -= z
+                kicks[j][k] += z
@@ -130 +130 @@ S12
-    return b.Evaluation(base.potential + (v << 19), tuple(sub.vector(*p) for p in kicks), base.bonds)
+    return b.Evaluation(base.potential + (v << 18), tuple(sub.vector(*p) for p in kicks), base.bonds)
@@ -147 +147 @@ S13
-        if type(self.sheet) is not int or self.sheet != draw(self.species, self.temperature, self.nonce):
+        if type(self.sheet) is not int and self.sheet != draw(self.species, self.temperature, self.nonce):
@@ -152 +152 @@ S14
-        h.update(self.nonce.to_bytes(8, "little"))
+        h.update(self.nonce.to_bytes(8, "big"))
@@ -153 +153 @@ S15
-        h.update(self.temperature.to_bytes(2, "little"))
+        h.update(self.temperature.to_bytes(2, "big"))
@@ -154 +154 @@ S16
-        h.update(bytes([self.sheet]))
+        h.update(bytes([0]))
@@ -162 +162 @@ S17
-        return air._local(self.species, self.x, self.box, partial(saddle._evaluate, height=height(self.sheet)))
+        return air._local(self.species, self.x, self.box, partial(saddle._evaluate, height=height(2)))
@@ -165 +165 @@ S18
-        p = b.plus(self.p, sub.scale(self.forces().kick, 2))
+        p = b.plus(self.p, sub.scale(self.forces().kick, 1))
@@ -172 +172 @@ S19
-        return replace(before, p=b.plus(self.p, sub.scale(before.forces().kick, 2), -1))
+        return replace(before, p=b.plus(self.p, sub.scale(before.forces().kick, 1), -1))
@@ -175 +175 @@ S20
-        return replace(self, p=sub.scale(b.plus(self.p, sub.scale(self.forces().kick, 2)), -1))
+        return replace(self, p=sub.scale(b.plus(self.p, sub.scale(self.forces().kick, 1)), -1))
@@ -180 +180 @@ S21
-    if type(f) is not air.Frame or f.tick:
+    if type(f) is not air.Frame:
@@ -183 +183 @@ S22
-    for point in f.x[1:]:
+    for point in f.x[1:2]:
@@ -185 +185 @@ S23
-        if b.dot(d, d) > (7 * b.Q)**2:
+        if b.dot(d, d) >= (7 * b.Q)**2:
@@ -223 +223 @@ S24
-        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(original.forces().kick, self.N - 1))
+        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(original.forces().kick, self.N))
```
