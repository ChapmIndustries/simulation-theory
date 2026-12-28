"""XB-7. Single substitutions in memory. Only an observed mismatch counts."""
import math
import sys
from hashlib import sha256
from pathlib import Path
from types import ModuleType

import numpy as np

from simtheory import walk_landau7 as prep
from simtheory.contracts import walk_magnetic as mag

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_X = "b1c00b7ed465ffbb68a65f9dd6c23ab920099d601da892758f264c1bce811d6a"


class LandauSource:
    """Read the original XB-7 compilation unit from the two live files.

    X fingerprints cover the entire mutated unit. Compile exactly the
    bytes we hash, including the shared Harper seam, with no saved copy.
    """

    runner = ROOT / "experiments/walk_landau7.py"
    shared = Path(prep.__file__)

    def __str__(self):
        return str(self.runner)

    def read_text(self, encoding="utf-8"):
        runner = self.runner.read_text(encoding=encoding)
        helpers = self.shared.read_text(encoding=encoding)
        # Reverse only the extraction. The extra import occupies one line.
        prefix, suffix = runner.split("from simtheory.walk_landau7 import ")
        unit = prefix + suffix.split("\n", 1)[1]
        tau = helpers[helpers.index("TAU = "):helpers.index("def harper(")]
        spectrum, packet = helpers[helpers.index("def harper("):].split("def project(")
        unit = unit.replace("\n\ndef freeze(", tau + "def freeze(", 1)
        unit = unit.replace("def h_angles(", spectrum + "def h_angles(", 1)
        unit = unit.replace("def centre(", "def project(" + packet + "\n\ndef centre(", 1)
        if sha256(unit.encode()).hexdigest() != ORIGINAL_X:
            raise ValueError("XB-7 mutation source drift")
        return unit


FILES = {
    "M": Path(mag.__file__),
    "X": LandauSource(),
    "B": ROOT / "experiments/walk_landau7_feedback.py",
}

# name, target, exact source site, replacement, probe
EDITS = (
    ("lost-bias", "M", "[[p] * q", "[[0] * q", "bias"),
    ("conjugate-rotation", "M", "np.arange(d) - exponent", "np.arange(d) + exponent", "frame"),
    ("periodic-power", "M", "(k % (2 * d)) >= d", "(k % (2 * d)) >= 2*d", "frame"),
    ("linear-frame", "M", "(-p * x * y)", "(-p * x)", "frame"),
    ("H-north", "M", "e + n, e - n", "e + n, e + n", "H"),
    ("H-west", "M", "w + s, w - s", "w - s, w - s", "H"),
    ("H-cross", "M", "e + n, e - n", "e + s, e - n", "H"),
    ("G-diagonal", "M", "sum(axis=0) - 2 * a", "sum(axis=0) - a", "G"),
    ("wrong-reversal", "M", "else (d + 2) % 4", "else d", "hop"),
    ("transposed-hop", "M", "idx[d], (dy, dx)", "idx[d], (dx, dy)", "hop"),
    ("wrong-direction", "M", "idx[d], (dy, dx)", "idx[d], (-dy, -dx)", "hop"),
    ("reverse-phase", "M", "if d < 2 else -edge", "if d < 2 else edge", "hop"),
    ("swapped-links", "M", "(ax, ay)[d % 2]", "(ay, ax)[d % 2]", "hop"),
    ("one-step-delay", "M", "self.stream(mix(psi, self.rule))", "self.stream(psi)", "hop"),
    ("wrong-trace", "X", "trace[0, 0] += 2", "trace[0, 0] -= 2", "P"),
    ("missing-area", "X", "np.roll(a, 1, axis=0) - v - b", "np.roll(a, 1, axis=0) - b", "P"),
    ("wrong-holonomy", "X", "west[0, -1] = np.exp(-1j * tx)", "west[0, -1] = 1", "seam"),
    ("twice-flux", "X", "ty - TAU * p * x", "ty - 2 * TAU * p * x", "seam"),
    ("half-beat", "X", "2.0**(-q // 2)", "2.0**(-q)", "comb"),
    ("conjugate-data", "X", "np.asarray(signal, complex)", "np.asarray(signal, complex).conj()", "tones"),
    ("wrong-weight", "X", "np.angle(poles), weights", "np.angle(poles), weights * 2", "tones"),
    ("drop-y", "X", "+ 1j * np.where(y == cut", "+ 0j * np.where(y == cut", "centre"),
    ("cut-image", "X", "np.where(x == cut, 0, x)", "x", "centre"),
    ("tight-period", "X", "period/prediction - 1) <= .02", "period/prediction - 1) <= .002", "period"),
    ("relax-radius", "X", "radius >= .25", "radius >= .025", "radius"),
    ("disconnected", "B", "ZERO if mode == FEEDBACK_OFF else j", "ZERO if mode != PHASE_OFF else j", "current"),
    ("disable-phase", "B", "rotate(phase(0, h[k], old.B)", "rotate(phase(0, 0, old.B)", "return"),
)


