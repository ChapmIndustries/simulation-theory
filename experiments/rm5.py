"""RM-5. From repository root with PYTHONPATH=src:. Run once per registered key."""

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
from simtheory.contracts import heat_bath as h
from simtheory.contracts import reactive_bend as b

PLAN = Path("runs/2026-12-29_rm5_REGISTRATION.md")
FORECAST = Path("runs/2026-12-29_rm5_forecast.json")
MOVIE = Path("runs/2026-12-29_rm5.json")
PLAN_SHA = "b7a381e1ac6298116294e59d1ccced4b5d52c9be1009d3bb55355c4c05e92627"
FORECAST_SHA = "7bb46ff527d037260749d3a56e63cc76d4521d6098e8214c3997c09777c9b3e5"
GENESIS = "ad688f9bd5cc48d33325cb6ae5c1e070d2937e868e2e636cb56d706e30b3382b"
TICKS = 16384
KEYS = (291229, 291230)
Frame = dict[str, Any]


def quality(c: list[float]) -> bool:
    return (
        len(c) == 8
        and all(isfinite(v) and v >= -1e-6 for v in c)
        and abs(c[0] + 2 * c[2] + c[4] + 2 * c[5] + c[6] - 256) <= 1e-6
        and abs(c[1] + 2 * c[3] + c[4] + c[5] + c[7] - 128) <= 1e-6
    )


def seals() -> tuple[list[float], bool]:
    frozen = FORECAST.read_bytes()
    if sha256(PLAN.read_bytes()).hexdigest() != PLAN_SHA or sha256(frozen).hexdigest() != FORECAST_SHA:
        raise ValueError("broken registration")
    d = json.loads(frozen)
    if tuple(d["labels"]) != mix.LABELS or d["temperature_K"] != 1800:
        raise ValueError("wrong forecast")
    return d["prediction"], (
        quality(d["prediction"]) and quality(d["coarse_prediction"]) and d["max_abs_grid_change"] <= 0.25
    )


def synchronized(gas: b.State, f: b.Evaluation) -> int:
    """Kinetic numerator over 4*DEN."""
    return sum(
        h.FACTOR[e] * sum((2 * a + c) ** 2 for a, c in zip(v, j, strict=True))
        for v, j, e in zip(gas.p, f.kick, gas.species, strict=True)
    )


def temperature(value: int, samples: int = 1) -> Fraction:
    return Fraction(value * h.KB_DEN, 6 * h.DEN * mix.N * h.KB_NUM * samples)


def frame(gas: b.State, f: b.Evaluation) -> Frame:
    xyz = [[b.nearest(a * 1000, b.Q) % 24000 for a in v] for v in gas.x]
    return dict(t=gas.tick, x=xyz, bonds=f.bonds, root=gas.root().hex())


