# Brief GB — completed

**The degree-four correction improves the small-box predictions substantially, but the evidence does not establish a useful truncation bound at \(L=64\).** The second-density calculation also produces a considerably stronger prospective discrimination test than CE-v1.

All calculations use repository commit `020771b3045bb78f6894dfda7de878eb5d7d2510`.

- Completed degree-four calculations through tick 64 at \(L=4,6,8\).
- Completed 131,072 independent simulation histories at each box size.
- Computed both additional densities at \(L=64\).
- Preserved the existing FA and CE source files unchanged.
- Ran the new regression tests and CF smoke test successfully.
- **Did not run CE-v1 or CF-v1 in registered mode.**

## 1. Degree-four hierarchy

### 1.1 Mathematical construction

Let the normalized channel fluctuation be

\[
z_{x,i}=\frac{n_{x,i}-d}{\sqrt{d(1-d)}}.
\]

Products indexed by distinct site-channel pairs form an orthonormal basis under the equilibrium Bernoulli measure.

Write \(P_r\) for projection onto products of total degree at most \(r\), \(C\) for the fair collision transfer operator, and \(S\) for streaming.

The prediction is

\[
c_r(t)=\langle J,(SP_rCP_r)^tJ\rangle,
\]

with stress normalized to give \(c_r(0)=1/4\).

At degree four, the allowed spatial partitions are

| Occupied sites | Allowed degree partitions |
|---:|---|
| 1 | 1, 2, 3, 4 |
| 2 | 1+1, 2+1, 1+2, 3+1, 1+3, 2+2 |
| 3 | 1+1+1 and permutations of 2+1+1 |
| 4 | 1+1+1+1 |

The implementation below independently enumerates translation classes of occupied-site supports, constructs the restricted product collision matrices and performs streaming through canonicalized channel identifiers. It does not reuse FA's C++ symmetry reduction for the degree-four propagation.

### Important correction concerning exactness

Degree six is the maximum **single-site** polynomial degree. It is not the maximum total polynomial degree on a multi-site lattice.

Streaming separates factors, after which collisions at distinct sites can independently increase their degrees. The full basis extends to degree \(6L^2\).

For example, already at \(L=4\) the unrestricted Boolean state space has \(2^{96}\) elements. Consequently, calling a global degree-six projection exact would be incorrect. I used the permitted direct-simulation alternative.

### 1.2 Independent implementation cross-check

Maximum absolute difference across ticks 0–64 between the new support-based implementation and the existing pair and triplet implementations:

| L | Degree two | Degree three |
|---:|---:|---:|
| 4 | 6.94e-18 | 4.16e-17 |
| 6 | 6.94e-18 | 1.39e-17 |
| 8 | 6.94e-18 | 6.94e-18 |

This is agreement at floating-point roundoff.

### 1.3 Complete convergence tables

All entries in the following three tables are in **units of \(10^{-6}\)**, rounded for display. MC is the direct simulation mean. SE is one standard error.

Each simulation uses 64 independent batches of 2,048 histories, 128 updates per history, every available time origin, and both shear components.

#### L = 4

| t | c2 | c3 | c4 | MC | SE |
|---:|---:|---:|---:|---:|---:|
|0|250000|250000|250000|249927|256|
|1|170898|170898|170898|170838|218|
|2|116825|116825|116825|116804|205|
|3|92416|92402|92402|92356|201|
|4|72529|72633|72729|72661|201|
|5|69216|79590|83285|84267|203|
|6|62076|77130|83261|86209|199|
|7|56283|69477|76570|81769|198|
|8|50441|62513|70002|76775|202|
|9|47704|58854|66184|76318|199|
|10|44205|55712|63310|74767|200|
|11|40913|52430|60746|72252|200|
|12|37725|48981|57843|69380|204|
|13|35400|46482|55714|69062|207|
|14|33027|43999|53478|67994|203|
|15|30798|41649|51374|66589|202|
|16|28681|39349|49327|65067|202|
|17|26889|37499|47791|64502|194|
|18|25168|35661|46206|63459|196|
|19|23570|33935|44697|62182|194|
|20|22062|32248|43197|60757|193|
|21|20718|30808|41980|60271|194|
|22|19448|29392|40755|59546|191|
|23|18278|28070|39608|58744|192|
|24|17176|26781|38471|57835|194|
|25|16175|25639|37508|57272|196|
|26|15234|24522|36542|56506|192|
|27|14368|23481|35639|55770|185|
|28|13554|22468|34745|54930|184|
|29|12810|21551|33968|54550|189|
|30|12111|20658|33192|53972|197|
|31|11469|19825|32466|53332|202|
|32|10866|19016|31748|52650|197|

#### L = 6

