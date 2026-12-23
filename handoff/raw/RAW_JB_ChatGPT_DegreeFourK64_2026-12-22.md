# Brief JB — result and handoff

**Verdict: the unrestricted 64 × 64, K=64 prediction remains uncomputed.** I implemented and validated an exact Fourier/contact solver, including a version that eliminates the stored separated-quartet state. The resource bounds for these methods exceed the requested budget.

The strongest new findings are:

- The compressed contact-history layout still requires at least **21.29 GiB**.
- Retaining the symmetry-reduced Fourier state requires at least **2.17 TiB**.
- Reconstructing that state from contact history requires at least **6.51 quadrillion floating-point operations** using the implemented contraction order.
- An exact rank witness on the 64 × 64 torus gives rank **36/36 across every two-leg partition**, even after removing contact quartets.

These bounds apply to the evaluated algorithms. A different factorization could still succeed.

I used commit `f483e91baabd1ca4a323188ad6d0118835e7f272`. The brief internally references an earlier commit, whose relevant implementation and theory inputs I verified were identical.

## 1. Results

| Density | K | Unrestricted degree four | Wall time |
|---|---:|---:|---:|
| 1/8 | 16 | 0.063091327066754 | 145.423 s |
| 1/8 | 64 | Uncomputed | — |
| 1/4 | 16 | 0.020443374913969962 | 138.367 s |
| 1/4 | 64 | Uncomputed | — |
| 3/8 | 16 | 0.019253608852938874 | 151.855 s |

The IA implementation remains unchanged.

**Cutoff-5 agreement holds through lag 12 inclusive.** At lag 13 the differences, diagnostic minus unrestricted, are:

| Density | Maximum absolute difference, lags 0–12 | Difference at lag 13 |
|---|---:|---:|
| 1/8 | 0 | −1.535716574276036 × 10⁻⁶ |
| 1/4 | 0 | −5.557906290840770 × 10⁻⁸ |

The time-reversal split requires collision layers through \(\lfloor(K-1)/2\rfloor\). At \(K=12\) the last required layer has radius five. At \(K=13\) it has radius six.

## 2. Acceptance checks

| Check | Result |
|---|---|
| Existing K≤16 implementation preserved | PASS |
| Independent L=4,6,8 comparison through K=64 | PASS |
| Fourier history replay versus cached modes | PASS |
| Cutoff-5 early-lag comparison | PASS |
| Exact contact-rank calculation | PASS |
| Exact separated-quartet rank witness | PASS |
| Ruff | PASS |
| mypy, 44 source files | PASS |
| Five smoke outputs byte-identical | PASS |
| Unrestricted 64 × 64 K=64 calculation | **RESOURCE LIMIT** |

All 15 distinct tests passed across two overlapping test selections. One concurrent repeat was killed under memory pressure on this execution host, which has approximately 9.7 GiB of RAM. The repeat subsequently passed with the memory-intensive jobs separated.

No registered execution was performed. The CG smoke output was used only for byte comparison. No CG-v1 measurement was consulted.

### Actual test output

`IA_FULL=1 pytest -qs tests/test_fhp_closure_quad.py -k 'not full_box or cost'`

```text
...L=4 K=64 spectral=6.719s max_abs(IA,JB) vs reference 1.25e-16 5.83e-16
...L=6 K=64 spectral=8.402s max_abs(IA,JB) vs reference 6.25e-17 5.97e-16
.L=8 K=64 spectral=29.804s max_abs(IA,JB) vs reference 5.9e-17 5.83e-16
..L=4 d=1/8 K=64 replay vs IA 1.25e-15
....
13 passed, 2 deselected in 137.84s (0:02:17)
```

`IA_FULL=1 pytest -qs tests/test_fhp_closure_quad.py -k full_box`

```text
L=64 d=0.125 E16=0.063091327066753994 159.403s cutoff5=100.957s max_abs[0..12]=0 diff13=-1.53571657e-06
.L=64 d=0.25 E16=0.020443374913969962 140.810s cutoff5=92.743s max_abs[0..12]=0 diff13=-5.55790629e-08
...
4 passed, 11 deselected in 494.42s (0:08:14)
```

Additional independent replay checks:

```text
L=6 replay K=64 wall_s=17.870 peak_KiB=1129092
L=6 replay vs cache 0.0
L=8 replay K=64 wall_s=83.514 peak_KiB=3292708
L=8 replay vs cache 0.0
```

