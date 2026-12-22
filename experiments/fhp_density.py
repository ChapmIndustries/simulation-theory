"""GB theory and CF runner. Leave the CE module untouched."""
import argparse
import json
import os
import time
from types import FunctionType, SimpleNamespace

import numpy as np

import fhp_triplet_closure as fa

cc = fa.cc


def bind(f, **kw):
    return FunctionType(f.__code__, dict(f.__globals__, **kw), f.__name__, f.__defaults__)


def model(d=0.25):
    if d not in (0.125, 0.25, 0.375):
        raise ValueError("density")
    private = SimpleNamespace(**dict(vars(cc), D=d))
    vertex = bind(fa.vertex, cc=private)

    def pair(L, lag):
        return bind(cc.prediction, L=L, MAX=lag, vertex=bind(cc.vertex, D=d))()

    return SimpleNamespace(pair=pair, prediction=bind(fa.prediction, vertex=vertex),
                           vertex=vertex, boltzmann=bind(cc.boltzmann, D=d))


def theory(d):
    m = model(d)
    b = m.boltzmann()
    print(d, b[1] * 4, 0.25 / (1 - 4*b[1]) - 0.125)
    for f in (m.pair, m.prediction):
        start = time.perf_counter()
        c = f(64, 64)
        print(f.__name__, (c-b)[3:].cumsum()[[13, 61]].tolist(), time.perf_counter()-start)


D = 0.125
TARGET = np.array([0.062646073829441, 0.205567180148864])
MARGIN = np.array([0.0025, 0.0075])


def seed(i):
    return f"CF-v1/{i:04d}".encode("ascii")


def measure(i):
    ticks = 100_000 if i in cc.SMOKE else fa.db.TICKS
    rng = cc.rng_for(seed(i), 64, "-", "stress")
    cells = cc.sample(rng, [np.full((64, 64), D)] * 6)
    sums, _, counts = cc.box.acf_sums(cells, cc.gk.key_for(seed(i), "run"), ticks, 64)
    if (counts.sum(), *(counts @ fa.E)) != cc.gk.totals(cells):
        raise RuntimeError("conservation failure")
    return i, ticks, cc.box.kernels_from_sums(sums, ticks, 4096) * (cc.gk.CHI/(3*D*(1-D)))


def analyse(rows, smoke):
    context = SimpleNamespace(SMOKE=cc.SMOKE, boltzmann=model(D).boltzmann)
    judge = bind(fa.analyse, cc=context, excess=bind(fa.excess, cc=context),
                 TARGET=TARGET, MARGIN=MARGIN)
    return dict(judge(rows, smoke), domain="CF-v1/", density=D)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--theory", type=float, choices=(.125, .25, .375))
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    args = parser.parse_args()
    if args.theory is not None:
        return theory(args.theory)
    keys = [cc.gk.key_for(seed(i), "run") for i in fa.IDS + cc.SMOKE]
    if len(set(keys)) != len(keys):
        raise RuntimeError("duplicate run key")
    os.environ.pop("ST_FHP_KERNEL_BITS", None)
    cc.box.kernel()
    ids = cc.SMOKE if args.smoke else fa.IDS
    with fa.Pool(min(4, len(ids))) as pool:
        report = analyse(pool.map(measure, ids, chunksize=1), args.smoke)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
