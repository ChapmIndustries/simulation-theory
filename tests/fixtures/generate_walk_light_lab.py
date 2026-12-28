"""Produce the four driven XB-5 histories and an independent display oracle for Explorer 13."""

import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import chain
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory import walk_light_xb5 as xb
from simtheory.contracts.walk_light import FULL, Light
from simtheory.contracts.walk_waves import require

PLAN = ROOT / "runs/2026-12-26_explorer_lesson13_REGISTRATION.md"
DIGEST = "9ad75fb167dfa5228141a4026745794a04267ecbf5bf949722c5913b233f0087"
OUT = HERE / "walk_light_lab.json"
TICKS = (0, 1, 2, 4)
SITES = (0, 1, 4, 12, 23)
W, T = 24, 128
JOBS = ((2, False), (2, True), (3, False), (3, True))
# Driven rows from runs/2026-12-26_walk_light5.md. Each digest binds
# genesis through tick 128 in order, exactly as in the XB-5 runner. The
# first CE build matched these with separate experiment and fixture
# launches. Pinning them saves a second full simulation on every check.
REFERENCE = {
    (2, False): (
        "410e1d58ff72ef31275b411816f85510cc63bd6b946f135df8f02304cd9060f3",
        "2 length 0.111179189 0.078539816 6.421263586 6.421392044 0.000020005 0.000019219 0.815480033 1 PASS",
    ),
    (2, True): (
        "f96081a06f40fc08fff6b16f120121f3ac96e8d58975147b4b282ef5541b5b0c",
        "2 k 0.111179189 0.349065850 0.463518461 0.463521877 0.000007369 0.000844426 0.142622437 1 PASS",
    ),
    (3, False): (
        "6d279a005c71e74f4a2d0a13e0c888e1112b4a75285634000b4e3e54ee727c82",
        "3 length 0.167539123 0.078539816 3.459932114 3.460167590 0.000068058 0.000191842 0.540544175 1 PASS",
    ),
    (3, True): (
        "21d3e450e5846c90a6f6eb851ce56abd8a775fded924cb0be800f4ee1fa429fd",
        "3 k 0.167539123 0.349065850 0.421518142 0.421582719 0.000153199 0.002372332 0.057912435 1 PASS",
    ),
}


def compact(value: object) -> bytes:
    return json.dumps(value, separators=(",", ":")).encode("ascii") + b"\n"


def site(grid: Light, r: int) -> list[str]:
    words = grid.e[r][0], grid.v[r][0], grid.j[r][0], grid.b[r], *chain.from_iterable(grid.psi[r].psi)
    return [format(v, "x") for v in words]


def strings(data: xb.History) -> list[list[str]]:
    return [list(map(str, row)) for row in data]