| t | c2 | c3 | c4 | MC | SE |
|---:|---:|---:|---:|---:|---:|
|0|250000|250000|250000|250143|148|
|1|170898|170898|170898|170977|128|
|2|116825|116825|116825|116886|112|
|3|80093|80079|80080|80131|103|
|4|64218|64202|64202|64286|103|
|5|51057|51132|51197|51298|100|
|6|40369|40535|40685|40800|98|
|7|38713|43139|44611|45105|99|
|8|35051|41266|43526|44510|102|
|9|30822|37320|39976|41500|107|
|10|27446|32950|35761|37818|102|
|11|24427|29133|31913|34274|101|
|12|21618|25734|28422|30947|102|
|13|19971|23784|26539|29715|99|
|14|18260|21951|24759|28176|94|
|15|16590|20177|23015|26446|92|
|16|15061|18533|21391|24782|85|
|17|13695|16956|19803|23158|88|
|18|12441|15486|18284|21620|90|
|19|11429|14364|17163|20734|89|
|20|10490|13298|16064|19771|85|
|21|9626|12306|15018|18760|85|
|22|8834|11408|14069|17782|91|
|23|8120|10568|13168|16805|101|
|24|7470|9791|12321|15890|106|
|25|6899|9137|11627|15234|105|
|26|6379|8521|10954|14550|97|
|27|5907|7950|10316|13908|90|
|28|5478|7433|9733|13304|93|
|29|5090|6950|9179|12766|91|
|30|4737|6504|8659|12220|88|
|31|4420|6112|8209|11780|88|
|32|4132|5745|7777|11348|87|

#### L = 8

| t | c2 | c3 | c4 | MC | SE |
|---:|---:|---:|---:|---:|---:|
|0|250000|250000|250000|249906|107|
|1|170898|170898|170898|170787|99|
|2|116825|116825|116825|116682|90|
|3|80093|80079|80080|79916|85|
|4|55117|55102|55101|54932|81|
|5|44940|44927|44925|44778|78|
|6|36278|36313|36352|36268|78|
|7|29222|29263|29351|29316|78|
|8|23459|23569|23694|23670|90|
|9|22539|24532|25129|25228|91|
|10|20582|23343|24190|24408|86|
|11|18283|21149|22114|22498|82|
|12|15965|18658|19654|20181|82|
|13|14161|16407|17395|18019|81|
|14|12578|14479|15414|16081|83|
|15|11178|12809|13677|14326|89|
|16|9912|11339|12141|12710|94|
|17|9039|10394|11208|11834|92|
|18|8211|9511|10321|10971|90|
|19|7439|8675|9468|10138|85|
|20|6723|7898|8664|9342|79|
|21|6084|7201|7948|8621|73|
|22|5514|6559|7280|7975|73|
|23|5008|5978|6666|7384|74|
|24|4553|5454|6107|6814|82|
|25|4163|5026|5661|6390|85|
|26|3811|4632|5244|5974|87|
|27|3496|4270|4855|5538|89|
|28|3212|3943|4500|5154|88|
|29|2957|3649|4182|4848|85|
|30|2728|3381|3888|4496|85|
|31|2524|3136|3617|4197|88|
|32|2340|2915|3370|3904|92|

### 1.4 Integrated residuals

Define

\[
R_r(K)=\sum_{t=3}^{K}\left[c_{\rm MC}(t)-c_r(t)\right].
\]

These use unrounded values. The uncertainty is computed from integrated batch statistics, retaining covariance between lags.

| L | K | R2 | R3 | R4 | MC SE |
|---:|---:|---:|---:|---:|---:|
|4|16|0.354052|0.214265|0.119242|0.002769|
|4|32|1.000433|0.708988|0.427005|0.005710|
|6|16|0.096094|0.049853|0.023711|0.001243|
|6|32|0.230580|0.146959|0.081001|0.002279|
|8|16|0.028024|0.010361|0.003114|0.000956|
|8|32|0.063800|0.031320|0.013716|0.001778|

The fraction of the preceding residual removed by adding each degree is

| L | K | Degree three removes | Degree four removes |
|---:|---:|---:|---:|
|4|16|39.5%|44.3%|
|4|32|29.1%|39.8%|
|6|16|48.1%|52.4%|
|6|32|36.3%|44.9%|
|8|16|63.0%|69.9%|
|8|32|50.9%|56.2%|

The strongest result is at \(L=8,K=16\). Together, degrees three and four remove approximately **88.9% of the pair-model residual**.

There is still a measurable residual. The degree-four prediction is approximately 3.26 SE low at that endpoint and 7.71 SE low at \(K=32\).

### 1.5 Degree-four correction at L = 64

Define the incremental ratio

\[
q_L(K)=
\frac{\sum_{t=3}^K(c_4(t)-c_3(t))}
{\sum_{t=3}^K(c_3(t)-c_2(t))}.
\]