`ruff check src tests/test_fhp_closure_quad.py` and `mypy src`

```text
All checks passed!
Success: no issues found in 44 source files
```

Smoke comparisons against the original pinned checkout:

```text
fhp_excess_viscosity byte-identical
fhp_pair_closure_long_lag byte-identical
fhp_triplet_closure byte-identical
fhp_density byte-identical
fhp_degree_four byte-identical
```

`PYTHONPATH=src python -m simtheory.fhp_spectral`

```text
1 / 8 (6, 3, 17) True True {'excluded': 25863, 'marked': 68051034, 'history_bytes': 22865149440, 'future_bytes': 19797595776, 'cache_bytes': 2386824268032, 'replay_flops': 6511256603191296}
2 / 8 (6, 3, 17) True True {'excluded': 25863, 'marked': 68051034, 'history_bytes': 22865149440, 'future_bytes': 19797595776, 'cache_bytes': 2386824268032, 'replay_flops': 6511256603191296}
```

## 3. Three highest-risk implementation details

1. **Contact stabilization.** A reverse scatter can miss symmetry-equivalent incoming labels. This caused an early discrepancy during development. Direct gathering fixed it, and the independent references now agree.
2. **Multiple simultaneous contacts.** The Fourier source must divide by the number of equal-site pairs and subtract the fictitious free collision even on illegal repeated-channel outputs.
3. **Momentum multiplicity and normalization.** Repeated momenta change permutation weights. Contact recovery and the final split inner products require different normalization factors.

## 4. Complete files

Four files follow. Three are new and one replaces the existing test file. SHA-256 values are calculated over UTF-8 contents with LF line endings and one final newline.

FILE: runs/2026-12-22_degree_four_K64_cost.md

````markdown
# JB | Degree four on the 64 x 64 torus

Base f483e91baabd1ca4a323188ad6d0118835e7f272. Theory only. No K=64 target.
The two exact Fourier schemes below exceed the budget. The bounds are
specific to their layouts and operations. Other factorizations remain open.

| d | Unrestricted E16 | Wall s | Unrestricted E64 | Wall s |
|---|---:|---:|---|---|
| 1/8 | 0.063091327066754 | 145.423 | unavailable | n/a |
| 1/4 | 0.020443374913969962 | 138.367 | unavailable | n/a |

The existing quad_prediction supplied E16. Times are individual calls in
one process, including compilation on the first call, four OpenMP threads,
one BLAS thread. Peak RSS 7,167,280 KiB. The separate radius-5 runs to 64
took 102.405 and 100.498 s. Their outputs equal the unrestricted curves
through lag 12. At lag 13 the differences (cut minus full) are
-1.535716574276036e-6 and -5.5579062908407695e-8, respectively.
For lag k the split needs collision layers only through floor((k-1)/2).
Each support at layer t fits a translate of the radius-t hexagon.
The final even overlap needs no collision on the next layer.

## Exact construction

Let N=L^2. Lift degree four to ordered legs, zero on repeated channel-site
IDs. Write X for the incoming field, Y for the projected collision output
and A for the single-leg vertex. Y4 - A^tensor4 X4 vanishes off contacts.
At (0,0,a,b) divide this difference by the number of equal-site pairs.
This includes a negative free term on illegal outputs. Fourier transform
in a,b. In a zero-total-momentum quartet the sum over six pair choices
restores the entire difference. Apply the four streaming phases.

Keep sorted momentum tuples with permutation weight 24/product(multiplicity!).
To recover a contact sum over the internal momentum with factor 1/N.
The code averages the six choices and both swaps within each of the two
pairs. Parseval gives the quartic split products with divisor 3*24*N^3
(shear normalization, leg ordering, three independent momenta).
Lower degrees stay in real space. Updating the modes once per step or
replaying the sources from zero gives the same recurrence.

## Why the dense methods miss the budget

Run PYTHONPATH=src python -m simtheory.fhp_spectral to reproduce the counts.

1. Cached modes. Start with N^3 ordered tuples. Discard at most 144*N^2
   with a point-group image of one momentum equal to a different slot
   (12 actions and 12 ordered slot choices). Discard at most 11*64^3
   more fixed slotwise by a nonidentity action, since at most 64 momenta
   are fixed per action. Even granting division by 24*12 and one real
   double per channel tuple, the remaining blocks of 6^4 entries need at least
   2,386,824,268,032 bytes. Conjugation is already covered by inversion.