def history(job: tuple[int, bool]) -> dict:
    s, upper = job
    expected, published = REFERENCE[job]
    grid = xb.launch(s, W, 0, FULL)
    roots = hashlib.sha256()
    rows, sources, digests = [], [], []
    snapshots: list[list[int | str]] = []
    for t in range(T + 1):
        if t:
            drive = xb.sheets(t, upper)
            require(len(drive) == W and all(x == -y for x, y in drive), "source polarization")
            sources.append([x for x, _ in drive])
            grid = grid.step(drive)
        require(grid.t == t and len(grid.e) == W, f"Clock or geometry {job} {t}")
        rows.append(xb.read(grid))
        roots.update(grid.state_root())
        if t in TICKS:
            snapshots.extend([t, r, format(grid.B, "x"), *site(grid, r)] for r in SITES)
        if t in (*TICKS, 16, T):
            words = [format(grid.B, "x")]
            for r in range(W):
                words.extend(site(grid, r))
            digests.append([t, hashlib.sha256(compact(words)).hexdigest()])
    require(roots.hexdigest() == expected, f"XB-5 roots {job}")

    # Fit t=1..128 only. Keep the two smoothed quadratures at full Q80
    # precision. t=0 in the fitted series is an extrapolation to the origin.
    channels = xb.extract(tuple(rows[1:]), s, upper)
    rate, loss, ratio, shape = xb.spatial_fit(channels, upper)
    pred = xb.cutoff(s, upper)
    omega, wp = xb.div(xb.PI, 9 if upper else 40), xb.plasma(s)
    require(omega > wp if upper else omega < wp, "drive relative to cutoff")
    require(shape and 2500 * loss <= xb.Q and 50 * abs(rate - pred) <= (pred if upper else rate), "profile")

    def observable(x: int) -> int:
        return x if upper else xb.div(isqrt(xb.Q * xb.Q // 2) * xb.Q, x)

    trig = tuple((xb.cos(t * omega), xb.sin(t * omega)) for t in range(T + 1))
    pairs = tuple(zip(*channels, strict=True))
    raw = [[xb.div(x, 1 << 56) for x in row] for row in rows]
    response = [[xb.div(a * c + b * d, 1 << 136) for a, b in pairs] for c, d in trig]
    amplitude = [isqrt(a * a + b * b) >> 56 for a, b in pairs]
    for row in chain(sources, raw, response, (amplitude,)):
        require(len(row) == W and all(abs(v) < 1 << 53 for v in row), "unsafe chart or source integer")
    case = {
        "s": s,
        "upper": upper,
        "source": sources,
        "raw": raw,
        "channels": strings(channels),
        "trig": strings(trig),
        "wp": xb.fmt(wp),
        "omega": xb.fmt(omega),
        "measured": xb.fmt(observable(rate)),
        "ratio": xb.fmt(ratio),
        "predicted": xb.fmt(observable(pred)),
        "response": response,
        "amplitude": amplitude,
        "rootsSha256": roots.hexdigest(),
        "q80": strings(tuple(rows)),
        "snapshots": snapshots,
        "digests": digests,
    }
    if upper:
        a, b = channels
        forward = sum(a[r] * b[r + 1] - b[r] * a[r + 1] for r in range(10, 18)) > 0
        case["forward"] = forward
        require(forward and 4 * ratio < xb.Q, "direction and amplitude ratio")
    else:
        require(amplitude[6] > amplitude[12] > 0, "attenuation")
    ref = pred if upper else rate
    error = xb.div(abs(rate - pred) * xb.Q, ref)
    name = "k" if upper else "length"
    readout = (
        f"{s} {name} {case['wp']} {case['omega']} {case['predicted']} {case['measured']} "
        f"{xb.fmt(error)} {xb.fmt(isqrt(loss * xb.Q))} {case['ratio']} {int(shape)} PASS"
    )
    require(readout == published, f"XB-5 readout {job}")
    return case


def build() -> bytes:
    require(hashlib.sha256(PLAN.read_bytes()).hexdigest() == DIGEST, "Lesson 13 registration mismatch")
    xb.freeze()
    require(xb.DRIVEN == JOBS and xb.Q == 1 << 80, "driven matrix or precision")
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        cases = list(pool.map(history, JOBS))
    for c in cases:
        print(f"s={c['s']} omega={c['omega']} fit={c['measured']} ratio={c['ratio']} roots_sha256={c['rootsSha256']}")
    a, b = (c["amplitude"] for c in cases[::2])
    require(a[12] * b[6] > b[12] * a[6], "denser slow response should fade more")
    return compact({"ticks": T, "width": W, "cases": cases})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="reject stale or missing data without writing")
    args = parser.parse_args()
    data = build()
    if args.check:
        if not OUT.is_file() or OUT.read_bytes() != data:
            parser.error(f"Missing or stale {OUT.name}")
    else:
        OUT.write_bytes(data)
    print(f"PASS {OUT.name}  {len(data)} bytes  SHA-256 {hashlib.sha256(data).hexdigest()}")
