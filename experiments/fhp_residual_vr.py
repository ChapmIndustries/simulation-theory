"""BQ design pilot. Print precision and costs only. Run from repo root on Linux."""

import argparse
import hashlib
import json
import os
import resource
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_residual_stress as s  # noqa: E402

f = s.f
WIDTHS = (64, 128)
START = {"smoke": 9100000, "pilot": 9200000, "main": 9300000}
STRIDE = 65536
TARGET = 1.8810434443400658e-6 / 3
BUDGET = 12960
METHODS = ("pooled", "cross", "zero")
RATIOS = ((1, 1), (3, 2), (2, 1), (3, 1))


def seed(tag, w, i):
    if not 0 <= i < 10000:
        raise ValueError("seed index")
    offset = START[tag] + 10000 * WIDTHS.index(w) + i
    return hashlib.sha256(f"BQ-v1/{offset}".encode()).digest()


def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + r.ru_utime + r.ru_stime


def collect(job):
    tag, w, i, ticks, burn = job
    start = cpu()
    key = seed(tag, w, i)
    cells = f.tb.evolve(f.tb.equilibrium_zero(key, w), f.gk.key_for(key, "burn"), burn)
    raw, n = f.run_kernel(cells, f.gk.key_for(key, "meas4"), ticks, "corr", stride=STRIDE)
    z = f.unpack(raw, n)
    counts = ticks // STRIDE + 1 - np.ceil(np.arange(257) / STRIDE)
    if not (np.isfinite(raw).all() and f.conserved(z["final"], w) and np.array_equal(z["gcount"], counts)):
        raise ValueError(f"invalid kernel result {w} {i}")
    mean = z["ssum"] / (ticks + 1)
    row = np.concatenate((z["acc"][:, :, s.LAGS].ravel(), mean, np.outer(mean, mean).ravel()))
    return row, cpu() - start


def baseline(total, n, method):
    m = total[-56:-49]
    product = np.outer(m, m)
    if method == "pooled":
        return product / n**2
    cross = (product - total[-49:].reshape(7, 7)) / (n * (n - 1))
    if method == "cross":
        return cross
    if method == "zero":
        return np.zeros_like(cross)
    raise ValueError(method)


def stack(rows, w, ticks, method, groups):
    n = len(rows)
    if n % groups or groups < 2 or n - n // groups < 2:
        raise ValueError("group size")
    total = rows.sum(axis=0)

    def estimate(row, count):
        pairs = count * (ticks + 1 - s.LAGS)
        acc = row[:-56].reshape(7, 7, -1)
        centered = acc - baseline(row, count, method)[:, :, None] * pairs
        return s.curves(w, centered, np.zeros(7), 1, pairs)

    blocks = rows.reshape(groups, n // groups, -1).sum(axis=1)
    return np.stack([estimate(total, n)] + [estimate(total - b, n - n // groups) for b in blocks])


def evaluate(data, ticks, method, groups):
    a, b = (stack(data[w], w, ticks, method, groups) for w in WIDTHS)
    diff = b - a
    error = max(s.check(x, f"{method} {label} {i}") for label, arr in
                (("64", a), ("128", b), ("delta", diff)) for i, x in enumerate(arr))
    windows = [arr[:, 2].mean(axis=1) for arr in (a, b, diff)]
    return windows, error


def compare(data, costs, ticks):
    candidates = []
    for method in METHODS:
        windows, error = evaluate(data, ticks, method, len(data[64]))
        se = np.array([s.jack(x) for x in windows])
        if not np.all(np.isfinite(se) & (se > 0)):
            raise ValueError("invalid SE")
        variance = se[:2] ** 2 * [len(data[w]) for w in WIDTHS]
        for ratio in RATIOS:
            unit = float(np.dot(costs, ratio))
            noise = float(np.sqrt(np.sum(variance / ratio) * unit))
            per = min(9999 // (16 * max(ratio)), int(BUDGET / (16 * unit)))
            counts = [16 * per * r for r in ratio]
            candidates.append(dict(method=method, ratio=ratio, max_error=error,
                                   paired_equal_se=float(se[2]), width_se=se[:2].tolist(),
                                   se_sqrt_cpu_s=noise, se_one_cpu_hour=noise / 60,
                                   cpu_s_to_target=(noise / TARGET)**2, main_counts=counts,
                                   projected_main_se=noise / np.sqrt(unit * per * 16) if per else None))
    return sorted(candidates, key=lambda x: x["se_sqrt_cpu_s"])


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    tag, n, ticks, burn = ("smoke", 4, 320, 16) if args.smoke else ("pilot", 32, 100000, 4000)
    start = time.monotonic()
    for name in ("ST_FHP_MODES", "ST_FHP_KERNEL_BITS", "ST_SANITIZE", "ST_FHP_NATIVE"):
        os.environ.pop(name, None)
    f.binary()
    f.tb.kernel()
    data, costs = {}, []
    with Pool(4) as pool:
        for w in WIDTHS:
            jobs = [(tag, w, i, ticks, burn) for i in range(n)]
            rows, times = zip(*pool.map_async(collect, jobs, chunksize=1).get(max(0, 890 - time.monotonic() + start)))
            data[w] = np.stack(rows)
            costs.append(float(np.mean(times)))
    results = compare(data, costs, ticks)
    print(json.dumps(dict(tag=tag, widths=WIDTHS, seeds_each=n, ticks=ticks, burn=burn,
                          cpu_s_per_seed=costs, target_se=TARGET, elapsed_s=time.monotonic()-start,
                          candidates=results), allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
