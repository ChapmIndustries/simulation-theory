"""DB finite-box predictions and CD-v1 late shear contrast. PYTHONPATH=src."""

import argparse
import json

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_closure import SMOKE, SMOKE_TICKS
from simtheory.fhp_obs import D

IDS = tuple(range(4096))
TICKS = 4_000_000
DOMAIN = "CD-v1/"
TARGET = 0.000502275507452
MARGIN = 0.000150


def prediction(L, lag=1024):
    return fc.pair_prediction(L, lag, D)


def returns():
    return fc.returns(D)


def contrast(c):
    return fc.contrast(c)


def seed(i):
    return f"{DOMAIN}{i:04d}".encode("ascii")


def measure(i):
    ticks = SMOKE_TICKS if i in SMOKE else TICKS
    return i, ticks, fc.measure(seed(i), ticks, 256, D)


def analyse(rows, smoke):
    ids, ticks = (SMOKE, SMOKE_TICKS) if smoke else (IDS, TICKS)
    raw = fc.kernels(rows, ids, ticks, 256)
    mean = raw.mean(axis=0)
    gate = bool(np.max(abs(mean[:, :3] - fc.boltzmann(D, 2))) <= 0.001)
    errors = contrast(raw.mean(axis=1)) - TARGET
    m = float(errors.mean())
    h = float(1.97 * errors.std(ddof=1) / np.sqrt(len(ids)))
    verdict = "SMOKE" if smoke else "INCONCLUSIVE"
    if gate and not smoke:
        if abs(m) + h <= MARGIN:
            verdict = "CONFIRM"
        elif abs(m) - h > MARGIN:
            verdict = "REFUTE"
    return dict(verdict=verdict, gate=None if smoke else gate, ticks=ticks, domain=DOMAIN,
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
            d = c - fc.boltzmann(D, len(c) - 1)
            report[str(L)] = dict(residual=d.tolist(), excess=d.cumsum().tolist(),
                                  nu=(c.cumsum() - 0.125).tolist(), contrast=float(contrast(c)))
    else:
        rows = fc.run_jobs(IDS, args.smoke, seed, measure)
        report = analyse(rows, args.smoke)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
