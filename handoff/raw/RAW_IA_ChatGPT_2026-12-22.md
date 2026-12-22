# Brief IA — results and handoff

**Verdict: HOLD CG-v1.** The unrestricted degree-four calculation succeeded through K = 16 at all three densities. The unrestricted K = 64 calculation remains unresolved.

The most important finding is that **the degree-four correction at density 1/4 through tick 16 has the opposite sign from the earlier small-box extrapolation.**

Base commit `b8f85b661e578517a2fbb9876b19062bc4dbf453`. I reconstructed the pinned tree from the preceding checkout and the 23 GitHub file changes, checking the fetched blob hashes.

No registered execution was performed. I did not consult CE-v1 or CF-v1 measurements or verdicts.

## 1. Full 64 × 64 results

All values below use

\[
E_K=\sum_{t=3}^{K}\left[c(t)-\frac14(1-3d(1-d)^3)^t\right].
\]

| Density | K | Pair | Degree three | Degree four |
|---|---:|---:|---:|---:|
| 1/8 | 16 | 0.057090768821926 | 0.062646073829441 | **0.063091327066754** |
| 1/8 | 64 | 0.189254149636240 | 0.205567180148864 | Unresolved |
| 1/4 | 16 | 0.020102148033645 | 0.020450990442736 | **0.020443374913970** |
| 1/4 | 64 | 0.033029868192901 | 0.033830702601149 | Unresolved |
| 3/8 | 16 | 0.019288272939657 | 0.019245871907964 | **0.019253608852939** |
| 3/8 | 64 | 0.036231247504303 | 0.036821621249958 | Unresolved |

### Increment at K = 16

| Density | Degree three minus pair | Degree four minus degree three | Increment ratio |
|---|---:|---:|---:|
| 1/8 | +0.005555305007515 | +0.000445253237313 | +0.08015 |
| 1/4 | +0.000348842409091 | −0.000007615528766 | −0.02183 |
| 3/8 | −0.000042401031693 | +0.000007736944975 | −0.18247 |

The 1/4 result considerably weakens the previous rationale for anticipating a large positive degree-four correction at K = 16.

### Wall times

Python 3.12.16, NumPy 2.4.6, GCC 14.2.0, Intel Xeon Platinum 8573C. Native propagation uses four OpenMP threads. Some measurements shared the host with other checks.

| Density | Pair through 64 | Degree three through 64 | Degree four through 16 |
|---|---:|---:|---:|
| 1/8 | 0.149 s | 54.20 s | 148.63 s |
| 1/4 | 0.116 s | 53.05 s | 165.12 s |
| 3/8 | 0.183 s | 61.66 s | 237.22 s |

The two requested densities were recomputed with the final implementation. Both matched the original calculation at every lag through 16, bit for bit.

Real output:

```text
0.25 0.020443374913969962 165.1200310480001 max delta 0.0
0.125 0.063091327066754 148.62557931000015 max delta 0.0
```

## 2. Computational method and outstanding limitation

The implementation uses the shared 56-dimensional degree-four vertex. It retains the following total-degree partitions.

| Occupied sites | Allowed partitions |
|---:|---|
| 1 | 1, 2, 3, 4 |
| 2 | 1+1, 2+1, 1+2, 3+1, 1+3, 2+2 |
| 3 | 1+1+1 and permutations of 2+1+1 |
| 4 | 1+1+1+1 |

Translation, leg permutations, inversion and reflection reduce storage. Reflection reverses the xy stress.

### Time reversal

Let \(S\) denote streaming, \(C\) the projected collision, \(R\) channel reversal and \(J\) the initial stress. The relevant identities are

\[
C^T=C,\qquad RCR=C,\qquad RSR=S^T,\qquad RJ=J.
\]

Writing \(x_t=(SC)^tJ\) and \(y_t=Cx_t\) gives

\[
c(2t+1)=\frac{\langle x_t,Ry_t\rangle}{3},
\qquad
c(2t+2)=\frac{\langle Sy_t,Ry_t\rangle}{3}.
\]

This allows the K = 16 calculation to finish from seven forward propagation steps plus the final streaming contraction.

The largest layer contained 845,543,540 coefficients. A sequential scratch spill kept the calculation within available memory.

### Why K = 64 remains open

The four-distinct-site sector alone requires approximately 26.96 TiB of doubles after translation reduction, or about 6.74 TiB after a further ideal fourfold symmetry reduction.

I also implemented a contact-only Green-function formulation. With \(A\) the single-particle collision matrix, define

\[
G_m=(SA)^{m-1}S,\qquad H_m=G_m A.
\]

Each previous contact contributes its actual four-leg output propagated by \(G_m^{\otimes4}\), minus the fictitious independent collision propagated by \(H_m^{\otimes4}\). This eliminates explicit storage of separated quartets.

The implementation agrees with the independent calculation in the short-lag checks. Its direct summation cost is severe. I stopped an additional L = 4, K = 5 contact-only benchmark after approximately 14 minutes. That method still needs substantial optimization.

For this particular contact-history representation, even a conservative lower bound on storage exceeds available memory. With \(r=\min(t,63-t)\), count just three-site configurations consisting of the origin and two other sites within radius \(r\). Divide by at most twelve equivalent origins and symmetries. Each retained block contains 1,836 coefficients for both input and output.

The resulting lower bound is

\[
16\cdot1836\sum_{t=0}^{63}
\frac{\binom{3r(r+1)}2}{12}
=147{,}533{,}557{,}248\text{ bytes}.
\]

That is 137.4 GiB, before indexing and other sectors. The host has 9.7 GiB RAM and approximately 18 GiB available disk. This is a bound on the implemented representation, not a universal lower bound on every possible solver.

Real output from unrestricted requests:

```text
0.25 MemoryError: contact history needs at least 147533557248 bytes, host has 10451398656
0.125 MemoryError: contact history needs at least 147533557248 bytes, host has 10451398656
0.375 MemoryError: contact history needs at least 147533557248 bytes, host has 10451398656
```

## 3. K = 64 diagnostic calculations

I completed additional calculations on the 64 × 64 periodic box retaining all lower degrees and all two-site blocks, with a spatial cutoff on three- and four-site degree-four supports.

**These numbers are diagnostics. They must not enter the registration as unrestricted targets.**

| Density | Cutoff | E16 | E64 | Wall time |
|---|---:|---:|---:|---:|
| 1/8 | 4 | 0.062993762734389 | 0.205723734287119 | 108.27 s |
| 1/8 | 5 | 0.063061094319643 | 0.205819607211528 | 125.76 s |
| 1/4 | 4 | 0.020440732863633 | 0.033830070292804 | 123.50 s |
| 1/4 | 5 | 0.020442596137072 | 0.033835367808611 | 165.63 s |

Real output:

```text
4 0.25 [0.02044073286363344, 0.033830070292803605] 123.49823073100015 shared_prefix_max 0.0
4 0.125 [0.06299376273438909, 0.20572373428711918] 108.26666508799985 shared_prefix_max 0.0
5 0.25 [0.020442596137072173, 0.03383536780861074] 165.630225205 shared_prefix_max 0.0
5 0.125 [0.06306109431964252, 0.2058196072115278] 125.75576233900006 shared_prefix_max 0.0
```

The shared-prefix comparison covers the lags where the spatial restriction cannot yet affect the returned stress.

At 1/4, increasing the cutoff from four to five changes the sign of the apparent K = 64 increment relative to degree three. At 1/8, it shifts E64 by approximately 0.000095873.

Neither sequence establishes convergence. No extrapolation was performed.

## 4. Independent validation

### Agreement with `experiments/fhp_four.py`

All comparisons cover every lag from zero through 64 at density 1/4.

| L | Maximum absolute difference | Required | Result |
|---:|---:|---:|---|
| 4 | 1.3184e−16 | 1e−14 | PASS |
| 6 | 5.5511e−17 | 1e−14 | PASS |
| 8 | 5.7246e−17 | 1e−14 | PASS |

Real output from the final implementation:

