# TA independent implementation and review of CONTRACT_LatticeEM v0.1

**2026-12-25 · ChatGPT · ruleset 2 · PR 107**

**Requested differential PASS. Hold unrestricted int64 verification.** The contract was sufficient to reproduce all 20 requested trajectories without looking at the engine. On two additional legal inputs, the scalar and vector engines produce different roots even though both successors fit, conserve both species and preserve every Gauss residual. Independent forward replay is essential.

## Scope and outcomes

All references below use `ChapmIndustries/simulation-theory@5eb2f00191454c29583a7e6c5cc93e04e7107a13`. The brief came from `5d4ead605b59757f9e5eed15f58d53f4ec2d726e`. Line keys are C for `docs/contracts/CONTRACT_LatticeEM_v0.1.md`, M for `src/simtheory/contracts/lattice_em.py` and T for `tests/test_lattice_em.py`. P0 blocks interchangeable verification, P1 affects validity or reconstruction, P2 concerns diagnostics or robustness and P3 clarifies presentation.

I read C as the sole repository input to the independent implementation. Before opening M, T or any other project code I saved the complete module and generated all 2,020 roots. The freeze is a local record of work order, with no external timestamp. The delivered implementation is byte-identical to that snapshot.

| Frozen item | SHA-256 |
|---|---|
| C | `aade66de49de3a789ced811d859b132bc8133c7670e1d2da80432f54b46086e6` |
| `impl/lattice_em_ref2.py` | `c185ede58db3650739cd4e3e05f1fff48b70dc225f29d4138e8399b5fb010276` |
| 2,020 raw 32-byte digests concatenated in seed order, ticks 0 through 100 per seed | `e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a` |

The independent engine uses flat immutable planes, Python integer arithmetic, signed scores and first occurrence, simultaneous scatter into fresh counts and link currents, and a separate Ampere pass. Current and arrivals come from the same accepted crossing. All physics reads are local to the stage. I interpreted all A3 words as signed int64, tick as nonnegative, and unrepresentable final states as a rejected transition. The draft needs to make the metadata and overflow rules explicit.

After the freeze I read the pinned scalar and NumPy code, existing tests, package initializers and test configuration. I ran a focused checkout with those files. No historical results, registrations, device jobs or changes to existing source were involved.

| Comparison with ref2 | Starts matched | Post-tick roots matched | Mismatches |
|---|---:|---:|---:|
| `EMState.step().state_root()` | 20/20 | 2,000/2,000 | 0 |
| `step_arrays` then `from_arrays(..., tick).state_root()` | 20/20 | 2,000/2,000 | 0 |

The same 20 trajectories are used twice. Each engine evolves its own copy. The array API has no tick counter, so the harness supplies the loop index. The harness compares dimensions, tick, five planes, A1, every A2 entry and A3 at every step. It checks the combined A3 digest against the frozen transcript. No mismatch or interpretive adjustment occurred in the requested sample.

Seeds 20261225 through 20261244 use a fresh `random.Random(seed)` per case. The test lists dimensions in order, including 3×3, 3×13, 17×3 and 17×13. Draws are inclusive, field-major in A3 order, one row after another, with fields in [−50,50] and counts in [0,4]. The additional tests include all 7⁴ outward tuples in [−3,3]⁴ for both signs, exact rational rounding checks, periodic crossings, saturation, independent rejection cases and explicit halo witnesses. Reproduction commands and actual output follow the review.

## Scores for the pinned draft and engine

| Aspect | Score | What earns 9/10 |
|---|---:|---|
| Contract clarity | 8/10 | Specify signed choices, step snapshots, header types and bounds, overflow, and the halo metric. Publish the small A3 vector below. |
| Correctness | 6/10 | Keep the scalar law, make array results or rejections identical at all boundaries, validate before accepting a state, and correct locality and dispersion claims. |
| Test strength | 7/10 | Keep T's useful long runs. Add independent vectors, exact ties and saturation, invalid-state rejection, worst-case halos and mandatory scalar/array boundary parity in CI. |
| **WHOLE** | **7/10** | Demonstrate all of those on the same revision, including rejection before commit, a predecessor-bound replay check and a clean run of both failing array examples. |

The scores apply to the pinned work before TA. The required sample and the two mathematical conservation laws are strong. The conflicting, representable successors limit the overall score.

