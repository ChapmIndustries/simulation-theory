"""FA degree <= 3 projection and CE-v1. Run with PYTHONPATH=src."""

import argparse
import json

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_closure import SMOKE, SMOKE_TICKS
from simtheory.fhp_obs import D

IDS = tuple(range(4096))
TICKS = 4_000_000
DOMAIN = "CE-v1/"
TARGET = np.array([0.020450990442736, 0.033830702601149])
MARGIN = np.array([0.00017, 0.00038])


def vertex():
    return fc.vertex(D, 3)


def prediction(L=64, lag=64):
    return fc.triplet_prediction(L, lag, D)


def excess(c):
    return fc.excess(c, D)


def check():
    b = fc.direct(4, 16, D, 20261221)
    return dict(mean=b.mean(axis=0).tolist(), se=(b.std(axis=0, ddof=1) / 8).tolist(),
                pair=fc.pair_prediction(4, 16, D).tolist(), triplet=prediction(4, 16).tolist())


def seed(i):
    return f"{DOMAIN}{i:04d}".encode("ascii")


def measure(i):
    ticks = SMOKE_TICKS if i in SMOKE else TICKS
    return i, ticks, fc.measure(seed(i), ticks, 64, D)


def analyse(rows, smoke):
    return fc.joint_report(rows, smoke, IDS, TICKS, D, TARGET, MARGIN, DOMAIN)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("theory", "check", "smoke", "registered"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    if args.theory:
        c = prediction()
        p = fc.pair_prediction(64, 64, D)
        report = dict(pair=p.tolist(), triplet=c.tolist(), correction=(c-p).tolist(),
                      excess=excess(c).tolist(), nu=(c.cumsum() - 0.125).tolist())
    elif args.check:
        report = check()
    else:
        rows = fc.run_jobs(IDS, args.smoke, seed, measure)
        report = analyse(rows, args.smoke)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
