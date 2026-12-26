# VB-1 | Local coupled replay and the plasma work audit

2026-12-25 · [Base e9f3389](https://github.com/ChapmIndustries/simulation-theory/commit/e9f3389335d52cd0e3cafaf5909933750868ab3e) · [Brief VB](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a/handoff/briefs/BRIEF_VB_CoupledCone_ChatGPT_2026-12-25.md)

**Exact projection passed.** Across 96 randomized histories, 16,176 comparisons of complete local owners matched the scalar box. Each comparison includes all seven EM entries, both positive links and the real and imaginary parts of all four channels, including absent channels. The audit also recovered an exactly constant adjusted plasma balance through changing external drives and limited grants.

**Reading less and finishing sooner have different thresholds.** For a 4×4 patch four ticks after a checkpoint, side 13 is the first square box with any EM input saving. On 32×32 the cone read 256 EM owners and updated 344, versus a box footprint of 1,024 owners and 4,096 updates. The first dense timing sweep found no crossing. Its median paired time ratio was below one at every measured side. The predicted loss on 4×4 **failed**. Even at that size local projection skips whole-box validation. It supplies a narrower guarantee.

**The sparse supplement found a timing crossover with reversals.** The table uses the seven-pair rule from the registrations. A ratio below one favors the cone. These data come from the delivered command after both full test runs had produced their summaries.

| Incident walk and temporal input | First box-to-cone switch | Paired medians at that switch | Other changes in the faster path |
|---|---|---|---|
| Dense, grid | None in 22 sizes from 4 to 96 | 0.90171 at 4 and 0.00443 at 96 | Cone faster throughout |
| Sparse, grid | 12 → 13 | 1.10574 → 0.98633 | Box ahead at 5 after a near-tie at 4, box ahead again at 14, cone ahead at 15–16 |
| Sparse, zero | 11 → 12 | 1.21094 → 0.89572 | Box ahead again at 13, cone ahead at 14–16 |

At side 16 the sparse ratios were 0.67828 with the grid and 0.75347 without it. The supplementary endpoint prediction for zero temporal input held. The exact read threshold at 13 is independent of host speed. The sparse timing data only support a transition region on this host. At some sizes even the ratio of separate medians falls on the opposite side of one from the median of paired ratios. The paired rule was fixed in advance.

| Side | EM reads / box | EM updates / box | Link reads / updates | Channel reads / updates | Dense median ms, cone / box |
|---:|---:|---:|---:|---:|---:|
| 4 | 16 / 16 | 64 / 64 | 32 / 128 | 64 / 256 | 1.569 / 1.741 |
| 12 | 144 / 144 | 304 / 576 | 77 / 231 | 110 / 256 | 5.487 / 14.985 |
| 13 | 164 / 169 | 316 / 676 | 77 / 232 | 112 / 256 | 4.628 / 16.978 |
| 32 | 256 / 1,024 | 344 / 4,096 | 77 / 231 | 110 / 256 | 5.588 / 127.499 |
| 96 | 256 / 9,216 | 344 / 36,864 | 77 / 231 | 110 / 256 | 6.259 / 1,595.960 |

The combined run passed 336 pairs and 5,376 owner comparisons. The earlier dense run passed another 154 pairs and 2,464 comparisons. Recomputing the medians from all raw samples and comparing counts across profiles gave

~~~text
../bench.log 22 rows 154 pairs 2464 owners
../combined.log 48 rows 336 pairs 5376 owners
PASS counts across profiles, raw samples and median arithmetic
~~~

## Reproduce

Install the files at their repository paths on the pinned base. The cost table, count checks and raw times need only the standard library and project. From the repository root run

~~~sh
PYTHONPATH=src python experiments/coupled_cone_bench.py
~~~

Both registration digests are checked before the first simulation. Keep the files as UTF-8 with LF. The program raises on mismatches even under optimized Python. Every paired timing uses the same resident snapshot and ordered inputs. Counts are deterministic. Wall times and near-ties are host dependent.

## Using the renderer

~~~python
from simtheory.contracts.quantum_walk_gauge import Layer
from simtheory.coupled_cone import CoupledCone

# block is a valid CoupledBlock with an accepted next transition
cone = CoupledCone(block, [(Layer(mix=True), None)])
answer = cone.render([(0, 0), (-1, 0)], block.walk.t + 1)
v = answer[0, 0]
print(v.em, v.ax, v.ay, v.coin, cone.stats)
~~~

The first schedule entry advances the checkpoint itself. A query consumes only the prefix through its **absolute** target tick. Supply a sequence of (Layer, temporal) pairs. The second item is None, a Z4 grid indexed [y][x] or a stable callable taking x,y. Routes are looked up by source. Wrapping and duplicate merging use the original dimensions. Each call is cold. Failed calls discard partial field history. The returned amplitudes are raw Gaussian pairs. For normalization keep the original n0 and add the number of mixing layers in the consumed prefix to the checkpoint mix count.

For a lazy store use `simtheory.coupled_cone.Checkpoint` with an EM Checkpoint, signed charge, read_link(x,y,axis) and read_channel(x,y,d). Each EM read yields a tuple in EMState.grids() order. Axis 0 is +x and 1 is +y. Channel order is E,N,W,S. Checkpoint and schedule must stay fixed. The resident adapter borrows the sealed CoupledBlock._em through a read closure, because the public accessor copies every grid. Replay reads the old field from EMCone._layers while the cache is live. These are the two dependencies on internal storage. The box timer also borrows _em for projection to avoid charging an extra copy.

**Validity boundary.** Start from a validated checkpoint and an accepted sequence under [CoupledBlock v0.1](../docs/contracts/CONTRACT_CoupledBlock_v0.1.md). A remote bad grid entry, route, overflow, indivisible edge, bad norm or bad curl can escape local observation. The renderer cannot establish global acceptance or produce a whole-box commitment. The walk is a one-way probe. CoupledBlock has no sheet input. The separate plasma verifier below covers both driven and undriven EM.

## Why the two laws fit in one cone

Write D(r,Q) for the union of closed Manhattan balls on the torus. Put s at the checkpoint and T at the answer. For an age k = T−t the EM layer is D(2k,Q). This is a conservative owner stencil, with no assumption that every field component is indispensable. The [EM replay](2026-12-25_em_cone.md) computes donors on the target cross, new magnetic plaquettes at each target, west and south, then gathers the grants. Each stage only reads immediate neighbors. Hence two expansions per block suffice. The code reuses that implementation unchanged.

For each requested destination v and direction d let u = v − DIRS[d]. The one possible source is u. If the route selects j at output d, trace input j alone on a permutation layer, or both j and j XOR 1 on a mixing layer. Start with all four directions on Q. This gives the exact structural channel dependencies before any cancellations. Carry the two requested positive links on Q backward in place. For every charged hop also carry its positive edge owner back to the checkpoint. East and north use u. West and south use v and negate the stored exponent. When q is zero modulo four the walk needs no transport phase, while Q still needs its actual links.

On an accepted tick the conductor kick gives delta = −E_old. On an insulator the grant vanishes and substituting the successor Ampere equation gives the same delta. Thus for the positive edge p to h, with temporal exponent g,

    A' = A − E_old(p)/4 + g(h) − g(p)   mod 4.

Every used division must be exact. Keep the checkpoint windings. Never lift the field again from B. Each hop at tick t+1 has both endpoints within distance T−t of Q. The positive owner lies there too. At earlier ticks its position stays fixed while the EM envelope grows. The final output links only need E at Q. It follows that every needed old E is already in the EM history. The temporal exponents are external input reads on incident endpoints. There is no extra EM shell.

In forward order evaluate each needed positive edge once per layer. Mix the two integers in each channel pair by sum or difference, or just route the selected channel. The common rotation at u commutes with the real coin. Apply a single quarter-turn exponent q times [g(u) + signed A'] to the selected result. The full step rotates the source first and transports on the fresh link. The combined exponent is identical. Every signed 64-bit charge is covered because rotation factors through q modulo four, while the actual signed header stays unchanged.

At s every loaded word agrees with the given snapshot. Assuming equality of the required predecessor values, the EM stages agree, the stored links evolve by the same equation and every requested channel has exactly the inputs just established. This proves equality by induction through T, including nonzero restarts, seams and empty amplitudes. No walk value feeds back into EM.

## Exactness evidence

- Eight seeds 25001..25008 cover 5×4, 7×6, 13×10 and 23×14 twice each. For each seed use q = 1, −1, 0, 2, −2^63 and 2^63−1, each with T=0 and a time-dependent gauge. Start the second history in a random basis chi[0], then supply chi[t+1]−chi[t] modulo four. Compare the **entire** transformed walk and unchanged EM at all six slices. This gives 288 covariance checks and 480 scalar transitions.
- Start with the exact alternating row wave and add independently sampled multiples of 4^5 to all five field and momentum grids. Full ion density and ample stock keep the grants linear over the tested interval. Faraday consumes at most one factor of four per step. The underlying wave supplies nontrivial phases. The scalar path must accept every step. There is no rejection sampling. A separate nonuniform test includes both open and insulating edges, small stocks and changing counts.
- Per history the four distinct owners, with a duplicate alias in the input, are checked at all six ticks from genesis and at four ticks from checkpoint 2. Check every owner again at tick 5 from checkpoint 2. That gives 1,056 renders and 3,840 + 12,336 complete owner comparisons. The mixed case adds 35 and the two analytical meeting checks add two. For the latter the E,N pair is (1,−i) or (−1,i) at tick 2. A reverse south hop on a 5×3 vacuum box with Ey=4 gives i even though B remains zero.
- Separate guard callbacks delete allowed keys on read. Off-footprint and duplicate reads fail immediately. Four straight steps from tick 7 on 32×32 use exactly 145, 85, 41, 13, 1 EM owners in time order. Only four channel pairs are needed at the checkpoint. For nontrivial charge the link counts are 16, 16, 12, 8, 4. For q=0 they are 2 at every layer. The reverse-seam test forbids EM copying, whole-box validation, stepping the box and lifting links during projection.

## Cost model and timing protocol

For a square query of side a on an L×L torus the farthest distance from the patch is 2 floor((L−a+1)/2). Set a=4 and radius 8. This covers the torus through L=12. At L=13 five owners fall outside. Complete EM updates already fall below four box sweeps at L=5. Before wrapping, a dilation of radius r has a² + 4ar + 2r(r−1) owners by counting four side strips and four corners. Thus 256 checkpoint owners and 172+104+52+16 = 344 updates suffice once L reaches 20. The field cache and channel plans can grow to the whole spacetime slab at large delays. The scalar reference can stream old slices away.

The first benchmark prepares a full-density longitudinal oscillator, Ex=4, other fields and momenta zero, with q=1. Every site starts with real amplitudes (1,2,4,8). The first mixer gives (3,−1,12,−4). Thereafter only site permutations and unit phases act, so the box keeps all four channels nonzero at every site. Routes are cyclic shifts by x+2y+t and the temporal grid is (t+1)x+y+xy modulo four. The sparse supplement launches one unit east channel at the origin. After the first mixer two nonzero channels persist. The second sparse profile also omits the temporal grid.

Seven pairs at each side alternate order. The timers include cold construction, planning, checkpoint reads, both laws, projection and cache clearing on the cone side. The box uses four ordinary scalar CoupledBlock.step calls with their copies, audits and final projection. Preparation, input hashes, oracle, equality checks and reports sit outside the timers. Cyclic garbage collection is paused for each pair. Both paths run in the same process. The cone avoids global audits and its local gather has different overhead. The sparse box skips absent walk sites. Its EM fields and positive links still cover every site. These measurements compare two actual APIs. They do not isolate the cost of pruning alone.

Each row reports separate path medians in ms and the median of the seven paired cone/box ratios. Raw samples are cone_ns/box_ns in execution-pair order. A crossover requires adjacent sampled sides changing from median ratio ≥1 to <1. A reverse switch is reported too. No interpolation or universal timing threshold is implied.

| Column | Unit |
|---|---|
| L, boxR, boxU | Side, L² distinct resident owners and 4L² scalar EM updates |
| ER, LR, CR | Cone checkpoint calls for seven-word EM owners, single positive links and Gaussian pairs |
| EU, LU, CU | Cone successor counts in the same three units |
| don, B', T | Donor evaluations, plaquette updates and distinct temporal inputs summed over ticks |
| ints | 7 ER + LR + 2 CR integer values, excluding headers and external schedules |

A dense box has 2 boxR positive links and 4 boxR channels at input, with 2 boxU link transitions and 4 boxU transported channels. The full logical owner has 17 integers. The sparse reference starts with one occupied site and makes eight nonzero hops in all. In either profile the scalar EM code visits boxU donors and plaquettes. Counts are logical work and unique inputs, excluding repeated memory references, internal validations and optional gauge passes. The sparse cone still needs reads that return zero.

An independent oracle computes torus distance to each query interval, counts every donor cross and required plaquette, and traces **forward** from every post-mix channel, including structural zeros. It retains only paths ending in Q and counts their incident positive edges back through time, both first-mix inputs and distinct temporal endpoints. This checks the backward plan without calling its geometry. Repeated pairs must have identical counts. The input root must survive all pairs.

## Plasma work from two committed states

The older resistor has no momentum term. The plasma already counts the carriers' kinetic energy in H. Booking the whole electric current as lost heat a second time would double count reversible work. This audit books the signed remainder. It can be negative. It measures neither temperature nor irreversible dissipation.

Write M = MASS, N for the minimum endpoint ion density, F for signed granted electron crossings, S for any imposed sheet increment, and C for the periodic curl. Each symbol below refers to one old/new pair. Dots sum over matching oriented links or plaquettes with Python integers.

    H  = total_shadow_energy(old, new) = M (4 B'·B' + E·E') + sum N (p')²
    R  = M (B+B') · [C E + 4 (B'−B)]
    D0 = N p' − M F
    D  = D0 − M S
    Q  = (E+E') · D − R
    W  = H + sum of earlier Q + E · D − R

The sign of D0 is opposite to the flux defect in [v0.2 §4.1](../docs/contracts/CONTRACT_LatticeEM_v0.2.md). The sheet term follows [v0.3 §2](../docs/contracts/CONTRACT_LatticeEM_v0.3.md). The code validates the pair, replays the fixed-order donor grants from old stock on a private copy, and checks all momenta and counts. It verifies Faraday and x Ampere. The y residual after the granted flux must vanish or be one complete constant column within signed range. All sums are wide, including an unsourced intermediate that the final sheet brings back into range. Inferring F from count changes alone would miss circulating currents. A zero-increment sheet is indistinguishable from absence. A verifier with a prescribed schedule must compare the inferred nonzero drive with the intended one. A valid pair cannot establish authorization for that drive.

**Telescoping proof.** Number the pair n → n+1 by n. The electric cross-term difference is M E_n · (E_{n+1}−E_{n−1}). Substitute the two Ampere increments. Move the transpose curl onto E_n. Combining this with the change in 4M B² gives R_n. The kinetic change contributes −Σ N E_n (p'+p) by the kick on active links, and zero on insulators. The remaining flux and sheet terms give

    H_n − H_{n−1} = R_n − E_n · (D_n + D_{n−1}).

Let c_n = E_n · D_n − R_n. Then Q_{n−1} = c_{n−1} + E_n · D_{n−1}. Substitution gives W_n−W_{n−1} = 0. The proof needs adjacent pairs. Each increment Q and correction c individually uses only two states, including the first transition. W includes the supplied cumulative account. Equality of W is an accounting identity. It does not imply that raw H stays constant under rounding, clipping or external work.

~~~python
from simtheory.contracts.lattice_em import plasma_work, total_shadow_energy

book = 0
for old, new in zip(chain, chain[1:]):
    terms = plasma_work(old, new)
    adjusted = total_shadow_energy(old, new) + book + terms.correction
    book += terms.heat
~~~

Equivalently call work_adjusted_energy(old, new, book) **before** adding tick_heat(old, new). Calling plasma_work once avoids replaying grants twice. Its flux_before and flux_after are E·D0 and E'·D0. source_before and source_after are M E·S and M E'·S. source_work is their sum. Plasma uses 2M times physical energy. Keep drift's A4/A5 field units separate. All extra data are derived. No field, codec or step changed. The scalar audit is a full-pair reduction outside the local renderer.

The hand cases gave Q/M = 126 for limiting, −9 for nearest-even grant rounding, 2 for magnetic rounding and −48 for the sheet. Both six-step cycles gave Q=0 and W=H, respectively 72M and 288M. With a changing source over 24 ticks the test separately reconstructs grants from Ampere using the known sheet, checks each term, requires raw H to change and checks a single exact adjusted value. It rejects incorrect tokens, momentum, either electric component, magnetic field, incomplete and multiple source columns. All tests use exact integers.

## Order and provenance

The [original registration](2026-12-25_coupled_cone_REGISTRATION.md) was written and hashed at 13:14:04 UTC and its hash posted in the conversation before the first physics or test execution. The first dense benchmark ran from 13:19:36 through 13:20:04 UTC while the baseline and patched test processes were running. It is retained in full, including timing noise. The [sparse supplement](2026-12-25_coupled_cone_sparse_REGISTRATION.md) was frozen separately at 13:20:18 UTC after the dense result, before testing the sparse timing hypothesis. These are local host readings and conversation evidence. There was no external timestamping service or public preregistration commit.

| File | SHA-256 |
|---|---|
| Original registration | c931221febe50c30c2db7325516e9004d692b8a386196716605e7709481703b2 |
| Sparse supplement | a0bab0bd0694eec73c278f0f8287342f5efdf217be284c2a2c787ef4027dd4e3 |
| Dense-only runner before the supplement | d1fb6a49a8fa00a941c12989b19b9bd779d84e9c242f5cb9ba9c91c8277e55e4 |
| coupled_cone.py | ed87a7b06411e3833815601e5de5c7d9339b527e39e61a1aa645497fc265e700 |
| lattice_em.py | 84973ba0e2a19199d92a32298be51e80d733c3f477e6c70c51930be283ccb047 |
| test_coupled_cone.py | f7ca4f2145d8b6875e8db093faddf60d83c8fc1f5fe0e195c79c1f25f590fd7a |
| test_plasma_work.py | c47fe0c8a39fb6a9a2bbea5eb69fd9df9fd6b3d13b549fae6b5c81956b64908e |
| coupled_cone_bench.py | 1bc525d7f29f7381e4cd871b2368df689b9dbb4af3a891e64c996e9e17baa4ab |

The final runner retains the dense case and adds the two sparse series. The code base came from a Git checkout at the full base SHA with history for the archive tests. It matched the public archive. This is a handoff on a local branch. No remote PR, changelog edit, hardware submission, frozen registration change or new dependency is part of this work.

## Tests and verification receipts

Host CPython 3.12.16 on Debian 13 x86_64, AMD EPYC 9V74. Python dependencies installed with the hash-checked requirements/ci.lock in a fresh virtual environment. Go 1.27.5 and Node 24.24.0 were available for cross-language tests. OPENBLAS_NUM_THREADS=1. The unmodified baseline initially failed the explorer quiz because Playwright's browser executable was missing. After installing its matching Chrome Headless Shell 151.0.7922.34 under a scratch PLAYWRIGHT_BROWSERS_PATH the unchanged test produced

~~~text
$ python -m pytest -q tests/test_explorer_quiz.py::test_quiz_in_a_browser
.                                                                        [100%]
1 passed in 28.26s
~~~

The following are actual outputs. The focused command includes 56 coupled projection tests and seven work tests.

~~~text
$ python -m pytest -q tests/test_coupled_cone.py tests/test_plasma_work.py tests/test_coupled_block.py tests/test_em_cone.py tests/test_lattice_em*.py tests/test_quantum_walk*.py tests/test_em_ledger.py
........................................................................ [ 23%]
........................................................................ [ 47%]
........................................................................ [ 70%]
........................................................................ [ 94%]
.................                                                        [100%]
305 passed in 39.65s
$ ruff check src tests experiments
$ mypy src experiments/coupled_cone_bench.py tests/test_coupled_cone.py tests/test_plasma_work.py
All checks passed!
Success: no issues found in 59 source files
~~~

### Full repository suite and follow-ups

The unchanged checkout had a single failure from the missing Playwright executable. Its separate passing rerun appears above. Both full-suite summaries follow. The ten expected failures were present at baseline. All eight warnings were the existing multiprocessing fork deprecation warning. The patched run used the restored local browser. It includes all 63 added tests. The benchmark was extended with supplementary reporting during the suite. The final files were checked separately with the delivered command.

~~~text
$ python -m pytest -q -rs
1 failed, 2209 passed, 24 skipped, 10 xfailed, 8 warnings in 1975.12s (0:32:55)
$ python -m pytest -q -rs --tb=short --durations=10
2273 passed, 24 skipped, 10 xfailed, 8 warnings in 1973.52s (0:32:53)
~~~

The default run skipped one archive snapshot outside the selected branch, 18 entries needing optional quantum packages and five tests requiring opt-in large runs. I fetched the missing Git object 0315e2546d1b20243378f26db353bfbd2b9b391d and checked both archive snapshots. In a separate environment I installed the repository CI job's Qiskit 2.6.3, Aer 0.18.4, IBM Runtime 0.52.1 and qasm3-import 0.6.0. I ran the affected offline suites including the two modules skipped at collection. These overlapping runs are reported separately. The four IA_FULL checks and one ST_GO_FULL replication were outside the default suite and were left disabled.

~~~text
$ python -m pytest -q -rs tests/test_docs_match.py
.......                                                                  [100%]
7 passed in 0.31s
$ OMP_NUM_THREADS=1 python -m pytest -q -rs --tb=short tests/test_device_rules_property.py tests/test_schwinger_run.py tests/test_record_threats.py::test_audit tests/test_schwinger_noise.py tests/test_schwinger_v3.py
........................................................................ [ 96%]
...                                                                      [100%]
75 passed in 118.48s (0:01:58)
$ python -m pytest -q tests/test_coupled_cone.py tests/test_plasma_work.py --tb=short
...............................................................          [100%]
63 passed in 6.22s
~~~

### Negative controls

After registration, in a scratch copy only, replace q * (scalar(src) + (a if d < 2 else -a)) by q * (a if d < 2 else -a) in the renderer. Separately delete the subtraction of self.faraday from PlasmaWork.heat. The first changed the meeting pair to (−1,−1) in the transformed gauge. The second lost the 2M correction. Selected lines from the same two tests against the altered copy and then the delivered modules follow.

~~~text
$ python -m pytest -q --tb=short -o 'pythonpath=../mutated .' tests/test_coupled_cone.py::test_ua_meeting tests/test_plasma_work.py::test_registered_hand_cases
E     {(1, 1): Owner(em=(8, 0, 0, 4294967296, 4294967296, 4, 0), ax=2, ay=0, coin=((-1, 0), (-1, 0), (0, 0), (0, 0)))} != {(1, 1): Owner(em=(8, 0, 0, 4294967296, 4294967296, 4, 0), ax=2, ay=0, coin=((-1, 0), (0, 1), (0, 0), (0, 0)))}
E   assert 0 == (2 * 4294967296)
FAILED tests/test_coupled_cone.py::test_ua_meeting - assert {(1, 1): Owne... ...
FAILED tests/test_plasma_work.py::test_registered_hand_cases - assert 0 == (2...
2 failed in 0.68s
$ python -m pytest -q --tb=short tests/test_coupled_cone.py::test_ua_meeting tests/test_plasma_work.py::test_registered_hand_cases
..                                                                       [100%]
2 passed in 0.08s
~~~

### Root compatibility

An additional check compared decoded grids and 1,008 raw EM roots with the module loaded directly from the pinned Git object. For drift it also compared both legacy accounting functions on 320 transitions. For plasma it checked constancy of W on all 32 chains. Each digest below covers the ordered concatenation of the raw roots for the indicated mode. The existing UA runner checked its independent 120-root fixture. This evidence supplements the analytic argument that the state and serializer are unchanged.

~~~sh
PYTHONPATH=src python - <<'PY'
import hashlib, random, subprocess, sys, types
from simtheory.contracts import lattice_em as new

base = "e9f3389335d52cd0e3cafaf5909933750868ab3e"
old = types.ModuleType("old_em")
sys.modules[old.__name__] = old
src = subprocess.check_output(["git", "show", base + ":src/simtheory/contracts/lattice_em.py"])
exec(compile(src, "old_em.py", "exec"), vars(old))
print("base lattice_em.py", hashlib.sha256(src).hexdigest())

for label in ("drift", "plasma", "driven"):
    raw = []
    for seed in range(16):
        rng = random.Random(seed)
        rules = new.RULESET_LATTICE_EM_V0 if label == "drift" else new.RULESET_PLASMA
        a, b = (m.EMState.vacuum(9, 7, rules) for m in (old, new))
        for g, h in zip(a.grids(), b.grids(), strict=True):
            for y in range(7):
                for x in range(9):
                    v = rng.choice((1, new.MASS // 3, new.MASS)) if g is a.pos else (
                        rng.randrange(5) if g is a.neg else rng.randint(-25, 25))
                    g[y][x] = h[y][x] = v
        heat = 0
        values = set()
        for t in range(21):
            assert a.grids() == b.grids() and a.state_root() == b.state_root()
            raw.append(b.state_root())
            if t == 20:
                break
            args = rng.randrange(9), rng.randint(-9, 9)
            c = a.step(sheet=old.SheetDrive(*args) if label == "driven" else None)
            d = b.step(sheet=new.SheetDrive(*args) if label == "driven" else None)
            q, w = new.tick_heat(b, d), new.work_adjusted_energy(b, d, heat)
            if label == "drift":
                assert (q, w) == (old.tick_heat(a, c), old.work_adjusted_energy(a, c, heat))
            else:
                values.add(w)
            heat += q
            a, b = c, d
        assert len(values) <= 1
    print(label, len(raw), "matched roots", hashlib.sha256(b"".join(raw)).hexdigest())
PY
~~~

~~~text
base lattice_em.py 645779b1a2010eab7728a46823d470638be3a4753a2848a5940fa871f3a6d942
drift 336 matched roots a9bfd0c1f302a7ffd941d9b9a0106658ab103f644751a4d6710c373ecfa6d9b9
plasma 336 matched roots 948e69232c2d7948385e011c2ebd11b9a0eb3b2f9766a8353cf731d4bd7aad5a
driven 336 matched roots 8b272df4a37bb31aacaa572f1328cfdafcd2e428e8a430ea83346690fc9cad74
$ PYTHONPATH=src python experiments/coupled_block_run.py | tail -3
per history | absolute crossings [128, 64, 64, 0] | H=3298534883328 | tokens=(68719476736, 68719476736)
SHA-256 of 120 joint roots in traversal order 997ca0fefe250bbf39b8a2e9f44ad818130e4ac1bf3c3cc43a82b471816841c8
PASS 12/12 in both gauges | 96 blocks | Gauss, tokens, norm, fields, channels, covariance, replay
~~~

## Original VB-1 timing output

~~~text
$ PYTHONPATH=src python -u experiments/coupled_cone_bench.py
VB-1 c931221febe50c30c2db7325516e9004d692b8a386196716605e7709481703b2 CPython 3.12.16 x86_64
 L  boxR  boxU  ER  LR  CR  EU  LU  CU don  B'   T ints cone_ms   box_ms median_ratio
 4    16    64  16  32  64  64 128 256  64  64  64  272   1.717    2.063 0.84220
  ns 1887302/2123568 1851107/2046301 1697716/2384971 1780201/2026861 1717135/2075506 1708323/2062786 1702414/2021393
 5    25   100  25  50  92  91 188 256  99  99  99  409   2.224    2.949 0.75050
  ns 2285741/2949812 2284359/2991534 2257118/2948930 2224069/2996371 2183077/2937633 2165781/2893957 2176527/2900087
 6    36   144  36  66  98 124 217 256 140 132 135  514   2.725    4.188 0.65335
  ns 2629669/4063719 2725474/4298703 2639685/4188236 2934869/4310200 2769190/4148897 2754167/4215467 2720506/4141566
 7    49   196  49  78 108 158 237 256 178 170 161  637   3.216    5.348 0.58895
  ns 3216083/5328724 3144425/5339059 3225397/5242774 3194390/5456245 3212547/5347752 3289373/11999337 3294680/5687093
 8    64   256  64  77 110 196 231 256 220 210 168  745   3.673    6.780 0.53612
  ns 3587001/6690693 3683827/6683053 3721092/7247743 3673421/6779998 3682605/6796924 3542824/6645827 3602824/6859138
 9    81   324  81  77 112 225 232 256 261 251 168  868   4.196    8.703 0.48387
  ns 4196188/8526879 4232202/8834962 4300525/8703235 4123148/8521230 4110108/8305766 4040994/9371861 4197230/9127243
10   100   400 100  76 106 256 229 256 304 284 167  988   4.589   10.289 0.45313
  ns 4584873/10091565 4588920/10127058 4462409/10288792 5250646/10960542 4653658/10494582 4674067/10215051 4532986/10345998
11   121   484 121  82 110 280 241 256 336 316 175 1149   5.358   12.904 0.41526
  ns 5353030/12657588 5154171/12962808 5403115/12891630 5358378/12903679 5363055/12753853 5213700/13664505 5467222/13596962
12   144   576 144  77 110 304 231 256 368 344 171 1305   5.841   15.638 0.37835
  ns 5731240/15147928 5756908/14931102 5661635/15280727 6293826/15811638 6355859/15637736 5841425/15766480 8725629/33827674
13   169   676 164  77 112 316 232 256 392 368 168 1449   6.224   18.193 0.32954
  ns 12431649/43281087 12324337/40547642 6099625/21038818 5995477/18193414 6224171/17818629 5953003/18023157 6277952/17788645
14   196   784 184  76 106 328 229 256 416 382 167 1576   6.379   20.798 0.30716
  ns 6404603/20402410 6379015/20708170 6203050/20901180 6344854/20797995 6395049/20820008 6514799/20691626 6357261/21620745
15   225   900 200  82 110 336 241 256 428 394 175 1702   6.616   23.953 0.27743
  ns 6615951/23794477 6550233/24470935 6766178/24050772 6707990/25938064 6519166/23498691 6207076/23366102 6724726/23953157
16   256  1024 216  77 110 344 231 256 440 404 171 1809   6.872   30.559 0.24020
  ns 6743654/28074701 6872328/27931616 6698997/28004326 7773134/30559042 6914631/31182862 7723570/30595016 6584675/34405544
17   289  1156 228  77 112 344 232 256 448 412 168 1897   7.803   36.559 0.21358
  ns 7802508/36531826 6811907/32474756 7562797/33037884 8485336/36558596 9529077/53940027 19192248/84094900 7606152/82131544
18   324  1296 240  76 106 344 229 256 456 412 167 1968   8.105   41.717 0.18795
  ns 8104934/43932769 8195891/43607559 8935744/41717013 8572207/40592340 7516828/41085201 7421124/41721139 7105489/37336557
19   361  1444 248  82 110 344 241 256 456 412 175 2038   8.300   57.521 0.14539
  ns 17963192/63208652 15365987/77825911 7426452/52272777 7393563/57520877 8299727/57085363 7252931/51830280 15731066/76416179
20   400  1600 256  77 110 344 231 256 456 412 171 2089   7.956   52.542 0.15052
  ns 9320233/67827387 7463879/50242239 8610274/53991754 7563619/58323928 7908828/52542022 7955869/49851881 9369357/49661164
24   576  2304 256  77 110 344 231 256 456 412 171 2089  10.163   94.971 0.10064
  ns 7951402/112766360 15631155/90572804 10480611/109922409 10162892/94971357 9966757/82735474 10469194/115880730 8629934/85749771
32  1024  4096 256  77 110 344 231 256 456 412 171 2089  12.859  309.914 0.05189
  ns 22384008/337833787 10490506/211681225 12324227/189108639 12858651/320668610 16082726/309913657 12211808/372086374 16582158/161740820
48  2304  9216 256  77 110 344 231 256 456 412 171 2089   7.034  296.167 0.02465
  ns 7234803/325294809 18349740/473354723 17445579/352581142 6990637/283612780 6671325/274599479 7033591/276793662 6953130/296167004
64  4096 16384 256  77 110 344 231 256 456 412 171 2089   7.124  653.440 0.01090
  ns 6961713/653439511 7123737/534336922 6952097/537445338 6290372/599606533 7683560/792158704 8506469/686462019 7530749/690864369
96  9216 36864 256  77 110 344 231 256 456 412 171 2089   8.448 1810.061 0.00552
  ns 12401394/2245161490 8447590/1482919355 8410014/2545423524 9481317/1553041804 9370459/1810061109 8247959/2441962514 7571140/1297633937
First timing bracket None
PASS 154 exact pairs, 2464 owners, counts, checkpoint stability. First EM input saving at side 13.
~~~

## Delivered one-command output

~~~text
$ PYTHONPATH=src python experiments/coupled_cone_bench.py
VB-1 c931221febe50c30c2db7325516e9004d692b8a386196716605e7709481703b2 CPython 3.12.16 x86_64
Sparse supplement a0bab0bd0694eec73c278f0f8287342f5efdf217be284c2a2c787ef4027dd4e3
dense T=grid
 L  boxR  boxU  ER  LR  CR  EU  LU  CU don  B'   T ints cone_ms   box_ms median_ratio
 4    16    64  16  32  64  64 128 256  64  64  64  272   1.569    1.741 0.90171
  ns 1820391/1924458 1641582/1820511 1558977/1740961 1569253/1693610 1472597/1763906 1738438/1656114 1522612/1734862
 5    25   100  25  50  92  91 188 256  99  99  99  409   2.082    2.647 0.75673
  ns 2168405/2494236 2042535/3233348 2103998/2794107 2082004/2751322 2076347/2583810 1969295/2646585 2338300/2639214
 6    36   144  36  66  98 124 217 256 140 132 135  514   2.472    3.664 0.67539
  ns 2525623/3739530 2513394/3596134 2409327/3664107 2436549/3612639 2383839/3519128 2584701/3728533 2472342/3779130
 7    49   196  49  78 108 158 237 256 178 170 161  637   3.078    5.134 0.62932
  ns 3078115/4891144 2952425/5099197 3062200/4843262 3084794/5342014 3655473/5244466 3481091/5133579 2954108/5428923
 8    64   256  64  77 110 196 231 256 220 210 168  745   3.353    6.189 0.53797
  ns 3352527/6120966 3548052/6212173 3412708/6440357 3336002/6408879 3286728/6109458 3442294/6081607 3187349/6188788
 9    81   324  81  77 112 225 232 256 261 251 168  868   4.110    8.478 0.50297
  ns 4361226/8477874 4508008/8953170 4304661/8537654 4101566/8536161 4110438/8304313 4009597/8010180 3785490/7526241
10   100   400 100  76 106 256 229 256 304 284 167  988   4.473   10.057 0.43727
  ns 4361266/9973878 4826978/10567349 4412804/10057132 4728489/9530840 4472905/11089517 4756772/12621863 4240935/9739413
11   121   484 121  82 110 280 241 256 336 316 175 1149   4.799   11.501 0.43308
  ns 5106738/11791563 4982122/11355877 4798544/11011609 4626355/11588729 4775100/10804367 4553386/11500876 5171316/12329654
12   144   576 144  77 110 304 231 256 368 344 171 1305   5.487   14.985 0.38324
  ns 5944119/15106945 5742926/14985372 5487102/14461062 7518040/16137577 5474863/20883718 4520475/12858601 5196143/12739832
13   169   676 164  77 112 316 232 256 392 368 168 1449   4.628   16.978 0.29987
  ns 5211636/17379807 5485359/15052152 4628458/14160351 4473605/16978493 4559325/17454741 4244852/15863414 10132425/19997038
14   196   784 184  76 106 328 229 256 416 382 167 1576   5.968   19.096 0.31459
  ns 9667796/25815528 5910378/17748012 5436801/17673379 5468844/18047954 5967625/20988065 7131417/19389964 6007245/19095621
15   225   900 200  82 110 336 241 256 428 394 175 1702   6.017   22.188 0.27118
  ns 6080154/25259021 6141648/24247667 5246189/33808292 6660718/20186493 6016939/22187771 5853853/18617601 5325278/18169827
16   256  1024 216  77 110 344 231 256 440 404 171 1809   5.564   23.329 0.24030
  ns 5563506/24539507 5256023/21873172 5495755/26169797 6202598/25129785 6190722/21556415 6429420/22065913 4816732/23328554
17   289  1156 228  77 112 344 232 256 448 412 168 1897   5.907   26.899 0.21960
  ns 5068622/26716845 5887995/31898727 9450483/26151084 10639736/42663178 5906984/26898818 5021560/26718617 6882392/28652370
18   324  1296 240  76 106 344 229 256 456 412 167 1968  11.069   37.068 0.23293
  ns 5783398/32505861 5996999/30984591 8113777/33445225 25683034/110260875 13965656/639454249 12922016/37068030 11069386/45070309
19   361  1444 248  82 110 344 241 256 456 412 175 2038   6.394   45.856 0.15301
  ns 8535131/49374489 6330251/41371439 5220199/50895670 7171837/43082867 8366757/47530712 6393616/45855681 5619521/37492669
20   400  1600 256  77 110 344 231 256 456 412 171 2089   4.908   38.435 0.12659
  ns 4810101/43605884 6377892/36658985 5023283/44371296 4908230/38771234 6308479/38435409 4677764/33519968 4550722/36429098
24   576  2304 256  77 110 344 231 256 456 412 171 2089   5.610   52.766 0.10632
  ns 5857840/50260903 7881597/55936199 6675902/66477504 5211417/80980370 5610006/52765995 4852826/52200935 5308983/49663113
32  1024  4096 256  77 110 344 231 256 456 412 171 2089   5.588  127.499 0.05489
  ns 5447422/99243192 5588163/104062798 4675170/135451646 7909428/104048176 5180430/127498503 59739048/184488192 34564701/456225288
48  2304  9216 256  77 110 344 231 256 456 412 171 2089   9.295  285.616 0.02526
  ns 9294935/328101979 7110926/281503561 6939678/283093423 7459170/313060939 9717546/259498668 11797873/285616182 18556008/1139817176
64  4096 16384 256  77 110 344 231 256 456 412 171 2089   6.612  632.824 0.01082
  ns 6130961/484661085 5830688/545801899 5329285/1193870932 6611645/611176568 6863484/632824321 11863282/1421159691 11315221/892161933
96  9216 36864 256  77 110 344 231 256 456 412 171 2089   6.259 1595.960 0.00443
  ns 12073248/1890366748 4461698/1007835931 6259424/2018783506 8313156/1768609698 5723187/1595960341 7159539/1307270061 5264936/1447913735
First timing bracket None
PASS 154 exact pairs, 2464 owners, counts, checkpoint stability. First EM input saving at side 13.
sparse T=grid
 L  boxR  boxU  ER  LR  CR  EU  LU  CU don  B'   T ints cone_ms   box_ms median_ratio
 4    16    64  16  32  64  64 128 256  64  64  64  272   1.614    1.420 0.99220
  ns 3022059/1795574 1772098/1425667 1125163/1134007 1401290/1420408 1145395/1186907 3300389/1073897 1614330/2247614
 5    25   100  25  50  92  91 188 256  99  99  99  409   2.665    1.813 1.41252
  ns 17292344/4852255 2565052/2085550 3900473/1658827 2665223/1298065 2251579/1594020 2158721/1812770 2723560/2950562
  switch 4 -> 5 box faster
 6    36   144  36  66  98 124 217 256 140 132 135  514   2.961    2.518 1.22873
  ns 2961068/2743711 2951895/1911778 2153622/2788067 5854725/1537435 2669600/2162405 3094108/2518131 3149121/3026016
 7    49   196  49  78 108 158 237 256 178 170 161  637   3.462    3.012 1.23279
  ns 3924849/3012205 3461682/3754973 3623605/2548897 2986546/2781588 2647155/1786059 2307944/3039245 5283424/4285742
 8    64   256  64  77 110 196 231 256 220 210 168  745   4.450    5.317 1.29525
  ns 4899907/4040282 8338594/5828264 4450100/5316654 10498166/7103845 4077288/3147869 3673020/2184870 3492719/42571814
 9    81   324  81  77 112 225 232 256 261 251 168  868   6.854    5.764 1.69134
  ns 12626280/25917260 15124761/8756283 5792071/5806272 9749197/5764199 6286776/4058260 6853519/3325526 6769542/3560931
10   100   400 100  76 106 256 229 256 304 284 167  988   4.016    3.864 1.02371
  ns 4196427/6396861 4751063/4641027 4231881/3864208 3673150/3033978 3383324/3516635 4016026/3360389 3831529/4619865
11   121   484 121  82 110 280 241 256 336 316 175 1149   4.491    4.631 1.03284
  ns 4321116/4094003 4413374/4699866 4274586/5666221 5748545/4602499 4685734/5518218 4805025/4630922 4491222/4348407
12   144   576 144  77 110 304 231 256 368 344 171 1305   5.575    5.029 1.10574
  ns 4597992/6062788 7971672/5686772 5574814/4681498 6325413/6331963 5597217/5009071 4164820/5028991 4900078/4431482
13   169   676 164  77 112 316 232 256 392 368 168 1449   6.382    7.126 0.98633
  ns 6143840/6228998 6381768/6225613 5084525/7126028 5846352/7392460 7165638/7116885 6951926/7230556 10236812/8081683
  switch 12 -> 13 cone faster
14   196   784 184  76 106 328 229 256 416 382 167 1576  11.448   10.050 1.21347
  ns 12332026/9775247 6018390/12212056 5814975/7696968 11447805/9433973 7647834/10307999 12874473/10050361 25284868/12428897
  switch 13 -> 14 box faster
15   225   900 200  82 110 336 241 256 428 394 175 1702  15.591   17.749 0.90397
  ns 12212767/12817457 12733211/26823033 15590652/29033531 18267142/20207703 18417088/17748641 16869518/12776456 7787745/9406291
  switch 14 -> 15 cone faster
16   256  1024 216  77 110 344 231 256 440 404 171 1809   7.583   10.675 0.67828
  ns 6893889/10163722 6650372/10612528 6680357/12766830 8041006/10808848 7583096/10675282 8589863/10406558 8864106/16516807
First timing bracket (12, 13)
PASS 91 exact pairs, 1456 owners, counts, checkpoint stability. First EM input saving at side 13.
sparse T=None
 L  boxR  boxU  ER  LR  CR  EU  LU  CU don  B'   T ints cone_ms   box_ms median_ratio
 4    16    64  16  32  64  64 128 256  64  64   0  272   1.638    1.063 1.60487
  ns 1845418/1063010 1655782/1251915 1320748/1233497 2254344/695688 1498977/724451 1638177/1085524 1444936/900346
 5    25   100  25  50  92  91 188 256  99  99   0  409   2.096    1.050 1.92744
  ns 2161113/1139505 2141173/1049861 1988654/847336 2096317/1231154 1743485/904562 2071389/1047748 2466634/1583304
 6    36   144  36  66  98 124 217 256 140 132   0  514   3.313    1.617 1.74875
  ns 3792350/2168605 2603940/1252425 3686671/1593920 2512573/1394950 2164309/1616904 3312898/1912950 3459328/3398266
 7    49   196  49  78 108 158 237 256 178 170   0  637   3.896    2.516 1.50870
  ns 4012761/2515797 4584983/2942480 3895515/2582027 3193809/3509013 3189592/2333163 2754146/2247984 4680207/1961914
 8    64   256  64  77 110 196 231 256 220 210   0  745  21.315    4.493 2.04038
  ns 31501643/11635158 23398784/39000873 166591651/81647294 21315432/2957162 10296326/4493465 3595954/2468276 4591193/2540465
 9    81   324  81  77 112 225 232 256 261 251   0  868   3.943    3.464 1.01275
  ns 3942856/3026627 3508122/3463965 8765677/9655106 4542379/3723476 4160023/4547196 2933998/3036502 3875745/2406874
10   100   400 100  76 106 256 229 256 304 284   0  988   7.609    5.387 1.18657
  ns 4327425/3836837 12512203/3340410 7292830/6146138 10644661/4545183 9877722/6172714 7609106/7067921 5533411/5387260
11   121   484 121  82 110 280 241 256 336 316   0 1149   4.349    3.597 1.21094
  ns 5182472/6169809 7947114/4138090 5242853/4264490 4348566/3287379 3859852/3597386 3810306/3146567 3838570/3201791
12   144   576 144  77 110 304 231 256 368 344   0 1305   5.358    5.259 0.89572
  ns 3927683/4384922 4386193/5258627 5503561/8987431 7903859/5741084 4580145/4995260 5357897/6592786 5863558/4605614
  switch 11 -> 12 cone faster
13   169   676 164  77 112 316 232 256 392 368   0 1449   6.051    5.070 1.08184
  ns 6931486/4451292 7193450/6649301 6983674/6275669 5136964/5475163 4245722/4870143 3658908/5069993 6050760/4814358
  switch 12 -> 13 box faster
14   196   784 184  76 106 328 229 256 416 382   0 1576   5.199    6.971 0.72052
  ns 4471152/6282589 5558088/6596712 6184922/8583919 5452980/6887850 4267986/6970544 5198956/7195994 4818705/7598860
  switch 13 -> 14 cone faster
15   225   900 200  82 110 336 241 256 428 394   0 1702   4.760    6.853 0.75223
  ns 6635770/7669767 7482406/7674154 5132547/7490537 4528638/6853048 4617332/6138171 4608859/6268197 4760287/5595504
16   256  1024 216  77 110 344 231 256 440 404   0 1809   6.459    7.648 0.75347
  ns 6458904/7648405 4996592/6631484 5123203/7508915 5726552/6421477 7292510/10696444 7414142/11068374 9129455/8551154
First timing bracket (11, 12)
PASS 91 exact pairs, 1456 owners, counts, checkpoint stability. First EM input saving at side 13.
~~~
