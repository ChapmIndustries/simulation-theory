"""Run a sealed RM-7 key from the repository root with PYTHONPATH=src:."""

from __future__ import annotations

import argparse
import json
from collections import deque
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from math import isfinite
from pathlib import Path
from time import process_time
from typing import Any

from simtheory import mixture_shell as mix
from simtheory import water_census as wc
from simtheory.contracts import heat_bath as h
from simtheory.contracts import reactive_bend as b

PLAN = Path("runs/2026-12-29_rm7_REGISTRATION.md")
FORECAST = Path("runs/2026-12-29_rm7_forecast.json")
MOVIE = Path("runs/2026-12-29_rm7.json")
PLAN_SHA = "26d8f7ed2978d358a92d5d95a629f6d8b1fe0d1db9489ce11c63a950a4caadaf"
FORECAST_SHA = "24d0b1cbebf032a001bf1c9f0db4a19a0a6a915562c01929194ee7780e9e3f7b"
GENESIS = "ad688f9bd5cc48d33325cb6ae5c1e070d2937e868e2e636cb56d706e30b3382b"
SWITCH = "9c2bc3db75bc6c07cc6e7723a81df10989ab74fb34f808c22eefd7e6f0eefbe2"
KEYS = (291207, 291208)
WIDTH = (10, 7, 6, 5, 7, 4, 6, 6, 6, 6)
CAP, FIRST, STRIDE, GROUP = 147456, 49152, 8192, 4096
WINDOW = 4 * GROUP
Frame = dict[str, Any]


def quality(c: list[float]) -> bool:
    return (
        len(c) == 10 and all(isfinite(v) and v >= -1e-8 for v in c)
        and abs(c[0] + 2*c[2] + c[4] + 2*c[5] + c[6] + 2*c[7] + c[8] - 256) <= 1e-8
        and abs(c[1] + 2*c[3] + c[4] + c[5] + 2*c[6] + 2*c[7] + c[9] - 128) <= 1e-8
    )


def seals() -> tuple[list[float], bool]:
    data = FORECAST.read_bytes()
    if sha256(PLAN.read_bytes()).hexdigest() != PLAN_SHA or sha256(data).hexdigest() != FORECAST_SHA:
        raise ValueError("broken registration")
    d = json.loads(data)
    if (tuple(d["labels"]) != wc.LABELS or d["temperature_K"] != 1500
            or d["volume_A3"] != 24**3 or d["atoms_H_O"] != [256, 128]):
        raise ValueError("forecast domain")
    return d["prediction"], (
        quality(d["prediction"]) and quality(d["coarse_prediction"]) and d["positive_finite_volumes"]
        and d["max_abs_grid_change"] <= 0.25
    )


def kinetic(gas: b.State, f: b.Evaluation) -> int:
    """Synchronized kinetic numerator over 4 DEN."""
    return sum(
        h.FACTOR[e] * ((2*p[0]+j[0])**2 + (2*p[1]+j[1])**2 + (2*p[2]+j[2])**2)
        for e, p, j in zip(gas.species, gas.p, f.kick, strict=True)
    )


def temperature(k: int, count: int = 1) -> Fraction:
    return Fraction(k * h.KB_DEN, 6 * h.DEN * mix.N * h.KB_NUM * count)


def frame(gas: b.State, f: b.Evaluation) -> Frame:
    xyz = [[b.nearest(a * 1000, b.Q) % 24000 for a in v] for v in gas.x]
    return dict(t=gas.tick, x=xyz, bonds=f.bonds, root=gas.root().hex())


def quarters(rows: deque[tuple[int, ...]]) -> list[list[int]]:
    """Contiguous sums. Each sample includes all ten counts then kinetic, majority flags and residual count."""
    if len(rows) != WINDOW:
        raise ValueError("window length")
    seq = list(rows)
    return [list(map(sum, zip(*seq[i:i + GROUP], strict=True))) for i in range(0, WINDOW, GROUP)]


def flat(sums: list[int]) -> bool:
    return len(sums) == 4 and max(sums) - min(sums) <= 2 * GROUP and abs(sums[0] - sums[-1]) <= GROUP


def majority(water_sum: int, end: int) -> bool:
    return water_sum > 64 * WINDOW and end > 64


