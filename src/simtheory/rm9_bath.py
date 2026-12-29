"""RM-9 deterministic preparatory data. No trajectory or global feedback."""
from __future__ import annotations

import struct
from hashlib import blake2b, sha256
from itertools import product
from pathlib import Path
from random import Random

from simtheory import mixture_shell as mix
from simtheory.contracts import heat_bath2 as h
from simtheory.contracts import reactive_bend as b

PLAN = Path("runs/2026-12-29_rm9_REGISTRATION.md")
PLAN_SHA = "7d60484b6c0fbd00f7c7ddc96718f37e3ff03f46cc6a63c7942a62d81bf21c81"
LAW = h.Law()
BLOCK = 4096


def seal() -> None:
    if sha256(PLAN.read_bytes()).hexdigest() != PLAN_SHA:
        raise ValueError("RM-9 registration mismatch")


def initial(side: str) -> h.Ledger:
    seal()
    s = mix.genesis()
    if side == "R":
        return h.Ledger(s, LAW)
    if side != "P":
        raise ValueError("side")
    rng = Random(mix.SEED)
    sites = list(product(range(2, 24, 4), repeat=3))
    rng.shuffle(sites)
    oxygen = [i for i, el in enumerate(s.species) if el == b.O]
    hydrogen = iter(i for i, el in enumerate(s.species) if el == b.H)
    pos = list(s.x)
    for i, (x, y, z) in zip(oxygen, sites[:128], strict=True):
        pos[i] = x * b.Q, y * b.Q, z * b.Q
        axes = [0, 1, 2]
        rng.shuffle(axes)
        a, c, _ = axes
        first = rng.choice((-1, 1)) * 2549675538
        second = rng.choice((-1, 1)) * 3292951572
        for offset in (second, -second):
            v = list(pos[i])
            v[a] += first
            v[c] += offset
            pos[next(hydrogen)] = v[0], v[1], v[2]
    return h.Ledger(b.State(s.box, s.species, tuple(pos), s.p), LAW)


def mask(t: int) -> tuple[int, ...]:
    """Preselect by the common exogenous gate only. _draw rechecks every hit."""
    if t < LAW.delay:
        return ()
    prefix = struct.pack("<QQ", LAW.seed, t)
    return tuple(i for i, suffix in enumerate(IDS)
                 if blake2b(prefix + suffix, person=b"RA02-hit", digest_size=8).digest()[0] == 0)


IDS = tuple(struct.pack("<Q", i) for i in range(mix.N))


def draw(t: int, i: int, el: int, kick: b.Vector) -> b.Vector:
    v = h._draw(LAW, t, i, el, kick)
    if v is None:
        raise ArithmeticError("spurious gate")
    return v