```text
reference 4 1.3183898417423734e-16 12.342400681999948
reference 6 5.551115123125783e-17 2.8807721540000557
reference 8 5.724587470723463e-17 19.213702531999957
native vs original 0:10 0.125 0.0
E16 0.125 0.063091327066754
contact 0.125 1.1102230246251565e-16
native vs original 0:10 0.25 0.0
E16 0.25 0.020443374913969962
contact 0.25 6.938893903907228e-17
```

The contact comparisons cover lags zero through four.

### Direct simulation on L = 4

I ran `fc.direct(4, 64, .25, 20261225)` with 64 independent batches of 2,048 histories, giving 131,072 histories.

**The requested agreement to statistical precision fails beyond the earliest lags.** The independently implemented degree-four solvers agree with one another while the physical simulation resolves contributions omitted by the projection.

Columns below are lag, degree-four prediction, simulation mean, simulation standard error and standardized residual.

```text
direct (64, 65)
0 0.25 0.24992688989762496 0.00025625088271686425 -0.2853067337755116
1 0.1708984375 0.17083818051550126 0.0002181748217016658 -0.27618670215363805
2 0.11682510375976564 0.11680398191784103 0.00020474760327345362 -0.10316038667570006
3 0.0924024897885261 0.09235611163749896 0.00020089333619307363 -0.2308595790482669
4 0.07272874669955355 0.07266129387749566 0.00020096807034178472 -0.335639497076193
5 0.08328486690515045 0.08426713858026758 0.0002027395710372922 4.844992371698574
8 0.07000238538982108 0.07677514537744723 0.00020179028331809704 33.56336031775001
16 0.04932674252249241 0.06506711496598835 0.00020225111216644863 77.82588819853773
32 0.03174788002873316 0.052650375191425264 0.0001969550724407683 106.12823982473597
64 0.020133526084774603 0.041267474899944076 0.00020003092029255703 105.65340990412795
residual [0.11924209 1.11159691] se [0.00276865 0.0114925 ]
```

The cumulative residuals are approximately 43.1 standard errors at K = 16 and 96.7 standard errors at K = 64.

Degree four is a falsifiable approximation. Its small-box discrepancy is substantial.

## 5. Acceptance checks

### Ruff, mypy and closure tests

Commands executed with `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `ST_FHP_NATIVE=1` and `PYTHONPATH=src:experiments`.

```bash
ruff check
mypy src
pytest -q tests/test_fhp_{closure*,density*,excess_viscosity*,pair_closure*,triplet_closure*}.py
```

Real output:

```text
All checks passed!
Success: no issues found in 43 source files
...............ss.ss....................................                 [100%]
=============================== warnings summary ===============================
tests/test_fhp_density_grok.py::test_kernel_survives_forked_workers
tests/test_fhp_density_grok.py::test_kernel_survives_forked_workers
  /opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/multiprocessing/popen_fork.py:66: DeprecationWarning: This process (pid=33) is multi-threaded, use of fork() may lead to deadlocks in the child.
    self.pid = os.fork()

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
52 passed, 4 skipped, 2 warnings in 91.79s (0:01:31)
```

The four skipped cases are the new expensive tests gated by `IA_FULL=1`. I executed their underlying numerical comparisons separately, as reported above. The existing fork regression passed with two Python deprecation warnings.

### Smoke JSON and theory regression

I ran all four smoke commands before and after the changes.

```bash
python experiments/fhp_excess_viscosity.py --smoke
python experiments/fhp_pair_closure_long_lag.py --smoke
python experiments/fhp_triplet_closure.py --smoke
python experiments/fhp_density.py --smoke
```

SHA-256 values, identical before and after:

```text
f7264c8a706f74fd0a115255806d163aa965a558b100a7c48436f1169d42d47f  excess_viscosity.json
2477cb80aed29994120352cd912b2e246732ae13e42b724eb2f2ad4bfd4513dc  pair_closure_long_lag.json
3e7db7c1d29fe3cf1d1b101f887a0914e8e7b72731ab467190282cc3a0d09622  triplet_closure.json
7eb9d6a120a95e74ed06fa85b316bb5da427a2a1f51055c1eaf51e7c3b5ac380  density.json
24c453e075280a69ca756201bb3908807f72cf6b9e2cead4fb8b3a7ed7be3ca8  ce.json
```

I also ran both theory commands before and after, covering all three CF densities.

```bash
python experiments/fhp_triplet_closure.py --theory
python experiments/fhp_density.py --theory .125
python experiments/fhp_density.py --theory .25
python experiments/fhp_density.py --theory .375
```

The CE JSON compares directly. For CF I removed only the elapsed-time fields before `cmp`.

```text
MATCH after/ce.json
MATCH after/density.json
MATCH after/excess_viscosity.json
MATCH after/pair_closure_long_lag.json
MATCH after/triplet_closure.json
MATCH after/cf.125
MATCH after/cf.25
MATCH after/cf.375
```

Final CF theory output:

```text
0.125 0.748779296875 0.8701409135082604
pair [0.05709076882192554, 0.18925414963624015] 0.12577784599989172
prediction [0.06264607382944057, 0.2055671801488642] 81.85006459700003
0.25 0.68359375 0.6651234567901234
pair [0.020102148033644848, 0.033029868192901116] 0.17853931399986323
prediction [0.020450990442736027, 0.03383070260114895] 101.89354045999994
0.375 0.725341796875 0.7852222222222223
pair [0.01928827293965726, 0.03623124750430282] 0.19241321200001948
prediction [0.019245871907964035, 0.03682162124995781] 113.65473280600008
```

An initial concurrent diagnostic process was killed by memory pressure. Both diagnostic calculations subsequently completed separately. The comparisons above all succeeded.

### Seed-domain check

The literal grep cannot be empty because the pinned brief contains its own requested seed string.

```text
$ git grep -anF 'CG-v1/'
handoff/briefs/BRIEF_DegreeFour64_ChatGPT_2026-12-22b.md:23:   seeds (domain CG-v1/, show `git grep -anF 'CG-v1/'` is empty), same joint decision rule and gates as CE-v1,

$ git grep -anF 'CG-v1/' -- . ':!handoff/briefs/BRIEF_DegreeFour64_ChatGPT_2026-12-22b.md'
$ echo $?
1
```

The base tree contained 799 tracked files. No prior CG seed use was found.

I checked the proposed production and smoke keys against one another and against CE and CF.

```text
CG 8196 8196
CG+CE+CF 16392
```

All 16,392 keys are distinct.

## 6. Registration and power

The proposed K = 16 margins are strictly below half the absolute degree-four increment.

| Density | Absolute gap | Proposed margin | Planned half-width | Marginal confirmation probability at target |
|---|---:|---:|---:|---:|
| 1/8 | 0.000445253237313 | 0.0002200 | 0.00009999 | 99.31% |
| 1/4 | 0.000007615528766 | 0.0000037 | 0.00006511 | 0% under fixed planned width |

The planning calculation uses the CE/CF Gaussian approximation and 4,096 seeds of four million updates.

At 1/4, roughly 4.44 million seeds of that length would be required for 95% marginal confirmation power at K = 16 alone under those assumptions.

**I recommend prioritizing 1/8 if both earlier registrations refute.** I made that prospective selection explicit in the draft. The K = 64 target and margin remain open, with a predefined rule for calculating the margin once the unrestricted target is available.

## 7. Three riskiest places

1. **Elimination of separated quartets.** The contact-only implementation must cancel the independently propagated fictitious collision at every contact. Its validation currently extends through four ticks. It needs independent review and a substantially faster contraction strategy before full-scale use.

2. **Symmetry and causal support.** Translation stabilizers, reflected channel masks and the time-reversal inner product all affect multiplicities and signs. Independent all-lag small-box comparisons pass to floating-point precision. The full-box calculation also reproduced exactly across implementations of the separated-site contraction.

3. **Scientific interpretation and power.** The degree-four increment changes sign across densities, and the direct L = 4 simulation rejects quantitative accuracy at later lags. A spatial cutoff can even reverse the apparent K = 64 correction. The 1/4 registration would be severely underpowered at the CE sample size.

---

# 8. Complete files

All hashes below were computed from the local files using UTF-8, LF line endings and one trailing newline.

FILE: src/simtheory/fhp_closure.py

```python
"""Finite-box FHP-I shear closures and measurements. Requires NumPy and a source checkout.

Only native code is read from experiments. The bit kernel needs C99 and the
triplet step needs g++ with OpenMP. Neither is built at import time.
"""
from __future__ import annotations