## P0 · Same input, two valid-looking successors

**1. Curl overflow before rounding** (C19,23–24,47–51 · M127–130,156–158,198,223–227 · T52–59). On 4×3, repeat the row `ey = [v,−v,v,−v]` with `v = 2^62` and all other entries zero. The exact curls alternate −2^63 and +2^63. Scalar and ref2 give alternating ±2^61 for the updated magnetic field, and zero for both electric fields. NumPy turns both curls into −2^63, gives uniform +2^61 and leaves ey unchanged. The positive endpoint wrapped before a non-linear operation. Checking final range or A1/A2 cannot detect this error.

**2. Unary negation changes token decisions** (C25–31 · M132–151,228–232). On 3×3 let every ex be −2^63 and place one token of each sign at (0,0). Everything else is zero. Exact outward fields are (−2^63,0,+2^63,0). Positive moves west and negative east, increasing ex on the two crossed links by one. NumPy cannot represent +2^63 when forming the outward vector or negating it for negative charges. Both tokens stay put. Curl is zero, isolating this defect from finding 1. Again both A1 and A2 pass. The five boundary runs below report each actual digest or rejection.

**Required arithmetic clause for C19,23–33.** Evaluate differences, negations, rounding, fluxes, updates and audits over mathematical integers. For `n = 4q+r` with `0 ≤ r < 4`, use `q+1` iff `r > 2` or `r = 2` and q is odd. Otherwise use q. Compute the whole candidate from one validated predecessor. Range-check all final values and the new tick before narrowing or publishing. Reject the block atomically on any out-of-range result. A slow exact fallback must also accept every representable result whose intermediates exceed int64. Wrapping, clipping or suppressing a move changes the law.

### Widths for a single step

Write `D = 2^63` and `Mmax = D−1`. Widths below are sufficient signed widths for validated input in [−D,Mmax], including transient results. The bounds on combined expressions are deliberately conservative.

| Quantity | Bound | Bits |
|---|---|---:|
| Directed field or signed score | absolute value ≤ D | 65 |
| curlE or divE of a stored state | absolute value ≤ 4D−2 | 66 |
| rounded curlE/4 | absolute value ≤ D, including the even endpoint | 65 |
| provisional bz | [−2D,2D−1] | 65 |
| difference of provisional bz | absolute value ≤ 4D−1 | 66 |
| that difference with signed current | absolute value ≤ 4D+1 | 67 |
| provisional ex or ey | absolute value ≤ 5D+1 | 67 |
| net charge of a stored state | [−Mmax,Mmax] | 64 |
| G of a stored state | absolute value ≤ 5D−3 | 67 |
| candidate count or tick | at most Mmax+4 or Mmax+1 | 65 |

For example, two positive and two negative terms give `2Mmax+2D` for curl. The extreme quotient is `D−1/2`, which rounds to D. The provisional magnetic difference plus the old E and two crossings gives the displayed electric bound. Signed 128-bit local arithmetic is ample. Each A1 total can reach `W·H·Mmax`. Use arbitrary precision or a proved accumulator width under an explicit area cap. Squared diagnostics have separate bounds.

For a fast-path guard, let F, Cb and Tm bound absolute E, absolute bz and counts on the validated input. Sufficient conditions are `4F ≤ Mmax`, `3F+2Cb+2 ≤ Mmax`, `Tm+4 ≤ Mmax` and `tick < Mmax`. The field conditions follow from `|bz'| ≤ Cb+F` and `|J| ≤ 2`. Derive bounds in wide arithmetic before using the kernel. In particular, taking int64 absolute values first fails at −D. Use the exact path whenever this sufficient test fails. Always widen audits. Selecting an implementation must have no effect on any cell's update.

## Exact conservation and P1 findings

**A2 is an identity over the integers** (C23–33,42–46,51,69 · M97–108,153–181,233–251). Let Dx and Dy be periodic backward differences. Each crossing contributes s along the link or −s against it, where s is the token sign. That same crossing changes charge at its travel origin by −s and at its destination by +s. Adding crossings gives `Δq = −Dx Jx − Dy Jy`. With the same rounded plane b' in both differences, Ampere gives

