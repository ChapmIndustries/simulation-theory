**Brief FA completed. The triplet correction reverses sign and accounts for approximately 75% of the previously observed shortfall**, assuming its integrated contribution transfers between the two box sizes.

I computed the full degree-three recursion through tick 64 on the requested periodic 64×64 lattice. No fitted parameters, smaller-box substitution, or registered production run was used.

| Checkpoint | Pair excess | Triplet correction | Corrected excess |
|---|---:|---:|---:|
| 16 | 0.020102148 | +0.000348842 | **0.020450990** |
| 32 | 0.030322138 | +0.000728769 | **0.031050907** |
| 64 | 0.033029868 | +0.000800834 | **0.033830703** |

The correction is negative through tick 6, positive at tick 7, and cumulatively positive at tick 9. The cumulative contribution peaks near tick 56 before declining slightly.

The distinction between the 64×64 calculation and the earlier 128×128 measurement matters. I address that explicitly below.

## 1. Complete deliverables

Base commit `36783d824650b04b5b448bfc633dd95d1c28f0ff`.

Four new files follow. The C++ companion makes the full 64×64 calculation practical while retaining the existing Python collision tables and measurement machinery.

### Implementation

FILE: experiments/fhp_triplet_closure.py

```python
"""FA degree <= 3 projection and CE-v1. Run with PYTHONPATH=src."""
import argparse
import ctypes as ct
import json
import os
import subprocess
import sys
from itertools import combinations, permutations
from multiprocessing import Pool
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_pair_closure_long_lag as db  # noqa: E402

cc = db.cc
I, J = cc.I, cc.J
G = np.array(list(combinations(range(6), 3))).T
E = np.array(cc.lg.OFFSETS, dtype=np.int32)


def vertex():
    states = (np.arange(64)[:, None] >> np.arange(6)) & 1
    p = np.where(states, cc.D, 1 - cc.D).prod(axis=1)
    z = (states - cc.D) / np.sqrt(cc.D * (1 - cc.D))
    b = np.column_stack((z, z[:, I] * z[:, J], z[:, G].prod(axis=1)))
    return b[np.array(cc.lg.COLLISION_TABLE)].mean(axis=1).T @ (p[:, None] * b)


def engine(L):
    if not 4 <= L <= 64:
        raise ValueError("supported sides 4..64")
    with TemporaryDirectory() as tmp:
        so = str(Path(tmp) / "step.so")
        subprocess.run(["g++", "-O3", "-march=native", "-shared", "-fPIC", "-fopenmp",
                        str(Path(__file__).with_name("fhp_triplet_step.cpp")), "-o", so], check=True)
        lib = ct.CDLL(so)
    ptr = ct.c_void_p
    lib.plan.argtypes = [ct.c_int, ptr, ptr]
    lib.step.argtypes = [ct.c_int, ct.c_int, ptr, ptr, ptr, ptr]
    lib.step.restype = None
    blocks = lib.plan(L, E.ctypes.data, None)
    idx = np.empty((blocks, 216), np.int32)
    lib.plan(L, E.ctypes.data, idx.ctypes.data)
    def stream(a, x, y):
        lib.step(L * L, blocks, idx.ctypes.data, a.ctypes.data, x.ctypes.data, y.ctypes.data)

    return blocks, stream


def prediction(L=64, lag=64):
    blocks, stream = engine(L)
    n = L * L
    v = vertex()
    a = v[:6, :6].copy()
    stress = np.prod(cc.CVEC, axis=1)
    single = stress.copy()
    pair = np.zeros((n, 6, 6))
    x = np.zeros((blocks, 6, 6, 6))
    y = np.empty_like(x)
    r = np.indices((L, L)).reshape(2, n).T
    neg = (-r % L) @ [L, 1]
    src = ((r[:, None, None] + E[:, None] - E) % L) @ [L, 1]
    d = np.arange(6)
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
        pair = pair[src, d[:, None], d]
        stream(a, x, y)
        x, y = y, x
        c.append(stress @ single / 3)
    return np.array(c)


def check():
    """Independent 4x4 histories. Last axis indexes replicas."""
    from simtheory.fast import step

    rng = np.random.default_rng(20261221)
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    table = bits @ np.array([[0, 1, -1, 0, 1, -1], [2, -1, -1, 2, -1, -1]]).T
    batches = []
    for _ in range(64):
        shape = (4, 4, 2048)
        cells = cc.sample(rng, [np.full(shape, cc.D)] * 6)
        series = []
        for t in range(129):
            series.append(table[cells].sum(axis=(0, 1)))
            if t < 128:
                cells, _ = step(cells, rng.integers(2, size=shape, dtype=np.uint8))
        s = np.array(series)
        sums = np.array([(s[t:] * s[:129-t]).sum(axis=(0, 1)) for t in range(17)])
        batches.append(cc.box.kernels_from_sums(sums.T, 128, 16).mean(axis=0) / shape[-1])
    b = np.array(batches)
    return dict(mean=b.mean(axis=0).tolist(), se=(b.std(axis=0, ddof=1) / 8).tolist(),
                pair=db.prediction(4, 16).tolist(), triplet=prediction(4, 16).tolist())


IDS = tuple(range(4096))
TARGET = np.array([0.020450990442736, 0.033830702601149])
MARGIN = np.array([0.00017, 0.00038])


def seed(i):
    return f"CE-v1/{i:04d}".encode("ascii")


def measure(i):
    ticks = 100_000 if i in cc.SMOKE else db.TICKS
    rng = cc.rng_for(seed(i), 64, "-", "stress")
    cells = cc.sample(rng, [np.full((64, 64), cc.D)] * 6)
    sums, _, counts = cc.box.acf_sums(cells, cc.gk.key_for(seed(i), "run"), ticks, 64)
    if (counts.sum(), *(counts @ E)) != cc.gk.totals(cells):
        raise RuntimeError("conservation failure")
    return i, ticks, cc.box.kernels_from_sums(sums, ticks, 4096)


def excess(c):
    return (c - cc.boltzmann())[..., 3:].cumsum(axis=-1)[..., [13, 61]]


def analyse(rows, smoke):
    ids, ticks = (cc.SMOKE, 100_000) if smoke else (IDS, db.TICKS)
    if [(i, t) for i, t, _ in rows] != [(i, ticks) for i in ids]:
        raise ValueError("wrong job list")
    raw = np.stack([x for _, _, x in rows])
    if raw.shape != (len(ids), 2, 65) or raw.dtype != np.float64 or not np.isfinite(raw).all():
        raise ValueError("invalid kernels")
    mean = raw.mean(axis=0)
    gate = bool(np.max(abs(mean[:, :3] - cc.boltzmann()[:3])) <= 0.001)
    errors = excess(raw.mean(axis=1)) - TARGET
    m = errors.mean(axis=0)
    h = 2.25 * errors.std(axis=0, ddof=1) / np.sqrt(len(ids))
    verdict = "SMOKE" if smoke else "INCONCLUSIVE"
    if gate and not smoke:
        if np.all(abs(m) + h <= MARGIN):
            verdict = "CONFIRM"
        elif np.any(abs(m) - h > MARGIN):
            verdict = "REFUTE"
    return dict(verdict=verdict, gate=None if smoke else gate, ticks=ticks, domain="CE-v1/",
                delta=m.tolist(), half=None if smoke else h.tolist(), target=TARGET.tolist(),
                mean=mean.tolist(), records=[[i, x.tolist()] for i, _, x in rows])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("theory", "check", "smoke", "registered"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    if args.theory:
        c = prediction()
        p = db.prediction(64, 64)
        report = dict(pair=p.tolist(), triplet=c.tolist(), correction=(c-p).tolist(),
                      excess=excess(c).tolist(), nu=(c.cumsum() - 0.125).tolist())
    elif args.check:
        report = check()
    else:
        keys = [cc.gk.key_for(seed(i), "run") for i in IDS + cc.SMOKE]
        if len(set(keys)) != len(keys):
            raise RuntimeError("duplicate run key")
        os.environ.pop("ST_FHP_KERNEL_BITS", None)
        cc.box.kernel()
        ids = cc.SMOKE if args.smoke else IDS
        with Pool(min(4, len(ids))) as pool:
            report = analyse(pool.map(measure, ids, chunksize=1), args.smoke)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
```