This ratio is determined entirely by theory.

| L | K | Degree-three increment | Degree-four increment | q |
|---:|---:|---:|---:|---:|
|4|16|0.139788|0.095022|0.6798|
|6|16|0.046241|0.026142|0.5653|
|8|16|0.017662|0.007247|0.4103|
|4|32|0.291445|0.281983|0.9675|
|6|32|0.083621|0.065958|0.7888|
|8|32|0.032480|0.017605|0.5420|
|4|64|0.457618|0.710640|1.5529|
|6|64|0.107949|0.101944|0.9444|
|8|64|0.040216|0.024123|0.5998|

**Conditional engineering estimate.** Assume, for planning purposes, that the largest computed box's ratio transfers unchanged to \(L=64\). Apply it to FA's independently determined increments.

| K | FA increment | Assumed q | Estimated additional degree-four term | Estimated E4 |
|---:|---:|---:|---:|---:|
|16|0.000348842|0.4103|+0.0001431|0.0205941|
|64|0.000800834|0.5998|+0.0004804|0.0343111|

These are extrapolations, with no fitted parameters and no statistical coverage guarantee.

The \(K=16\) estimate is within CE's margin of 0.00017. The \(K=64\) estimate exceeds CE's margin of 0.00038.

This gives a concrete reason to preserve CE's ability to return REFUTE.

### 1.6 What can actually be bounded?

The equilibrium collision transfer operator is a contraction in the Bernoulli \(L^2\) norm. Streaming preserves that norm, and orthogonal projection cannot increase it.

Consequently,

\[
|c(t)|,\ |c_r(t)|\leq \frac14.
\]

The unrestricted, rigorous bound

\[
|E_K-E_{K,r}|\leq \frac{K-2}{2}
\]

is valid but scientifically unhelpful here.

A more informative exact local result is available at tick three. The existing DB return decomposition, recomputed during this task, gives

```text
{3: -1.3533597666537394e-05,
 4: 4.531338504421005e-07,
 5: -4.779146078881527e-09,
 6: 6.363467041326554e-43}
```

Thus, at tick three on the large box, the omitted contribution beyond degree three is approximately

\[
4.4835470\times10^{-7}.
\]

This local calculation cannot control later excursions through repeatedly separated and reunited channel products.

**No useful rigorous truncation bound at \(L=64,K=16\) or \(64\) is defensible from these results.** In particular, the observed \(q_4(64)>1\) rules out assuming a uniform geometric decrease across the tested boxes.

---

## 2. Second-density predictions

The density-dependent Boltzmann stress eigenvalue and viscosity are

\[
\lambda(d)=1-3d(1-d)^3,
\]

\[
c_B(t)=\frac14\lambda(d)^t,
\qquad
\nu_B=\frac{1}{4(1-\lambda)}-\frac18.
\]

### 2.1 Computed predictions at L = 64

| Density | Boltzmann eigenvalue | Boltzmann viscosity |
|---:|---:|---:|
|1/8|0.748779296875|0.870140913508260|
|1/4|0.683593750000|0.665123456790123|
|3/8|0.725341796875|0.785222222222222|

| Density | K | Pair E | Triplet E | Triplet correction |
|---:|---:|---:|---:|---:|
|1/8|16|0.057090768821926|0.062646073829441|+0.005555305007515|
|1/8|64|0.189254149636240|0.205567180148864|+0.016313030512624|
|1/4|16|0.020102148033645|0.020450990442736|+0.000348842409091|
|1/4|64|0.033029868192901|0.033830702601149|+0.000800834408248|
|3/8|16|0.019288272939657|0.019245871907964|−0.000042401031693|
|3/8|64|0.036231247504303|0.036821621249958|+0.000590373745655|

The quarter-density row uses FA's existing pinned results. Both new densities were calculated here.

### 2.2 Actual theory runtimes

| Density | Pair | Triplet |
|---:|---:|---:|
|1/8|0.159 s|51.489 s|
|3/8|0.143 s|44.492 s|

Real stdout:

```text
0.125 0.748779296875 0.8701409135082604
pair [0.05709076882192554, 0.18925414963624015] 0.15856318299999828
prediction [0.06264607382944057, 0.2055671801488642] 51.48887383
0.375 0.725341796875 0.7852222222222223
pair [0.01928827293965726, 0.03623124750430282] 0.1430492460000039
prediction [0.019245871907964035, 0.03682162124995781] 44.49194964099999
```

### 2.3 Density selection

I select **\(d=1/8\)** for CF-v1.

Relative to the quarter-density test, its triplet correction is approximately 15.9 times larger at tick 16 and 20.4 times larger at tick 64.

The 3/8 result is also scientifically interesting because the triplet correction changes sign between the endpoints. Its early increment is too small for the proposed sampling plan to discriminate reliably.

