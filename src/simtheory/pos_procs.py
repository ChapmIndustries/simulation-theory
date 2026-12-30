"""Process harness shared by the settlement and window experiments."""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys

from simtheory import ledger as L
from simtheory import pos_adaptive as A
from simtheory import pos_bench as X
from simtheory import pos_net as N

SRC = "source"
G_ATTACK = 10_000
FEE = 3200
BYTE_PPM = 7812          # price of one byte sent or received: 1/128 credit (one hash block)
CARRY_PPM = 10           # price of keeping one credit reserved for one tick
WINDOW = 8               # claim window in ticks
PPM = 1_000_000
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "experiments", "pos_procs.py"))


class Meter:
    """Counts calls of the ledger hash in this process (every module calls it as ``L.H``)."""

    def __init__(self) -> None:
        self.n = 0
        self.orig = L.H

        def counting(person: bytes, data: bytes) -> bytes:
            self.n += 1
            return self.orig(person, data)

        L.H = counting


def chain_layers(ticks: int):
    """(parent world, parent block hash, tick) for ``ticks`` consecutive ticks of the bench chain."""
    chain = L.Chain.start(X.SEED, X.W, X.H, 1, 4)
    for _ in range(ticks):
        chain.advance()
        yield chain.world, chain.blocks[-1].hash(), chain.blocks[-1].height


def spawn(role: str, **a) -> tuple[subprocess.Popen, list[str]]:
    env = dict(os.environ)
    src = os.path.join(os.path.dirname(os.path.dirname(HERE)), "src")
    env["PYTHONPATH"] = src + os.pathsep + env.get("PYTHONPATH", "")
    p = subprocess.Popen([sys.executable, HERE, "--role", role, json.dumps(a)],
                         stdout=subprocess.PIPE, text=True, env=env)
    assert p.stdout is not None
    line = p.stdout.readline().split()
    if not line:
        raise RuntimeError(f"{role} process did not start")
    return p, line


def height_for(n: int) -> int:
    return max(1, math.ceil(math.log2(n + 1)))


def ci(xs: list[int], z: float = 1.96) -> tuple[float, float, float]:
    n = len(xs)
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0
    half = z * math.sqrt(var / n)
    return m, m - half, m + half


def find_bad_cell(b: X.Bench):
    job = b.new_tick().job(0)
    for c in b.halo:
        w0 = A.Eclipsed(N.TrustingWorker("t"), N.LyingStore(b.parent, c))
        w0.compute(job, b.store)
        if b.bad(w0) == 1:
            return c
    raise AssertionError