2. Source replay. Grant local rank compression, storing real sources
   inside causal cones before transforming them. For a pair at zero
   and two distinct nonzero spectator sites, let T copy each legal pair
   to both orders. Set W=T V21 and D=T V22-(A tensor A)T, where Vab
   maps degree b to a. Exact ranks of A, W and [W,D] are 6, 3 and 17.
   The code clears the Bernoulli normalization factors before elimination.
   Modulo W the contributions from lower degree or a pair at another
   site disappear. The same-site pair defect therefore still has
   (17-3)*6^2=504 independent coordinates per marked support.
3. Count just seven radius-(t-2) hexagons centered at zero and the six
   vertices of that radius. Each includes the pair site. Count unordered
   spectator pairs sharing at least one hexagon by intersecting membership
   bits. Exclude up to 25,863 pairs per layer with nontrivial stabilizer
   by summing fixed-pair and two-cycle counts. Layers 2..29 alone leave
   68,051,034 marked supports before division by 12. This costs at least
   22,865,149,440 bytes (21.29 GiB) for the dense source history.
   A time subdivision accumulating dense future contact responses in
   the same local coordinates for layers 24..31 needs at least 18.44 GiB
   for that batch. These count allocated coordinates, not proved nonzeros
   along a single trajectory.
4. Even if sources were supplied from external storage for free, replay
   uses 1+...+31 noninitial free steps. Four dense length-six dots per
   real component cost 44 FLOPs. Using just the generic modes from (1)
   gives 6,511,256,603,191,296 FLOPs, requiring 904.34 GFLOP/s sustained
   for two hours before transforms, phases or reductions. Even a model
   granting four 4 GHz cores 32 double FLOPs per cycle takes 12,717 s.
   This arithmetic estimate applies to the implemented contraction order.

## Rank check and risks

At momenta (1,2), (7,11), (17,6), (-25,-19) the second collision has
rank 36 across all three channel pair cuts for both densities. The rank
stays 36 even after the second stream with all contact quartets removed.
The second streaming phases factor by leg and preserve rank. full_mode
enumerates the assignments of output legs to first-stream sites in the
basis of products of 8*bit-m, m=8d. The variance per leg is m*(8-m).
All denominators are units modulo 193. Since 11^32 = -1 mod 193, evaluation
at 11 respects the primitive 64th root relation. A nonzero determinant
there proves a nonzero determinant over the complex numbers. This rules
out a uniform exact rank below 36 for these channel cuts. It gives no
bound on approximate ranks or more general space-time compression.

Three risks deserve regression checks.

- Stabilizers can make a reverse scatter miss incoming labels. Gather
  each canonical four-leg label directly from its chosen pair.
- Multiple simultaneous contacts and forbidden repeated IDs require the
  exact pair divisor and subtraction of the full free collision.
- Repeated momenta change orbit weights. Check both split parities and
  the contact normalization against fhp_four.projected at every lag.

Run IA_FULL=1 pytest -qs tests/test_fhp_closure_quad.py with single-thread
BLAS. The small-box checks cover all 65 lags at L=4,6,8. The large-box
checks cover the available prefix and the cost bounds only.
````

SHA-256: `0fe41cbcde45b73d4c79cb481c789bfbbeed2ad621a4a50885ce497cd737e163`

FILE: src/simtheory/fhp_spectral.py