The low-density test therefore offers the clearest opportunity to expose a failure of the hierarchy.

---

## 3. Complete deliverable files

Four new files. No modifications to the frozen CE implementation.

SHA-256 values are for UTF-8, LF line endings, with one trailing newline.

### File 1 — independent degree-four hierarchy

FILE: experiments/fhp_four.py

```python
"""Small periodic boxes. Run with OPENBLAS_NUM_THREADS=4 PYTHONPATH=src."""
from itertools import combinations, product

import numpy as np

import fhp_triplet_closure as fa


def direct(L):
    from simtheory.fast import step
    rng = np.random.default_rng(20261221 + L)
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    table = bits @ np.array([[0, 1, -1, 0, 1, -1], [2, -1, -1, 2, -1, -1]]).T
    batches = []
    for _ in range(64):
        shape = (L, L, 2048)
        cells = fa.cc.sample(rng, [np.full(shape, 0.25)] * 6)
        s = np.empty((129, 2048, 2), np.int64)
        for t in range(129):
            s[t] = table[cells].sum(axis=(0, 1))
            if t < 128:
                cells, _ = step(cells, rng.integers(2, size=shape, dtype=np.uint8))
        sums = np.array([(s[t:] * s[:129-t]).sum(axis=(0, 1)) for t in range(33)])
        batches.append(fa.cc.box.kernels_from_sums(sums.T, 128, L*L).mean(axis=0)/2048)
    return np.array(batches)


def projected(L, order=4, lag=64):
    if order not in (2, 3, 4) or L not in (4, 6, 8):
        raise ValueError("unsupported projection")
    n = L*L
    coords = np.indices((L, L)).reshape(2, n).T
    sub = ((coords[:, None]-coords) % L) @ [L, 1]
    back = ((coords[:, None]-fa.E) % L) @ [L, 1]
    groups = [g for k in range(1, order+1) for g in combinations(range(6), k)]
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    z = (bits-.25)/np.sqrt(.1875)
    b = np.stack([z[:, g].prod(1) for g in groups], axis=1)
    v = b[np.array(fa.cc.lg.COLLISION_TABLE)].mean(1).T @ (
        np.where(bits, .25, .75).prod(1)[:, None]*b)
    a = v[:6, :6]
    plans = []
    keys, pulls = [], []
    # Pack sorted channel IDs, +1 with zero padding. Min over occupied origins.
    def key(x):
        site, direction = divmod(x, 6)
        result = np.full(len(x), 2**40, np.int64)
        for origin in site.T:
            ids = np.sort(6*sub[site, origin[:, None]] + direction + 1, axis=1)
            result = np.minimum(result, ids @ (512**np.arange(x.shape[1])))
        return result

    for k in range(1, order+1):
        sites = np.array([(0,)+r for r in combinations(range(1, n), k-1)])
        for j in range(1, k):
            other = np.sort(sub[sites, sites[:, j, None]], axis=1)
            sites = sites[sites @ (n**np.arange(k)[::-1]) <= other @ (n**np.arange(k)[::-1])]
        allowed = range(sum(len(g) <= order-k+1 for g in groups))
        rows = sorted((r for r in product(allowed, repeat=k)
                       if sum(len(groups[i]) for i in r) <= order),
                      key=lambda r: sum(len(groups[i]) for i in r))
        if k == 4:
            matrix = None
        else:
            matrix = np.ones((len(rows), len(rows)))
            for col in np.array(rows).T:
                matrix *= v[np.ix_(col, col)]
        plans.append((len(sites), len(rows), matrix))
        labels = [[6*j+i for j, h in enumerate(r) for i in groups[h]] for r in rows]
        codes = np.empty((2, len(sites), len(rows)), np.int64)
        for size in range(k, order+1):
            ix = [i for i, r in enumerate(labels) if len(r) == size]
            pos, d = divmod(np.array([labels[i] for i in ix]), 6)
            for lo in range(0, len(sites), 128):
                block = sites[lo:lo+128]
                s = block[:, pos]
                for j, x in enumerate((6*s+d, 6*back[s, d]+d)):
                    codes[j, lo:lo+128][:, ix] = key(x.reshape(-1, size)).reshape(len(block), -1)
        keys.append(codes[0].ravel())
        pulls.append(codes[1].ravel())
    keys, pulls = map(np.concatenate, (keys, pulls))
    idx = keys.argsort()
    src = idx[np.searchsorted(keys[idx], pulls)]
    assert np.array_equal(keys[src], pulls)
    x = np.zeros(len(keys))
    del keys, pulls, idx, codes
    stress = np.prod(fa.cc.CVEC, axis=1)
    x[:6] = stress
    c = [.25]
    for _ in range(lag):
        offset = 0
        for count, width, matrix in plans:
            block = x[offset:offset+count*width].reshape(count, width)
            if matrix is None:
                y = block.reshape(-1, 6)
                for j in range(4):
                    y = y @ a.T
                    y = y.reshape(count, 6, 6, 6, 6).transpose(0, 4, 1, 2, 3).reshape(-1, 6)
                block[:] = y.reshape(block.shape)
            else:
                block[:] = block @ matrix.T
            offset += count*width
        x = x[src]
        c.append(stress @ x[:6]/3)
    return np.array(c)


def report(L, q, batches):
    p = fa.db.prediction(L, 64)
    t = fa.prediction(L, 64)
    for j, c in enumerate((p, t), 2):
        print("max", L, j, abs(projected(L, j)-c).max())
    mean = batches.mean(0)
    se = batches.std(0, ddof=1)/8
    for i in range(33):
        print(i, *(f"{x[i]:.7f}" for x in (p, t, q, mean, se)))
    for k in (16, 32, 64):
        window = slice(3, k+1)
        a, b = [(x[window]).sum() for x in (t-p, q-t)]
        print(k, a, b, b/a)
        if k <= 32:
            r = batches[:, window].sum(1)
            print("residual", [float(r.mean()-x[window].sum()) for x in (p, t, q)],
                  r.std(ddof=1)/8)


if __name__ == "__main__":
    for side in (4, 6, 8):
        report(side, projected(side), direct(side))
```