def run(key: int) -> None:
    cpu = process_time()
    prediction, q = seals()
    if key not in KEYS:
        raise ValueError("unregistered key")
    law = replace(h.RM5, seed=key)
    start = h.Ledger(mix.genesis(), law)
    initial = h.joint(start)
    if start.gas.root().hex() != GENESIS or h.momentum(start) != b.ZERO:
        raise ArithmeticError("wrong ignition")
    print("plan", PLAN_SHA, "forecast", FORECAST_SHA, "key", key)
    print("tick", *mix.LABELS, "other_components K_eq gas_eV heat_eV defect_eV hits CPU_s")
    ring: deque[tuple[b.State, b.Evaluation]] = deque(maxlen=129)
    overview: list[Frame] = []
    detail: list[Frame] = []
    focus: tuple[int, ...] = ()
    trace, ledger = sha256(), sha256()
    live: dict[tuple[int, ...], int] = {}
    longest: tuple[int, int, tuple[int, ...]] = (0, 0, ())
    late_common: set[tuple[int, ...]] = set()
    summaries = [[0] * 8 for _ in range(2)]
    kin = [0, 0]
    late_major = component_major = late_residual = winner_frames = 0
    peak = peak_t = wet = first = new_after = episodes = 0
    prev_d = max_defect = abs_path = max_jump = 0
    min_gas = max_gas = initial
    prev = start
    for t, (s, f, gas_e) in enumerate(h.trajectory(start, TICKS)):
        gas = s.gas
        c, water, other = mix.census(gas.species, f.bonds)
        if (
            gas.tick != t or gas.species != start.gas.species or h.momentum(s) != b.ZERO
            or tuple(map(sum, zip(*f.kick, strict=True))) != b.ZERO
            or gas_e + s.heat + s.defect != initial or not mix.balanced(c, 256, 128)
            or (t == 0 and c != (0, 0, 128, 64, 0, 0, 0, 0))
            or (t <= s.law.delay and (s.hits or s.heat or s.recoil != b.ZERO))
        ):
            raise ArithmeticError(f"identity at {t}")
        trace.update(gas.root())
        ledger.update(s.root())
        jump = abs(s.defect - prev_d)
        prev_d = s.defect
        abs_path += jump
        max_jump = max(max_jump, jump)
        max_defect = max(max_defect, abs(s.defect))
        min_gas, max_gas = min(min_gas, gas_e), max(max_gas, gas_e)
        residual = sum(other.values())
        if t % 1024 == 0:
            if gas.energy(f) * h.DEN != gas_e:
                raise ArithmeticError("reference energy disagrees")
            if t:
                h.verify(prev, s)
            print(t, *c, residual, round(float(temperature(synchronized(gas, f))), 4),
                  *(round(v / h.DEN, 10) for v in (gas_e, s.heat, s.defect)),
                  s.hits, round(process_time() - cpu, 3), flush=True)
            overview.append(frame(gas, f))
        if not focus:
            ring.append((gas, f))
            if water:
                first, focus = t, water[0]
                detail = [frame(v, g) for v, g in ring if (t - v.tick) % 16 == 0]
                ring.clear()
        elif t <= first + 128 and (t - first) % 16 == 0:
            detail.append(frame(gas, f))
        fresh = sum(ids not in live for ids in water)
        episodes += fresh
        if t > s.law.delay and not new_after and fresh:
            new_after = t
        live = {ids: live.get(ids, t) for ids in water}
        for ids, since in live.items():
            if t - since + 1 > longest[0]:
                longest = (t - since + 1, since, ids)
        wet += int(bool(water))
        if c[5] > peak:
            peak, peak_t = c[5], t
        if t == s.law.delay:
            print("prefix gas", gas.root().hex(), "gas trace", trace.hexdigest(), flush=True)
        if t > TICKS // 2:
            side = int(t > 3 * TICKS // 4)
            for k, val in enumerate(c):
                summaries[side][k] += val
            kin[side] += synchronized(gas, f)
            late_major += int(c[5] > 64)
            component_major += int(2 * c[5] > sum(c[:6]) + residual)
            winner_frames += int(mix.winner(c) == "H2O")
            late_residual += residual
            if t == TICKS // 2 + 1:
                late_common.update(water)
            else:
                late_common.intersection_update(water)
        prev = s

    if gas.tick != TICKS:
        raise ArithmeticError("incomplete trace")
    n = TICKS // 2
    avg = [(a + z) / n for a, z in zip(*summaries, strict=True)]
    temp = temperature(sum(kin), n)
    deviations = [v - target for v, target in zip(avg, prediction, strict=True)]
    bands = [abs(d) <= w for d, w in zip(deviations, mix.WIDTH, strict=True)]
    gates = dict(Q=q, I=True, E=100 * max_defect <= 96 * h.DEN,
                 T=s.heat > 0 and 1620 <= temp <= 1980, C=all(bands), W=avg[5] > 64 and c[5] > 64)
    for k, row in enumerate(summaries):
        print("half", k + 1, [v / (n // 2) for v in row], "K", float(temperature(kin[k], n // 2)))
    print("late", avg, "K", float(temp), "other components mean", late_residual / n)
    print("delta", deviations, "in band", bands)
    print("end winner", mix.winner(c), "other", dict(sorted(other.items())))
    print("majority frames stock, components, PC wins", late_major, component_major, winner_frames)
    print("first", first, focus, "first new post-bath", new_after, "peak", peak, "at", peak_t, "wet", wet)
    print("episodes", episodes, "longest (frames, first, IDs)", longest, "continuous late", len(late_common))
    print("denominator", h.DEN, "recoil", s.recoil, "gas momentum", gas.momentum())
    for name, v in (("initial", initial), ("final", gas_e), ("heat", s.heat), ("defect", s.defect),
                    ("bath", s.heat + s.defect), ("joint", gas_e + s.heat + s.defect),
                    ("min gas", min_gas), ("max gas", max_gas), ("max |defect|", max_defect),
                    ("max |step defect|", max_jump), ("sum |step defect|", abs_path)):
        print(name, v, v / h.DEN)
    print("final gas", gas.root().hex(), "ledger", s.root().hex())
    print("trace gas", trace.hexdigest(), "ledger", ledger.hexdigest())
    print("gates", gates, "key", key, "PASS" if all(gates.values()) else "FAIL")
    if key == KEYS[0]:
        record = dict(schema="rm-h2o/1", box=24000, unitsPerAngstrom=1000, species=start.gas.species,
                      overview=overview, focus=focus, detail=detail)
        payload = (json.dumps(record, separators=(",", ":")) + "\n").encode("ascii")
        MOVIE.write_bytes(payload)
        print("movie", sha256(payload).hexdigest(), len(payload))
    print("CPU seconds", process_time() - cpu)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("key", type=int, choices=KEYS)
    run(parser.parse_args().key)
