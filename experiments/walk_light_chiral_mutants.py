"""Behavioral probes for single-site changes to DB. No writeback or digest kills."""

from __future__ import annotations

import sys
from math import cos, sin
from pathlib import Path
from types import ModuleType

import numpy as np

SOURCE = Path(__file__).with_name("walk_light_chiral.py")
# name, probe, unique old text, replacement
EDITS = (
    ("wrong density", "field", "self.s**2 / 64", "self.s / 64"),
    ("reflected ky", "field", "pi * self.b / 16", "-pi * self.b / 16"),
    ("omit quadrature", "field", "mean @ ap - diff @ bp", "mean @ ap"),
    ("kick sign", "field", "kick = theta -", "kick = theta +"),
    ("wrong reverse angle", "field", "h * qm - kick", "h * qm + kick"),
    ("stale magnetism", "field", "d[:, None] * new_h", "d[:, None] * mag"),
    ("reverse departure", "field", "(pp - h * pm)", "(pp - pm)"),
    ("reverse hop", "field", ", h * pm, h * qm", ", pm / h, h * qm"),
    ("wrong speed", "field", "(d.conj() @ e) / 4", "(d.conj() @ e) / 2"),
    ("missing mixed term", "scalar", "- r**2 * (1 + u)", "- 0 * (1 + u)"),
    ("bare denominator", "scalar", "4 * C * z", "2 * C * z"),
    ("wrong diagonal", "scalar", "cos((x - y) / 2)", "cos((x + y) / 2)"),
    ("single pair", "scalar", "cos(w - a)", "cos(w + a)"),
    ("weak line", "fit", "(-line.amplitude, line.w)", "(line.amplitude, line.w)"),
    ("poor resolution", "window", "cutoff: float = 0.0001", "cutoff: float = 0.001"),
    (
        "leak as power",
        "window",
        "longitudinal) / np.linalg.norm(transverse))",
        "longitudinal) / np.linalg.norm(transverse)) ** 2",
    ),
    ("loose relative", "gate", "0.02 * abs(expected)", "0.03 * abs(expected)"),
    ("loose absolute", "gate", "max(1e-4,", "max(2e-4,"),
    ("miss tiny split", "gate", "max(1e-4,", "min(1e-4,"),
    ("allow sign change", "gate", "pole_diff * measured <= 0", "False"),
    ("drop linear gate", "gate", "and split_ok(measured, linear_diff)", ""),
    ("loose equality", "gate", "abs(v) <= 1e-9", "abs(v) <= 1e-8"),
    ("false square symmetry", "gate", "x.a * x.b == y.a * y.b", "True"),
    ("skip x reflection", "gate", "(-y.a, y.b)", "(y.a, y.b)"),
    ("skip y reflection", "gate", "(y.a, -y.b)", "(y.a, y.b)"),
    ("loose window", "quality", "p.ref.line.w) <= 1e-4", "p.ref.line.w) <= 1e-3"),
    ("loose pole", "quality", "0.005 * p.w", "0.01 * p.w"),
    ("allow weak", "quality", "self.amplitude >= 0.1", "self.amplitude >= 0.05"),
    ("ignore damping", "quality", "self.radius - 1) <= 0.01", "self.radius - 1) <= 0.1"),
    ("allow noise", "quality", "self.residual <= 0.02", "self.residual <= 0.1"),
)


def observe(mod: ModuleType, probe: str) -> bool:
    c = mod.Case(2, 4, 2)
    if probe in ("field", "window"):
        # Inputs do not move if the code under test silently reflects ky.
        k = np.array([np.pi / 4, np.pi / 8])
        x, y = np.exp(1j * k)
        state = np.r_[1 - 1 / y, 1 / x - 1, np.zeros(11)]
        m = mod.tangent(c)
        fields = []
        for _ in range(65):
            fields.append(state[:2])
            state = m @ state
        data = mod.readout(c, np.array(fields))
        return abs(data.line.w - 0.461528003) < 2e-8 and abs(data.leak - 0.072732) < 2e-6
    if probe == "scalar":
        # Check off the roots by an unexpanded 2x2 determinant.
        x, y = c.k
        w = 0.63
        u = cos((x - y) / 2)
        d = -4 * sin(w / 2) ** 2
        t = np.array([-2 * sin(y / 2), 2 * sin(x / 2)])
        matrix = d * np.eye(2) + np.outer(t, t) / 4
        factor = 1 / d
        for i in (1, -1):
            h = cos(w + i * (x + y) / 2)
            q = 4 * h * (h - u) + 2 * (u**2 - 1)
            factor *= q
            v = np.array([-2 * sin((w + i * y) / 2), 2 * sin((w + i * x) / 2)])
            matrix -= 355 / (904 * 64 * q) * np.outer(v, v)
        return abs(mod.secular(c, w)[0] - np.linalg.det(matrix) * factor) < 1e-12
    if probe == "fit":
        t = np.arange(65)
        return abs(mod.fit(np.sin(0.61 * t) + 0.2 * np.cos(0.32 * t)).w - 0.61) < 1e-10
    if probe == "gate":
        a, b, s = mod.Case(2, -4, 2), mod.Case(2, 4, -2), mod.Case(2, 2, 4)
        return (
            mod.pair_check(c, a, (0.01, 0.01, 0.01))
            and not mod.pair_check(c, a, (0.01, 0.01, 0.01025))
            and not mod.pair_check(c, b, (0.001, 0.001, 0.00111))
            and mod.pair_check(c, b, (0.001, 0.001, 0.00108))
            and not mod.pair_check(c, b, (0.00001, 0.00001, -0.00001))
            and not mod.pair_check(c, b, (0.01, 0.011, 0.01))
            and not mod.pair_check(c, s, (0.0, 0.0, 2e-9))
        )
    if probe == "quality":

        def sig(w, r=1.0, amp=0.5, err=0.0):
            return mod.Signal(mod.Line(w, r, amp, err), 0.0, 0.0)

        base = mod.Prediction(0.5, sig(0.5))
        return (
            mod.frequency_ok(base, sig(0.5))
            and not mod.frequency_ok(mod.Prediction(0.503, sig(0.5)), sig(0.5))
            and not any(
                mod.frequency_ok(base, value)
                for value in (sig(0.5002), sig(0.5, 1.02), sig(0.5, amp=0.07), sig(0.5, err=0.03))
            )
        )
    raise ValueError("unknown probe")


def check(text: str, probe: str) -> bool:
    name = "_db_local_probe"
    module = ModuleType(name)
    module.__file__ = str(SOURCE)
    sys.modules[name] = module
    try:
        exec(compile(text, str(SOURCE), "exec"), module.__dict__)
        module.freeze()
        return bool(observe(module, probe))
    finally:
        del sys.modules[name]


def main() -> int:
    text = SOURCE.read_text(encoding="utf-8")
    probes = sorted({row[1] for row in EDITS})
    if not all(check(text, p) for p in probes):
        raise RuntimeError("unclean baseline")
    seen = set()
    kills = 0
    for name, probe, old, new in EDITS:
        if text.count(old) != 1:
            raise ValueError(name)
        changed = text.replace(old, new, 1)
        if changed in seen or changed == text:
            raise ValueError("duplicate")
        seen.add(changed)
        # Any exception propagates and fails the run, never counts as a kill.
        killed = not check(changed, probe)
        print("KILL" if killed else "SURVIVED", name, "|", probe)
        kills += int(killed)
    ok = kills == len(EDITS) and kills >= 12
    print("PASS" if ok else "FAIL", f"{kills}/{len(EDITS)} behavioral kills, {len(probes)} clean probes")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
