"""XB-9f. Verify the frozen checkpoint, run all receivers and score once."""

from __future__ import annotations

import argparse
import multiprocessing as mp
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np

from simtheory import far_source as fs
from simtheory.contracts.walk_radiate import cosine
from simtheory.far_field import CUTS, END, HALF, controls, domain, receive
from simtheory.local_radiation import NAMES, require

LOADS = (1, 3, 4)
V = Q(48028533, 100000000)
ORDER, BITS = 1024, 64
HISTORY = None


def drives(rows, label):
    """Integer currents and their fixed denominator. Mean matches U on every link."""
    require(len(rows) == fs.N, "source count")
    unit = 512 * fs.PEAK * fs.UNIT
    if label == "mean":
        total = sum(p * row for p, row in zip(fs.P, rows, strict=True))
        require(total.any(), "mean drive")
        return (4 * p * total for p in fs.P), unit * sum(fs.P)
    require(label in LOADS, "load")
    return (label * p * row for p, row in zip(fs.P, rows, strict=True)), unit


def run_one(label):
    currents, d = drives(HISTORY, label)

    def progress(t):
        print(f"receiver={label} t={t}", flush=True)

    return receive(currents, d, fs.N, progress=progress)


def centroid(x):
    power = [s*s for s in x]
    return Q(sum(t * b for t, b in enumerate(power, 1)), sum(power)) if sum(power) else None


@cache
def phases():
    def c(k):
        k %= ORDER
        lo, hi = cosine(min(k, ORDER-k), ORDER, BITS)
        return lo + hi

    return [(c(k), c(ORDER//4 - k)) for k in range(ORDER)]


def spectral(rows, d):
    """Return absolute pooled two-sided band power and fraction. t=1 for first sample."""
    require(len(rows) == END, "trace length")
    x = np.array(rows, dtype=object)
    c = phases()
    amp = 0
    for k in range(36, 69):
        basis = np.array([c[t*k % ORDER] for t in range(1, END+1)], dtype=object)
        projections = basis.T @ x
        amp += 2 * sum(z*z for z in projections.flat)
    num = Q(amp, ORDER * (2 << BITS)**2)
    norm = sum(z*z for z in x.flat)
    return num / (d * 4**END)**2, num / norm if norm else Q(0)


def limits(q, side):
    return min(side) > 0 and sum(side) > q*q / 200


def radial(a, z, delta):
    return abs(a-z) * 100 <= a, abs(delta) * 200 < a


def on_time(ta, tz, distance):
    if ta is None or tz is None:
        return False
    return 25 * abs((tz-ta) * V - distance) <= 2 * distance


def scaled(i, m, ref):
    return 16 * i == m*m * ref


def contrast(signal, mean):
    return signal > 0 and 0 <= 4 * mean <= signal


def fmt(x):
    return "NA" if x is None else f"{float(x):.13g}"


def report(data):
    failed, bands = [], {}

    def check(ok, message):
        if not ok:
            failed.append(message)

    main, mean = data[4], data["mean"]
    require(np.array_equal(main.u * mean.d, mean.u * main.d), "mean endpoint match")
    print("U79 and final signed charge matched exactly, mean nonempty")
    for m in (*LOADS, "mean"):
        result = data[m]
        result.verify()
        q = Q(4 if m == "mean" else m, 512)
        check(2 * result.peak_h <= Q(1, 10000), f"{m} weak")
        print(f"load={m} H79={fmt(result.release)} max_2H={fmt(2*result.peak_h)}")
        times, trace = {}, sha256()
        for r in CUTS:
            side = result.sides[r]
            total = result.total(r)
            rows = result.traces[r]
            for row in rows:
                trace.update((" ".join(map(str, row)) + "\n").encode("ascii"))
            times[r] = [centroid(x) for x in zip(*rows, strict=True)]
            power, fraction = spectral(rows, result.d)
            bands[m, r] = power
            print(f" R={r} I={fmt(total)} I/q^2={fmt(total/q**2)} I/(8R)={fmt(total/(8*r))}"
                  f" H_end={fmt(result.stored[r])} ENWS={' '.join(map(fmt, side))}")
            print(f"   tau_ENWS={' '.join(map(fmt, times[r]))} band={fmt(power)} fraction={fmt(fraction)}")
            if m != "mean":
                check(limits(q, side), f"{m} R={r} side/floor")
                check(scaled(total, m, main.total(r)), f"{m} R={r} scaling")
                check(fraction >= Q(1, 2), f"{m} R={r} spectrum")
        print(f" shared_B_sha256={trace.hexdigest()}")
        for a, z in combinations(CUTS, 2):
            i, j = result.total(a), result.total(z)
            delta = result.stored[z] - result.stored[a]
            ratios = fmt(abs(delta)/i) if i > 0 else "NA"
            lags = []
            for axis, ta, tz in zip(NAMES, times[a], times[z], strict=True):
                lags.append(None if ta is None or tz is None else tz-ta)
                if m != "mean":
                    check(on_time(ta, tz, z-a), f"{m} {a}:{z} delay {axis}")
            print(f" {a}:{z} dH={fmt(delta)} gap={fmt(i-j)} |dH|/I={ratios} work=0 residual=0"
                  f" target={fmt((z-a)/V)} lag_ENWS={' '.join(map(fmt, lags))}")
            if m != "mean":
                rad, store = radial(i, j, delta)
                check(rad, f"{m} {a}:{z} 1/r")
                check(store, f"{m} {a}:{z} storage")
    for r in CUTS:
        signal, other = bands[4, r], bands["mean", r]
        print(f"R={r} mean/moving band={fmt(other/signal) if signal else 'NA'}")
        check(contrast(signal, other), f"R={r} temporal contrast")
    for miss in failed:
        print("MISS", miss)
    print("XB-9f", "FAIL" if failed else "PASS", f"misses={len(failed)}")
    return failed


def trial(path, digest, jobs):
    global HISTORY
    fs.freeze()
    domain(HALF, END, 213, CUTS)
    print(f"XB-9f plan={fs.PIN} L={2*HALF} max+guard={213+END+4} window=1..{END} cuts={CUTS} jobs={jobs}")
    HISTORY = fs.load(path, digest)
    print(f"checkpoint_sha256={digest} verified", flush=True)
    static, cap, null = controls()
    print(f"static H={static} max|E|/2={cap} null H={null} central charge=1/128"
          " b=0 and every side zero throughout both controls", flush=True)
    labels = (*LOADS, "mean")
    if jobs > 1:
        with mp.get_context("fork").Pool(jobs) as pool:
            results = pool.map(run_one, labels)
    else:
        results = list(map(run_one, labels))
    report(dict(zip(labels, results, strict=True)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("digest")
    parser.add_argument("--jobs", type=int, choices=(1, 2, 4), default=1)
    args = parser.parse_args()
    try:
        trial(args.path, args.digest, args.jobs)
    except Exception:
        print("XB-9f FAIL incomplete evidence", flush=True)
        raise