def probe(m, name):
    if name == "bias":
        return m.snapshot(3, 8).bz == [[3] * 8 for _ in range(8)]
    if name == "frame":
        a = mag.empty(8)
        a[0, 5, 5, 0] = 1
        a[1, 5, 6, 3] = 2
        a[2, 6, 5, 0] = 3
        b = m.frame(1, 8)(a)
        return b[0, 5, 5, 3] == -1 and b[1, 5, 6, 1] == 2 and b[2, 6, 5, 2] == -3
    if name in ("H", "G"):
        a = np.array([1, 3, 5, 7], object)
        return (m.mix(a, mag.H).tolist() == [4, -2, 12, -2] if name == "H"
                else m.mix(a, mag.G).tolist() == [14, 10, 6, 2])
    if name == "hop":
        a, b = mag.empty(8), mag.empty(8)
        a[0, 2, 5, 0] = 1
        b[2, 2, 6, 0] = -1
        b[3, 3, 5, 1] = 1
        b[0, 2, 4, 0] = 1
        b[1, 1, 5, 3] = -1
        return np.array_equal(m.Walk(mag.snapshot(1, 8), 0, mag.G).step(a), b)
    if name == "P":
        p = m.polynomial(1, 8)
        return p[0] == (4, 0, 0, 0) and p[4] == (72, -8, 0, 8)
    if name == "seam":
        a = m.harper(1, 8, math.pi, 0)
        return abs(a[0, -1] + 1) < 1e-12 and abs(a[5, 5] - math.sqrt(2)) < 1e-12
    if name == "comb":
        return abs(m.h_angles(8)[1] - math.acos(1/16)/8) < 1e-12
    if name == "tones":
        t = np.arange(65)
        freq, wt = m.pencil(.6 * np.exp(-.4j*t) + .4 * np.exp(.9j*t))
        return np.allclose(freq, [-.4, .9]) and np.allclose(wt, [.6, .4])
    if name == "centre":
        a = np.zeros((4, 8, 8))
        a[0, 5, 0] = 1
        return m.centre(a) == (1j, 1)
    if name in ("period", "radius"):
        radius = .1 if name == "radius" else .6
        path = radius * np.exp(2j * math.pi * np.arange(121)/20)
        predicted = 20 if name == "radius" else 20 / 1.004
        try:
            m.orbit(path, predicted)
        except ValueError as exc:
            if str(exc) not in ("tiny orbit", "orbit period"):
                raise
            return name == "radius" and str(exc) == "tiny orbit"
        return name == "period"
    if name in ("current", "return"):
        a, state = m.launch(0)
        try:
            s1 = m.advance(state, a, m.FULL)
        except ValueError as exc:
            if name == "current" and str(exc) == "Gauss":
                return False
            raise
        if name == "current":
            return s1.e[0] == (-(s1.B // 8192),) * 2
        s2 = m.advance(s1, a, m.FULL)
        s3 = m.advance(s2, a, m.FULL)
        return 32 * s3.rho[10] < 3 * sum(s3.rho)
    raise KeyError(name)


def evaluate(key, body, name):
    ident = "simtheory.contracts._xb7_probe" if key == "M" else "_xb7_probe"
    m = ModuleType(ident)
    m.__file__ = str(FILES[key])
    m.__package__ = ident.rpartition(".")[0]
    sys.modules[ident] = m
    try:
        exec(compile(body, m.__file__, "exec"), m.__dict__)
        if key != "M":
            m.freeze()
        return probe(m, name)
    finally:
        del sys.modules[ident]


def run():
    seen = set()
    for label, key, old, new, name in EDITS:
        src = FILES[key].read_text(encoding="utf8")
        if src.count(old) != 1 or not evaluate(key, src, name):
            raise RuntimeError(f"site or baseline: {label}")
        changed = src.replace(old, new, 1)
        digest = sha256(changed.encode()).hexdigest()
        if digest in seen or evaluate(key, changed, name):
            raise RuntimeError(f"duplicate or survived: {label}")
        seen.add(digest)
        print(f"KILL {key} {label} probe={name} {digest}")
    if len(seen) < 16:
        raise RuntimeError("too few kills")
    print(f"XB-7 mutants killed={len(seen)}/{len(EDITS)}")


if __name__ == "__main__":
    run()