```python
"""Degree-four Fourier/contact solver and full-box resource counts."""
from __future__ import annotations

import ctypes as ct
import os
import subprocess
from functools import cache
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.contracts import lattice_gas as lg
from simtheory.fhp_obs import CVEC


@cache
def _library() -> ct.CDLL:
    with TemporaryDirectory() as tmp:
        so = Path(tmp) / "spectral.so"
        src = Path(__file__).resolve().parents[2] / "experiments" / "fhp_spectral.cpp"
        subprocess.run([os.getenv("CXX", "g++"), "-O3", "-std=c++17", "-march=native",
                        "-shared", "-fPIC", "-fopenmp", src, "-o", so], check=True)
        lib = ct.CDLL(str(so))
    p = ct.c_void_p
    lib.plan4.argtypes = [ct.c_int, p, p, p]
    lib.plan4.restype = p
    lib.drop4.argtypes = [p]
    lib.drop4.restype = None
    lib.count4.argtypes = [p]
    lib.count4.restype = ct.c_size_t
    lib.contact4.argtypes = [p] * 5
    lib.wave4.argtypes = [p, p, p, ct.c_int, p, p]
    return lib


def spectral_prediction(L: int, lag: int, d: float, *, replay: bool = False) -> np.ndarray:
    """Exact projection on validation boxes. Replay eliminates the separated state."""
    if not 4 <= L <= 64 or not 0 <= lag <= 64 or d not in (.125, .25, .375):
        raise ValueError("unsupported box, lag or density")
    if lag == 0:
        return np.array([.25])
    n = L * L
    layers = (lag + 1) // 2 if replay else 1
    # Reserve twelve field volumes for FFTs, reductions and contact plans.
    # The number of sorted zero-sum tuples is at most C(n+2,3).
    modes = 0 if replay else n*(n+1)*(n+2)//6
    if 16*1296*((layers+12)*n*n + modes) > 15 << 30:
        raise MemoryError("spectral workspace exceeds the 15 GiB plan")
    lib = _library()
    groups = np.array([sum(1 << j for j in g) for k in range(1, 5)
                       for g in combinations(range(6), k)], np.int32)
    stress = np.prod(CVEC, axis=1)
    v = np.ascontiguousarray(fc.vertex(d, 4))
    plan = lib.plan4(L, fc.E.ctypes.data, groups.ctypes.data, v.ctypes.data)
    if not plan:
        raise MemoryError("contact plan")
    try:
        state = None if replay else np.zeros((lib.count4(plan), 1296), complex)
        field = np.zeros((L, L, L, L, 1296))
        source = np.empty_like(field)
        history: list[np.ndarray] = []
        axes = (0, 1, 2, 3)
        c = np.zeros(lag + 2)
        c[0] = .25
        for t in range((lag+1)//2):
            ans = c[2*t+1:].ctypes.data
            if lib.contact4(plan, None if t else stress.ctypes.data, field.ctypes.data, source.ctypes.data, ans):
                raise MemoryError("contact step")
            if not replay:
                history.clear()
            history.append(np.ascontiguousarray(np.fft.fftn(source, axes=axes)))
            refs = (ct.c_void_p * len(history))(*(a.ctypes.data for a in history))
            spec = np.empty_like(history[-1])
            if lib.wave4(plan, None if state is None else state.ctypes.data, refs, len(history), spec.ctypes.data, ans):
                raise MemoryError("spectral step")
            # Each unordered choice of contact pair contributes four
            # orderings. Finish the two within-pair swaps after reduction.
            q = spec.reshape(n, n, 6, 6, 6, 6)
            q = (q + q.swapaxes(4, 5)) * .5
            q = (q + q.transpose(1, 0, 3, 2, 4, 5)) * .5
            field = np.ascontiguousarray(np.fft.ifftn(q.reshape(source.shape), axes=axes).real)
        return c[:lag+1]
    finally:
        lib.drop4(plan)


def _rank(matrix: np.ndarray) -> int:
    """Small exact elimination. Clear each pivot column below its leading entry."""
    from fractions import Fraction

    basis: dict[int, list[Fraction]] = {}
    for r in matrix.tolist():
        row = [Fraction(int(x)) for x in r]
        for i, x in enumerate(row):
            if not x:
                continue
            if i not in basis:
                basis[i] = [a/x for a in row]
                break
            for j in range(i, len(row)):
                row[j] -= x*basis[i][j]
    return len(basis)


def _moments(m: int) -> np.ndarray:
    if m not in (1, 2, 3):
        raise ValueError("use 1, 2 or 3 eighths")
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    z = 8*bits-m
    p = np.where(bits, m, 8-m).prod(axis=1)
    raw = np.where(bits[:, None, :], z, 1).prod(axis=2).T.astype(object)
    return raw[np.asarray(lg.COLLISION_TABLE)].sum(axis=1).T @ (p[:, None]*raw)


def contact_rank(m: int) -> tuple[int, int, int]:
    """At d=m/8 return ranks of A, pair creation W and [W, pair defect]."""
    ids = np.r_[1 << np.arange(6), (1 << fc.I)+(1 << fc.J)]
    h = _moments(m)[np.ix_(ids, ids)]
    a = h[:6, :6]
    lift = (np.eye(36, dtype=int)[6*fc.I+fc.J] + np.eye(36, dtype=int)[6*fc.J+fc.I]).T
    w = lift @ h[6:, :6]
    defect = (2*8**6)*(lift @ h[6:, 6:]) - np.kron(a, a) @ lift
    return _rank(a), _rank(w), _rank(np.column_stack((w, defect)))


def full_mode(m: int, *, separated: bool = False) -> bool:
    """Exact full rank witness for all three 2|2 cuts after collision two.

    Evaluate a primitive 64th root at 11 modulo 193. Use products of
    (8*bit-m) as basis so only rational denominators are required.
    """
    a = (_moments(m)[:, 1 << np.arange(6)] % 193).astype(np.int64)
    for j in range(64):
        a[j] = a[j]*pow(2*8**6*(m*(8-m))**j.bit_count(), -1, 193) % 193
    launch = a @ [0, 1, -1, 0, 1, -1]
    channels = np.indices((6,)*4).reshape(4, -1)
    d = 1 << channels
    step = fc.E @ [8, 1]
    delta = step[channels]
    factors = {}
    for mask in range(1, 16):
        ids = np.bitwise_or.reduce(d[[i for i in range(4) if mask >> i & 1]], axis=0)
        distinct = np.array([int(x).bit_count() == mask.bit_count() for x in ids])
        factors[mask] = (a[ids]*distinct[:, None]).T
    phase = np.array([[1, 2], [7, 11], [17, 6], [-25, -19]]) @ fc.E.T
    out = np.zeros(1296, dtype=np.int64)
    # Assign four ordered output legs to the distinct first-stream sites.
    for r in product(range(6), repeat=4):
        h = sum(1 << j for j in set(r))
        power = int(sum(phase[i, j] for i, j in enumerate(r))) % 64
        val = launch[h]*pow(11, power, 193)
        for j in set(r):
            slot = sum(1 << i for i, t in enumerate(r) if t == j)
            val = val*factors[slot][j] % 193
        if separated:
            # After two streams both coordinates are in [-2,2]. The
            # omitted second phases are invertible one-leg factors.
            pos = step[list(r), None]+delta
            val = val*(np.diff(np.sort(pos, axis=0), axis=0) != 0).all(axis=0)
        out += val
    for k in range(1, 4):
        b = out.reshape((6,)*4).swapaxes(1, k).reshape(36, 36) % 193
        for i in range(36):
            nz = np.flatnonzero(b[i:, i])
            if not nz.size:
                return False
            t = i+nz[0]
            b[[i, t]] = b[[t, i]]
            scale = pow(int(b[i, i]), -1, 193)
            b[i+1:] = (b[i+1:] - np.outer(b[i+1:, i], b[i])*scale) % 193
    return True


def full_box_cost(m: int) -> dict[str, int]:
    """Lower counts for the specified dense algorithms, not for arbitrary solvers."""
    a, w, joint = contact_rank(m)
    n = 64**2
    sites = np.indices((64, 64)).reshape(2, n).T
    # Overcount all unordered pairs fixed (possibly swapped) by nonidentity D6.
    bad = 0
    x, y = sites.T.copy()
    ids = np.arange(n)
    for h in range(12):
        if h == 6:
            x, y = x+y, -y
        p = 64*(x % 64) + y % 64
        if h:
            f = int(np.sum(p == ids))
            bad += (f-1)*(f-2)//2 + (int(np.sum(p[p] == ids))-f)//2
        x, y = -y, x+y
    # Count only seven inner hexagons per layer.
    labels = late = 0
    bits = np.arange(128)
    overlap = (bits[:, None] & bits) != 0
    for t in range(2, 32):
        r = t-2
        code = np.zeros(n, int)
        for i, center in enumerate(np.vstack(([0, 0], r*fc.E))):
            u, v = ((sites-center+32) % 64 - 32).T
            inside = np.maximum.reduce([abs(u), abs(v), abs(u+v)]) <= r
            code |= inside.astype(int) << i
        counts = np.bincount(code[1:], minlength=128)
        pairs = int(counts @ overlap @ counts - counts[1:].sum())//2
        if t <= 29:
            labels += max(0, pairs-bad)
        if t >= 24:
            late += max(0, pairs-bad)
    # Grant free S4 and D6 reductions and one real number per component.
    generic = n**3 - 144*n*n - 11*64**3
    components = ((generic+287)//288)*6**4
    return dict(excluded=bad, marked=labels, history_bytes=((labels+11)//12)*(joint-w)*a*a*8,
                future_bytes=((late+11)//12)*(joint-w)*a*a*8,
                cache_bytes=8*components, replay_flops=components*44*(31*32//2))


if __name__ == "__main__":
    for m in (1, 2):
        print(m, "/ 8", contact_rank(m), full_mode(m), full_mode(m, separated=True), full_box_cost(m))
```