SHA-256: `2d7dc0cbf2c7c826276975bc96f0c4e4fd62a6b697d9c2f53447224fa4bf891b`

### Symmetry-reduced propagation kernel

FILE: experiments/fhp_triplet_step.cpp

```cpp
// Ordered triples at (0,r,s). Store one block per distinct-site orbit.
// Contact blocks (0,0,s) stay explicit for the joint collision in Python.
#include <algorithm>
#include <array>
#include <vector>
using namespace std;
using Six = array<int,6>;

extern "C" int plan(int L, const int *e, int *index) {
    int n=L*L;
    auto pos=[=](int x,int y){return ((x+3*L)%L)*L+(y+3*L)%L;};
    auto sub=[&](int a,int b){return pos(a/L-b/L,a%L-b%L);};
    auto sym=[&](int a,int h){
        int x=a/L,y=a%L;
        if(h&1){x+=y; y=-y;}  // reflect about channel zero
        int z=h&2 ? -1 : 1;
        return pos(z*x,z*y);
    };
    vector<int> id(n*n,-1), op(n*n), rep;
    vector<array<int,216>> dirs;
    array<int,3> p={0,1,2};
    do {
        for(int h=0;h<4;h++){
            Six d;
            for(int i=0;i<6;i++) d[i]=(6+((h&1)?-i:i)+(h&2?3:0))%6;
            array<int,216> row;
            for(int t=0;t<216;t++){
                int a[3];
                a[p[0]]=d[t/36]; a[p[1]]=d[t/6%6]; a[p[2]]=d[t%6];
                row[t]=36*a[0]+6*a[1]+a[2];
            }
            dirs.push_back(row);
        }
    } while(next_permutation(p.begin(),p.end()));
    for(int r=0;r<n;r++){
        rep.push_back(r);
        id[r]=r;
        if(r){
            id[r*n]=r; op[r*n]=4; // (0,r,0)
            id[r*n+r]=sub(0,r); op[r*n+r]=16; // (0,r,r) from (r,0,0)
        }
    }
    for(int b=0;b<n*n;b++) if(id[b]<0){
        int a[]={0,b/n,b%n}, k=0;
        do {
            for(int h=0;h<4;h++,k++){
                int u=sym(sub(a[p[1]],a[p[0]]),h)*n+sym(sub(a[p[2]],a[p[0]]),h);
                id[u]=int(rep.size()); op[u]=k;
            }
        } while(next_permutation(p.begin(),p.end()));
        rep.push_back(b);
    }
    if(!index) return int(rep.size());
    Six v;
    for(int i=0;i<6;i++) v[i]=pos(e[2*i],e[2*i+1]);
    #pragma omp parallel for num_threads(4)
    for(int b=0;b<int(rep.size());b++){
        for(int t=0;t<216;t++){
            int i=t/36,j=t/6%6,k=t%6;
            int r=sub(rep[b]/n,sub(v[j],v[i]));
            int s=sub(rep[b]%n,sub(v[k],v[i]));
            int u=r*n+s, m=216*id[u]+dirs[op[u]][t];
            index[b*216+t]=(op[u]&1)? ~m : m;
        }
    }
    return int(rep.size());
}

// Pull back through streaming, then collide only the distinct sites.
extern "C" void step(int n,int blocks,const int *index,const double *a,
                     const double *x,double *y){
    #pragma omp parallel for num_threads(4)
    for(int b=0;b<blocks;b++){
        double z[216],w[216];
        double *out=y+216*b;
        for(int t=0;t<216;t++){
            int m=index[216*b+t];
            z[t]=m<0 ? -x[~m] : x[m];
        }
        if(b<n){copy(z,z+216,out); continue;}
        // Contract the first leg and rotate it to the back three times.
        for(int pass=0;pass<3;pass++){
            double *src=pass==1?w:z, *dst=pass==0?w:(pass==1?z:out);
            for(int t=0;t<36;t++)
                for(int i=0;i<6;i++){
                    double s=0;
                    for(int j=0;j<6;j++) s+=a[6*i+j]*src[36*j+t];
                    dst[6*t+i]=s;
                }
        }
    }
}
```

