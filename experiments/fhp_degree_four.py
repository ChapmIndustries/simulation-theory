"""CG-v1: fresh-seed test of the degree-four closure at density 1/8, K = 16 only. Run with PYTHONPATH=src.

DRAFT until the registration in runs/2026-12-22_degree_four_REGISTRATION_DRAFT.md is frozen.
--theory recomputes the target (64 x 64, about 3 min and 8 GiB); --smoke runs seeds 9000 and 9001.
Never run --registered before the freeze commit.
"""

import argparse
import json
import os
import time

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_closure import SMOKE, SMOKE_TICKS

IDS = tuple(range(4096))
TICKS = 4_000_000
DOMAIN = "CG-v1/d0125/"
D = 0.125
K = 16
TARGET = 0.063091327066754
DEGREE_THREE = 0.062646073829441
MARGIN = 0.000220
STUDENT = 2.25


def seed(i: int) -> bytes:
    return f"{DOMAIN}{i:04d}".encode("ascii")


def measure(i: int) -> fc.Row:
    ticks = SMOKE_TICKS if i in SMOKE else TICKS
    return i, ticks, fc.measure(seed(i), ticks, 64, D)


def decide(m: float, h: float, gate: bool) -> str:
    if not gate:
        return "INCONCLUSIVE"
    if abs(m) + h <= MARGIN:
        return "CONFIRM"
    if abs(m) - h > MARGIN:
        return "REFUTE"
    return "INCONCLUSIVE"


def analyse(rows: list[fc.Row], smoke: bool) -> dict:
    ids, ticks = (SMOKE, SMOKE_TICKS) if smoke else (IDS, TICKS)
    raw = fc.kernels(rows, ids, ticks, 64)
    mean = raw.mean(axis=0)
    gate = bool(np.max(abs(mean[:, :3] - fc.boltzmann(D, 2))) <= 0.001)
    errors = fc.excess(raw.mean(axis=1), D)[:, 0] - TARGET
    m = float(errors.mean())
    h = float(STUDENT * errors.std(ddof=1) / np.sqrt(len(ids)))
    verdict = "SMOKE" if smoke else decide(m, h, gate)
    return dict(verdict=verdict, gate=None if smoke else gate, ticks=ticks, domain=DOMAIN, density=D, K=K,
                target=TARGET, degree_three=DEGREE_THREE, margin=MARGIN, delta=m, half=None if smoke else h,
                mean=mean.tolist(), records=[[i, x.tolist()] for i, _, x in rows])


def theory() -> None:
    start = time.perf_counter()
    c = fc.quad_prediction(64, K, D)
    value = float((c - fc.boltzmann(D, K))[3:].sum())
    print(json.dumps(dict(E16=value, target=TARGET, diff=value - TARGET, seconds=time.perf_counter() - start)))


def main() -> None:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--theory", action="store_true")
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    args = parser.parse_args()
    if args.theory:
        return theory()
    if args.registered and os.environ.get("CG_V1_FROZEN") != "1":
        raise SystemExit("CG-v1 is a draft; set CG_V1_FROZEN=1 only after the freeze commit")
    rows = fc.run_jobs(IDS, args.smoke, seed, measure)
    print(json.dumps(analyse(rows, args.smoke), allow_nan=False))


if __name__ == "__main__":
    main()