import atexit
import ctypes as ct
import hashlib
import os
import shutil
import subprocess
from collections.abc import Callable
from functools import cache
from itertools import combinations, permutations, product
from multiprocessing import Pool
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp

import numpy as np

from simtheory.contracts import lattice_gas as lg
from simtheory.fhp_obs import CVEC, rng_for, sample

_EXP = Path(__file__).resolve().parents[2] / "experiments"
I, J = np.triu_indices(6, 1)
G = np.array(list(combinations(range(6), 3))).T
E = np.array(lg.OFFSETS, dtype=np.int32)
Stream = Callable[[np.ndarray, np.ndarray, np.ndarray], None]
Row = tuple[int, int, np.ndarray]
SMOKE = (9000, 9001)
SMOKE_TICKS = 100_000


def _check_density(d: float) -> None:
    if not 0 < d < 1:
        raise ValueError("density must be strictly between 0 and 1")


def boltzmann(d: float, lags: int) -> np.ndarray:
    """Uncorrelated baseline for lags zero through lags, inclusive."""
    _check_density(d)
    return 0.25 * (1 - 3 * d * (1 - d) ** 3) ** np.arange(lags + 1)


def _states(d: float) -> tuple[np.ndarray, np.ndarray]:
    _check_density(d)
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    return (bits - d) / np.sqrt(d * (1 - d)), np.where(bits, d, 1 - d).prod(axis=1)


def vertex(d: float, k: int) -> np.ndarray:
    """Fair collision in centered Bernoulli products, ordered by degree then channels.

    Rows index output monomials and columns input monomials. Omit the constant.
    """
    if not 1 <= k <= 6:
        raise ValueError("degree must be 1..6")
    z, p = _states(d)
    groups = [g for j in range(1, k + 1) for g in combinations(range(6), j)]
    basis = np.stack([z[:, g].prod(axis=1) for g in groups], axis=1)
    post = basis[np.asarray(lg.COLLISION_TABLE)].mean(axis=1)
    return post.T @ (p[:, None] * basis)


def pair_prediction(L: int, lag: int, d: float) -> np.ndarray:
    """Propagate degree one and two, storing both orders of each separated pair."""
    v = vertex(d, 2)
    a = v[:6, :6]
    stress = np.prod(CVEC, axis=1)
    single = stress.copy()
    pair = np.zeros((L, L, 6, 6))
    shifts = E[None, :, :] - E[:, None, :]
    c = [0.25]
    for _ in range(lag):
        local = v @ np.r_[single, pair[0, 0, I, J]]
        single = local[:6]
        out = a @ pair @ a.T
        out[0, 0] = 0
        out[0, 0, I, J] = out[0, 0, J, I] = local[6:]
        for i in range(6):
            for j in range(6):
                pair[:, :, i, j] = np.roll(out[:, :, i, j], shifts[i, j], axis=(0, 1))
        c.append(stress @ single / 3)
    return np.array(c)


def engine(L: int) -> tuple[int, Stream]:
    """Plan the permutation and reflection orbits. Keep the index and CDLL alive in stream."""
    if not 4 <= L <= 64:
        raise ValueError("supported sides 4..64")
    with TemporaryDirectory() as tmp:
        so = str(Path(tmp) / "step.so")
        subprocess.run(["g++", "-O3", "-march=native", "-shared", "-fPIC", "-fopenmp",
                        str(_EXP / "fhp_triplet_step.cpp"), "-o", so], check=True)
        lib = ct.CDLL(so)
    ptr = ct.c_void_p
    lib.plan.argtypes = [ct.c_int, ptr, ptr]
    lib.step.argtypes = [ct.c_int, ct.c_int, ptr, ptr, ptr, ptr]
    lib.step.restype = None
    blocks = lib.plan(L, E.ctypes.data, None)
    idx = np.empty((blocks, 216), np.int32)
    lib.plan(L, E.ctypes.data, idx.ctypes.data)

    def stream(a: np.ndarray, x: np.ndarray, y: np.ndarray) -> None:
        lib.step(L * L, blocks, idx.ctypes.data, a.ctypes.data, x.ctypes.data, y.ctypes.data)

    return blocks, stream


def triplet_prediction(L: int, lag: int, d: float) -> np.ndarray:
    """Joint contact, two-site projection and symmetry-reduced three-site propagation."""
    v = vertex(d, 3)
    blocks, stream = engine(L)
    n = L * L
    a = v[:6, :6].copy()
    stress = np.prod(CVEC, axis=1)
    single = stress.copy()
    pair = np.zeros((n, 6, 6))
    x = np.zeros((blocks, 6, 6, 6))
    y = np.empty_like(x)
    r = np.indices((L, L)).reshape(2, n).T
    neg = (-r % L) @ [L, 1]
    src = ((r[:, None, None] + E[:, None] - E) % L) @ [L, 1]
    channels = np.arange(6)
    c = [0.25]
    for _ in range(lag):
        local = v @ np.r_[single, pair[0, I, J], x[0][tuple(G)]]
        single = local[:6]
        # Distinct two-site inputs: 1+1, 2+1 and 1+2. Keep these outputs only.
        q = np.zeros((n, 21, 21))
        q[:, :6, :6] = pair
        q[:, 6:, :6] = x[:n, I, J, :]
        q[:, :6, 6:] = q[neg, 6:, :6].transpose(0, 2, 1)
        out = (v[:21, :21] @ q) @ v[:21, :21].T
        pair = out[:, :6, :6]
        pair[0] = 0
        pair[0, I, J] = pair[0, J, I] = local[6:21]
        x[:n] = 0
        x[:n, I, J, :] = x[:n, J, I, :] = out[:, 6:, :6]
        x[0] = 0
        for perm in permutations(G):
            x[0][perm] = local[21:]
        pair = pair[src, channels[:, None], channels]
        stream(a, x, y)
        x, y = y, x
        c.append(stress @ single / 3)
    return np.array(c)


def _quad_numpy(lag: int, d: float) -> np.ndarray:
    """Compiler-free L=4 check. Store every translation anchored at an occupied site."""
    groups = [g for j in range(1, 5) for g in combinations(range(6), j)]
    v = vertex(d, 4)
    coords = np.indices((4, 4)).reshape(2, 16).T
    keys, pulls, plans = [], [], []
    for k in range(1, 5):
        sites = np.array([(0, *r) for r in combinations(range(1, 16), k - 1)])
        rows = [r for r in product(range((56, 41, 21, 6)[k-1]), repeat=k)
                if sum(len(groups[i]) for i in r) <= 4]
        matrix = np.ones((len(rows), len(rows)))
        for j in np.array(rows).T:
            matrix *= v[np.ix_(j, j)]
        plans.append((len(sites), matrix))
        codes = np.zeros((2, len(sites), len(rows)), np.int64)
        labels = [[6*i+h for i, g in enumerate(r) for h in groups[g]] for r in rows]
        for degree in range(k, 5):
            ix = [i for i, a in enumerate(labels) if len(a) == degree]
            loc, ch = divmod(np.array([labels[i] for i in ix]), 6)
            pos = coords[sites[:, loc]]
            for b in (0, 1):
                p = pos - b * E[ch]
                rel = ((p - p[:, :, :1]) % 4) @ [4, 1]
                codes[b][:, ix] = np.sort(6*rel + ch + 1, axis=-1) @ (128**np.arange(degree))
        keys.append(codes[0].ravel())
        pulls.append(codes[1].ravel())
    key, pull = np.concatenate(keys), np.concatenate(pulls)
    perm = key.argsort()
    take = perm[np.searchsorted(key[perm], pull)]
    if not np.array_equal(key[take], pull):
        raise RuntimeError("incomplete streaming permutation")
    x = np.zeros(len(key))
    stress = np.prod(CVEC, axis=1)
    x[:6] = stress
    c = [0.25]
    for _ in range(lag):
        j = 0
        for count, matrix in plans:
            m = count * len(matrix)
            x[j:j+m] = (x[j:j+m].reshape(count, -1) @ matrix.T).ravel()
            j += m
        x = x[take]
        c.append(stress @ x[:6] / 3)
    return np.array(c)