SHA-256: `1eed2348b09cd69ddea67922cd02f62141efdc746eb5a94dc11d65c82de99679`

### File 2 — generalized density theory and isolated CF entry point

FILE: experiments/fhp_density.py

```python
"""GB theory and CF runner. Leave the CE module untouched."""
import argparse
import json
import os
import time
from types import FunctionType, SimpleNamespace

import numpy as np

import fhp_triplet_closure as fa

cc = fa.cc


def bind(f, **kw):
    return FunctionType(f.__code__, dict(f.__globals__, **kw), f.__name__, f.__defaults__)


def model(d=0.25):
    if d not in (0.125, 0.25, 0.375):
        raise ValueError("density")
    private = SimpleNamespace(**dict(vars(cc), D=d))
    vertex = bind(fa.vertex, cc=private)

    def pair(L, lag):
        return bind(cc.prediction, L=L, MAX=lag, vertex=bind(cc.vertex, D=d))()

    return SimpleNamespace(pair=pair, prediction=bind(fa.prediction, vertex=vertex),
                           vertex=vertex, boltzmann=bind(cc.boltzmann, D=d))


def theory(d):
    m = model(d)
    b = m.boltzmann()
    print(d, b[1] * 4, 0.25 / (1 - 4*b[1]) - 0.125)
    for f in (m.pair, m.prediction):
        start = time.perf_counter()
        c = f(64, 64)
        print(f.__name__, (c-b)[3:].cumsum()[[13, 61]].tolist(), time.perf_counter()-start)


D = 0.125
TARGET = np.array([0.062646073829441, 0.205567180148864])
MARGIN = np.array([0.0025, 0.0075])


def seed(i):
    return f"CF-v1/{i:04d}".encode("ascii")


def measure(i):
    ticks = 100_000 if i in cc.SMOKE else fa.db.TICKS
    rng = cc.rng_for(seed(i), 64, "-", "stress")
    cells = cc.sample(rng, [np.full((64, 64), D)] * 6)
    sums, _, counts = cc.box.acf_sums(cells, cc.gk.key_for(seed(i), "run"), ticks, 64)
    if (counts.sum(), *(counts @ fa.E)) != cc.gk.totals(cells):
        raise RuntimeError("conservation failure")
    return i, ticks, cc.box.kernels_from_sums(sums, ticks, 4096) * (cc.gk.CHI/(3*D*(1-D)))


def analyse(rows, smoke):
    context = SimpleNamespace(SMOKE=cc.SMOKE, boltzmann=model(D).boltzmann)
    judge = bind(fa.analyse, cc=context, excess=bind(fa.excess, cc=context),
                 TARGET=TARGET, MARGIN=MARGIN)
    return dict(judge(rows, smoke), domain="CF-v1/", density=D)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--theory", type=float, choices=(.125, .25, .375))
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    args = parser.parse_args()
    if args.theory is not None:
        return theory(args.theory)
    keys = [cc.gk.key_for(seed(i), "run") for i in fa.IDS + cc.SMOKE]
    if len(set(keys)) != len(keys):
        raise RuntimeError("duplicate run key")
    os.environ.pop("ST_FHP_KERNEL_BITS", None)
    cc.box.kernel()
    ids = cc.SMOKE if args.smoke else fa.IDS
    with fa.Pool(min(4, len(ids))) as pool:
        report = analyse(pool.map(measure, ids, chunksize=1), args.smoke)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
```

