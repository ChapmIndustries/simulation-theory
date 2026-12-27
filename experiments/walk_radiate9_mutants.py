"""Single edits in memory. No edit of the checked-out files or frozen plan."""

from __future__ import annotations

import sys
from functools import cache
from hashlib import sha256
from pathlib import Path
from types import ModuleType

import numpy as np

from experiments.walk_radiate9 import freeze
from simtheory import radiate_metrics
from simtheory.contracts import walk_radiate
from simtheory.contracts.walk_waves import require
from simtheory.experiment_workers import worker_pool

# Wrong arithmetic, transport, field dynamics, energy and analysis on fixed probes.
EDITS = (
    ("periodic-power", "hop", "b[mask] = -b[mask]", "b[mask] = b[mask]"),
    ("reverse-frame", "frame", "(-x * y) % q", "(x * y) % q"),
    ("G-bypass", "hop", "mix(psi, G)", "2 * psi"),
    ("same-slot", "hop", "incoming[(i + 2) % 4]", "incoming[i]"),
    ("swap-axes", "hop", "(dy, dx), axis", "(dx, dy), axis"),
    ("no-conjugate", "hop", "(-x, -y,", "(x, y,"),
    ("east-head-link", "hop", "np.roll(x, 1, 1), np.roll(y, 1, 0)", "x, np.roll(y, 1, 0)"),
    ("north-head-link", "hop", "np.roll(x, 1, 1), np.roll(y, 1, 0)", "np.roll(x, 1, 1), y"),
    ("cyclic-product", "weight", "(a, -a), axis=-1", "(a, a), axis=-1"),
    ("wrong-harmonic", "weight", "k : k + d", "k+1 : k + d+1"),
    ("ignore-x-head", "current", "np.roll(west, -1, 1)", "west"),
    ("ignore-y-head", "current", "np.roll(south, -1, 0)", "south"),
    ("add-counterflow", "current", " - e, np.roll(south", " + e, np.roll(south"),
    ("wrong-charge", "current", "return 4 * np.stack", "return 2 * np.stack"),
    ("half-up", "round", "k[i] -= k[i] % 2", "k[i] -= 0"),
    ("wrong-cosine", "round", "mid[0] = 1 << bits", "mid[0] = 2 << bits"),
    ("backward-curl", "curl", "np.roll(y, -1, 1) - y", "np.roll(y, 1, 1) - y"),
    ("dual-sign", "dual", "np.roll(b, 1, 1) - b", "b - np.roll(b, 1, 1)"),
    ("no-stagger", "energy", "4 * b - curl(e)", "4 * b"),
    ("bad-real-fold", "energy", "out[2 * h - i - j] -= v", "out[2 * h - i - j] += v"),
    ("lose-switch", "switch", "rot(out, sign * after)", "rot(out, sign * before)"),
    ("switch-reverse", "switch", "head, tail, -1", "head, tail, 1"),
    ("open-loop", "history", "if self.on else self.bias", "if False else self.bias"),
    ("old-B", "history", "dual(b) - j", "dual(4 * s.b) - j"),
    ("plus-current", "history", "dual(b) - j", "dual(b) + j"),
    ("missing-kick", "history", "4 * s.a - s.e", "4 * s.a"),
    ("double-faraday", "history", "4 * s.b - curl(s.e)", "4 * s.b - 2 * curl(s.e)"),
    ("wrong-support", "history", "+ work - d * switch", "- work - d * switch"),
    ("no-work", "history", "work = 2 * dot", "work = 0 * dot"),
    ("one-sample-front", "detector", "above[:-1] & above[1:]", "above[:-1]"),
    ("radial-field", "detector", "(1, 0, 1, 0)", "(0, 1, 0, 1)"),
    ("late-E", "detector", "e[LATE - 1 : -1]", "e[LATE:]"),
    ("wrong-pad", "detector", "peak / FFT", "peak / (2 * FFT)"),
    ("like-sign", "detector", "ew < -0.5", "ew > 0.5"),
    ("zero-delay", "detector", "delay = t24 - t16", "delay = t24 - t24"),
)