SHA-256: `51797dbeaf535fa14f0bf3fc3424e505aed3936f762f18d85f89d3196921078b`

FILE: experiments/fhp_spectral.cpp

```cpp
// Real-space contact collisions, Fourier-space free quartets. Build alone.
#include "fhp_quad.cpp"
#include <complex>
#include <omp.h>

using Z = complex<double>;
constexpr int D = 1296;
struct Mode {
    Four p;
    int weight;
};

struct Plan : Model {
    vector<int> link, read4;
    vector<double> y;
    vector<Mode> modes;
    vector<Z> phase;
    Four perm[6];
    int ix[6][D], rev[D];

    Plan(int L,const int* e,const int* groups,const double* v):Model(L,e,groups,v) {
        cone(L/2,false);
        index.resize(width);
        read4.resize(width,-1);
        y.resize(width+1);
        for(auto& b:blocks) {
            int u=b.base;
            for(auto& l:layouts[b.layout].labels) {
                if(l.legs<4) index[u]=pull(b,l);
                else {
                    // Choose an adjacent equal pair in site order. An
                    // inverse scatter via link can miss stabilizer images.
                    Four q{0,1,2,3};
                    while(l.site[q[0]]!=l.site[q[1]]) rotate(q.begin(),q.begin()+1,q.end());
                    int origin=b.site[l.site[q[0]]], r=0;
                    for(int j=2;j<4;j++) r=r*n+sub(b.site[l.site[q[j]]],origin);
                    for(int j=3;j>=0;j--) r=r*6+l.dir[q[j]];
                    read4[u]=r;
                }
                ++u;
            }
        }
        // After planning lower-degree streaming, reuse pull as a signed
        // lookup at the current time. Exclude duplicate channel IDs.
        for(int i=0;i<n;i++) fill_n(back[i],6,i);
        for(int a=0;a<n;a++) for(int b=0;b<n;b++) {
            Block block{{0,0,a,b},0,0,0};
            for(auto& l:layouts[4].labels) {
                bool ok=true;
                for(int i=0;i<4;i++) for(int j=0;j<i;j++)
                    if(block.site[i]==block.site[j] && l.dir[i]==l.dir[j]) ok=false;
                link.push_back(ok?pull(block,l):0);
            }
        }
        for(int a=0;a<n;a++) {
            for(int i=0;i<6;i++) {
                int k=(a/L*e[2*i]+a%L*e[2*i+1])%L;
                phase.push_back(polar(1.,-2*acos(-1.)*k/L));
            }
            for(int b=a;b<n;b++) for(int c=b;c<n;c++) {
                int d=sub(sub(sub(0,a),b),c);
                if(d<c) continue;
                Four p{a,b,c,d};
                int w=24;
                for(int j=1,r=1;j<4;j++) {
                    r=p[j]==p[j-1]?r+1:1;
                    w/=r;
                }
                modes.push_back({p,w});
            }
        }
        int h=0;
        for(int i=0;i<4;i++) for(int j=i+1;j<4;j++) {
            Four& p=perm[h];
            p={i,j};
            int u=2;
            for(int k=0;k<4;k++) if(k!=i && k!=j) p[u++]=k;
            for(int r=0;r<D;r++) {
                auto& l=layouts[4].labels[r];
                rev[r]=l.reverse;
                int q=0;
                for(int k=3;k>=0;k--) q=6*q+l.dir[p[k]];
                ix[h][r]=q;
            }
            ++h;
        }
    }
    static double get(const vector<double>& a,int i) {return i<0?-a[-i]:a[i];}

    void contact(const double* stress,const double* in,double* out,double* ans) {
        vector<double> x(width+1);
        if(stress) copy_n(stress,6,x.data()+1);
        else {
            for(int i=0;i<width;i++)
                x[i+1]=read4[i]>=0?in[read4[i]]:get(y,index[i]);
        }
        for(auto& b:blocks) collide(b.layout,&x[1+b.base],&y[1+b.base]);
        // Quartic terms in both split products are counted in wave().
        double odd=0,even=0;
        for(auto& b:blocks) {
            int i=b.base;
            for(auto& l:layouts[b.layout].labels) {
                if(l.legs<4) {
                    double z=b.weight*y[1+b.base+l.reverse];
                    odd+=x[i+1]*z;
                    even+=get(y,index[i])*z;
                }
                ++i;
            }
        }
        ans[0]=odd/3;
        ans[1]=even/3;
        for(int a=0;a<n;a++) for(int b=0;b<n;b++) {
            size_t u=(size_t(a)*n+b)*D;
            double f[D],g[D];
            for(int j=0;j<D;j++) f[j]=get(x,link[u+j]);
            collide(4,f,g);
            int pairs=1+2*(a==0)+2*(b==0)+(a==b);
            for(int j=0;j<D;j++) out[u+j]=(get(y,link[u+j])-g[j])/pairs;
        }
    }

    void wave(Z* state,const Z** history,int steps,Z* field,double* ans) const {
        // One live mode per worker in replay mode. With a cache, only
        // the latest source is needed. Each worker owns its reduction.
        size_t size=size_t(n)*n*D;
        vector<Z> acc(4*size);
        vector<array<double,2>> sums(modes.size());
        #pragma omp parallel for num_threads(4) schedule(static)
        for(size_t m=0;m<modes.size();m++) {
            auto [p,w]=modes[m];
            Z prev[D]{},y0[D],tmp[D],mult[D];
            Z* x=state?state+m*D:prev;
            size_t base[6];
            for(int h=0;h<6;h++) {
                Four q=perm[h];
                base[h]=(size_t(p[q[2]])*n+p[q[3]])*D;
            }
            for(int j=0;j<D;j++) {
                mult[j]=1;
                for(int i=0;i<4;i++)
                    mult[j]*=phase[6*p[i]+layouts[4].labels[j].dir[i]];
            }
            for(int t=0;t<steps;t++) {
                const Z* src=x;
                for(int i=0;i<4;i++) {
                    Z* dst=i%2?y0:tmp;
                    for(int k=0;k<6;k++) for(int j=0;j<D/6;j++) {
                        Z s=0;
                        for(int r=0;r<6;r++) s+=v[56*k+r]*src[6*j+r];
                        dst[k*(D/6)+j]=s;
                    }
                    src=dst;
                }
                for(int h=0;h<6;h++) {
                    auto a=history[t]+base[h];
                    for(int j=0;j<D;j++) y0[j]+=a[ix[h][j]];
                }
                if(t==steps-1) for(int j=0;j<D;j++)
                    sums[m][0]+=real(conj(x[j])*y0[rev[j]]);
                for(int j=0;j<D;j++) x[j]=mult[j]*y0[j];
            }
            for(int j=0;j<D;j++) sums[m][1]+=real(conj(x[j])*y0[rev[j]]);
            for(int h=0;h<6;h++) {
                auto a=acc.data()+size*omp_get_thread_num()+base[h];
                for(int j=0;j<D;j++) a[ix[h][j]]+=(w/6.)*x[j];
            }
        }
        for(int i=0;i<2;i++) {
            long double u=0;
            for(size_t m=0;m<modes.size();m++) u+=modes[m].weight*sums[m][i];
            ans[i]+=double(u/(72.L*n*n*n));
        }
        for(size_t i=0;i<size;i++)
            field[i]=(acc[i]+acc[i+size]+acc[i+2*size]+acc[i+3*size])/double(n);
    }
};

extern "C" Plan* plan4(int L,const int* e,const int* groups,const double* v) {
    try {return new Plan(L,e,groups,v);} catch(...) {return nullptr;}
}
extern "C" void drop4(Plan* p) {delete p;}
extern "C" size_t count4(Plan* p) {return p->modes.size();}
extern "C" int contact4(Plan* p,const double* s,const double* in,double* out,double* ans) {
    try {p->contact(s,in,out,ans); return 0;} catch(...) {return -1;}
}
extern "C" int wave4(Plan* p,Z* x,const Z** h,int t,Z* field,double* ans) {
    try {p->wave(x,h,t,field,ans); return 0;} catch(...) {return -1;}
}
```