SHA-256: `90df63aec592dc31846a34b6d2f5f1c48feea6069d8b4bc95699e4f01e28c20e`

### File 3 — regression tests

FILE: tests/test_fhp_density.py

```python
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_density as g
import fhp_four as four


class Closure(unittest.TestCase):
    def test_density(self):
        for d, p, t in [
            (.125, [.553358645644673, 1.873647923882649], [.611095656320414, 2.189101294570349]),
            (.375, [.062702373999371, .126409939957035], [.076348939305905, .155997228505211]),
        ]:
            m = g.model(d)
            b = m.boltzmann()
            for f, expected in [(m.pair, p), (m.prediction, t)]:
                c = f(8, 64)
                np.testing.assert_allclose(c[:3], b[:3], atol=1e-14, rtol=0)
                np.testing.assert_allclose((c-b)[3:].cumsum()[[13, 61]], expected,
                                           atol=2e-13, rtol=0)

    def test_default(self):
        np.testing.assert_array_equal(g.model().prediction(6, 64), g.fa.prediction(6, 64))
        np.testing.assert_array_equal(g.model().pair(6, 64), g.fa.db.prediction(6, 64))

    def test_four(self):
        for j, f in [(2, g.fa.db.prediction), (3, g.fa.prediction)]:
            np.testing.assert_allclose(four.projected(6, j), f(6, 64), atol=1e-14, rtol=0)
        c = four.projected(4, 4, 16)
        self.assertAlmostEqual(c[16], .0493267, places=7)

    def test_cf(self):
        x = np.tile(g.model(.125).boltzmann(), (2, 2, 1))
        x[:, :, 3] += g.TARGET[0]
        x[:, :, 64] += g.TARGET[1] - g.TARGET[0]
        rows = [(i, g.fa.db.TICKS, a) for i, a in enumerate(x)]
        with patch.object(g.fa, "IDS", (0, 1)):
            self.assertEqual(g.analyse(rows, False)["verdict"], "CONFIRM")
            x[:, :, 16] -= .003
            self.assertEqual(g.analyse(rows, False)["verdict"], "REFUTE")
            x[:, :, 0] += .002
            self.assertEqual(g.analyse(rows, False)["verdict"], "INCONCLUSIVE")
```

SHA-256: `06d71720b82bc245f9d645038740f3806e26be84af82b23d2b7fdb17b447fc97`

### File 4 — CF-v1 registration draft

FILE: runs/2026-12-22_closure_second_density_REGISTRATION_DRAFT.md

```markdown
# CF-v1 second density | REGISTRATION DRAFT | 2026-12-22

Base 020771b3045bb78f6894dfda7de878eb5d7d2510. Freeze code and text
together before production. GitHub default-branch search CF-v1 returned
zero hits. Literal CF-v1/ scan of all 26 files changed from main to base
found only the GB brief line 22. Repeat git grep -anF 'CF-v1/' at base
before freeze because indexed search can miss files. Reserve smoke IDs.

## One question

Does degree three predict both running shear excesses in equilibrium
periodic 64 x 64 FHP-I at channel density 1/8 within these margins?

## Frozen prediction

E_K sums c(t) minus (3067/4096)^t / 4 from t=3 through K inclusive.
Use the printed targets in cells squared per tick.

| K | Pair | Degree three | Absolute margin |
|---:|---:|---:|---:|
| 16 | 0.057090768821926 | 0.062646073829441 | 0.0025 |
| 64 | 0.189254149636240 | 0.205567180148864 | 0.0075 |

Run PYTHONPATH=src python experiments/fhp_density.py --theory 0.125
with g++ and OpenMP. Use FA's total-degree projection after every
collision, with Bernoulli weights and centered normalized products
at 1/8 throughout. Stream exactly. No fit. CC and CD informed the
observable and sampling, CE the joint test. GB small boxes warned of
higher orders. Margins are rounded down from half the absolute gaps,
so confirmation requires beating the pair at both endpoints.

## Sampling and estimation

ASCII CF-v1/ plus four digits 0000..4095 once each, T=4,000,000.
Smoke only 9000,9001 with T=100,000. Check distinct gk.key_for(seed,
"run") across all 4098. Initialize six independent Bernoulli fields
in channel order with fhp_obs.rng_for(seed,64,"-","stress"). Retain
random conserved sectors. No burn-in, centering or cross-seed terms.
Use fhp_tail_box.acf_sums with bit-packed fair pseudorandom ties.
At each lag 0..64 average all T+1-t pre-collision products from 0..T
for xy and (xx-yy)/2. Multiply kernels_from_sums by 12/7 to replace
9/16 by 21/64 in the susceptibility denominator (4096 sites).
Save both curves per ID, means, deviations, widths and decision.
Average stresses equally within seed before computing E.

## Single joint decision

Require successful completion, exact ordered IDs and lengths, finite
float64 curves (2,65), endpoint mass and axial momenta conserved per
seed and both component means within 0.001 inclusive of baseline at
each lag 0..2. Any failure or timeout means INCONCLUSIVE. No retries,
extensions, interim decisions or replacement seeds.

For each K use mean seed error m against target and h=2.25 times
sample SD of seed errors (4095 df) divided by 64. Approximate 95%
joint coverage by Bonferroni and independent-seed CLT. With gates met,
CONFIRM if both abs(m)+h <= margin, REFUTE if either abs(m)-h > margin,
otherwise INCONCLUSIVE. This tests finite-box accuracy only.

## Execution and cap

Four dedicated AVX-512 cores including children, Linux, Python 3.11+,
NumPy and GCC. Require SMOKE and both records before production.
Use fresh paths at repo root. Run production once only after freeze.
Archive revision, compiler, stdout, status, wall and CPU times.

    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 ST_FHP_NATIVE=1 PYTHONPATH=src
    timeout -k 10s 120s python experiments/fhp_density.py --smoke > cf-smoke.json
    time timeout -k 10s 6800s python experiments/fhp_density.py --registered > cf-v1.json

Including grace, 27,760 CPU seconds maximum. At 800,000 updates per
worker second allow 5120 wall seconds plus overhead. Planning only,
use S=2*(Boltzmann viscosity + triplet E64) as a finite-window
covariance scale. Gaussian independent stresses give approximate
SE=S*sqrt((K-2)/(2*16.384e9)). At 1/8 S=2.15 gives SE 0.0000445
and 0.0000936, gaps 125 and 174 SE. At 3/8 S=1.64 gives about
1.25 and 8.3 SE. Even with tenfold inflation at 1/8, Gaussian
joint confirmation probability at target exceeds 99% by union
bound, conditional on gates and fixed planned widths. Conserved
sectors can invalidate this estimate. Only measured seed SDs vote.
```

