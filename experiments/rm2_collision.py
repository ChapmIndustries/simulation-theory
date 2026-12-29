"""Exploratory replay. Run with PYTHONPATH=src:. from repository root."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path

from experiments import reactive_md_rm2 as rm
from simtheory.contracts import reactive_bend as m

PLAN = "6b1d8cf7884ada281618ba2c549f59426bb407e8232f3f3587907bdeea4c52e7"
HOT_ROOT = "ca59eea7af40a7bc0f8354bf07767ac2321c63a14ad7ce3de4bdd0a3cdbe6a81"


def synced(f, v, n):
    # v in units 1/(2n) of the original momentum
    return (f.potential + Fraction(sum(m.dot(a, a) for a in v), 16*n*n*m.MASS[0]))/m.U


def replay(s, n):
    f = s.forces()
    v = tuple(tuple(n*(2*p+j) for p, j in zip(a, b)) for a, b in zip(s.p, f.kick))
    initial = synced(f, v, n)
    x = s.x
    for _ in range(n):
        v = m.plus(v, f.kick)
        dx = tuple(tuple(m.nearest(c, 2*n*n*m.MASS[0]) for c in a) for a in v)
        x = tuple(tuple(a % s.box for a in row) for row in m.plus(x, dx))
        f = m.local_evaluation(s.box, s.species, x)
        v = m.plus(v, f.kick)
    if n == 1 and x != s.step().x:
        raise ArithmeticError("one-step mismatch")
    return float(synced(f, v, n)-initial)


def snapshot(s):
    f = s.forces()
    distances = [(m.dot(d, d), e) for e, d in m.neighbours(s.box, s.x).items()]
    sq, edge = min(distances) if distances else (None, None)
    return dict(t=s.tick, E=float(s.energy(f)), U=f.potential/m.U,
                K=float(s.energy(f)-Fraction(f.potential, m.U)), pair=edge,
                r=sqrt(sq)/m.Q if edge else None)


def peak():
    s = rm.hot()
    maximum, previous, prev, event = -1, None, None, None
    for t in range(rm.NSTEP):
        f = s.forces()
        e = s.energy(f)
        if t and abs(e-previous) > maximum:
            maximum, event = abs(e-previous), prev
        prev, previous = s, e
        s = s._advance(f)
    if s.root().hex() != HOT_ROOT:
        raise ArithmeticError("registered replay mismatch")
    return dict(root=s.root().hex(), before=snapshot(event), after=snapshot(event.step()),
                synchronized_delta={n: replay(event, n) for n in (1, 2, 4, 8, 16)})


def smaller():
    s = rm.hot()
    p = [[m.nearest((x//4096)*9, 40) for x in a] for a in s.p]
    for k in range(3):
        p[0][k] -= sum(a[k] for a in p)
    return replace(s, p=tuple(tuple(4096*x for x in a) for a in p))


def scale_new():
    d = rm.drift(smaller(), False)
    return {k: v for k, v in d.items() if k not in ("G3", "G4")}


if __name__ == "__main__":
    rm.check_registration()
    path = Path(__file__).resolve().parents[1] / "runs/2026-12-28_rm2_collision_plan.md"
    if sha256(path.read_bytes()).hexdigest() != PLAN:
        raise ValueError("plan mismatch")
    with ProcessPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(peak), pool.submit(scale_new), pool.submit(rm.legacy_test, smaller())]
        out = {k: job.result() for k, job in zip(("peak", "scale_new", "scale_old"), jobs)}
    print(json.dumps(out, sort_keys=True, indent=1))