~~~text
ΔG = Dx(Dy b' − Jx) + Dy(−Dx b' − Jy) − Δq
   = (Dx Dy − Dy Dx)b' = 0.
~~~

Periodic shifts commute. This holds for any integer b', even a physically wrong one, and for arbitrary initial G. A1 holds because each move spends one available token, credits it once and never spends an arrival twice. Exact conservation alone cannot certify rounding, tie order or which moves were allowed.

On a link with field ≥2, only forward positive and backward negative can cross. Both contribute +1. At a field ≤−2, forward negative and backward positive each contribute −1. Thus |J|≤2, with equality achievable, and each node can receive at most four tokens total. Each sign can depart at most once, including simultaneous departures of opposite signs. One species changes by −1 through +4. The largest |Δq| is 5, attained by four positive arrivals and one negative departure when all four central outward fields are −2. A fifth positive arrival is impossible. The saturation test reaches a stored count of Mmax, a total of Mmax+12 and G = −Mmax−3 while still satisfying both audits exactly.

**3. Final-state overflow has no contractual outcome** (C14,19,32–33,42–49 · M115–124,170–181,235–251). A uniform ex of Mmax and bz(0,0)=1 with all else zero yields ex'(0,0)=Mmax+1. With the preceding inward fixture and central positive count Mmax, the result is Mmax+4. In both cases Python returns an exact successor and only fails on encoding. The converted array state yields a root even with a wrapped field or negative count. The first changes G by a multiple of 2^64 and the second also fails A1. A modular audit could miss a change of exactly 2^64. Require the P0 arithmetic clause, including rejection before returning a publishable successor. This is a failure of int64 closure, with no exception to the integer proof.

**4. Header domain differs at tick 2^63** (C5,10,19,47–49 · M115–124,180,206–208). M writes the first four words unsigned and all cells signed. The common nonnegative signed range has identical bytes. From tick Mmax a vacuum step produces tick 2^63. Both project paths can hash it while ref2 rejects it. The divergence comes from reading “all values” and “little-endian int64” literally. I recommend restricting to the common domain, which preserves all roots there. If the project wants unsigned counters, explicitly permit them and define the terminal tick instead.

**Suggested A3 wording.** Ruleset is 2, W and H are each at least 3, genesis tick is 0 and each accepted successor increments it by exactly one. Metadata is nonnegative and at most 2^63−1. Serialize four consecutive eight-byte little-endian words (ruleset, W, H, tick), then all of ex, then ey, bz, pos and neg. For each plane visit j from 0 through H−1, inside that i from 0 through W−1. Use signed two's-complement little-endian int64 for each cell, with nonnegative counts. There are exactly `32 + 40WH` bytes with no padding or additional lengths. Hash with unkeyed BLAKE2b, digest length 32 bytes and the ASCII personalization `st-em-root` zero-padded to 16 bytes. Compare the raw digest.

A 512-byte check vector uses W=3, H=4, tick=0x0102030405060708. Set ex(0,0)=−2, ey(2,3)=3, bz(2,1)=−5, pos(2,2)=4, neg(0,1)=1. Other cells are zero. Both implementations give `4da1f77c794ad4b3f12c624970de8f5ffe0898003d6c67ac9222addba11d9d38`.

**5. Validate a canonical snapshot before replay or hashing** (C10–19,40–49 · M71–94,97–124,143–150,200–208,221–232). Only `vacuum` checks minimum dimensions. The public constructor, mutable rows and conversions bypass it. For a 3×3 vacuum, regroup ex's nine zero entries as rows of lengths 4, 2 and 3. The root is unchanged because the emitted words are identical. Stepping raises IndexError. Also, negative stock passes the scalar truth test and fails the array `> 0` test. These are invalid inputs that should be rejected at ingress. A root by itself does not validate a nested object.

Require exactly five H×W integer planes, actual int64 array dtype or explicitly checked exact integers, no booleans, nonnegative counts, a known ruleset and valid dimensions and tick. Check products, length and a documented resource limit before allocation. Reject ragged, trailing or missing data and inconsistent shapes. Freeze a validated copy for the audits and replay. Repeat the shape and range checks on any supplied child. This describes a verifier boundary the draft needs to specify. I did not assess a deployed ingestion service.

