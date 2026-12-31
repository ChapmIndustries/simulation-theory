"""BQ: Q2 follow-up. --smoke/--pilot print precision and costs only; --main runs
the frozen registration (runs/2026-12-20_q2_followup_REGISTRATION.md).
Run from repo root on Linux."""

import argparse
import hashlib
import json
import os
import resource
import sys
import time
from multiprocessing import Pool
from multiprocessing import TimeoutError as PoolTimeout
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from simtheory import fhp_residual_stress as s  # noqa: E402

f = s.f
WIDTHS = (64, 128)
START = {"smoke": 9100000, "pilot": 9200000, "main": 9300000}
STRIDE = 65536
TARGET = 1.8810434443400658e-6 / 3
BUDGET = 12960
METHODS = ("pooled", "cross", "zero")
# Frozen 2026-12-20 by the registration (BQ v2): pilot winner zero, 2:1,
# 25920 worker CPU s, counts from the archived pilot JSON costs.
MAIN_METHOD = "zero"
MAIN_COUNTS = {64: 2272, 128: 1136}
MAIN_GROUPS = 16
MAIN_WALL_S = 7800
MARGIN = 2.0705614578339132e-7
T15 = 2.131
BANDS = ((64, 89), (90, 180), (181, 256))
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


def decide(d, se):
    """Registered decision rule; exact equalities fall through to INCONCLUSIVE."""
    if not (np.isfinite(d) and np.isfinite(se) and se > 0):
        return "NO DECISION", None
    if abs(d) > 3 * se:
        return "DIFFERENCE", bool(abs(d) + T15 * se < MARGIN)
    if abs(d) == 3 * se:
        return "INCONCLUSIVE", None
    if abs(d) + T15 * se < MARGIN:
        return "NONE AT THIS SCALE", None
    return "INCONCLUSIVE", None


def summarize(data, ticks, counts=None):
    """Score the frozen main data. Raises on closure or count failure."""
    counts = counts or MAIN_COUNTS
    for w in WIDTHS:
        if data[w].shape[0] != counts[w] or not np.isfinite(data[w]).all():
            raise ValueError(f"wrong count or nonfinite rows at width {w}")
    a, b = (stack(data[w], w, ticks, MAIN_METHOD, MAIN_GROUPS) for w in WIDTHS)
    diff = b - a
    error = max(s.check(x, f"main {label} {i}") for label, arr in
                (("64", a), ("128", b), ("delta", diff)) for i, x in enumerate(arr))
    windows = {label: arr.mean(axis=2) for label, arr in (("64", a), ("128", b), ("delta", diff))}
    out = {label: {name: dict(window=float(win[0, k]), se=float(s.jack(win[:, k])))
                   for k, name in enumerate(s.NAMES)} for label, win in windows.items()}
    d, se = out["delta"]["RQ"]["window"], out["delta"]["RQ"]["se"]
    verdict, small = decide(d, se)
    bands = {label: {f"{lo}..{hi}": float(arr[0, 2, lo - 64:hi - 63].mean()) for lo, hi in BANDS}
             for label, arr in (("64", a), ("128", b))}
    curves = {label: arr[0].tolist() for label, arr in (("64", a), ("128", b), ("delta", diff))}
    # Registered sensitivity report: cross centering alongside zero; cannot change the decision.
    ca, cb = (stack(data[w], w, ticks, "cross", MAIN_GROUPS)[:, 2].mean(axis=1) for w in WIDTHS)
    cross = {label: dict(window=float(x[0]), se=float(s.jack(x)))
             for label, x in (("64", ca), ("128", cb), ("delta", cb - ca))}
    return dict(cross_centered_rq=cross, decision=verdict, interval_practically_small=small, d=d, se=se,
                interval=[d - T15 * se, d + T15 * se], margin=MARGIN, max_closure_error=error,
                windows=out, rq_bands=bands, curves=curves)


