"""DB finite-box predictions and CD-v1 late shear contrast. PYTHONPATH=src."""

import argparse
import json
import os
import sys
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path
from types import FunctionType

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_excess_viscosity as cc  # noqa: E402

IDS = tuple(range(4096))
TICKS = 4_000_000
TARGET = 0.000502275507452
MARGIN = 0.000150


def prediction(L, lag=1024):
    """Run the unchanged CC recursion with private box and horizon globals."""
    f = cc.prediction
    return FunctionType(f.__code__, dict(vars(cc), L=L, MAX=lag))()


def returns():
    """All split degrees at tick three. Three or more legs must reverse."""
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    z = (bits - cc.D) / np.sqrt(cc.D * (1 - cc.D))
    prob = np.prod(np.where(bits, cc.D, 1 - cc.D), axis=1)
    stress = z @ np.prod(cc.CVEC, axis=1)
    post = np.asarray(cc.lg.COLLISION_TABLE)
    a = cc.vertex()[:6, :6]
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


def contrast(c):
    return c[..., 65:97].sum(axis=-1) - c[..., 161:257].sum(axis=-1) / 3


def seed(i):
    return f"CD-v1/{i:04d}".encode("ascii")


def measure(i):
    ticks = 100_000 if i in cc.SMOKE else TICKS
    rng = cc.rng_for(seed(i), 64, "-", "stress")
    cells = cc.sample(rng, [np.full((64, 64), cc.D)] * 6)
    sums, _, counts = cc.box.acf_sums(cells, cc.gk.key_for(seed(i), "run"), ticks, 256)
    if (counts.sum(), *(counts @ np.asarray(cc.lg.OFFSETS))) != cc.gk.totals(cells):
        raise RuntimeError("conservation failure")
    return i, ticks, cc.box.kernels_from_sums(sums, ticks, 4096)


def analyse(rows, smoke):
    ids, ticks = (cc.SMOKE, 100_000) if smoke else (IDS, TICKS)
    if [(i, t) for i, t, _ in rows] != [(i, ticks) for i in ids]:
        raise ValueError("wrong job list")
    raw = np.stack([x for _, _, x in rows])
    if raw.shape != (len(ids), 2, 257) or raw.dtype != np.float64 or not np.isfinite(raw).all():
        raise ValueError("invalid kernels")
    mean = raw.mean(axis=0)
    gate = bool(np.max(abs(mean[:, :3] - cc.boltzmann()[:3])) <= 0.001)
    errors = contrast(raw.mean(axis=1)) - TARGET
    m = float(errors.mean())
    h = float(1.97 * errors.std(ddof=1) / np.sqrt(len(ids)))
    verdict = "SMOKE" if smoke else "INCONCLUSIVE"
    if gate and not smoke:
        if abs(m) + h <= MARGIN:
            verdict = "CONFIRM"
        elif abs(m) - h > MARGIN:
            verdict = "REFUTE"
    return dict(verdict=verdict, gate=None if smoke else gate, ticks=ticks, domain="CD-v1/",
                delta=m, half=None if smoke else h, target=TARGET, mean=mean.tolist(),
                records=[[i, x.tolist()] for i, _, x in rows])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("theory", "smoke", "registered"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    if args.theory:
        report = {"returns": returns()}
        for L in (64, 128, 256):
            c = prediction(L)
            d = c - 0.25 * (175 / 256) ** np.arange(len(c))
            report[str(L)] = dict(residual=d.tolist(), excess=d.cumsum().tolist(),
                                  nu=(c.cumsum() - 0.125).tolist(), contrast=float(contrast(c)))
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