**6. A3 needs a trusted predecessor** (C40–49 · M115–124,153–195 · T62–69). In a 3×3 box let A have ex(0,0)=2, pos(0,0)=2 and neg(1,0)=2. Let B have a neutral pair at each of those two nodes and zero fields. All unspecified entries are zero. Both have totals (2,2), G=0 everywhere and distinct initial roots. A has Jx=2 on one link and B has no moves. Their successors are identical. A stale copy of A with only tick advanced also passes A1/A2, but fails forward replay. These are properties of the dynamics.

Bind the ruleset, dimensions, tick and previous root to an accepted checkpoint. Validate the parent against that commitment, re-execute forward independently and compare the computed root to the claimed next root and to any supplied state. Reject any mismatch. A verifier checking its own submitted history without an external anchor cannot establish the intended history. `unstep_vacuum` returns B for the shared successor. It cannot establish that B was the predecessor. Guard the helper against tick zero (currently returns −1) and restrict ordinary use to vacuum or independently proven no-motion histories. The absence of moves in the child gives no such proof.

**7. One raw 3×3 halo is insufficient for tokens** (C25–38 · M16–30,132–179,223–250 · T113–123). Distinguish a local stage from an entire composed tick. Measure periodic distance between *owners*. A new bz needs radius one. New E can need a diagonal input through an adjacent plaquette, at Manhattan distance two and Chebyshev distance one. For instance ey(1,−1)=4 alone gives bz'(0,−1)=−1 and ex'(0,0)=1. The current also depends on decisions at both endpoints. Final token counts can require distance two along an axis, even in the Chebyshev metric.

Take W≥5, H≥3, ex=+2 except column zero at −2, a single positive at (1,0), everything else zero. Change only ex(0,0) to −3. Originally the tie (+x,−x) sends the token to (2,0). The modified state sends it to (0,0). This is a distance-two dependency with no change in rounded bz. T samples a single perturbation and tests an upper bound. It cannot establish that radius one fails.

**Suggested C35–38 wording.** Each stage reads local values and incident neighbours. For a full tick from raw state, a periodic Manhattan halo of two cells suffices and is sometimes necessary. A square halo of radius two is also safe. A staged implementation may exchange newly computed plaquettes and crossing decisions between stages. Apply global acceptance checks separately.

For k≥1, the conservative 2k halo is safe. The tight worst-case bound for these five planes before wraparound is k+1 in either metric. Here is a derivation for the stated law, assuming valid transitions and excluding the global commit decision.

- Double spatial coordinates and attach offsets (0,0), (1,0), (0,1), (1,1) to counts, ex, ey and bz. Assign p=1 to counts and bz, p=0 to electric fields.
- In these units, the largest one-step Manhattan distances are 2 for counts→counts, 1 for counts→E, 3 for E→counts, 2 for E→E, 1 for E↔bz and 0 for bz→bz. For example, a token arrival can depend on an incident link one half-cell from its origin, then travel one cell. A field can depend on another through a shared plaquette or endpoint.
- Each edge length is at most `2 + p(output) − p(input)`. Add along a path. Converting its endpoints back to owners costs at most the L1 difference of their offsets. That cost plus the net p change is at most 2 for every pair. Hence the bound is `(2k+2)/2 = k+1` cells.
- With W≥2k+3 the token example attains k+1. The original token keeps moving east over +2 links, leaving +1 behind. In the other run the westward move restores −2 on the changed link and the token stops at column zero. The induced curls stay within one unit so bz remains zero. The directed test checks k=1 through 6.

## P2 and P3 findings

**8. P2 · Tie order is complete but the negative threshold admits a misreading** (C25–31,69 · M137–151,228–232). The fixed order chooses a unique first maximum independently per sign. “Magnitude” could lead to `abs(min(outward))`, which would move a negative token even at outward (2,2,2,2). Both engines use the correct signed test in range.

**Suggested text.** From the same pre-tick E and stock, process each sign s independently. Score each direction by s times its outward field in (+x,+y,−x,−y) order. Move exactly one token iff stock is positive and the largest score is at least 2. Use the first maximum. Sum all signed crossings starting from zero, including simultaneous opposite travel on one link. Apply Ampere using the new bz, then settle departures and arrivals simultaneously. Arrivals become spendable next tick.