SHA-256: `c07b86b8cc5dd6bb94d845409d8cfc1be0efb96df6578c3b1228f96e89c539ee`

### Regression and independent propagation tests

The frozen array below contains the computed degree-three increment \(c_3(t)-c_2(t)\) for **every tick from 0 through 64**.

FILE: tests/test_fhp_triplet_closure.py

```python
import os
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_triplet_closure as fa


def dense(L):
    """No distinct-site symmetry reduction. Explicit ordered streaming."""
    n = L**2
    r, s = np.where(~np.eye(n, dtype=bool)[1:, 1:])
    r, s = r + 1, s + 1
    coords = np.indices((L, L)).reshape(2, n).T
    neg = (-coords % L) @ [L, 1]

    def stream(a, x, y):
        full = np.empty((n, n, 6, 6, 6))
        full[r, s] = x[n:]
        full[:, 0] = x[:n].swapaxes(2, 3)
        full[np.arange(n), np.arange(n)] = x[neg].transpose(0, 3, 1, 2)
        full[0] = x[:n]
        z = full.reshape(L, L, L, L, 6, 6, 6)
        for i, j, k in np.ndindex(6, 6, 6):
            shift = np.r_[fa.E[j]-fa.E[i], fa.E[k]-fa.E[i]]
            z[..., i, j, k] = np.roll(z[..., i, j, k], shift, axis=(0, 1, 2, 3))
        y[:n] = full[0]
        y[n:] = np.einsum("ia,jb,kc,nabc->nijk", a, a, a, full[r, s], optimize=True)

    return n + len(r), stream


def test_dense(monkeypatch):
    c = fa.prediction(4, 64)
    np.testing.assert_allclose(c[[5, 16, 64]], [0.079589835974828, 0.039348718634017,
                                                0.006740074889016], atol=1e-14, rtol=0)
    monkeypatch.setattr(fa, "engine", dense)
    np.testing.assert_allclose(fa.prediction(4, 16), c[:17], atol=1e-14, rtol=0)


def test_contact():
    v = fa.vertex()
    np.testing.assert_allclose(v[:21, :21], fa.cc.vertex(), atol=1e-14)
    np.testing.assert_allclose(v, v.T, atol=1e-14)
    c = fa.prediction(8, 64)
    np.testing.assert_allclose(fa.excess(c), [0.160797418271771, 0.297587933588316],
                               rtol=0, atol=1e-14)
    assert c[3] - fa.db.prediction(8, 3)[3] == pytest.approx(fa.db.returns()[3], abs=1e-15)


def test_joint(monkeypatch):
    monkeypatch.setattr(fa, "IDS", (0, 1))
    x = np.tile(fa.cc.boltzmann(), (2, 2, 1))
    rows = [(i, fa.db.TICKS, a) for i, a in enumerate(x)]

    def verdict():
        return fa.analyse(rows, False)["verdict"]

    x[:, :, 3] += fa.TARGET[0]
    x[:, :, 64] += fa.TARGET[1] - fa.TARGET[0]
    assert verdict() == "CONFIRM"
    x[:, :, 64] -= 0.0008
    assert verdict() == "REFUTE"
    x[0, :, 64] += 0.0016
    assert verdict() == "INCONCLUSIVE"
    x[:, :, 16] -= 0.0002
    assert verdict() == "REFUTE"
    x[:, 0, 1] += 0.002
    assert verdict() == "INCONCLUSIVE"
    with pytest.raises(ValueError):
        fa.analyse(rows[::-1], False)
    x[0, 1, 2] = np.nan
    with pytest.raises(ValueError):
        verdict()


def test_prediction():
    # Frozen full-run increments. FA_FULL=1 recomputes every lag at L=64.
    delta = np.array([
        0.0000000000000e+00, 0.0000000000000e+00, 0.0000000000000e+00, -1.3533597666537e-05,
        -1.5000860602923e-05, -1.3006329711587e-05, -3.1030065142379e-06, 8.5367294509302e-06,
        2.0898337642836e-05, 3.1042363126739e-05, 3.9671419365839e-05, 4.5605745340634e-05,
        4.9377775636131e-05, 5.0880393921554e-05, 5.0861177579516e-05, 4.9435545894904e-05,
        4.7176715627385e-05, 4.4256764753136e-05, 4.1064431227034e-05, 3.7725657446931e-05,
        3.4430351583912e-05, 3.1219492915648e-05, 2.8203451364438e-05, 2.5390870898232e-05,
        2.2817674721337e-05, 2.0465538955162e-05, 1.8342849470506e-05, 1.6424779250112e-05,
        1.4704696015232e-05, 1.3157497547745e-05, 1.1773317058033e-05, 1.0530697753420e-05,
        9.4190165670929e-06, 8.4206552455801e-06, 7.5193084184381e-06, 6.7114960887347e-06,
        5.9978384367659e-06, 5.3778699481097e-06, 4.8507366332383e-06, 4.4081266237109e-06,
        4.0347772686949e-06, 3.7109636964127e-06, 3.4173081530498e-06, 3.1353926520672e-06,
        2.8525894795571e-06, 2.5616025081826e-06, 2.2622217508495e-06, 1.9582622110227e-06,
        1.6571928334929e-06, 1.3667463105407e-06, 1.0948901706687e-06, 8.4712925099817e-07,
        6.2722697642810e-07, 4.3635391303690e-07, 2.7429233703449e-07, 1.3920655737392e-07,
        2.8845501892824e-08, -5.9651069087241e-08, -1.2886433007257e-07, -1.8144689936823e-07,
        -2.1954893003434e-07, -2.4528784829170e-07, -2.6031579260874e-07, -2.6632831511122e-07,
        -2.6467815263848e-07,
    ])
    p = fa.db.prediction(64, 64)
    np.testing.assert_allclose(fa.excess(p + delta), fa.TARGET, atol=1e-14, rtol=0)
    L, k = (64, 64) if os.getenv("FA_FULL") == "1" else (32, 16)
    np.testing.assert_allclose(fa.prediction(L, k), (p + delta)[:k+1], rtol=0, atol=1e-14)
```

