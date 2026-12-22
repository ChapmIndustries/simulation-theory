"""GB theory and CF-v1 second-density test. Run with PYTHONPATH=src."""

import argparse
import json
import time
from dataclasses import dataclass
from typing import Final

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_closure import SMOKE, SMOKE_TICKS

IDS = tuple(range(4096))
TICKS = 4_000_000
DOMAIN = "CF-v1/"
D: Final = 0.125
TARGET = np.array([0.062646073829441, 0.205567180148864])
MARGIN = np.array([0.0025, 0.0075])


@dataclass(frozen=True)
class Model:
    d: float

    def pair(self, L, lag):
        return fc.pair_prediction(L, lag, self.d)

    def prediction(self, L=64, lag=64):
        return fc.triplet_prediction(L, lag, self.d)

    def vertex(self):
        return fc.vertex(self.d, 3)

    def boltzmann(self):
        return fc.boltzmann(self.d, 64)


def model(d=0.25):
    if d not in (0.125, 0.25, 0.375):
        raise ValueError("density")
    return Model(d)


def theory(d):
    m = model(d)
    b = m.boltzmann()
    print(d, b[1] * 4, 0.25 / (1 - 4*b[1]) - 0.125)
    for f in (m.pair, m.prediction):
        start = time.perf_counter()
        c = f(64, 64)
        print(f.__name__, fc.excess(c, d).tolist(), time.perf_counter()-start)


def seed(i):
    return f"{DOMAIN}{i:04d}".encode("ascii")


def measure(i):
    ticks = SMOKE_TICKS if i in SMOKE else TICKS
    return i, ticks, fc.measure(seed(i), ticks, 64, D)


def analyse(rows, smoke):
    report = fc.joint_report(rows, smoke, IDS, TICKS, D, TARGET, MARGIN, DOMAIN)
    return dict(report, density=D)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--theory", type=float, choices=(.125, .25, .375))
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    args = parser.parse_args()
    if args.theory is not None:
        return theory(args.theory)
    rows = fc.run_jobs(IDS, args.smoke, seed, measure)
    report = analyse(rows, args.smoke)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