def run(key: int) -> None:
    cpu = process_time()
    prediction, q = seals()
    if key not in KEYS:
        raise ValueError("unregistered key")
    law = replace(h.RM7, seed=key)
    start = h.Ledger(mix.genesis(), law)
    initial = h.joint(start)
    if start.gas.root().hex() != GENESIS or h.momentum(start) != b.ZERO:
        raise ArithmeticError("wrong ignition")
    print("plan", PLAN_SHA, "forecast", FORECAST_SHA, "key", key, "Q", q)
    print("tick", *wc.LABELS, "residual_components T_next_K T_gas_K gas_eV heat_eV defect_eV hits CPU_s")
    window: deque[tuple[int, ...]] = deque(maxlen=WINDOW)
    ring: deque[tuple[b.State, b.Evaluation]] = deque(maxlen=129)
    overview: list[Frame] = []
    detail: list[Frame] = []
    focus: tuple[int, ...] = ()
    trace, ledger = sha256(), sha256()
    previous = start
    max_defect = path = max_jump = 0
    first = peak = peak_t = all_major = 0
    plateau = last_flat = resource = False
    for t, (s, f, value) in enumerate(h.trajectory(start, CAP)):
        gas = s.gas
        c, waters, other = wc.census(gas.species, f.bonds)
        root = gas.root()
        if (
            gas.tick != t or gas.species != start.gas.species or h.momentum(s) != b.ZERO
            or tuple(map(sum, zip(*f.kick, strict=True))) != b.ZERO
            or value + s.heat + s.defect != initial or not wc.balanced(c, 256, 128)
            or (t == 0 and c != (0, 0, 128, 64, 0, 0, 0, 0, 0, 0))
            or (t <= s.law.delay and (s.hits or s.heat or s.recoil != b.ZERO))
            or (t == 4096 and root.hex() != SWITCH)
        ):
            raise ArithmeticError(f"identity at {t}")
        trace.update(root)
        ledger.update(s.root())
        jump = abs(s.defect - previous.defect)
        path += jump
        max_jump = max(jump, max_jump)
        max_defect = max(abs(s.defect), max_defect)
        residual = sum(other.values())
        k = kinetic(gas, f)
        window.append((*c, k, int(c[5] > 64), int(2*c[5] > sum(c[:8]) + residual), residual))
        all_major += int(c[5] > 64)
        if c[5] > peak:
            peak, peak_t = c[5], t
        if not focus:
            ring.append((gas, f))
            if waters:
                first, focus = t, min(waters)
                detail = [frame(v, g) for v, g in ring if (t - v.tick) % 16 == 0]
                ring.clear()
        elif t <= first + 128 and (t - first) % 16 == 0:
            detail.append(frame(gas, f))
        if t >= FIRST and (t - FIRST) % STRIDE == 0:
            totals = [part[2] for part in quarters(window)]
            check = flat(totals)
            plateau = check and last_flat
            last_flat = check
            print("check", t, "H2 sums", totals, "means", [v / GROUP for v in totals],
                  "flat", check, "plateau", plateau)
        resource = t % 1024 == 0 and process_time() - cpu >= 4700
        if t % GROUP == 0 or resource:
            if gas.energy(f) * h.DEN != value:
                raise ArithmeticError("Fraction energy mismatch")
            if t:
                h.verify(previous, s)
            print(t, *c, residual, law.target(t), round(float(temperature(k)), 4),
                  *(round(v / h.DEN, 10) for v in (value, s.heat, s.defect)),
                  s.hits, round(process_time() - cpu, 3), flush=True)
            overview.append(frame(gas, f))
            if t == 4096:
                print("prefix gas", root.hex(), "gas trace", trace.hexdigest(), flush=True)
        previous = s
        if plateau or resource:
            break

    complete = plateau or t == CAP
    print("stop", t, "plateau", plateau, "cap", t == CAP, "resource", resource)
    print("end", *c, "other", dict(sorted(other.items())))
    print("first", first, focus, "peak", peak, "at", peak_t, "all majority frames", all_major)
    print("denominator", h.DEN, "recoil", s.recoil, "gas momentum", gas.momentum())
    for name, v in (("initial", initial), ("final", value), ("heat", s.heat), ("defect", s.defect),
                    ("bath", s.heat + s.defect), ("joint", value + s.heat + s.defect),
                    ("max |defect|", max_defect), ("max |step defect|", max_jump), ("sum |step defect|", path)):
        print(name, v, v / h.DEN)
    print("final gas", root.hex(), "ledger", s.root().hex())
    print("trace gas", trace.hexdigest(), "ledger", ledger.hexdigest())
    gates = dict(Q=q, I=complete, E=100 * max_defect <= 96 * h.DEN, P=plateau, T=False, C=False, W=False)
    if t >= s.law.delay + law.ramp + WINDOW:
        parts = quarters(window)
        for i, row in enumerate(parts):
            print("quarter", i+1, [x / GROUP for x in row[:10]], "K", float(temperature(row[10], GROUP)))
        total = list(map(sum, zip(*parts, strict=True)))
        avg = [x / WINDOW for x in total[:10]]
        temp = temperature(total[10], WINDOW)
        delta = [x - y for x, y in zip(avg, prediction, strict=True)]
        bands = [abs(x) <= y for x, y in zip(delta, WIDTH, strict=True)]
        print("window", t-WINDOW+1, t, "sums", total)
        print("late", avg, "K", float(temp), "other components mean", total[13] / WINDOW)
        print("delta", delta, "in band", bands)
        print("late fractions stock, components", total[11] / WINDOW, total[12] / WINDOW)
        gates.update(T=s.heat > 0 and 1350 <= temp <= 1650, C=all(bands), W=majority(total[5], c[5]))
    print("gates", gates, "key", key, "PASS" if all(gates.values()) else "FAIL")
    if key == KEYS[0]:
        record = dict(schema="rm-h2o/1", box=24000, unitsPerAngstrom=1000, species=start.gas.species,
                      overview=overview, focus=focus, detail=detail)
        payload = (json.dumps(record, separators=(",", ":")) + "\n").encode("ascii")
        wc.validate_movie(json.loads(payload))
        MOVIE.write_bytes(payload)
        print("movie", sha256(payload).hexdigest(), len(payload), len(overview), len(detail))
    print("CPU seconds", process_time() - cpu)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("key", type=int, choices=KEYS)
    run(parser.parse_args().key)