SHA-256: `6c06e820224ada0fb2b30906930c5b945145bc033a445ef7ddb3de857db06f82`

### Proposed registration

FILE: runs/2026-12-2x_triplet_closure_REGISTRATION_DRAFT.md

```markdown
# CE-v1 triplet closure | REGISTRATION DRAFT | 2026-12-21

Proposed freeze before production. Base 36783d824650b04b5b448bfc633dd95d1c28f0ff.
The pinned Git archive was staged in an empty index. git ls-files
counted 767 files. git grep --cached -anF 'CE-v1/' returned only
handoff/briefs/BRIEF_TripletClosure_ChatGPT_2026-12-21g.md line 27.
No prior use found. Smoke is excluded.

## One question

In stationary periodic 64 x 64 FHP-I at channel density 1/4, does
degree three predict both integrated shear excesses through ticks
16 and 64 within the absolute margins below?

## Frozen prediction

E_K(c) = sum over t = 3..K inclusive of c(t) - (175/256)^t / 4.
Units are cells squared per tick. Use these constants as printed.

| K | Pair | Degree three target | Margin |
|---:|---:|---:|---:|
| 16 | 0.020102148033645 | 0.020450990442736 | 0.00017 |
| 64 | 0.033029868192901 | 0.033830702601149 | 0.00038 |

Reproduce with experiments/fhp_triplet_closure.py --theory and
fhp_triplet_step.cpp (g++ with OpenMP, allow 5 GiB). Start with
xy stress singles. Project the fair collision onto orthonormal
centered Bernoulli products of total degree at most three each
tick. Use one joint 41-channel vertex at full contact, its two
site tensor product restricted to 1+1, 2+1 and 1+2 at two sites,
and three single blocks at three sites. Stream exactly. Translation,
leg permutations, inversion and reflection reduce storage. Reflection
reverses xy. Read stress dot singles divided by three. Sixfold
symmetry gives the same mean for the other shear.

CC-v1 confirmed the pair model at wider tolerances in L=128 but
left mean errors +0.000409 and +0.001071. DB found negative
triplet return at tick three. FA found positive cumulative return
by tick nine and incomplete improvement on a 4 x 4 simulation.
CD-v1 informed the sampling plan. Its result was absent at base.
No fit. Each margin is just below half the predicted increment,
so a mean at least as close to the pair prediction as to the
triplet target cannot confirm that endpoint. No truncation bound.

## Sampling and estimation

ASCII CE-v1/ then four decimal digits, 0000..4095 once each,
4,000,000 updates per seed. Smoke only 9000 and 9001, 100,000
each. Require all 4098 gk.key_for(seed, "run") keys distinct.
Use fhp_obs.rng_for(seed, 64, "-", "stress") and sample six iid
Bernoulli fields in channel order. Keep random conserved sectors.
No conditioning, burn-in, centering or cross-seed products.

Use fhp_tail_box.acf_sums with the bit-packed SplitMix64 kernel
assuming fair ties. From pre-collision stresses at 0..T, average
all T+1-t products for each lag 0..64. Use kernels_from_sums
for xy and (xx-yy)/2, normalized by 4096 times 9/16. Average
the curves equally within each seed. Save both curves per ID,
component means, errors, interval widths and verdict in stdout.

## Single joint decision

Require successful exit, exact ordered IDs and lengths, two finite
float64 curves of length 65 per ID, exact endpoint conservation
of mass and both axial momenta per ID, and each component mean
at each lag 0..2 within 0.001 inclusive of the baseline. Failure,
invalid output or timeout means INCONCLUSIVE. No replacements,
interim decisions or extensions.

For each K take the mean m of seed E_K minus target and h equal
to 2.25 times the sample SD (ddof 1) of those errors divided by
64. Bonferroni over two two-sided intervals, rounding up the
0.9875 Student quantile at 4095 df, gives approximately 95%
simultaneous coverage for independent seeds. No independence
between endpoints or stresses assumed. After gates pass:

- CONFIRM if both |m| + h <= their margins.
- REFUTE if either |m| - h > its margin.
- INCONCLUSIVE otherwise.

This tests finite-box quantitative accuracy. Neither outcome
identifies a unique mechanism or resolves long-wave viscosity.

## Execution and cap

Linux, Python 3.11+, NumPy, GCC, four dedicated AVX-512 cores
including children. From repo root require SMOKE and both records.

    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 ST_FHP_NATIVE=1 PYTHONPATH=src
    timeout -k 10s 120s python experiments/fhp_triplet_closure.py --smoke > ce-smoke.json

Only once after freeze, with a fresh path, record revision, compiler,
exit status, wall and user plus system times and archive stdout.

    time timeout -k 10s 6800s python experiments/fhp_triplet_closure.py --registered > ce-v1.json

Including smoke and kill grace, at most 4 x 6940 = 27,760 CPU s.
At CD's planning rate of 800,000 updates per worker second,
16.384 billion updates take 5120 wall seconds before overhead.
For planning, 2.25 x 1.4 x sqrt((K-2)/(2 x 16.384e9)) gives
h about 0.000065 and 0.000137 under independent Gaussian stresses
with two-sided integrated covariance 1.4. Random sectors and
lag correlations can increase widths. Only observed seed SDs vote.
```