SHA-256: `5c3235298ef9601de917a751a02c22fe9d2b943e7dce9d99fbd524229c838476`

FILE: tests/test_fhp_closure_quad.py

```python
"""Degree-four checks. IA_FULL=1 enables the memory-intensive 64 x 64 cases."""
import os
import sys
from pathlib import Path
from time import perf_counter

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_four
from simtheory import fhp_closure as fc
from simtheory import fhp_spectral as fs


@pytest.mark.parametrize("d", [.125, .25, .375])
def test_return(d):
    q = fc.quad_prediction(8, 5, d)
    t = fc.triplet_prediction(8, 5, d)
    np.testing.assert_allclose(q[:3], fc.boltzmann(d, 2), atol=1e-15, rtol=0)
    assert q[3] - t[3] == pytest.approx(fc.returns(d)[4], abs=1e-15)
    np.testing.assert_allclose(q[:5], fc.quad_prediction(8, 4, d), atol=1e-15, rtol=0)


def test_small():
    q = fc.quad_prediction(4, 64, .25)
    check_curves(4, q)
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
    check_curves(side, fc.quad_prediction(side, 64, .25))


def check_curves(side, ia):
    ref = fhp_four.projected(side)
    start = perf_counter()
    jb = fs.spectral_prediction(side, 64, .25)
    print(f"L={side} K=64 spectral={perf_counter()-start:.3f}s max_abs(IA,JB) vs reference "
          f"{max(abs(ia-ref)):.3g} {max(abs(jb-ref)):.3g}")
    for q in (ia, jb):
        np.testing.assert_allclose(q, ref, rtol=0, atol=1e-14)


def test_replay():
    a = fs.spectral_prediction(4, 11, .125, replay=True)
    np.testing.assert_allclose(a, fc.quad_prediction(4, 11, .125), rtol=0, atol=1e-14)


@pytest.mark.skipif(os.getenv("IA_FULL") != "1", reason="recompute all Fourier histories")
def test_replay_full():
    a = fs.spectral_prediction(4, 64, .125, replay=True)
    b = fc.quad_prediction(4, 64, .125)
    print(f"L=4 d=1/8 K=64 replay vs IA {max(abs(a-b)):.3g}")
    np.testing.assert_allclose(a, b, rtol=0, atol=1e-14)


def test_contact_sum():
    q = fc.quad_prediction(4, 4, .25, contact_only=True)
    np.testing.assert_allclose(q, fc.quad_prediction(4, 4, .25), rtol=0, atol=1e-14)
    with pytest.raises(ValueError):
        fc.quad_prediction(4, 4, .25, contact_only=True, radius=1)


@pytest.mark.skipif(os.getenv("IA_FULL") != "1", reason="64 x 64, about 8 GiB")
@pytest.mark.parametrize("d, target", [(.125, .063091327066754), (.25, .020443374913970)])
def test_full_box(d, target):
    start = perf_counter()
    q = fc.quad_prediction(64, 16, d)
    elapsed = perf_counter()-start
    value = (q - fc.boltzmann(d, 16))[3:].sum()
    assert abs(value-target) <= 1e-14
    start = perf_counter()
    diagnostic = fc.quad_prediction(64, 64, d, radius=5)
    print(f"L=64 d={d} E16={value:.17g} {elapsed:.3f}s cutoff5={perf_counter()-start:.3f}s "
          f"max_abs[0..12]={max(abs(diagnostic[:13]-q[:13])):.3g} diff13={diagnostic[13]-q[13]:.9g}")
    assert abs(diagnostic[13]-q[13]) > 1e-14
    np.testing.assert_allclose(diagnostic[:13], q[:13], rtol=0, atol=1e-14)


@pytest.mark.parametrize("m", [1, 2])
def test_full_box_cost(m):
    assert fs.contact_rank(m) == (6, 3, 17)
    assert pow(11, 32, 193) == 192 and fs.full_mode(m)
    assert fs.full_mode(m, separated=True)
    cost = fs.full_box_cost(m)
    assert cost["marked"] == 68051034
    assert cost["history_bytes"] > 15 << 30
    assert cost["future_bytes"] > 15 << 30
    for replay in (False, True):
        with pytest.raises(MemoryError, match="15 GiB"):
            fs.spectral_prediction(64, 64, m/8, replay=replay)
```

SHA-256: `c102bf954acbbc5327b40559b07d6bea4a200eca5d0800909a93fe0d5abc0ad3`

## 5. Recommendation to Claude

Land the spectral solver as an independently validated research implementation alongside IA, together with the cost and rank witnesses.

**Keep CG-v1 restricted to its existing K=16 endpoint.** There is no defensible unrestricted K=64 target from this work.

The most promising remaining direction is a different compression of the **space-time contact response**, with a controlled error bound if approximation is permitted. The exact rank result makes a uniform low-rank channel factorization particularly unattractive. The possibility of compressing correlations across different momenta or across time remains open.
