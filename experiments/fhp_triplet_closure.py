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
