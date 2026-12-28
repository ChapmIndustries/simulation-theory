"""XB-6 behavioral mutations. Source substitutions run in disposable modules only."""

from __future__ import annotations

import cmath
import math
import sys
from pathlib import Path
from types import ModuleType

SOURCE = Path(__file__).resolve().parents[1] / "src/simtheory/walk_light_xb6.py"

# Label, single-site source replacement, independent observation.
EDITS = (
    ("missing ky", "x * h + case.my * y * w", "x * h", "plaquettes"),
    ("reflected pulse", "x * h + case.my * y * w", "x * h - case.my * y * w", "plaquettes"),
    ("lost doubling", "case.scale * round", "1 * round", "amplitude"),
    ("tail as center", "np.vdot(p, field)", "np.dot(p, field)", "projection"),
    ("vacuum omits ky", "hypot(sin(x / 2), sin(y / 2))", "abs(sin(x / 2))", "vacuum"),
    ("missing reverse pair", "for sign in (-1, 1):", "for sign in (1,):", "determinant"),
    ("lost mixed response", "xy -= a * u * v", "xy -= 0", "determinant"),
    ("missing reverse offset", "p - h * r", "p - r", "spectrum"),
    ("reversed kick", "kick = theta -", "kick = theta +", "spectrum"),
    ("stale magnetism", "out = e + dual(h) * mag", "out = e + dual(h) * state[4]", "spectrum"),
    ("wrong wave speed", " * e[0]) / 4", " * e[0]) / 2", "spectrum"),
    ("wrong reverse hop", "h * u - kick", "u / h - kick", "spectrum"),
    ("coin sign", "signs = np.array([-1, 1])", "signs = np.array([1, -1])", "spectrum"),
    ("damped pencil", "block[1:]", "block[1:] * 0.95", "fit"),
    ("weakest line", "-f.amplitude, f.frequency", "f.amplitude, f.frequency", "fit"),
    ("ignore weak tone", "0.001 * values[0]", "0.6 * values[0]", "fit"),
    ("bracket on pole", "0.9995 * self.ref.frequency", "0.9995 * self.omega", "window"),
    ("loose bracket", "1.0005 * self.ref.frequency", "1.005 * self.ref.frequency", "window"),
    ("loose pole", "<= 0.005 * self.omega", "<= 0.05 * self.omega", "pole"),
    ("source reversal", "-2 if t == 5", "2 if t == 5", "source"),
    ("early termination", "t not in (0, 5, 10)", "t not in (0, 5)", "source"),
    ("lost quadrature", "32 if t == 5", "0 if t == 5", "source"),
    ("field not intensity", "power = np.square(e)", "power = np.array(e)", "moment"),
    ("mirror center", "power @ np.exp(2j", "power @ np.exp(-2j", "moment"),
    ("distance in r", "angles * (128 / (2 * pi * sqrt(2)))", "angles * (128 / (2 * pi))", "track"),
    ("wrapped center", "angles = np.unwrap(", "angles = np.asarray(", "track"),
    ("drop susceptibility derivative", "+ alpha * u", "+ 0 * u", "derivative"),
    ("weak localization", "concentration >= 0.70", "concentration >= 0.07", "speed gate"),
    ("interchanged shifts", "np.roll(a[1], -1)", "np.roll(a[1], 1)", "smooth"),
    ("lost curvature", "np.sin(2 * d)", "2 * d", "smooth"),
    ("missing density", "j = (s**2 / 256)", "j = (1 / 256)", "smooth"),
    ("permit no scaling", "3.8 <= ratio", "0.8 <= ratio", "scaling"),
    ("ignore control fields", "self.equal and self.different", "self.different", "controls"),
    ("allow dark full", "self.equal and self.different", "self.equal", "controls"),
)


