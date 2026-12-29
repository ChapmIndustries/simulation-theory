"""PC experiment runner. Run from repository root with PYTHONPATH=src:."""

from __future__ import annotations

import argparse
import json
import platform
from collections import deque
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import lcm
from pathlib import Path
from random import Random
from statistics import median
from time import process_time

from simtheory import mixture_shell as mix
from simtheory import reactive_fast as fast
from simtheory.contracts import reactive_bend as m

PLAN = Path("runs/2026-12-28_rm_h2o_REGISTRATION.md")
SEAL = Path("runs/2026-12-28_rm_h2o_forecast.json")
MOVIE = Path("runs/2026-12-28_rm_h2o.json")
PLAN_SHA = "d78c3a22a77140e4781b43fa9fb820cf4655457f8ee39504eab74828a2f3bb6c"
FORECAST_SHA = "bb116cbc3fe9a6709154ea18315b5d563dfa24c5310efbf4da1be9f31d8b1c5f"
TICKS = 16384
M = lcm(*m.MASS)


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def benchmark_state(n: int) -> m.State:
    """Near-equilibrium dimers at separated shuffled cubic sites with thermal motion."""
    side = {32: 3, 128: 4, 512: 7}[n]
    rng = Random(10000+n)
    sites = list(product(range(2, 4*side, 4), repeat=3))
    rng.shuffle(sites)
    sp: list[int] = []
    positions: list[m.Vector] = []
    p: list[m.Vector] = []
    for k, (x, y, z) in enumerate(sites[:n//2]):
        el = int(k%3 == 2)
        r = m.nearest((120752 if el else 74144)*m.Q, 100000)
        for sign in (-1, 1):
            sp.append(el)
            # Unit direction (2,3,6)/7 exercises all three components.
            positions.append((x*m.Q+sign*(r//7), y*m.Q+sign*(3*r//14), z*m.Q+sign*(3*r//7)))
            a, b, c = (rng.randint(-30000000000, 30000000000) for _ in range(3))
            p.append((a, b, c))
    return m.State(4*side*m.Q, tuple(sp), tuple(positions), tuple(p))


def benchmark() -> None:
    cpu = platform.processor()
    info = Path("/proc/cpuinfo")
    if info.is_file():
        cpu = next((line.split(":", 1)[1].strip() for line in info.read_text().splitlines()
                    if line.startswith("model name")), cpu)
    print(cpu, platform.python_version(), "process_time seconds")
    for n in (32, 128, 512):
        start = benchmark_state(n)
        warm = fast.step(start)
        if warm.root() != start.step().root():
            raise ArithmeticError("warm up")
        times: list[list[float]] = [[], []]
        count = 5
        for batch in range(3):
            roots: list[list[bytes]] = [[], []]
            for which in (batch%2, 1-batch%2):
                evolve = (m.State.step, fast.step)[which]
                state = warm
                saved: list[m.State] = []
                t = process_time()
                for _ in range(count):
                    state = evolve(state)
                    saved.append(state)
                times[which].append(process_time()-t)
                roots[which] = [v.root() for v in saved]
            if roots[0] != roots[1]:
                raise ArithmeticError("timing mismatch")
        ref, opt = (count/median(samples) for samples in times)
        print(n, "5 steps x 3", times, "ticks/s", ref, opt, "ratio", opt/ref,
              "final", roots[0][-1].hex(), flush=True)


def frame(s: m.State, f: m.Evaluation) -> dict:
    # Quantize only this visual copy. A value rounding to L wraps to zero.
    return dict(t=s.tick, x=[[m.nearest(v*1000, m.Q) % 24000 for v in xyz] for xyz in s.x],
                bonds=f.bonds, root=s.root().hex())


def cross(s: m.State, f: m.Evaluation) -> Fraction:
    k = 0
    for p, j, el in zip(s.p, f.kick, s.species):
        k += (m.dot(p, p)+m.dot(p, j))*(M//m.MASS[el])
    return Fraction(4*M*f.potential+k, 4*M*m.U)


def increment(s: m.State, f: m.Evaluation, g: m.Evaluation, de: Fraction) -> bool:
    work = sum(m.dot(p, a)*(M//m.MASS[el]) + m.dot(p, b)*(M//m.MASS[el])
               for el, p, a, b in zip(s.species, s.p, f.kick, g.kick))
    return de*(4*M*m.U) == 4*M*(g.potential-f.potential)+work


def run() -> None:
    cpu = process_time()
    if digest(SEAL) != FORECAST_SHA:
        raise ValueError("forecast changed")
    predicted = json.loads(SEAL.read_bytes())
    start = s = mix.genesis()
    if start.root().hex() != predicted["genesis"]:
        raise ValueError("wrong genesis")
    e0 = Fraction(predicted["E0"])
    identity = abs(e0-120) <= Fraction(1, 10**6)
    ring: deque[tuple[m.State, m.Evaluation]] = deque(maxlen=129)
    overview: list[dict] = []
    detail: list[dict] = []
    focus: tuple[int, ...] = ()
    energies: list[Fraction] = []
    late = [0]*8
    peak = first = wet = episodes = peak_tick = 0
    longest: tuple[int, int, tuple[int, ...]] = (0, 0, ())
    starts: dict[tuple[int, ...], int] = {}
    bound_max = Fraction()
    prev: m.Evaluation | None = None
    undo_root = b""
    trace = sha256()
    print("registration", digest(PLAN), "forecast", digest(SEAL), flush=True)
    print("tick", *mix.LABELS, "E(eV) CPU(s)")
    for t in range(TICKS+1):
        f = fast.forces(s)
        c, waters, other = mix.census(s.species, f.bonds)
        e = cross(s, f)
        trace.update(s.root())
        ok = (s.tick == t and s.species == start.species and s.momentum() == m.ZERO
              and tuple(map(sum, zip(*f.kick))) == m.ZERO and mix.balanced(c, 256, 128))
        if prev is None:
            ok &= e == e0 and c == (0, 0, 128, 64, 0, 0, 0, 0)
        else:
            de = e - energies[-1]
            limit = m.error_bound(s.species, s.p, prev, f)
            bound_max = max(bound_max, limit)
            ok &= abs(de) <= limit and increment(s, prev, f, de)
        if not ok and identity:
            print("first identity miss", t)
        identity &= ok
        energies.append(e)
        if t == TICKS-64:
            undo_root = s.root()
        if t > TICKS//2:
            late = [a+b for a, b in zip(late, c)]
        if t % 1024 == 0:
            identity &= e == s.energy(f)
            print(t, *c, f"{float(e):.10f}", round(process_time()-cpu, 3), flush=True)
            overview.append(frame(s, f))
        if not focus:
            ring.append((s, f))
            if waters:
                first, focus = t, waters[0]
                detail = [frame(v, g) for v, g in ring if (t-v.tick)%16 == 0]
                ring.clear()
        elif t <= first+128 and (t-first)%16 == 0:
            detail.append(frame(s, f))
        episodes += sum(ids not in starts for ids in waters)
        starts = {ids: starts.get(ids, t) for ids in waters}
        for ids, since in starts.items():
            if t-since+1 > longest[0]:
                longest = (t-since+1, since, ids)
        wet += int(bool(waters))
        if c[5] > peak:
            peak, peak_tick = c[5], t
        prev = f
        if t < TICKS:
            s = s._advance(f)
    end = s
    for _ in range(64):
        s = fast.unstep(s)
    identity &= s.root() == undo_root
    avg = [x/8192 for x in late]
    winner = mix.winner(c)
    span = max(energies)-min(energies)
    departure = max(abs(e-e0) for e in energies)
    shift = (sum(energies[-4096:], Fraction())-sum(energies[1:4097], Fraction()))/4096
    gates = dict(P=predicted["P"], W=winner != "tie" and winner == predicted["winner"],
                 C=all(lo <= x <= hi for (lo, hi), x in zip(predicted["bands"], avg)), I=identity,
                 E=span <= Fraction(192, 100) and departure <= Fraction(96, 100)
                 and abs(shift) <= Fraction(384, 1000))
    print("late", avg, "endpoint winner", winner, "other", dict(sorted(other.items())))
    print("first water", first, focus, "peak", peak, "at", peak_tick, "wet ticks", wet,
          "episodes", episodes, "longest (frames, start, IDs)", longest)
    for name, val in (("E0", e0), ("Eend", energies[-1]), ("min", min(energies)), ("max", max(energies)),
                      ("span", span), ("departure", departure), ("shift", shift), ("max bound", bound_max)):
        print(name, val, float(val))
    print("min and max ticks", energies.index(min(energies)), energies.index(max(energies)))
    print("end", end.root().hex(), "SHA256(all binary roots)", trace.hexdigest(), "undo", s.root().hex())
    print("gates", gates, "RM-H2O", "PASS" if all(gates.values()) else "FAIL")
    record = dict(schema="rm-h2o/1", box=24000, unitsPerAngstrom=1000, species=start.species,
                  overview=overview, focus=focus, detail=detail)
    MOVIE.write_bytes((json.dumps(record, separators=(",", ":"))+"\n").encode())
    print("movie", digest(MOVIE), MOVIE.stat().st_size, "CPU seconds", process_time()-cpu)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("benchmark", "run"))
    if digest(PLAN) != PLAN_SHA:
        raise ValueError("plan changed")
    if parser.parse_args().action == "benchmark":
        benchmark()
    else:
        run()