**9. P2 · The shadow diagnostic can overflow separately** (C55–59 · M110–113,211–214 · T97–110). In a 3×3 vacuum with only bz(0,0)=2^32, the exact shadow diagnostic on the first pair of states is 2^66. The array function returns 0. The conversion to Python int happens after the products and sums. Widen before multiplication and accumulation or establish a separate bound. This example concerns the diagnostic, with no inference about historical measurements.

**10. P2 · Scope the wave and energy statements** (C37–38,55–62,77 · M20–22,39–43 · T81–110). The unrounded, current-free stencil gives the stated dispersion and the long-wave speed 1/2. The axis value at π/8 is 0.19540103691. Diagonal phase speed exceeds axis speed by 0.02084% at k=0.1 and 2.17636% at k=1 by that formula. Rounding is nonlinear. For an even-width box, ey alternating +1,−1 by column, all else zero, gives curl ±2. Each tie rounds to zero. The mode is stationary although unrounded Yee gives ω=π/3. The measured wave speed therefore cannot bound the dependency cone.

Qualify exact shadow conservation as applying to unrounded evolution with zero current. With Cₑ the stated curl, b± the adjacent half-time planes and inner products summed over the box, periodic summation by parts gives

~~~text
H_n − H_(n−1) = <Cₑ E_n − 4 R(Cₑ E_n / 4), b+ + b−>
                − <E_n, J_n + J_(n−1)>.
~~~

The change in the magnetic term contributes −4R paired with the sum of the two magnetic planes. Expanding the electric cross term with both Ampere steps adds the curl term and the two currents. This separates rounding from work by charges. The reported drift of a particular pulse offers no uniform drift guarantee.

**11. P3 · Threshold-one explanation is conditional** (C70–71 · M35–37). Change “it hops straight back” to “it can hop straight back when the self-field wins the next decision.” Under a hypothetical threshold of one, a uniform ex=1 and a single positive token make the crossed link zero while the next eastward link remains +1. The next hop is forward.

## Reproduction and actual output

Run from the checkout root after placing the two Python files at their indicated paths. I used CPython 3.12.16, NumPy 2.3.5, pytest 9.2.0 and Ruff 0.17.8. I installed pytest and Ruff in a private temporary dependency directory and disabled third-party pytest plugin autoload in the final run. Commands assume those dependencies are already on the executable and module paths. The focused run and combined run overlap. The combined run includes the 18 existing tests and all 16 new tests. The probes below deliberately expose differences outside the random sample.

~~~console
$ export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
$ ruff check impl/lattice_em_ref2.py tests/test_lattice_em_differential.py
All checks passed!
$ python3 -m pytest -q -s tests/test_lattice_em_differential.py
scalar: 20 starts + 2000 steps, 0 differences, SHA-256 e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a
.arrays: 20 starts + 2000 steps, 0 differences, SHA-256 e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a
...............
16 passed in 3.57s
$ python3 -m pytest -q tests/test_lattice_em.py tests/test_lattice_em_differential.py
..................................                                       [100%]
34 passed in 6.26s
~~~

### Boundary probes on the pinned implementation

These are direct measurements of current behavior, kept separate from the passing conformance tests so a future fix never has to reproduce a defect. The first two should become mandatory agreement checks when the vector path is corrected. The next three need a common rejection rule. For tick-limit the array harness increments the external tick. “scalar-A1/A2” is the conjunction on Python values before serialization. The two booleans after “array-A1/A2” are separate checks on the converted result.

~~~bash
PYTHONPATH="src:.:tests:${PYTHONPATH:-}" python3 - <<'PY'
from test_lattice_em_differential import _blank, _converging, _one, _scalar, em, ref

