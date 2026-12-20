"""BD Q2. Run as a script with --smoke or --pilot."""

import argparse
import hashlib
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_tail_fourpoint as f  # noqa: E402

LAGS = np.arange(64, 257)
NAMES = ["QQ", "QR", "RQ", "RR", "JJ"]


def curves(width, acc, sums, samples, pairs):
    cov = acc / pairs - np.outer(sums, sums)[:, :, None] / samples**2
    j, q = f.coefficients(width)
    r = j - q

    def contract(a, b):
        return np.einsum("ci,cj,ijl->l", a, b, cov) / (2 * width**2 * f.fm.CHI)

    return np.array([contract(q, q), contract(q, r), contract(r, q),
                     contract(r, r), contract(j, j)])


def check(x, label):
    if not np.isfinite(x).all():
        raise ValueError(f"{label} nonfinite")
    errors = abs(x[:4].sum(axis=0) - x[4])
    bad = np.flatnonzero(errors > 1e-10)
    if bad.size:
        i = bad[0]
        raise ValueError(f"{label} lag={LAGS[i]} {NAMES}={x[:, i].tolist()} error={errors[i]}")
    return float(errors.max())


def collect(job):
    folder, tag, width, i, ticks, burn = job
    seed = hashlib.sha256(f"BD-Q2-v1/{tag}/{width}/{i}".encode()).digest()
    path = folder / (seed.hex() + ".npz")
    if not path.exists():
        z = f.measure_seed(width, int.from_bytes(seed, "little"), ticks, burn)
        if not f.conserved(z["final"], width) or not np.isfinite(z["final"]).all():
            raise ValueError(f"conservation {seed.hex()}")
        if not np.array_equal(z["gcount"], ticks // 4 + 1 - np.ceil(np.arange(257) / 4)):
            raise ValueError(f"counts {seed.hex()}")
        data = np.append(z["acc"][:, :, LAGS], z["ssum"]).astype("<f8")
        digest = hashlib.sha256(seed + data.tobytes()).hexdigest()
        tmp = path.with_suffix(f".{os.getpid()}.npz")
        np.savez(tmp, data=data, digest=digest)
        tmp.replace(path)
    with np.load(path, allow_pickle=False) as archive:
        data = archive["data"]
        digest = hashlib.sha256(seed + data.tobytes()).hexdigest()
        if (data.shape != (49 * len(LAGS) + 7,) or data.dtype != "<f8"
                or digest != archive["digest"].item() or not np.isfinite(data).all()):
            raise ValueError(str(path))
    return data, digest


def analyse(groups, ticks, per):
    n = len(groups[64])
    result = {}
    stacks = {}
    for width, rows in groups.items():
        total = rows.sum(axis=0)

        def estimate(row, count, w=width):
            return curves(w, row[:-7].reshape(7, 7, -1), row[-7:],
                          count * (ticks + 1), count * (ticks + 1 - LAGS))

        stacks[str(width)] = np.stack([estimate(total, n * per)] +
                                      [estimate(total - row, (n - 1) * per) for row in rows])
    stacks["128-64"] = stacks["128"] - stacks["64"]
    for name, stack in stacks.items():
        err = max(check(x, f"{name} replicate={i}") for i, x in enumerate(stack))
        window = stack.mean(axis=2)
        result[name] = {"max_error": err, "estimate": stack[0].tolist(),
                        "se": jack(stack).tolist(), "mean": window[0].tolist(),
                        "mean_se": jack(window).tolist()}
    return result


def jack(stack):
    reps = stack[1:]
    return np.sqrt(len(reps) - 1) * reps.std(axis=0)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    tag, n, per, ticks, burn = ("smoke", 2, 1, 320, 16) if args.smoke else ("pilot", 16, 16, 250000, 4000)
    for key in ("ST_FHP_MODES", "ST_FHP_KERNEL_BITS", "ST_SANITIZE", "ST_FHP_NATIVE"):
        os.environ.pop(key, None)
    f.binary()
    f.tb.kernel()
    files = [Path(__file__), Path(f.__file__), f.SRC, f.tb.KERNEL_SRC,
             Path(f.tb.__file__), Path(f.fm.__file__), Path(f.gk.__file__)]
    version = hashlib.sha256(b"".join(p.read_bytes() for p in files) +
                             (sys.version + np.__version__).encode()).hexdigest()
    base = f.gk.ROOT / "runs" / f"2026-12-20_fhp_residual_stress_{tag}"
    folder = base.parent / (base.name + "." + version + ".raw")
    folder.mkdir(exist_ok=True)
    groups, manifest = {}, {}
    with Pool(4) as pool:
        for w in (64, 128):
            jobs = [(folder, tag, w, i, ticks, burn) for i in range(n * per)]
            rows, hashes = zip(*pool.map(collect, jobs, chunksize=1))
            groups[w] = np.array(rows).reshape(n, per, -1).sum(axis=1)
            manifest[w] = hashes
    results = analyse(groups, ticks, per)
    delta = results["128-64"]
    signals = [NAMES[i] for i in (1, 2, 3)
               if abs(delta["mean"][i]) > 3 * delta["mean_se"][i] > 0]
    status = "SMOKE" if args.smoke else "PASS" if signals else "INCONCLUSIVE"
    report = dict(tag=tag, version=version, ticks=ticks, burn=burn, hashes=manifest,
                  lags=LAGS.tolist(), order=NAMES, results=results, status=status,
                  signals=[] if args.smoke else signals)
    tmp = base.with_suffix(".tmp")
    tmp.write_text(json.dumps(report, allow_nan=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(base.with_suffix(".json"))
    print(status, {k: v["max_error"] for k, v in results.items()})


if __name__ == "__main__":
    main()
