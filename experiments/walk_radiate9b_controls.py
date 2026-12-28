"""Small exact witnesses and single-fault tests for the registered XB-9b claims."""

from collections.abc import Callable
from hashlib import sha256
from pathlib import Path
import sys
from types import ModuleType

import numpy as np

from experiments.walk_radiate9b_capture import freeze, parity
from simtheory.contracts import walk_radiate as r
from simtheory.contracts.walk_waves import require


def prepare(n, sites):
    p = np.zeros((4, n, n, n // 2), dtype=object)
    for x, y, channel in sites:
        p[:, y, x, 0] = 1
        p[channel, y, x, 0] = -1
    return p


def step(law, s):
    child = law.step(s)
    work = 2 * r.dot(child.j, child.e + 4 * s.e)
    switch = r.switching(s.psi, s.links, child.links)
    require(np.array_equal(child.k - 4 * s.k, switch), "walker work")
    require(np.array_equal(child.field - 16 * s.field, -work), "field work")
    require(np.array_equal(child.support - 16 * s.support, work - child.d * switch), "support work")
    return child, work, switch


def loop(law, last=3):
    n = law.n
    s = law.start(prepare(n, [(0, 0, 0), (1, 0, 1), (1, 1, 2), (0, 1, last)]))
    u, work, switch = step(law, s)
    expected = np.zeros_like(u.j)
    expected[0, 0, 0, 0] = expected[1, 0, 1, 0] = u.d
    expected[0, 1, 0, 0] = expected[1, 0, 0, 0] = -u.d
    require(np.array_equal(u.j, expected), "loop current")
    require(not r.div(u.j).any() and np.array_equal(u.rho, 4 * s.rho), "loop density")
    require(np.array_equal(u.beta, -u.rho) and np.array_equal(u.e, -u.j), "neutrality")
    require(not u.b.any() and not switch.any(), "no initial kick")
    h = np.zeros_like(u.field)
    h[0] = 8 * u.d**2
    require(np.array_equal(h, u.field) and np.array_equal(-h, u.support), "loop energy")
    require(np.array_equal(work, -h), "loop work")


def seam(law):
    n = law.n
    s = law.start(prepare(n, [(n - 1, 0, 0)]))
    mask = np.indices((n, n)).sum(0) % 2
    for t in range(9):
        if t:
            s, _, switch = step(law, s)
            require(not switch.any(), "one-parity L")
        require(not s.psi[:, mask == t % 2].any(), "occupied parity")
        require(not s.k.any() and not s.re.any(), "one-parity overlap")
        require(np.array_equal(s.field, -s.support), "one-parity balance")
        if t == 1:
            require(s.field[0] == 32 * s.d**2 and not s.field[1:].any(), "seam loading")
        if t == 2:
            require((s.links[0, 0, -1] - law.bias[0, 0, -1]) % n == 1, "seam switch")


def interference(m, fault=""):
    # A second adjacent site gives nonzero overlap and a priced phase change.
    n = 16
    p = prepare(n, [(n - 1, 0, 0)])
    p[2, 0, 0, n // 4] = 1
    other = p.copy() if fault == "omit-P" else parity(p, 0)
    a, b = r.Radiator(n, n, 0, True), m.Radiator(n, n, 0, True)
    x, y = a.start(p), b.start(other)
    k0 = x.k
    active = False
    for t in range(5):
        if t:
            x, w, ell = step(a, x)
            y, v, opposite = step(b, y)
            active |= bool(ell.any())
            require(np.array_equal(v, w), "W pair")
            require(np.array_equal(opposite, -ell), "L pair")
        expected = parity(y.psi, 0 if fault == "omit-time" else t)
        require(np.array_equal(x.psi, expected), "partner spinor")
        for attr in ("j", "rho", "beta", "a", "b", "e", "links", "field"):
            require(np.array_equal(getattr(x, attr), getattr(y, attr)), "pair " + attr)
        require(np.array_equal(x.k, y.k if fault == "same-K" else -y.k), "K sign")
        require(np.array_equal(x.re, y.re if fault == "same-Re" else -y.re), "Re sign")
        factor = 1 if fault == "half-cost" else 2
        shift = factor * x.d * (x.k - 4**t * k0)
        require(np.array_equal(y.support - x.support, shift), "S shift")
    require(active, "inactive interference probe")


EDITS = (
    ("wrong-arrival", "incoming[(i + 2) % 4]", "incoming[i]"),
    ("cut-feedback", "if self.on else self.bias", "if False else self.bias"),
    ("erase-work", "work = 2 * dot", "work = 0 * dot"),
    ("reverse-support", "work - d * switch", "work + d * switch"),
    ("wrong-switch", "rot(out, sign * after)", "rot(out, sign * before)"),
    ("reverse-source", "dual(b) - j", "dual(b) + j"),
    ("erase-kick", "4 * s.a - s.e", "4 * s.a"),
    ("reverse-E-phase", "(-x, -y,", "(x, -y,"),
)


def mutated(before, after):
    path = Path(r.__file__)
    source = path.read_text(encoding="utf-8")
    require(source.count(before) == 1, "ambiguous mutation")
    key = "simtheory.contracts._xb9b_mutant"
    mod = ModuleType(key)
    mod.__package__ = "simtheory.contracts"
    sys.modules[key] = mod
    try:
        exec(compile(source.replace(before, after), str(path), "exec"), mod.__dict__)
        interference(mod)
    finally:
        del sys.modules[key]


def run():
    freeze()
    for q in (16, 32):
        for gauge in (0, 1):
            law = r.Radiator(q, q, gauge, True)
            loop(law)
            seam(law)
            print(
                f"q={q} gauge={'AB'[gauge]} loop=PASS H1=2 W1=S1=-2 L1=0 neutral=1 "
                "seam=PASS slices=9 K=Re=L=0 H1=8 switch2=+1"
            )
    interference(r)
    trials: list[tuple[str, Callable[..., None], tuple[object, ...]]] = [(key, mutated, (a, b)) for key, a, b in EDITS]
    for label in ("omit-P", "omit-time", "same-K", "same-Re", "half-cost"):
        trials.append((label, interference, (r, label)))
    trials.append(("break-cycle", loop, (r.Radiator(16, 16, 0, True), 1)))
    killed = 0
    for label, function, args in trials:
        tag = sha256((label + "\n" + ("\n".join(map(str, args)) if function is mutated else "")).encode()).hexdigest()[
            :16
        ]
        try:
            function(*args)
        except ValueError as exc:
            if str(exc) not in {
                "continuity",
                "Ampere",
                "kick",
                "field work",
                "walker work",
                "joint energy",
                "support work",
                "W pair",
                "L pair",
                "partner spinor",
                "pair links",
                "K sign",
                "Re sign",
                "S shift",
                "loop current",
            }:
                raise
            print("KILL", label, str(exc), tag)
            killed += 1
        else:
            print("SURVIVE", label, tag)
    print(f"XB-9b controls PASS mutants={killed}/{len(trials)}")
    require(killed >= 8, "mutation threshold")


if __name__ == "__main__":
    run()