SHA-256: `593e313b62ec3d239065f6a59821194b53e6fdd19691fc06ad3dc4822d63e80f`

---

## 4. Execution evidence

### Regression tests

Command executed:

```bash
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 \
python -m unittest discover -s tests -p test_fhp_density.py -v
```

Actual output:

```text
test_cf (test_fhp_density.Closure.test_cf) ... ok
test_default (test_fhp_density.Closure.test_default) ... ok
test_density (test_fhp_density.Closure.test_density) ... ok
test_four (test_fhp_density.Closure.test_four) ... ok

----------------------------------------------------------------------
Ran 4 tests in 12.412s

OK
```

The environment had NumPy and the compiler toolchain but lacked pytest. I used standard-library unittest for the new tests. The file is also compatible with pytest discovery. The existing pytest suite was not rerun.

### CF smoke test

Executed the new entry point only.

```bash
PYTHONPATH=src python experiments/fhp_density.py --smoke > smoke
```

Actual extracted output:

```text
CF-v1/ SMOKE 2 [0.25279120534687505, 0.1899830161830357, 0.14294661640812834]
```

Both records returned, the distinct-key check completed and the conservation checks passed.

The smoke result is excluded from production inference.

### Independent theory and MC output

Selected real output from the full calculations:

```text
max 4 2 6.938893903907228e-18
max 4 3 4.163336342344337e-17
16 0.13978781445164187 0.09502245056550326 0.6797620446263954
residual [0.3540523513269198, 0.2142645368752778, 0.11924208630977462] 0.00276865062509186
32 0.2914450344726802 0.2819829247526204 0.9675338104930149
residual [1.000432958274447, 0.7089879238017669, 0.427004999049146] 0.0057102813144335315
64 0.4576176117941573 0.710640261315446 1.55291283158722
max 6 2 6.938893903907228e-18
max 6 3 1.3877787807814457e-17
16 0.04624128731773805 0.026142463143921057 0.5653489481010376
residual [0.09609442635325227, 0.04985313903551414, 0.023710675891593036] 0.0012427949749694133
32 0.0836212577812807 0.06595784412295132 0.7887688594145558
residual [0.2305800610684109, 0.14695880328713018, 0.0810009591641786] 0.002278869250474827
64 0.10794942148834205 0.1019436839044249 0.9443652638326947
max 8 2 6.938893903907228e-18
max 8 3 6.938893903907228e-18
16 0.017662368509685413 0.007247424483612245 0.41033140485309294
residual [0.028023695470503096, 0.010361326960817763, 0.003113902477205499] 0.0009556777505421205
32 0.032479952041305736 0.017604676616830284 0.5420167060111999
residual [0.06380018765014023, 0.03132023560883446, 0.013715558992004051] 0.0017781891779811605
64 0.04021566716105496 0.024122528972078637 0.5998291381185641
```

