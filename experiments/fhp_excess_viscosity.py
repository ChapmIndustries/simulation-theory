"""CC-v1 finite-lag FHP-I test. Run from repo root with PYTHONPATH=src."""

import argparse
import json

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_closure import SMOKE, SMOKE_TICKS
from simtheory.fhp_obs import D

L, MAX = 128, 64
TICKS = 2_000_000
OFFSETS = tuple(range(512))
DOMAIN = "CC-v1/"


def boltzmann():
    return fc.boltzmann(D, MAX)


def vertex():
    return fc.vertex(D, 2)


def prediction():
    return fc.pair_prediction(L, MAX, D)


def seed(i):
    return f"{DOMAIN}{i:04d}".encode("ascii")


def initial(i):
    return fc.initial(seed(i), L, D)


def measure(i):
    ticks = SMOKE_TICKS if i in SMOKE else TICKS
    return i, ticks, fc.measure(seed(i), ticks, MAX, D, L)


def decide(delta, half):
    margin = np.array([0.002, 0.003])
    if np.all(np.abs(delta) + half <= margin):
        return "CONFIRM"
    if np.any(np.abs(delta) - half > margin):
        return "REFUTE"
    return "INCONCLUSIVE"


def analyse(rows, theory, smoke):
    ids = SMOKE if smoke else OFFSETS
    ticks = SMOKE_TICKS if smoke else TICKS
    raw = fc.kernels(rows, ids, ticks, MAX, strict=False)
    b = boltzmann()
    c = raw.mean(axis=1)
    mean = c.mean(axis=0)
    err = np.stack([(c - theory)[:, 3:k+1].sum(axis=1) for k in (16, 64)], axis=1)
    delta = err.mean(axis=0)
    half = 2.26 * err.std(axis=0, ddof=1) / np.sqrt(len(ids))
    gate = bool(np.max(np.abs(raw.mean(axis=0)[:, :3] - b[:3])) <= 0.001)
    verdict = "SMOKE" if smoke else (decide(delta, half) if gate else "INCONCLUSIVE")
    return dict(verdict=verdict, gate=None if smoke else gate, L=L, ticks=ticks, domain=DOMAIN,
                delta=delta.tolist(), half=None if smoke else half.tolist(),
                nu64=float(mean.sum() - 0.125), measured=mean.tolist(),
                boltzmann=b.tolist(), residual=(mean - b).tolist(), pair=theory.tolist(),
                records=[[i, x.tolist()] for i, _, x in rows])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    smoke = parser.parse_args().smoke
    theory = prediction()
    rows = fc.run_jobs(OFFSETS, smoke, seed, measure)
    print(json.dumps(analyse(rows, theory, smoke), allow_nan=False))


if __name__ == "__main__":
    main()