def probe(m: ModuleType, name: str) -> bool:
    """True means the specified physical observation or decision is still correct."""
    ne = m.PLANES[2]
    if name == "plaquettes":
        grid = m.start(ne, m.FULL)

        def p(x, y):
            return round(2**32 * math.cos(math.pi * (2 * x + y) / 8))

        return all(
            grid.e[8 * y + x] == (p(x, y) - p(x, y - 1), p(x - 1, y) - p(x, y)) for y in range(16) for x in range(8)
        )
    if name == "amplitude":
        return m.start(m.STRIPES[1], m.FULL).e[0] == (2**33, -(2**33))
    if name == "projection":
        a, b = m.project(ne, m.start(ne, m.FULL))
        return a.real > 0 and abs(a.imag) + abs(b) < 1e-12
    if name == "vacuum":
        return abs(m.vacuum(*ne.k) - 0.432915316414) < 1e-10
    if name == "determinant":
        return abs(m.secular(*ne.k, 2, 0.461528002737)) < 1e-10
    if name == "spectrum":
        z = cmath.exp(0.461528002737j)
        matrix = m.tangent(*ne.k, 2, m.FULL)
        return min(abs(v - z) for v in m.np.linalg.eigvals(matrix)) < 1e-9
    if name == "fit":
        line = m.spectral([math.cos(0.53 * t) + 0.21 * math.sin(0.41 * t) for t in range(65)])
        return abs(line.frequency - 0.53) < 1e-9 and abs(line.modulus - 1) < 1e-9 and line.rms < 1e-9
    if name == "window":
        pred = m.Prediction(0.111399019, m.Line(0.111339833, 1, 0.5, 0))
        return pred.accepts(m.Line(0.11130, 1, 0.5, 0)) and not pred.accepts(m.Line(0.11140, 1, 0.5, 0))
    if name == "pole":
        line = m.Line(0.405, 1, 0.5, 0)
        return not m.Prediction(0.4, line).accepts(line)
    if name == "source":
        return m.packet(5)[28][0] < -(2**30) and m.packet(10)[24] == (2**30, -(2**30))
    if name == "moment":
        e = [0.0] * 128
        e[0], e[32] = 1, 2
        return abs(m.moment(e) - (0.2 + 0.8j)) < 1e-12
    if name == "track":
        points = [cmath.exp(2j * math.pi * (50 + t) / 128) for t in range(51)]
        return abs(m.track(points)[0] - 1 / math.sqrt(2)) < 1e-12
    if name == "derivative":
        return abs(m.speed(m.FULL) - 0.468884843) < 1e-9
    if name == "speed gate":
        return not m.packet_gate(0.469, 0.60, m.FULL)
    if name == "smooth":
        e = [0.02, 0.01, 0.005, -0.04]
        second = m.smooth(e, 3, 2)[2][0]
        vacuum = (e[1] + e[3] + e[2] - e[0]) / 2
        want = vacuum - 9 / 256 * sum(math.sin(2 * 355 / 904 * v) for v in (e[1], e[3]))
        return abs(second - want) < 1e-12
    if name == "scaling":
        return not m.scaling_gate(1)
    if name == "controls":
        return all(
            not m.History("probe", 0, [], [], [], [True, True, False], [True] * 3, a, b, b"").controls()
            for a, b in ((False, True), (True, False))
        )
    raise KeyError(name)


def exercise(source: str, observation: str) -> bool:
    module = ModuleType("_xb6_probe")
    module.__file__ = str(SOURCE)
    sys.modules[module.__name__] = module
    try:
        exec(compile(source, str(SOURCE), "exec"), module.__dict__)
        module.freeze()
        return probe(module, observation)
    finally:
        del sys.modules[module.__name__]


def main() -> int:
    src = SOURCE.read_text(encoding="utf-8")
    probes = sorted({r[3] for r in EDITS})
    for name in probes:
        if not exercise(src, name):
            raise RuntimeError("broken unmodified probe: " + name)
    killed = 0
    for label, old, new, observation in EDITS:
        if src.count(old) != 1 or old == new:
            raise RuntimeError("edit not unique: " + label)
        survived = exercise(src.replace(old, new), observation)
        killed += int(not survived)
        print("SURVIVED" if survived else "KILL", label, "|", observation)
    ok = killed == len(EDITS) and killed >= 16
    print("PASS" if ok else "FAIL", f"{killed}/{len(EDITS)} behavioral kills, {len(probes)} clean probes")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