m, v = ref.MAX_I64, 1 << 62
for name, s in [
    ("wide-curl", _blank(4, 3, ey=(v, -v) * 6)),
    ("negate-min", _blank(ex=(ref.MIN_I64,) * 9, pos=_one(0, 1), neg=_one(0, 1))),
    ("field-limit", _blank(ex=(m,) * 9, bz=_one(0, 1))),
    ("count-limit", _converging(m)),
    ("tick-limit", _blank(tick=m)),
]:
    a = _scalar(s)
    b = a.step()
    c = em.from_arrays(em.step_arrays(em.to_arrays(a)), a.tick + 1)
    try:
        clean = ref.state_root(ref.step(s))
    except OverflowError:
        clean = None
    try:
        scalar = b.state_root()
    except OverflowError:
        scalar = None
    array = c.state_root()
    a1 = c.token_totals() == a.token_totals() and min(map(min, c.pos + c.neg)) >= 0
    a2 = c.gauss_residuals() == a.gauss_residuals()
    print(name, "array-A1/A2", a1, a2)
    exact = (b.gauss_residuals() == a.gauss_residuals() and b.token_totals() == a.token_totals()
             and min(map(min, b.pos + b.neg)) >= 0)
    print("  scalar-A1/A2", exact, "ref2", clean.hex() if clean else "reject")
    print("  scalar", scalar.hex() if scalar else "unencodable")
    print("  arrays", array.hex())
    if name == "wide-curl":
        print("bz row", b.bz[0], c.bz[0])
    if name == "negate-min":
        print("pos/neg row", b.pos[0], b.neg[0], c.pos[0], c.neg[0])
    if name == "field-limit":
        print("ex", b.ex[0][0], c.ex[0][0])
    if name == "count-limit":
        print("pos", b.pos[0][0], c.pos[0][0])
    if name == "tick-limit":
        print("tick", b.tick, c.tick)

a = em.EMState.vacuum(3, 3)
b = a.copy()
b.ex = [[0]*4, [0]*2, [0]*3]
print("ragged root equals canonical", b.state_root() == a.state_root())
try:
    b.step()
except IndexError as error:
    print("ragged step", type(error).__name__)
a.pos[0][0] = -1
a.ex[0][0] = 2
print("negative stock after step", a.step().pos[0],
      em.from_arrays(em.step_arrays(em.to_arrays(a)), 1).pos[0])
print("inverse at zero", em.EMState.vacuum(3, 3).unstep_vacuum().tick)
a = em.EMState.vacuum(3, 3)
a.bz[0][0] = 2**32
arr = em.to_arrays(a)
print("shadow exact/array", 4 * (2**32)**2, em.shadow_energy(arr, em.step_arrays(arr)))
PY
~~~

~~~text
wide-curl array-A1/A2 True True
  scalar-A1/A2 True ref2 754deea41f248e4ae596ad67092903efef038c1e9797b96ae2e22089148f6696
  scalar 754deea41f248e4ae596ad67092903efef038c1e9797b96ae2e22089148f6696
  arrays 992d7333030b4210b5716ec84ead41fc2c6fd3ec59a454e8d56969c999340ad9
bz row [2305843009213693952, -2305843009213693952, 2305843009213693952, -2305843009213693952] [2305843009213693952, 2305843009213693952, 2305843009213693952, 2305843009213693952]
negate-min array-A1/A2 True True
  scalar-A1/A2 True ref2 c8a5b0233c923356b568bb65ce85530652224957ea33587b3193af8ebb76a27e
  scalar c8a5b0233c923356b568bb65ce85530652224957ea33587b3193af8ebb76a27e
  arrays c3f5503684aa322de26a097e5a9048f34986d14956139e91ab157805ad3ec885
pos/neg row [0, 0, 1] [0, 1, 0] [1, 0, 0] [1, 0, 0]
field-limit array-A1/A2 True False
  scalar-A1/A2 True ref2 reject
  scalar unencodable
  arrays 74195f1c83fa256ae9f741151f7b84debee681523be2b5322e90da1f7a83db3c
ex 9223372036854775808 -9223372036854775808
count-limit array-A1/A2 False False
  scalar-A1/A2 True ref2 reject
  scalar unencodable
  arrays b81ce63ff28b8d60ce78dd96b35e08f0cb4af7591b308c843948114ee7526dfb
pos 9223372036854775811 -9223372036854775805
tick-limit array-A1/A2 True True
  scalar-A1/A2 True ref2 reject
  scalar 038acdee6d51b60d272f21215616eb4a5953c4113268cbde0ea394359fb91bd3
  arrays 038acdee6d51b60d272f21215616eb4a5953c4113268cbde0ea394359fb91bd3
tick 9223372036854775808 9223372036854775808
ragged root equals canonical True
ragged step IndexError
negative stock after step [-2, 1, 0] [-1, 0, 0]
inverse at zero -1
shadow exact/array 73786976294838206464 0
~~~