@cache
def _quad_lib() -> ct.CDLL:
    with TemporaryDirectory() as tmp:
        so = str(Path(tmp) / "quad.so")
        cmd = [os.environ.get("CXX", "g++"), "-O3", "-std=c++17", "-shared", "-fPIC",
               str(_EXP / "fhp_quad.cpp"), "-o", so]
        try:
            subprocess.run([*cmd, "-march=native", "-fopenmp"], check=True)
        except subprocess.CalledProcessError:
            subprocess.run(cmd, check=True)
        lib = ct.CDLL(so)
    lib.quad.argtypes = [ct.c_int, ct.c_int, *([ct.c_void_p] * 5), ct.c_char_p, ct.c_int]
    return lib


def quad_prediction(L: int, lag: int, d: float, *,
                    radius: int | None = None, contact_only: bool = False) -> np.ndarray:
    """Total degree <=4. Optional spatial cutoff is a separate diagnostic.

    With x = (SC)^t J, y = Cx and R reversing velocities, the odd
    numerator is <x,Ry> and the next even one <Sy,Ry>. C is symmetric,
    RC=CR, RSR=S.T and RJ=J. Only t <= (lag-1)//2 is needed.

    At L=64 the explicit sparse step fits through lag 16 (roughly
    8 GiB RAM plus 2.6 GB in ST_QUAD_TMP or the working directory).
    For larger problems the contact-only Green sum eliminates quartets
    on distinct sites exactly. Its direct sums are slow even on L=4.
    """
    if not 4 <= L <= 64 or not 0 <= lag <= 64 or d not in (0.125, 0.25, 0.375):
        raise ValueError("unsupported box, lag or density")
    if radius is not None and not 0 <= radius <= 5:
        raise ValueError("diagnostic radius must be 0..5")
    if contact_only and radius is not None:
        raise ValueError("choose contact summation or the diagnostic")
    if radius is None and L >= 18 and lag > 16:
        contact_only = True
    if contact_only and hasattr(os, "sysconf"):
        # A center plus two distinct other sites in its ball has at most
        # 3 origins x 4 symmetries. Each block needs input and output.
        need = 0
        for t in range(lag):
            r = min(t, lag-1-t, (L-1)//2)
            b = 3*r*(r+1)
            need += b*(b-1)//2 * 1836 * 16 // 12
        if "SC_PHYS_PAGES" in os.sysconf_names:
            ram = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
            if 0 < ram < need:
                raise MemoryError(f"contact history needs at least {need} bytes, host has {ram}")
    if lag == 0:
        return np.array([0.25])
    try:
        lib = _quad_lib()
    except (FileNotFoundError, subprocess.CalledProcessError):
        if L == 4 and radius is None:
            return _quad_numpy(lag, d)
        raise
    groups = np.array([sum(1 << j for j in g) for k in range(1, 5)
                       for g in combinations(range(6), k)], np.int32)
    stress = np.prod(CVEC, axis=1)
    v = np.ascontiguousarray(vertex(d, 4))
    c = np.empty(lag + 1)
    mode = -2 if contact_only else (-1 if radius is None else radius)
    scratch = os.getenv("ST_QUAD_TMP", ".") if L >= 16 and lag >= 15 and mode == -1 else None
    with TemporaryDirectory(dir=scratch) as tmp:
        path = os.fsencode(Path(tmp) / "layer")
        width = lib.quad(L, lag, E.ctypes.data, groups.ctypes.data, v.ctypes.data,
                         stress.ctypes.data, c.ctypes.data, path, mode)
    if width < 0:
        raise MemoryError("quad workspace or scratch exhausted")
    return c


def returns(d: float) -> dict[int, float]:
    """All split degrees at tick three. Three or more legs must reverse."""
    z, prob = _states(d)
    stress = z @ np.prod(CVEC, axis=1)
    post = np.asarray(lg.COLLISION_TABLE)
    a = vertex(d, 2)[:6, :6]
    out = {}
    for degree in range(3, 7):
        groups = list(combinations(range(6), degree))
        basis = z[:, groups].prod(axis=2)
        launch = basis[post].mean(axis=1).T @ (prob * stress)
        close = (prob * stress[post].mean(axis=1)) @ basis
        total = 0.0
        for x, g in zip(launch, groups, strict=True):
            rev = (np.array(g) + 3) % 6
            total += x * a[rev, list(g)].prod() * close[groups.index(tuple(sorted(rev)))]
        out[degree] = float(total / 3)
    return out


def contrast(c: np.ndarray) -> np.ndarray | np.float64:
    """CD's two inclusive windows, with equal total weight."""
    if c.ndim == 0 or c.shape[-1] < 257:
        raise ValueError("contrast requires lags 0..256")
    return c[..., 65:97].sum(axis=-1) - c[..., 161:257].sum(axis=-1) / 3


def excess(c: np.ndarray, d: float) -> np.ndarray:
    """Cumulative departures at 16 and 64, starting with the first return at 3."""
    if c.ndim == 0 or c.shape[-1] < 65:
        raise ValueError("excess requires lags 0..64")
    return (c[..., :65] - boltzmann(d, 64))[..., 3:].cumsum(axis=-1)[..., [13, 61]]


def bernoulli(rng: np.random.Generator, shape: tuple[int, ...], d: float) -> np.ndarray:
    """Six independent fields, drawn in channel order."""
    _check_density(d)
    return sample(rng, [np.full(shape, d)] * 6)


def initial(seed: bytes, L: int, d: float) -> np.ndarray:
    return bernoulli(rng_for(seed, L, "-", "stress"), (L, L), d)


def run_key(seed: bytes) -> int:
    """Green-Kubo tie key with the fixed label 'run'."""
    digest = hashlib.blake2b(seed + b"run", digest_size=8, person=b"st-gk-tiekey").digest()
    return int.from_bytes(digest, "little")


@cache
def _kernel() -> Path:
    """Build from the checkout once per process, never trust an inherited binary path."""
    tmp = mkdtemp(prefix="fhp_closure_")
    owner = os.getpid()
    # Forked pool workers inherit atexit handlers; only the building process may delete the binary.
    atexit.register(lambda: os.getpid() == owner and shutil.rmtree(tmp, ignore_errors=True))
    exe = Path(tmp) / "fhp_kernel_bits"
    flags = ["-O3"]
    if os.environ.get("ST_SANITIZE"):
        flags = ["-O1", "-g", "-fsanitize=undefined,address", "-fno-sanitize-recover=all"]
    elif os.environ.get("ST_FHP_NATIVE"):
        flags += ["-march=native", "-mprefer-vector-width=512"]
    subprocess.run([os.environ.get("CC", "cc"), "-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic",
                    *flags, "-o", exe, _EXP / "c/fhp_kernel_bits.c"], check=True)
    return exe


def acf_sums(cells: np.ndarray, key: int, ticks: int, lag: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Read the bit kernel's two product sums, stress sums and final channel counts."""
    if cells.ndim != 2 or cells.dtype != np.uint8 or cells.shape[1] % 64 or cells.max(initial=0) > 63:
        raise ValueError("expected six-bit cells with width a multiple of 64")
    if not 0 <= key < 2**64 or not 0 <= lag <= ticks:
        raise ValueError("expected a u64 key and 0 <= lag <= ticks")
    h, w = cells.shape
    args = [str(_kernel()), str(w), str(h), str(key), str(ticks), "acf", str(lag)]
    data = subprocess.run(args, input=cells.tobytes(), capture_output=True, check=True).stdout
    n = 2 * (lag + 1)
    if len(data) != 8 * (n + 8):
        raise RuntimeError("unexpected kernel output length")
    a = np.frombuffer(data, dtype=np.int64).copy()
    return a[:n].reshape(2, lag + 1), a[n:n+2], a[n+2:]


def kernels_from_sums(sums: np.ndarray, ticks: int, sites: int, d: float) -> np.ndarray:
    """Uncentered xy and normal shear. Keep CF's two divisions and final rescaling."""
    _check_density(d)
    pairs = ticks + 1 - np.arange(sums.shape[1])
    raw = np.stack([3 / 16 * sums[0] / pairs, 1 / 16 * sums[1] / pairs])
    chi = 3 * d * (1 - d)
    return raw / (sites * (9 / 16)) * ((9 / 16) / chi)


def direct(L: int, lag: int, d: float, seed: int) -> np.ndarray:
    """Independent short histories for the small-box checks. Last cell axis indexes replicas."""
    from simtheory.fast import step

    if not 0 <= lag <= 128:
        raise ValueError("direct histories cover lags 0..128")
    rng = np.random.default_rng(seed)
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    table = bits @ np.array([[0, 1, -1, 0, 1, -1], [2, -1, -1, 2, -1, -1]]).T
    batches = []
    for _ in range(64):
        shape = (L, L, 2048)
        cells = bernoulli(rng, shape, d)
        series = []
        for t in range(129):
            series.append(table[cells].sum(axis=(0, 1)))
            if t < 128:
                cells, _ = step(cells, rng.integers(2, size=shape, dtype=np.uint8))
        s = np.array(series)
        sums = np.array([(s[t:] * s[:129-t]).sum(axis=(0, 1)) for t in range(lag + 1)])
        batches.append(kernels_from_sums(sums.T, 128, L * L, d).mean(axis=0) / shape[-1])
    return np.array(batches)


def measure(seed: bytes, ticks: int, lag: int, d: float, L: int = 64) -> np.ndarray:
    cells = initial(seed, L, d)
    sums, _, counts = acf_sums(cells, run_key(seed), ticks, lag)
    before = np.array([((cells >> i) & 1).sum() for i in range(6)], dtype=np.int64)
    if counts.sum() != before.sum() or not np.array_equal(counts @ E, before @ E):
        raise RuntimeError("conservation failure")
    return kernels_from_sums(sums, ticks, L * L, d)


def run_jobs(ids: tuple[int, ...], smoke: bool, seed: Callable[[int], bytes],
             worker: Callable[[int], Row]) -> list[Row]:
    if len({run_key(seed(i)) for i in ids + SMOKE}) != len(ids + SMOKE):
        raise RuntimeError("duplicate run key")
    _kernel()
    jobs = SMOKE if smoke else ids
    with Pool(min(4, len(jobs))) as pool:
        return pool.map(worker, jobs, chunksize=1)


def kernels(rows: list[Row], ids: tuple[int, ...], ticks: int, lag: int, *, strict: bool = True) -> np.ndarray:
    if [(i, t) for i, t, _ in rows] != [(i, ticks) for i in ids]:
        raise ValueError("wrong job list")
    raw = np.stack([x for _, _, x in rows])
    if raw.shape != (len(ids), 2, lag + 1) or (strict and raw.dtype != np.float64) or not np.isfinite(raw).all():
        raise ValueError("invalid kernels")
    return raw


def joint_report(rows: list[Row], smoke: bool, ids: tuple[int, ...], ticks: int,
                 d: float, target: np.ndarray, margin: np.ndarray, domain: str) -> dict:
    """CE and CF use the same two-endpoint test, including both early-lag gates."""
    if smoke:
        ids, ticks = SMOKE, SMOKE_TICKS
    raw = kernels(rows, ids, ticks, 64)
    mean = raw.mean(axis=0)
    gate = bool(np.max(abs(mean[:, :3] - boltzmann(d, 2))) <= 0.001)
    errors = excess(raw.mean(axis=1), d) - target
    m = errors.mean(axis=0)
    h = 2.25 * errors.std(axis=0, ddof=1) / np.sqrt(len(ids))
    verdict = "SMOKE" if smoke else "INCONCLUSIVE"
    if gate and not smoke:
        if np.all(abs(m) + h <= margin):
            verdict = "CONFIRM"
        elif np.any(abs(m) - h > margin):
            verdict = "REFUTE"
    return dict(verdict=verdict, gate=None if smoke else gate, ticks=ticks, domain=domain,
                delta=m.tolist(), half=None if smoke else h.tolist(), target=target.tolist(),
                mean=mean.tolist(), records=[[i, x.tolist()] for i, _, x in rows])
```

SHA-256: `45571c032067fa2a464a89f544a4fd9986498dd7031dc87aa8b06be2eeb40b63`

FILE: experiments/fhp_quad.cpp

```cpp
// FHP-I. Joint collisions only on contact blocks. A separated quartet
// uses four 6 by 6 contractions. No grid of four absolute positions.
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>
#include <stdexcept>
#include <cmath>
#include <memory>
#include <cstdio>
#include <fstream>
using namespace std;
using Four = array<int,4>;
using Key = uint64_t;

struct Part {
    Four start, dim;
    int begin, size;
};
struct Label {
    Four mask, site, dir;
    int legs, reverse;
};
struct Layout {
    vector<Part> parts;
    vector<Label> labels;
    vector<int> offset;
};
struct Block {
    Four site;
    int layout, base;
    double weight;
};
struct Entry {
    Key key = 0;
    int block = -1, action = 0;
};
struct Table {
    vector<Entry> a = vector<Entry>(1024);
    size_t used = 0;
    Entry& find(Key key) {
        size_t i = (key * 11400714819323198485ull) >> (64 - __builtin_ctzll(a.size()));
        while(a[i].block >= 0 && a[i].key != key) i = (i+1)&(a.size()-1);
        return a[i];
    }
    bool add(Entry e) {
        if(used*3 >= a.size()*2) {
            vector<Entry> tmp(2*a.size());
            tmp.swap(a);
            for(auto p:tmp) if(p.block>=0) find(p.key)=p;
        }
        Entry& f=find(e.key);
        if(f.block>=0) return false;
        f=e;
        ++used;
        return true;
    }
};

struct Model {
    int L, n, width=0;
    const double* v;
    int back[4096][6], sym[4][4096], mask[4][64]{};
    vector<Block> blocks;
    Table dict;
    Layout layouts[5]; // 0 reserved for three singles only
    int sub(int a,int b) const {
        int x=a/L-b/L, y=a%L-b%L;
        return (x+(x<0?L:0))*L+y+(y<0?L:0);
    }
    int pos(int x,int y) const {
        return (x+3*L)%L*L+(y+3*L)%L;
    }
    static int code(Four a) {
        return a[0]+(a[1]<<6)+(a[2]<<12)+(a[3]<<18);
    }
    Model(int side,const int* e,const int* groups,const double* vertex):
        L(side), n(L*L), v(vertex) {
        for(int s=0;s<n;s++) {
            for(int i=0;i<6;i++) back[s][i]=pos(s/L-e[2*i],s%L-e[2*i+1]);
            for(int h=0;h<4;h++) {
                int x=s/L,y=s%L,z=h&2?-1:1;
                if(h&1) {x+=y; y=-y;}
                sym[h][s]=pos(z*x,z*y);
                if(!s) for(int m=1;m<64;m++) for(int i=0;i<6;i++)
                    if(m>>i&1) mask[h][m]|=1<<((6+((h&1)?-i:i)+(h&2?3:0))%6);
            }
        }
        int first[]={0,0,6,21,41,56};
        for(int id=0;id<=4;id++) {
            int k=id?id:3;
            auto& q=layouts[id];
            if(k<4) q.offset.assign(1<<(6*k),-1);
            // Each allowed degree partition indexes one Cartesian product.
            for(int b=0;b<(1<<(2*k));b++) {
                Part p{{},{},int(q.labels.size()),1};
                int degree=0;
                for(int i=0;i<k;i++) {
                    int d=1+((b>>(2*i))&3);
                    degree+=d;
                    p.start[i]=first[d];
                    p.dim[i]=first[d+1]-first[d];
                    p.size*=p.dim[i];
                }
                if(degree>(id?4:3)) continue;
                q.parts.push_back(p);
                for(int j=0;j<p.size;j++) {
                    Label l{};
                    int t=j;
                    for(int i=0;i<k;i++) {
                        int m=groups[p.start[i]+t%p.dim[i]];
                        t/=p.dim[i];
                        l.mask[i]=m;
                        for(int d=0;d<6;d++) if(m>>d&1) {
                            l.site[l.legs]=i;
                            l.dir[l.legs++]=d;
                        }
                    }
                    if(k<4) q.offset[code(l.mask)]=int(q.labels.size());
                    q.labels.push_back(l);
                }
            }
            for(auto& l:q.labels) {
                Four m=l.mask;
                for(int& x:m) x=mask[2][x];
                l.reverse=offset(id,m);
            }
        }
    }
    int offset(int id,Four m) const {
        if(id!=4) return layouts[id].offset[code(m)];
        int r=0;
        for(int i=3;i>=0;i--) r=r*6+__builtin_ctz(m[i]);
        return r;
    }
    // For every possible occupied origin, store the inverse permutation
    // and channel action. Stabilizers count only once in the orbit weight.
    void insert(Four s,int id) {
        int k=id?id:3, index=int(blocks.size()), count=0;
        for(int h=0;h<4;h++) for(int j=0;j<k;j++) {
            Four u{};
            for(int i=0;i<k;i++) u[i]=4*sym[h][sub(s[i],s[j])]+i;
            sort(u.begin(),u.begin()+k);
            Key key=0;
            int action=h;
            for(int i=0;i<k;i++) {
                key=(key<<12)+(u[i]>>2);
                action|=(u[i]&3)<<(2+2*i);
            }
            if(!h && !j && dict.find(key).block>=0) return;
            count+=dict.add({key,index,action});
        }
        blocks.push_back({s,id,width,double(count)/k});
        width+=int(layouts[id].labels.size());
        if(width>1800000000) throw length_error("index");
    }
    // Only supports inside a translated causal hexagon can be populated.
    // Slide it until a site touches the leading edge. For a whole torus
    // one origin suffices.
    void cone(int t,bool bulk=true) {
        vector<int> ball,edge;
        vector<int> inside(n);
        for(int x=-t;x<=t;x++) for(int y=-t;y<=t;y++)
            if(abs(x+y)<=t && !inside[pos(x,y)]++) ball.push_back(pos(x,y));
        if(2*t+1>=L) {
            ball.clear();
            for(int s=0;s<n;s++) ball.push_back(s);
            edge.push_back(0);
        }
        else for(int s:ball) if(!inside[pos(s/L-1,s%L)]) edge.push_back(s);
        for(int a:edge) {
            insert({a},1);
            for(int i=0;i<int(ball.size());i++) if(ball[i]!=a) {
                insert({a,ball[i]},2);
                for(int j=0;j<i;j++) if(ball[j]!=a) {
                    insert({a,ball[i],ball[j]},3);
                    if(bulk) for(int k=0;k<j;k++) if(ball[k]!=a)
                        insert({a,ball[i],ball[j],ball[k]},4);
                }
            }
        }
    }
    int pull(const Block& b,const Label& l) {
        Four z{},m{};
        int o=back[b.site[0]][l.dir[0]];
        for(int i=0;i<l.legs;i++) {
            int d=l.dir[i], r=sub(back[b.site[l.site[i]]][d],o);
            z[i]=r*64+(1<<d);
            for(int j=i;j>0 && z[j]<z[j-1];j--) swap(z[j],z[j-1]);
        }
        Key key=0;
        int k=0;
        for(int i=0;i<l.legs;i++) {
            int r=z[i]>>6;
            if(i && r!=int(key&4095)) {key=(key<<12)+r; ++k;}
            m[k]|=z[i]&63;
        }
        auto e=dict.find(key);
        if(e.block<0) return 0;
        auto& src=blocks[e.block];
        int h=e.action&3;
        Four orig{};
        for(int i=0;i<=k;i++) orig[(e.action>>(2+2*i))&3]=mask[h][m[i]];
        int j=offset(src.layout,orig);
        if(j<0) return 0;
        return (h&1?-1:1)*(1+src.base+j);
    }
    // Map every input partition to every allowed output partition. Rotate
    // the contracted leg to the back. No intermediate degree projection.
    void collide(int id,const double* x,double* y) const {
        int k=id?id:3;
        auto& q=layouts[id];
        if(id==4 || id==0) {
            // The same 6 by 6 tensor power for every separated support.
            double aux[2][1296];
            const double* a=x;
            int stride=id?216:36;
            for(int i=0;i<k;i++) {
                double* out=i==k-1?y:aux[i&1];
                for(int t=0;t<stride;t++) for(int h=0;h<6;h++) {
                    double u=0;
                    for(int j=0;j<6;j++) u+=v[56*h+j]*a[6*t+j];
                    out[stride*h+t]=u;
                }
                a=out;
            }
            return;
        }
        fill_n(y,q.labels.size(),0.);
        double tmp[2][4096];
        for(auto& p:q.parts) for(auto& r:q.parts) {
            int size=p.size;
            const double* a=x+p.begin;
            for(int i=0;i<k;i++) {
                int ncol=p.dim[i], nrow=r.dim[i], stride=size/ncol;
                double* out=tmp[i&1];
                for(int h=0;h<nrow;h++) {
                    double* row=out+h*stride;
                    fill_n(row,stride,0.);
                    for(int j=0;j<ncol;j++) {
                        double w=v[56*(r.start[i]+h)+p.start[i]+j];
                        for(int t=0;t<stride;t++) row[t]+=w*a[j+ncol*t];
                    }
                }
                size=stride*nrow;
                a=out;
            }
            for(int i=0;i<size;i++) y[r.begin+i]+=a[i];
        }
    }
    // Eliminate free quartets. G[m] is (SA)^(m-1) S on a single leg,
    // H[m] = G[m] A. For each past contact layer use G^tensor4 on
    // its output minus H^tensor4 on its input. This cancels the
    // fictitious free collision, including repeated-channel outputs.
    using Matrix = array<double,36>;
    vector<vector<Matrix>> G,H;
    vector<vector<double>> X,Y;
    void green(int lag) {
        G.resize(lag+1);
        H.resize(lag+1);
        for(int t=1;t<=lag;t++) {
            G[t].resize(n);
            H[t].resize(n);
            for(int s=0;s<n;s++) for(int i=0;i<6;i++) for(int j=0;j<6;j++) {
                auto& a=G[t][s][6*i+j];
                if(t==1) a=double(i==j && !back[s][i]);
                else for(int k=0;k<6;k++) a+=v[56*i+k]*G[t-1][back[s][i]][6*k+j];
            }
            for(int s=0;s<n;s++) for(int i=0;i<6;i++) for(int j=0;j<6;j++)
                for(int k=0;k<6;k++) H[t][s][6*i+j]+=G[t][s][6*i+k]*v[56*k+j];
        }
    }
    double flight(int t,const Block& dest,const Label& out) const {
        double total=0;
        // The preceding support is separated. The last contact must
        // be at least two streams back. Sum over all leg bijections.
        for(int m=2;m<=t;m++) {
            auto& x=X[t-m];
            auto& y=Y[t-m];
            for(auto& b:blocks) {
                if(b.base+1>=int(x.size())) break;
                auto& labels=layouts[b.layout].labels;
                for(int l=0;l<int(labels.size());l++) {
                    auto& src=labels[l];
                    int u=1+b.base+l;
                    if(src.legs!=4 || (!x[u] && !y[u])) continue;
                    for(int h=0;h<4;h++) {
                        Four r{},d{},p{0,1,2,3};
                        for(int i=0;i<4;i++) {
                            r[i]=sym[h][dest.site[out.site[i]]];
                            d[i]=6*__builtin_ctz(mask[h][1<<out.dir[i]]);
                        }
                        double a=0;
                        do {
                            for(int z=0;z<n;z++) {
                                double f=y[u], g=x[u];
                                for(int i=0;i<4;i++) {
                                    int j=p[i], s=sub(sub(r[i],z),b.site[src.site[j]]);
                                    int k=d[i]+src.dir[j];
                                    f*=G[m][s][k];
                                    g*=H[m][s][k];
                                    if(!f && !g) break;
                                }
                                a+=f-g;
                            }
                        } while(next_permutation(p.begin(),p.end()));
                        total+=(h&1?-a:a)*b.weight/4;
                    }
                }
            }
        }
        return total;
    }
    // Memory reference for the Schur complement. No separated quartet
    // is stored. The direct Green sums are expensive even for short lags.
    void contacts(int lag,const double* stress,double* result) {
        green(lag);
        vector<int> ends;
        for(int r=0;2*r<lag;r++) {
            if(r<=L/2) cone(r,false);
            ends.push_back(int(blocks.size()));
        }
        result[0]=.25;
        for(int t=0;t<lag;t++) {
            int end=ends[min(t,lag-1-t)];
            int size=1+(end==int(blocks.size())?width:blocks[end].base);
            auto& x=X.emplace_back(size);
            auto& y=Y.emplace_back(size);
            #pragma omp parallel for num_threads(4) schedule(dynamic,1)
            for(int i=0;i<end;i++) {
                auto& b=blocks[i];
                auto& labels=layouts[b.layout].labels;
                double* in=x.data()+1+b.base;
                if(!t) copy_n(stress,6,in);
                else for(int j=0;j<int(labels.size());j++) {
                    int u=pull(b,labels[j]);
                    if(!u && labels[j].legs==4) in[j]=flight(t,b,labels[j]);
                    else if(abs(u)<int(Y[t-1].size()))
                        in[j]=u<0?-Y[t-1][-u]:Y[t-1][u];
                }
                collide(b.layout,in,y.data()+1+b.base);
            }
            double c=0;
            for(int j=0;j<6;j++) c+=stress[j]*y[1+j];
            result[t+1]=c/3;
        }
    }
    // Fixed-radius diagnostic. Keep all of degrees 1..3, all two-site
    // blocks, and degree four on up to radius R for three and four sites.
    vector<int> index;
    void restricted(int radius) {
        for(int t=0;t<=radius;t++) cone(t);
        for(int i=1;i<n;i++) {
            insert({0,i},2);
            for(int j=1;j<i;j++) insert({0,i,j},0);
        }
        index.resize(width);
        #pragma omp parallel for num_threads(4) schedule(dynamic,64)
        for(int i=0;i<int(blocks.size());i++) {
            auto& b=blocks[i];
            auto& labels=layouts[b.layout].labels;
            for(int j=0;j<int(labels.size());j++) index[b.base+j]=pull(b,labels[j]);
        }
        dict=Table{};
    }
    void run(int lag,const double* stress,double* result, const char* path,int radius) {
        if(radius>=0) restricted(radius);
        unique_ptr<double[]> old;
        int size=0;
        result[0]=0.25;
        for(int t=0;2*t<lag;t++) {
            if(radius<0 && t<=L/2) cone(t);
            if(width>870000000) throw length_error("workspace");
            unique_ptr<double[]> next(new double[width+1]);
            next[0]=0;
            vector<double> odd(blocks.size()), even(blocks.size());
            // Spill a sequential prefix at the peak. Read it back only
            // after freeing the preceding layer, never during a gather.
            int cut=0;
            if(width+size>990000000) {
                while(cut<int(blocks.size()) && blocks[cut].base<320000000) ++cut;
            }
            fstream fp;
            fp.exceptions(ios::failbit|ios::badbit);
            if(cut) fp.open(path,ios::in|ios::out|ios::trunc|ios::binary);
            for(int lo=0;lo<int(blocks.size());) {
                int hi=lo<cut?min(cut,lo+8192):int(blocks.size());
                int start=blocks[lo].base+1, stop=hi==int(blocks.size())?width+1:blocks[hi].base+1;
                vector<double> chunk(lo<cut?stop-start:0);
                #pragma omp parallel for num_threads(4) schedule(dynamic,32)
                for(int i=lo;i<hi;i++) {
                    auto& b=blocks[i];
                    auto& labels=layouts[b.layout].labels;
                    double x[1836]{};
                    double* y=lo<cut?&chunk[1+b.base-start]:&next[1+b.base];
                    if(!t) {if(!i) copy_n(stress,6,x);}
                    else for(int j=0;j<int(labels.size());j++) {
                        int u=index.empty()?pull(b,labels[j]):index[b.base+j];
                        if(abs(u)<size) x[j]=u<0?-old[-u]:old[u];
                    }
                    collide(b.layout,x,y);
                    double a=0, c=0;
                    for(int j=0;j<int(labels.size());j++) {
                        int r=labels[j].reverse;
                        a+=x[j]*y[r];
                        if(1+b.base+r<size) c+=x[j]*old[1+b.base+r];
                    }
                    odd[i]=a*b.weight;
                    even[i]=c*b.weight;
                }
                if(lo<cut) fp.write(reinterpret_cast<char*>(chunk.data()),8*chunk.size());
                lo=hi;
            }
            old.reset();
            if(cut) {
                fp.seekg(0);
                fp.read(reinterpret_cast<char*>(next.get()+1),8ull*blocks[cut].base);
            }
            size=width+1;
            double a=0,c=0;
            for(size_t i=0;i<blocks.size();i++) {a+=odd[i];c+=even[i];}
            result[2*t+1]=a/3;
            if(t) result[2*t]=c/3;
            old.swap(next);
        }
        // Final even lag needs only the previous support on both sides.
        if(lag && lag%2==0) {
            vector<double> sums(blocks.size());
            #pragma omp parallel for num_threads(4)
            for(int i=0;i<int(blocks.size());i++) {
                auto& b=blocks[i];
                auto& labels=layouts[b.layout].labels;
                double c=0;
                for(int j=0;j<int(labels.size());j++) {
                    int u=index.empty()?pull(b,labels[j]):index[b.base+j];
                    c+=(u<0?-old[-u]:old[u])*old[1+b.base+labels[j].reverse];
                }
                sums[i]=c*b.weight;
            }
            double c=0;
            for(double x:sums) c+=x;
            result[lag]=c/3;
        }
    }
};
extern "C" int quad(int L,int lag,const int* e,const int* groups,const double* v,
                    const double* stress,double* result, const char* path,int radius) {
    try {
        Model m(L,e,groups,v);
        if(radius==-2) m.contacts(lag,stress,result);
        else m.run(lag,stress,result,path,radius);
        return m.width;
    } catch(...) {return -1;}
}
```

SHA-256: `77953449d076f5618f29e7e8b6b61962b0f6be06808cf4050ed67d67e6279dd6`

FILE: tests/test_fhp_closure_quad.py

```python
"""Degree-four checks. IA_FULL=1 enables the memory-intensive 64 x 64 cases."""
import os
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_four
from simtheory import fhp_closure as fc


@pytest.mark.parametrize("d", [.125, .25, .375])
def test_return(d):
    q = fc.quad_prediction(8, 5, d)
    t = fc.triplet_prediction(8, 5, d)
    np.testing.assert_allclose(q[:3], fc.boltzmann(d, 2), atol=1e-15, rtol=0)
    assert q[3] - t[3] == pytest.approx(fc.returns(d)[4], abs=1e-15)
    np.testing.assert_allclose(q[:5], fc.quad_prediction(8, 4, d), atol=1e-15, rtol=0)


def test_small():
    q = fc.quad_prediction(4, 64, .25)
    np.testing.assert_allclose(q, fhp_four.projected(4), rtol=0, atol=1e-14)
    np.testing.assert_allclose(q, fc.quad_prediction(4, 64, .25, radius=4), rtol=0, atol=1e-14)
    r = fc.quad_prediction(4, 8, .25, radius=1)
    np.testing.assert_allclose(q[:5], r[:5], rtol=0, atol=1e-14)
    assert abs(q[5] - r[5]) > .001


def test_fallback(monkeypatch):
    def unavailable():
        raise FileNotFoundError

    monkeypatch.setattr(fc, "_quad_lib", unavailable)
    q = fc.quad_prediction(4, 6, .25)
    np.testing.assert_allclose(q, [0.25, .1708984375, .11682510375976564, .0924024897885261,
                                   .07272874669955355, .08328486690515045, .08326087564139349],
                               rtol=0, atol=1e-14)


def test_domain():
    np.testing.assert_array_equal(fc.quad_prediction(4, 0, .125), [.25])
    for args in [(3, 1, .25), (65, 1, .25), (4, -1, .25), (4, 65, .25), (4, 0, .5)]:
        with pytest.raises(ValueError):
            fc.quad_prediction(*args)
    with pytest.raises(ValueError):
        fc.quad_prediction(4, 8, .25, radius=-1)


@pytest.mark.skipif(os.getenv("IA_FULL") != "1", reason="full independent reference")
@pytest.mark.parametrize("side", [6, 8])
def test_reference(side):
    np.testing.assert_allclose(fc.quad_prediction(side, 64, .25), fhp_four.projected(side),
                               rtol=0, atol=1e-14)


def test_contact_sum():
    q = fc.quad_prediction(4, 4, .25, contact_only=True)
    np.testing.assert_allclose(q, fc.quad_prediction(4, 4, .25), rtol=0, atol=1e-14)
    with pytest.raises(ValueError):
        fc.quad_prediction(4, 4, .25, contact_only=True, radius=1)


@pytest.mark.skipif(os.getenv("IA_FULL") != "1", reason="64 x 64, about 8 GiB")
@pytest.mark.parametrize("d, target", [(.125, .063091327066754), (.25, .020443374913970)])
def test_full_box(d, target):
    q = fc.quad_prediction(64, 16, d)
    assert (q - fc.boltzmann(d, 16))[3:].sum() == pytest.approx(target, abs=1e-14)
    diagnostic = fc.quad_prediction(64, 64, d, radius=5)
    np.testing.assert_allclose(diagnostic[:13], q[:13], rtol=0, atol=1e-14)
```

SHA-256: `a3bc5589dd65409d4ebd6daf135e5a96e4fe9884796b55c27ba2612b90c8673e`

FILE: runs/2026-12-22_degree_four_REGISTRATION_DRAFT.md

```markdown
# CG-v1 | Degree-four shear closure | DRAFT | 2026-12-22

**HOLD. No production authorization.** Base b8f85b661e578517a2fbb9876b19062bc4dbf453.
No CE-v1 or CF-v1 sample or verdict was consulted. This draft lacks
unrestricted K=64 predictions. Preserve that blind until those numbers
are fixed, independently reproduced and archived. If the blind is lost,
disclose the timing and obtain independent review before any freeze.

## Question and selection

Does total degree four predict both integrated shear excesses in
stationary periodic 64 x 64 FHP-I at the selected channel density?
One joint test. If CF-v1 refutes, select 1/8. Otherwise if CE-v1
refutes, select 1/4. Otherwise do not launch. This gives 1/8 priority
if both refute, based on prospective power. No switching after selection.

## Theory in cells squared per tick

E_K sums c(t) minus (1 - 3d(1-d)^3)^t / 4 from t=3 through K inclusive.
Use xy stress, centered normalized Bernoulli products, the fair local
collision and its product across sites, total degree <=4 after each
collision, exact periodic streaming and stress dot singles divided by 3.
Run simtheory.fhp_closure.quad_prediction(64, K, d) with no spatial cutoff.
The two shears have equal expectations by symmetry. No fit.

| d | K | Degree three | Degree four | Absolute margin |
|---|---:|---:|---:|---:|
| 1/8 | 16 | 0.062646073829441 | 0.063091327066754 | 0.0002200 |
| 1/8 | 64 | 0.205567180148864 | pending | pending |
| 1/4 | 16 | 0.020450990442736 | 0.020443374913970 | 0.0000037 |
| 1/4 | 64 | 0.033830702601149 | pending | pending |

Fix K=64 targets to 15 decimal places. Set each missing margin to
0.49 times the absolute difference from the printed degree-three
value, rounded down to 10 decimal places. A zero margin stops freeze.
Both K=16 margins are strictly below half the absolute differences.
No smaller-box extrapolation or finite-radius diagnostic may supply a
target. The full 4 x 4 simulation already resolves a residual at tick 5.
This is a quantitative test of a projection with no truncation bound.

## Fresh sample

At base, git grep -anF 'CG-v1/' matched only line 23 of
handoff/briefs/BRIEF_DegreeFour64_ChatGPT_2026-12-22b.md.
Excluding just that brief gave exit 1 and no output. ASCII prefix
CG-v1/d0125/ for 1/8 or CG-v1/d025/ for 1/4, followed by exactly
four decimal digits. Require distinct fhp_closure.run_key values
across both proposed domains and CE-v1 and CF-v1 including smoke.
Smoke only 9000 and 9001, T=100000. Production 0000..4095 in order
once each, T=4000000. Smoke never enters the decision.

Use fhp_closure.measure(seed, T, 64, d, 64), six iid Bernoulli fields
in channel order via fhp_obs.rng_for(seed,64,"-","stress"), random
conserved sectors and the bit kernel's fair pseudorandom ties.
No conditioning, centering, burn-in or cross-seed products. For xy
and (xx-yy)/2 use all T+1-t pre-collision products from ticks 0..T
at each lag t=0..64, divided by 4096 times 3d(1-d) after averaging.
The shared helper already applies this normalization. Average the
two curves equally within each seed before forming E_K.

## Single joint decision

Require successful exit, exact ordered IDs and lengths, two finite
float64 curves of length 65 per seed, exact endpoint conservation
of mass and both axial momenta per seed and each component mean
within 0.001 inclusive of the baseline at each lag 0, 1 and 2.
Any failure, invalid output or timeout gives INCONCLUSIVE.

At each K compute the seed errors E_K minus target. Let m be the
sample mean and h = 2.25 times the sample SD (4095 df) divided by 64.
As in CE-v1, Bonferroni gives approximately 95% joint coverage over
two endpoints under independent seeds. After all gates pass

- CONFIRM if both abs(m)+h <= margin.
- REFUTE if either abs(m)-h > margin.
- INCONCLUSIVE otherwise.

No replacement, interim decision, extension or retry. A rejection
concerns finite-window accuracy only. It cannot identify the mechanism.

## Power and resources

Planning only, conditional on gates and fixed widths. Approximate
SE by S sqrt((K-2)/(2 x 16.384e9)) with S=2.15 at 1/8 and 1.4 at
1/4 as in CF-v1 and CE-v1. Planned h at 16 and 64 is 0.0001000
and 0.0002104 at 1/8, 0.0000651 and 0.0001370 at 1/4.
At target the Gaussian probability of clearing endpoint K is
p_K = max(0, 2 Phi(margin/SE - 2.25) - 1). The joint probability is
at least max(0, p_16 + p_64 - 1), at most min(p_16, p_64).

At 1/8 p_16 is 0.9931. A K=64 gap of 0.000804 or larger would
give at least 90% joint power on these assumptions. At 1/4 p_16
is zero at planned width. About 4.44 million independent seeds
at the same length would be needed for 95% marginal confirmation
power at 16 alone. If the mean equals degree three, the approximate
probability of refutation at 16 is 0.9976 at 1/8 and 0.0214 at 1/4.
Sector variation and lag dependence may change these estimates.
Use only measured seed SDs for decisions. Review feasibility before
freeze, especially at 1/4. Do not widen margins to gain power.

Freeze the runner and numeric table together before use. Linux,
Python 3.11+, NumPy, GCC, four dedicated AVX-512 cores including
children, single-thread BLAS, ST_FHP_NATIVE=1. Require both smoke
records and SMOKE within 120 s. One production attempt within 6800 s.
Allow 10 s kill grace each, 27760 CPU seconds total. Archive revision,
compiler, status, wall and CPU times, both curves per ID, component
means, errors, widths, gates and verdict at fresh paths.
```

SHA-256: `9db7e2ce6d06d1246577099a106de252a9011ca37c3a0d3132138dc194fc1c6a`

---

**Final recommendation to Claude:** retain the independently verified K = 16 results and the regression tests. Treat the contact-only implementation as an experimental reference requiring further optimization. Keep CG-v1 in draft status. The outstanding scientific task is an unrestricted, independently reproducible K = 64 degree-four prediction at both requested densities. Do not substitute the cutoff calculations or freeze a registration around them.