def run_main(folder, ticks=100000, burn=4000, counts=None, wall=MAIN_WALL_S, workers=4, tag="main"):
    counts = counts or MAIN_COUNTS
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    digests = [seed(tag, w, i) for w in WIDTHS for i in range(counts[w])]
    if len(set(digests)) != len(digests):
        raise ValueError("duplicate seeds")
    manifest = dict(tag=tag, ticks=ticks, burn=burn, counts={str(w): counts[w] for w in WIDTHS})
    path = folder / "manifest.json"
    if path.exists() and json.loads(path.read_text()) != manifest:
        raise ValueError(f"run folder holds a different configuration: {path}")
    if not path.exists():
        if any(folder.glob("*.npy")):
            raise ValueError(f"run folder has rows but no manifest: {folder}")
        path.write_text(json.dumps(manifest))
    log = folder / "wall.json"
    used = json.loads(log.read_text())["wall_s"] if log.exists() else 0.0
    start = time.monotonic()
    todo = [(tag, w, i, ticks, burn) for w in (128, 64) for i in range(counts[w])
            if not (folder / f"{w}_{i}.npy").exists()]
    status = "COMPLETE"
    if todo and used >= wall:
        status, todo = "INCOMPLETE", []
    if todo:
        with Pool(workers) as pool:
            results = pool.imap_unordered(_collect_tagged, todo, chunksize=1)
            for _ in todo:
                remaining = wall - (used + time.monotonic() - start)
                try:
                    if remaining <= 0:
                        raise TimeoutError
                    row, spent, job = results.next(timeout=remaining)
                except (TimeoutError, PoolTimeout):
                    # Hard wall: stop the workers instead of waiting for a stalled job.
                    status = "INCOMPLETE"
                    pool.terminate()
                    break
                np.save(folder / f"tmp_{job[1]}_{job[2]}.npy", np.append(row, spent))
                os.replace(folder / f"tmp_{job[1]}_{job[2]}.npy", folder / f"{job[1]}_{job[2]}.npy")
                log.write_text(json.dumps(dict(wall_s=used + time.monotonic() - start)))
                if used + time.monotonic() - start > wall:
                    status = "INCOMPLETE"
                    pool.terminate()
                    break
    elapsed = used + time.monotonic() - start
    log.write_text(json.dumps(dict(wall_s=elapsed)))
    data, cpu_s = {}, {}
    for w in WIDTHS:
        paths = [folder / f"{w}_{i}.npy" for i in range(counts[w])]
        if not all(p.exists() for p in paths):
            status = "INCOMPLETE"
            break
        arr = np.stack([np.load(p) for p in paths])
        data[w], cpu_s[w] = arr[:, :-1], float(arr[:, -1].sum())
    result = dict(tag=tag, status=status, widths=WIDTHS, counts=counts, ticks=ticks, burn=burn,
                  method=MAIN_METHOD, groups=MAIN_GROUPS, wall_s=elapsed, wall_cap_s=wall,
                  worker_cpu_s=cpu_s, seed_digest_sha256=hashlib.sha256(b"".join(digests)).hexdigest(),
                  python=sys.version.split()[0], numpy=np.__version__)
    if status == "COMPLETE" and elapsed <= wall:
        if counts != MAIN_COUNTS or tag != "main" or (ticks, burn) != (100000, 4000):
            result["note"] = "counts differ from the registration: not a registered result"
        result.update(summarize(data, ticks, counts))
    else:
        result["status"] = "INCOMPLETE"
        result["decision"] = "INCOMPLETE"
    return result


def _collect_tagged(job):
    row, spent = collect(job)
    return row, spent, job


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--main", metavar="FOLDER", help="frozen registered run; per-seed rows and resume in FOLDER")
    args = parser.parse_args()
    if args.main:
        for name in ("ST_FHP_MODES", "ST_FHP_KERNEL_BITS", "ST_SANITIZE", "ST_FHP_NATIVE"):
            os.environ.pop(name, None)
        f.binary()
        f.tb.kernel()
        print(json.dumps(run_main(args.main), allow_nan=False, indent=2))
        return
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