def waves(q=16):
    t = np.arange(125)
    T, radius = radiate_metrics.XB7[q]
    z = np.exp(2j * np.pi * t / T)
    b = np.column_stack((z.real, z.imag, -z.real, -z.imag))
    inner, outer = b.copy(), b.copy()
    inner[:32], outer[:48] = 0, 0
    outer[3] = 1  # isolated early sample
    e = np.zeros((125, 4, 2))
    e[:, range(4), (1, 0, 1, 0)] = outer * [1, -1, -1, 1]
    return q, radius * z, 0 * t, inner, outer, e, np.zeros_like(e)


def probe(m, key):
    if key == "detector":
        return m.measure(*waves())
    # Use deliberately non-symmetric deterministic integer inputs.
    v = np.arange(4 * 5 * 5 * 8).reshape(4, 5, 5, 8)
    p = ((v * v + 17 * v + 9) % 37 - 18).astype(object)
    links = (v[:2, ..., 0] // 8) ** 2 % 15
    f = p[:2, :, :, :4]
    if key == "frame":
        return m.Radiator(16, 16, 1, True).frame
    if key == "hop":
        return m.hop(p, m.shifts(links))
    if key == "weight":
        return m.weights(p)
    if key == "current":
        return m.arrived(p[..., :4] ** 2)
    if key == "round":
        return m.quantize(np.array([[a, 0, 0, 0] for a in range(-7, 8)], object), 2)
    if key == "curl":
        return m.curl(f)
    if key == "dual":
        return m.dual(f[0])
    if key == "energy":
        return m.shadow(f, f[1])
    if key == "switch":
        return m.switching(p, links, (links + 3) % 16)
    require(key == "history", "unknown probe")
    initial = np.zeros((4, 16, 16, 8), object)
    initial[:, 3, 4, 0] = [-1, 1, 1, 1]
    initial[2, 3, 5, 4] = 1
    law = m.Radiator(16, 16, 0, True)
    s = law.start(initial)
    for _ in range(3):
        s = law.step(s)
    return np.concatenate((s.psi.ravel(), s.e.ravel(), s.links.ravel(), s.k, s.support))


@cache
def baseline(key):
    return probe(radiate_metrics if key == "detector" else walk_radiate, key)


def trial(key, old, new):
    clean = baseline(key)
    module = radiate_metrics if key == "detector" else walk_radiate
    if not module.__file__:
        raise RuntimeError("module source required")
    path = Path(module.__file__)
    text = path.read_text(encoding="utf-8")
    require(text.count(old) == 1, "ambiguous or absent edit " + old)
    changed = text.replace(old, new)
    name = "simtheory.contracts._radiation_mutant"
    m = ModuleType(name)
    sys.modules[name] = m
    try:
        m.__package__ = "simtheory.contracts"
        exec(compile(changed, str(path), "exec"), m.__dict__)
        try:
            value = probe(m, key)
        except ValueError as exc:
            # Compilation, unexpected errors and a bad baseline are never kills.
            if key != "history" or str(exc) not in ("Ampere", "Faraday", "field work", "joint energy", "kick"):
                raise
            return str(exc).replace(" ", "-")
        if key == "detector":
            return next((k for k in clean if value[k] != clean[k]), "")
        return "" if np.array_equal(value, clean) else key
    finally:
        del sys.modules[name]


def evaluate(edit):
    label, key, old, new = edit
    reason = trial(key, old, new)
    tag = sha256((key + "\n" + old + "\n" + new + "\n").encode()).hexdigest()[:16]
    return label, reason, tag


def main():
    freeze()
    killed = 0
    with worker_pool(1, limit=len(EDITS)) as pool:
        for label, reason, tag in pool.map(evaluate, EDITS):
            killed += bool(reason)
            print("KILL" if reason else "SURVIVE", label, reason, tag)
    print(f"XB-9 mutants killed={killed}/{len(EDITS)}")
    return 0 if killed == len(EDITS) and killed >= 16 else 1


if __name__ == "__main__":
    raise SystemExit(main())
