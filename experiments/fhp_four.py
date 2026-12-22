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
                for _j in range(4):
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
