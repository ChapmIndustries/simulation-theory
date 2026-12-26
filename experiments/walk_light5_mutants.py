"""XB-5 behavioral mutations. Compile each change in memory without editing the contract."""

from __future__ import annotations

import sys
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from types import ModuleType

from simtheory.contracts import walk_light
from simtheory.contracts.walk_light import FEEDBACK_OFF, FULL, PHASE_OFF, Mesh, Setup

REG = Path(__file__).resolve().parents[1] / "runs/2026-12-26_walk_light5_REGISTRATION.md"
PIN = "16f33bc642babcf6a574c71e23fb34caf39d2b4e76bd8bba5f1155a61abd650a"
ZERO = ((0, 0),) * 16
DRIVE = ((3, -2),) * 16


def free(law, case):
    """Compare two complete source-free ticks against the unreduced v0.2 grid."""
    mode = {"off": FEEDBACK_OFF, "phase": PHASE_OFF}.get(case, FULL)
    stripe = int(case == "stripe")
    lanes = tuple((x + y) % 4 for y in range(4) for x in range(4))
    frames = tuple(((3, 4), (-4, 3), (5, 0), (4, -3))[r] for r in lanes)
    pulse = tuple((v, -v) for v in ((3, -1, 0, 6)[r] for r in lanes))
    cfg = Setup(Mesh(4, 4), 16, 3, mode, frames, 5, pulse)
    ref, got = cfg.start(), law.Light.start(cfg, stripe)
    count = 4 if stripe else 16
    for _ in range(2):
        ref, got = ref.step(), got.step()
        for name in ("psi", "v", "b", "j", "rho", "e"):
            if getattr(got, name) != getattr(ref, name)[:count]:
                return f"v0.2 {name}"
    return None


def forged(law, case, old, new):
    if case == "work":
        replace(new, work=new.work + 1)
    elif case == "gauss":
        # Flip one field component. Leave squared energy and B=0 unchanged.
        x, y = new.e[0]
        replace(new, e=((-x, y), *new.e[1:]))
    elif case == "continuity":
        # Corrupt a derived cache on this disposable state. Total flux unchanged,
        # feedback disconnected, so only a local continuity check detects it.
        object.__setattr__(new, "j", ((1, 0), (-1, 0), *new.j[2:]))
        law.audit(old, new, DRIVE)
    else:
        raise RuntimeError(case)


def probe(law, case):
    if case in ("full", "off", "phase", "stripe"):
        return free(law, case)
    cfg = Setup(Mesh(4, 4), 16, 3, FEEDBACK_OFF, ((1, 0),) * 16, 1, ZERO)
    old = law.Light.start(cfg)
    new = old.step(DRIVE)
    scale = new.B >> cfg.p
    if new.e != ((-3 * scale, 2 * scale),) * 16 or new.external != -16 * 13 * scale**2:
        return "driven cold step"
    if case == "drive":
        return None
    rejection = {"work": "signed energy", "gauss": "Gauss", "continuity": "continuity"}
    try:
        forged(law, case, old, new)
    except ValueError as exc:
        if str(exc) != rejection[case]:
            raise
        return None
    return "accepted corrupt " + case


# Label, unique original, replacement, targeted probe, exact expected behavioral failure.
# A named invariant rejection on a valid input is a kill. Other exceptions propagate.
CASES = (
    ("reverse x link", "phase(0, hx, self.B)", "phase(0, -hx, self.B)", "full", "v0.2 psi"),
    ("lose y kick", "phase(0, hy, self.B)", "phase(0, 0, self.B)", "full", "v0.2 psi"),
    ("stale phase", "phase(0, hx, self.B)", "phase(0, self.v[i][0], self.B)", "full", "v0.2 psi"),
    ("omit conjugation", "bar(c.frames[i])", "c.frames[i]", "full", "v0.2 psi"),
    ("wrong head", "mul(c.frames[r],", "mul(c.frames[i],", "full", "v0.2 psi"),
    ("shift hops", "tuple(links)", "tuple(links[1:] + links[:1])", "full", "v0.2 psi"),
    ("phase switch stuck", "gain = 0 if", "gain = 355 if", "phase", "phase disabled"),
    ("reversed Faraday", "self.b[i] - drop", "self.b[i] + drop", "full", "link circulation"),
    ("double wave speed", "m.curl(self.e, i), 4)", "m.curl(self.e, i), 1)", "full", "link circulation"),
    ("stale curl", "m.dual(mag, i)", "m.dual(tuple(f*z for z in self.b), i)", "full", "signed energy"),
    ("wrong plaquette", "m.dual(mag, i)", "m.dual(mag, m.near[i][0])", "full", "signed energy"),
    ("Ampere sign", "f * ex + dx", "f * ex - dx", "full", "Gauss"),
    ("feedback absent", "else j[i]", "else (0, 0)", "full", "Ampere"),
    ("feedback always", "(0, 0) if c.mode == FEEDBACK_OFF else j[i]", "j[i]", "off", "Ampere"),
    ("source missing", "factor = f * self.B >> c.p", "factor = 0", "drive", "Ampere"),
    ("source reversed", "factor = f * self.B >> c.p", "factor = -f * self.B >> c.p", "drive", "Ampere"),
    ("source work sign", "applied +=", "applied -=", "drive", "signed energy"),
    ("walk work sign", "work +=", "work -=", "full", "signed energy"),
    ("unstaggered H", "4 * z - m.curl(self.e, i)", "4 * z", "full", "signed energy"),
    ("carrier removed", "(-d[0], -d[1])", "d", "stripe", "v0.2 psi"),
    ("longitudinal shift", "(a, a, b, b)", "(a, b, b, a)", "stripe", "v0.2 psi"),
    ("lost multiplicity", "self.cfg.mesh.w if self.stripe else 1", "1", "stripe", "signed energy"),
    ("skip Gauss", "m.div(self.e, i) == net", "True", "gauss", "accepted corrupt gauss"),
    (
        "skip continuity",
        "new.rho[i] + m.div(new.j, i) == f * old.rho[i]",
        "True",
        "continuity",
        "accepted corrupt continuity",
    ),
    ("skip energy", "energy + self.work + self.external == initial", "True", "work", "accepted corrupt work"),
)


def exercise(source, case, expected):
    module = ModuleType("_xb5_probe")
    code = compile(source, "<walk_light probe>", "exec")
    if module.__name__ in sys.modules:
        raise RuntimeError("probe module already in use")
    sys.modules[module.__name__] = module
    try:
        exec(code, module.__dict__)
        try:
            return probe(module, case)
        except ValueError as exc:
            if str(exc) != expected:
                raise
            return str(exc)
    finally:
        del sys.modules[module.__name__]


def main():
    if sha256(REG.read_bytes()).hexdigest() != PIN:
        raise RuntimeError("XB-5 registration mismatch")
    source = Path(walk_light.__file__).read_text(encoding="utf-8")
    for case in sorted({row[3] for row in CASES}):
        if exercise(source, case, None) is not None:
            raise RuntimeError("failed unmodified control: " + case)
    seen = set()
    for name, before, after, case, expected in CASES:
        if before == after or source.count(before) != 1 or (before, after) in seen:
            raise RuntimeError("missing, repeated or ambiguous edit: " + name)
        seen.add((before, after))
        result = exercise(source.replace(before, after), case, expected)
        if result != expected:
            raise AssertionError((name, result, expected))
        print(f"KILL {name} | {case} | {result}")
    if len(seen) < 18:
        raise AssertionError("insufficient behavioral mutations")
    print(f"PASS {len(seen)}/{len(CASES)} behavioral kills")


if __name__ == "__main__":
    main()
