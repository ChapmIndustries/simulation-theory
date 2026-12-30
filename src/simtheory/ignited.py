"""Shared RM-10/11/13 initialization, audit and observation conventions."""

from __future__ import annotations

import json
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from typing import Any

from simtheory import mixture_shell as mix
from simtheory import reactive_fast as fast
from simtheory import water_census as wc
from simtheory.contracts import heat_bath as bath
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import SYNCHRONIZED as law
from simtheory.contracts import reactive_subcycle as sub

REG = "5594b1590510d049596cdee714c892a4408d90abe724a19386505ddc5f40a15f"
PLAN = Path("runs/2026-12-29_reactive_md_rm10_REGISTRATION.md")
ORIGINAL = "ad688f9bd5cc48d33325cb6ae5c1e070d2937e868e2e636cb56d706e30b3382b"
BAND = Fraction(1, 10)
LENGTH, STRIDE, RESET = 2048, 16, 64
KB = Fraction(bath.KB_NUM, bath.KB_DEN)
Row = dict[str, Any]


def check(ok: bool, label: str) -> None:
    if not ok:
        raise ValueError(label)


def check_plan() -> None:
    check(sha256(PLAN.read_bytes()).hexdigest() == REG, "broken registration")


def source() -> b.State:
    gas = mix.genesis()
    check(gas.root().hex() == ORIGINAL, "wrong mixture")
    return gas


def census(gas: b.State) -> wc.Counts:
    links = tuple(sorted(fast._Stencil(gas).bonds))
    counts = wc.census(gas.species, links)[0]
    check(wc.balanced(counts, 256, 128), "inventory")
    return counts


def emit(**values: Any) -> None:
    print(json.dumps(values, sort_keys=True, separators=(",", ":")), flush=True)


def initial(case: str, path: Path) -> b.State:
    gas = source()
    if case == "ignited":
        row = json.loads(path.read_bytes())
        check(row["reg"] == REG, "registration")
        hot = b.State(gas.box, gas.species, tuple(map(tuple, row["x"])), tuple(map(tuple, row["p"])), 3072 * 8)
        s = law.State(sub.Subcycle(8, hot), row["ref"], BAND)
        check(s.root() == row["root"], "preparation file")
        gas = replace(gas, x=hot.x)
    elif case != "fresh":
        raise ValueError("case")
    return replace(gas, p=(b.ZERO,) * 384)


def redraw(frame: b.State, j: sub.Vecs, seed: int, elapsed: int, *, kelvin: int = 1500) -> b.State:
    rule = bath.ScheduledLaw(seed=seed, delay=0, period=1, hot=kelvin, cold=kelvin)
    ps: list[b.Vector] = []
    for i, e in enumerate(frame.species):
        draw = bath._draw(rule, elapsed, i, e, b.ZERO)
        if draw is None:
            raise ValueError("missing draw")
        ps.append(draw)
    return replace(frame, p=b.plus(sub.scale(tuple(ps), 16), j, -1))


def temp(kin: int, n: int = 1) -> Fraction:
    return Fraction(2 * kin, 3 * 384 * law.DEN * n) / KB