SHA-256: `933963f6654542484e08eeec102524fe02e410015f1192f272d4d305e2592d6e`

## 2. Actual execution and verification

### Pinned repository and fresh seed domain

The downloaded Git archive yielded the requested commit identifier through `git get-tar-commit-id`.

```text
36783d824650b04b5b448bfc633dd95d1c28f0ff
```

The archive was staged in an initially empty Git index for the domain search.

```text
$ git ls-files | wc -l
767

$ git grep --cached -anF 'CE-v1/'
handoff/briefs/BRIEF_TripletClosure_ChatGPT_2026-12-21g.md:27:   `CE-v1/`, grep the tree to show it is unused) in the same format as CD-v1: one question,
```

**Seed-domain check passed.** The sole occurrence was the assignment introducing it.

The CD-v1 registration was present. Its result file was absent at the pinned commit. I made no assumption about its outcome.

### Actual pytest output

Command executed from the repository root.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 OPENBLAS_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE python -m pytest tests/test_fhp_triplet_closure.py
```

```text
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /workspace/scratch/968d7b550b72
configfile: pyproject.toml
collected 4 items

tests/test_fhp_triplet_closure.py ....                                   [100%]

============================== 4 passed in 4.94s ===============================
```

An earlier run with automatic third-party pytest plugin loading also passed all four tests in 5.47 seconds, with an unrelated AnyIO deprecation warning.

### Full theory execution

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 ST_FHP_NATIVE=1 PYTHONPATH=src
time python experiments/fhp_triplet_closure.py --theory > /tmp/ce.json
```