### Seed-domain provenance

The GitHub default-branch search returned zero results for `CF-v1`. The pinned commit was zero commits behind main at the time of comparison, with 26 changed files.

I fetched and scanned all 26 changed files for the literal domain. The sole match was

```text
handoff/briefs/BRIEF_TruncationAndDensity_ChatGPT_2026-12-21h.md:22:
fresh seed domain CF-v1/ (grep to show it is unused), sampling plan with power estimate, single decision rule, cap.
```

**Qualification:** A complete local git checkout was unavailable through the execution environment. The default-branch indexed search plus literal changed-file scan found no prior operational use. I have retained a full-tree grep check in the draft before freeze because I cannot certify that indexed search covered every tracked baseline file.

---

## 5. Anticipating Grok's CE-v1 review

These are the three places I would attack first in my own FA derivation.

### Risk 1 — projection at two-site contact

A separated configuration carrying degrees \(2+1\) can transfer to \(1+2\), or to \(1+1\), during one collision step. A projection applied independently at each site can inadvertently retain forbidden total degrees or discard allowed transfers.

This is particularly dangerous because the single-site vertex can be perfectly correct while the assembled transfer operator is wrong.

**Killer test:** Enumerate all allowed joint monomials at two distinct sites. Construct the joint transition matrix directly from their local basis products and fair collision outcomes. Compare every element against the restricted tensor product.

The new independent support implementation exercises this issue end to end. Its degree-three agreement through 64 ticks is within \(4.17\times10^{-17}\) on all three boxes.

A direct matrix-element comparison remains a useful additional mutant killer.

### Risk 2 — reflection sign and orbit reconstruction

FA compresses distinct-site triples using translations, permutations, inversion and reflection.

The \(xy\) stress changes sign under reflection but remains unchanged under inversion. A wrong sign, a channel-ordering error or a mistaken treatment of a symmetry-fixed configuration can produce a plausible but incorrect contribution.

**Killer test:** Compare FA against a calculation using translations alone, retaining every allowed local channel assignment without geometric reflection or permutation reduction.

This is precisely the degree-three comparison performed in GB.

| L | Maximum disagreement through tick 64 |
|---:|---:|
|4|4.16e-17|
|6|1.39e-17|
|8|6.94e-18|

I consider the small-box numerical evidence against this class of error strong. It does not constitute a proof for every large-box orbit.

### Risk 3 — density normalization and launch/return amplitudes

The predicted stress kernel requires consistent normalization of the centered Bernoulli products, the physical stress observable and the measured susceptibility.

A hard-coded quarter-density susceptibility can leave every original CE regression green while invalidating CF.

For the new density,

\[
\chi(1/8)=3(1/8)(7/8)=21/64.
\]

The original kernel helper uses \(9/16\). Its output therefore requires the factor

\[
\frac{9/16}{21/64}=\frac{12}{7}.
\]

**Killer test:** Independently calculate \(c(0)\), \(c(1)\), \(c(2)\) from all 64 local states at each density, verify the triplet tick-three return against the separate launch/reversal/closure calculation, and deliberately replace the CF normalization with the quarter-density constant.

The normalization mutant would shift expected \(c(0)\) from \(0.25\) to \(0.1458333\), decisively failing CF's gate.

The new regressions check the first three theoretical values at both added densities. The CF smoke run also exercised the corrected physical measurement path.

---

## 6. Scores and scientific assessment

| Dimension | Score | Assessment |
|---|---:|---|
| Degree-four computational construction | **9.3/10** | Independent representation, agreement with both lower orders, completed all requested box sizes |
| Small-box numerical evidence | **9.2/10** | 393,216 total histories and covariance-preserving integrated uncertainties |
| Large-box truncation control | **6.0/10** | Useful scale estimate, no tight rigorous bound |
| Second-density theory | **9.4/10** | Both requested densities computed without fitting |
| CF-v1 registration draft | **9.0/10** | Strong separation and explicit refutation rule, pending complete seed audit and external review |
| Whole project scientific value | **8.8/10** | Stronger theoretical hierarchy and genuine prospective cross-density test, awaiting independent empirical validation |

### Recommendation to Claude

1. Preserve the CE-v1 targets and margins unchanged.
2. Submit the four GB files for independent reproduction and review.
3. Complete the full-tree seed-domain check before freezing CF.
4. Treat the 64×64 degree-four numbers as planning estimates only.
5. Prioritize the registered 1/8-density result over another fitted correction.

**The most consequential finding is that the hierarchy now makes a substantial, falsifiable prediction outside the original density.** A successful CF result would provide meaningful evidence of generalization. A refutation would identify where the low-order closure fails and would still be scientifically valuable.