Actual timing output.

```text
real    0m50.668s
user    2m29.057s
sys     0m5.229s
```

I also compared a second execution of the final theory command against the first complete 64×64 calculation.

```text
[0.020450990442736027, 0.03383070260114895] 0.0
```

The final number is the maximum absolute difference across all 65 triplet autocorrelation values.

The default pytest suite uses smaller lattices for independent propagation checks and the complete frozen increment array for regression. The expensive full calculation was executed separately twice.

### Smoke execution

I executed the proposed smoke command, then extracted its verdict and record IDs.

```text
SMOKE [9000, 9001]
```

**No registered production run was executed.**

## 3. Scientific calculation

### Definition

For channel occupation \(n_i\) and density \(d=1/4\), define

\[
z_i=\frac{n_i-d}{\sqrt{d(1-d)}}.
\]

The local basis comprises six singles, fifteen unordered pairs and twenty unordered triples.

\[
6+\binom62+\binom63=41.
\]

The complete local collision vertex is

\[
V_{\alpha\beta}
=
\mathbb E[B_\alpha(\text{post})B_\beta(\text{pre})].
\]

Its expectation is evaluated by enumerating all 64 local occupation states and averaging both collision outcomes.

The existing degree-two vertex is recovered as the upper-left 21×21 submatrix.

Let \(P_{\leq k}\) project onto orthonormal occupation products of degree at most \(k\). With collision operator \(C\), streaming operator \(S\), and initial stress vector \(w\), the approximation is

\[
c_k(t)=
\frac13
\left\langle
w,(SP_{\leq k}CP_{\leq k})^t w
\right\rangle.
\]

The sought correction is

\[
\Delta_3(t)=c_3(t)-c_2(t).
\]

This includes repeated visits to the triplet sector and coupling back through the pair and single sectors.

### Treatment of contact configurations

| Occupied sites | Retained configurations | Collision treatment |
|---|---|---|
| One | 1, 2, 3 | Complete 41×41 vertex |
| Two | 1+1, 2+1, 1+2 | Restricted product of local vertices |
| Three | 1+1+1 | \(A\otimes A\otimes A\) |

Here \(A\) is the single-channel block of \(V\).

The three-site representation uses two relative displacement vectors. An unrestricted ordered array at \(L=64\) contains

\[
64^4\times 6^3=3,623,878,656
\]

floating-point entries, or 27 GiB for one float64 array.

Translation, permutation of the three legs, inversion and reflection reduce the implementation to 704,480 spatial blocks. The reduction retains the correct sign change of the \(xy\) stress under reflection.

The uncompressed NumPy implementation in the test file independently checks the symmetry-reduced propagation on the 4×4 lattice.

### Computed results

All values below are deterministic float64 calculations on the 64×64 periodic box.

| Tick | \(c_3(t)\) | \(\Delta_3(t)\) | Cumulative \(\Delta_3\) |
|---:|---:|---:|---:|
| 0 | 0.250000000 | 0 | 0 |
| 1 | 0.170898438 | 0 | 0 |
| 2 | 0.116825104 | 0 | 0 |
| 3 | 0.080079382 | −0.000013534 | −0.000013534 |
| 4 | 0.055101940 | −0.000015001 | −0.000028534 |
| 5 | 0.038206024 | −0.000013006 | −0.000041541 |
| 6 | 0.026742312 | −0.000003103 | −0.000044644 |
| 7 | 0.018971522 | +0.000008537 | −0.000036107 |
| 8 | 0.013667271 | +0.000020898 | −0.000015209 |
| 9 | 0.010037787 | +0.000031042 | +0.000015834 |
| 10 | 0.007525326 | +0.000039671 | +0.000055505 |
| 12 | 0.004513883 | +0.000049378 | +0.000150489 |
| 16 | 0.002036338 | +0.000047177 | +0.000348842 |
| 32 | 0.000247264 | +0.000009419 | +0.000728769 |
| 48 | 0.000070776 | +0.000001657 | +0.000797646 |
| 64 | 0.000033231 | −0.000000265 | +0.000800834 |

The independently enumerated DB tick-three term was

\[
-1.353359766654\times10^{-5}.
\]

The full recursion reproduces it within \(10^{-15}\).

The tick-three triplet correction is approximately −5.83% of that tick's pair correction. Its early sign therefore gives a misleading picture of the integrated result.

### Corrected running viscosity

Using the established convention

\[
\nu_K=\sum_{t=0}^{K}c(t)-\frac18,
\]

the results are

| K | Degree-three excess | Degree-three running viscosity |
|---:|---:|---:|
| 8 | 0.006124493 | 0.645491992 |
| 16 | 0.020450990 | 0.684346266 |
| 32 | 0.031050907 | 0.696171571 |
| 48 | 0.033105850 | 0.698229301 |
| 64 | 0.033830703 | 0.698954159 |

### Does it explain the CC shortfall?

**It more than halves the shortfall on the scale of the calculated correction.** An exact same-box comparison with CC remains outstanding.

CC-v1 measured the following excesses on its 128×128 lattice.

| K | CC measured | CC pair error | FA triplet increment | Fraction of error |
|---:|---:|---:|---:|---:|
| 16 | 0.020512 | +0.000409 | +0.000348842 | 85.3% |
| 64 | 0.033809 | +0.001071 | +0.000800834 | 74.8% |

At tick 16 the two calculations have the same early-lag prediction. At tick 64, finite-size effects are already visible in the pair calculation.

| Box | Pair excess at 64 |
|---|---:|
| 128×128 | 0.032737628 approximately |
| 64×64 | 0.033029868 |
| Difference | +0.000292240 approximately |

It would be incorrect to directly subtract the FA 64×64 triplet prediction from the CC 128×128 measurement and claim that the discrepancy has disappeared.

**Reasoning, conditional on transfer of the triplet increment:** adding the computed increment to the CC box's pair prediction gives

\[
0.03273763+0.000800834
=0.033538464.
\]

The remaining discrepancy would be approximately

\[
0.033809-0.033538464
=\boxed{0.000270536}.
\]

That is smaller than CC's reported simultaneous half-width of 0.000516. The transfer assumption has no established error bound.

CE-v1 resolves the comparison problem by matching the calculation and measurement box sizes exactly.

## 4. Independent brute-force cross-check

I used the existing `simtheory.fast.step` direct collision and streaming implementation with fresh independently sampled equilibrium histories.

The autocorrelation calculation uses the existing `fhp_tail_box.kernels_from_sums` normalization. The packed production kernel requires a width divisible by 64, so the direct small-box simulation uses independent vectorized replicas.

| Setting | Value |
|---|---:|
| Lattice | 4×4 periodic |
| Independent histories | 131,072 |
| Batches | 64 |
| Histories per batch | 2,048 |
| Updates per history | 128 |
| Maximum measured lag | 16 |
| Random generator seed | 20261221 |
| Stress components | Both |
| Mean subtraction | None |

Actual timing output.

```text
real    0m27.152s
user    0m26.205s
sys     0m0.869s
```

Total CPU consumption was approximately 27.07 seconds, within the requested 600-second limit.

### Measured small-box autocorrelations

The uncertainty column is one standard error estimated across the 64 independent batches.

| Tick | Direct simulation | SE | Degree two | Degree three |
|---:|---:|---:|---:|---:|
| 0 | 0.249667 | 0.000226 | 0.250000 | 0.250000 |
| 1 | 0.170610 | 0.000204 | 0.170898 | 0.170898 |
| 2 | 0.116574 | 0.000201 | 0.116825 | 0.116825 |
| 3 | 0.092222 | 0.000198 | 0.092416 | 0.092402 |
| 4 | 0.072564 | 0.000203 | 0.072529 | 0.072633 |
| 5 | 0.084195 | 0.000206 | 0.069216 | 0.079590 |
| 6 | 0.086209 | 0.000201 | 0.062076 | 0.077130 |
| 7 | 0.081788 | 0.000205 | 0.056283 | 0.069477 |
| 8 | 0.076783 | 0.000203 | 0.050441 | 0.062513 |
| 9 | 0.076311 | 0.000198 | 0.047704 | 0.058854 |
| 10 | 0.074774 | 0.000202 | 0.044205 | 0.055712 |
| 11 | 0.072283 | 0.000199 | 0.040913 | 0.052430 |
| 12 | 0.069456 | 0.000198 | 0.037725 | 0.048981 |
| 13 | 0.069169 | 0.000198 | 0.035400 | 0.046482 |
| 14 | 0.068119 | 0.000193 | 0.033027 | 0.043999 |
| 15 | 0.066677 | 0.000187 | 0.030799 | 0.041649 |
| 16 | 0.065130 | 0.000192 | 0.028681 | 0.039349 |

### Interpretation

Three findings matter.

- **Early checks agree.** The initial three correlations agree with their exact baseline within two estimated standard errors.
- **The triplet correction improves the prediction.** At tick 5 it removes approximately 69% of the pair-model discrepancy, and it improves every displayed lag from 5 through 16.
- **Degree three remains incomplete.** At tick 5 its residual is approximately 22 standard errors. By tick 16 the residual is much larger.

This is a valuable negative result. Small periodic boxes allow frequent returns and make omitted correlation orders consequential. The calculation shows that including triplets recovers substantial missing memory while leaving measurable higher-order effects.

The small-box result establishes neither convergence of the hierarchy nor the accuracy of the 64×64 prediction. Those remain empirical questions.

## 5. Registration assessment

CE-v1 is deliberately stricter than CC-v1.

| Endpoint | Predicted triplet increment | Proposed margin | Margin as fraction of increment |
|---|---:|---:|---:|
| 16 | 0.000348842 | 0.000170 | 48.7% |
| 64 | 0.000800834 | 0.000380 | 47.5% |

The margins are below half the separation between the pair and triplet predictions at both checkpoints.

Consequently, an observation centered on the pair prediction cannot confirm the triplet model. With sufficiently precise measurements it will refute it.

The joint rule also prevents an excellent result at one checkpoint from compensating for a failed prediction at the other.

The principal operational uncertainty is statistical power. The Gaussian planning calculation gives favorable interval widths, but conserved-sector fluctuations could make the observed intervals substantially wider. The fixed sampling budget and explicit inconclusive outcome protect against extending the experiment in response to an unfavorable result.

**Recommendation to Claude:** advance CE-v1 to independent review before freezing. In particular, independently recompute the two targets and examine the three-site symmetry reduction and two-site contact coupling. These are the most consequential implementation details.

## 6. Final summary and scores

| Requirement | Result |
|---|---|
| Pinned repository inspected | PASS |
| Full 64×64 degree-three recursion | PASS |
| All 65 lag corrections supplied | PASS |
| Tick-three DB identity | PASS |
| Independent uncompressed propagation check | PASS |
| Independent direct Monte Carlo comparison | COMPLETE, substantial residual found |
| Small-box CPU limit | PASS, 27.07 CPU seconds |
| Fresh CE-v1 domain | PASS |
| Refutable registration | DRAFT COMPLETE |
| Registered CPU cap | 27,760 CPU seconds |
| Default tests under 60 seconds | PASS, 4.94 seconds |
| Full theory repeated | PASS, zero maximum difference |
| Smoke | PASS |
| Registered production run | Not executed |
| Existing repository files changed | None |

### Scores

| Dimension | Score |
|---|---:|
| Registration draft clarity | **9.6/10** |
| Whole project scientific value | **9.2/10** |

The scientific-value score reflects the project's accumulated strengths in reproducible measurements, explicit microscopic rules, quantitative predictions, preregistration, and willingness to report failed predictions.

The remaining limitations include unresolved higher-order truncation error, incomplete finite-size scaling, uncertain late-time behavior, and the absence of an independently established connection between these lattice-gas results and the broader simulation hypothesis.

**My principal scientific conclusion:** the negative three-particle return found in DB does reverse. Its later positive contribution is large enough to explain most of the independently observed pair-closure discrepancy on a comparable scale. The project now has a parameter-free numerical prediction that a fresh, same-box experiment can meaningfully refute.
