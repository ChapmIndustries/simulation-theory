"""XB-8 single source substitutions. Uncaught exceptions abort the trial."""

from __future__ import annotations

import runpy
import sys
from hashlib import sha256
from pathlib import Path
from types import ModuleType

from simtheory.contracts import walk_crossed

ROOT = Path(__file__).resolve().parents[1]
FILES = {"law": Path(walk_crossed.__file__), "analysis": ROOT / "src/simtheory/walk_crossed8.py"}
# A kill requires a different observable on the same input as a passing baseline.
EDITS = (
    ("lost-Faraday-factor", "field", "[4 * e]", "[e]"),
    ("frame-sign", "frame", "(-self.b * x * y)", "(self.b * x * y)"),
    ("frame-no-y", "frame", "(-self.b * x * y)", "(-self.b * x)"),
    ("static-electric-link", "links", "self.e * (t % Q)", "self.e * 0"),
    ("short-clock", "links", "self.e * (t % Q)", "self.e * (t % D)"),
    ("magnetic-A-sign", "hop", "else self.b * x", "else -self.b * x"),
    ("magnetic-B-sign", "hop", "-self.b * y if", "self.b * y if"),
    ("drop-flux", "hop", "edge = edges[d % 2]", "edge = 0 * edges[d % 2]"),
    ("transpose-hop", "hop", "ids[d], (dy, dx)", "ids[d], (dx, dy)"),
    ("reverse-hop", "hop", "ids[d], (dy, dx)", "ids[d], (-dy, -dx)"),
    ("forward-slot", "hop", "(d + 2) % 4", "(d + 0) % 4"),
    ("wrong-axis-link", "hop", "edges[d % 2]", "edges[1 - d % 2]"),
    ("omit-conjugation", "hop", "else -edge", "else edge"),
    ("identity-coin", "hop", "mix(psi, G)", "psi"),
    ("no-electric-kick", "hop", "k = self.e * t", "k = 0"),
    ("preincrement", "hop", "k = self.e * t", "k = self.e * (t + 1)"),
    ("double-electric", "hop", "k = self.e * t", "k = 2 * self.e * t"),
    ("east-sign", "hop", "twist(out[2], -k)", "twist(out[2], k)"),
    ("west-sign", "hop", "twist(out[0], k)", "twist(out[0], -k)"),
    ("cyclic-no-sign", "hop", "np.negative(part, out=part)", "np.positive(part, out=part)"),
    ("drop-half-turn", "hop", "divmod(k % Q, D)", "divmod(k % D, D)"),
    ("x-current", "sign", "(west - east)", "(east - west)"),
    ("y-current", "sign", "(south - north)", "(north - south)"),
    ("one-box", "filter", "for u in range(w)", "for u in range(1)"),
    ("half-separation", "filter", "2 * w * (j - i)", "w * (j - i)"),
    ("lose-winding-sign", "orbit", "turns -= 1", "turns += 1"),
    ("accept-tiny-orbit", "orbit", "min(radii) >= F // 4", "min(radii) >= F // 16"),
    ("ignore-parallel", "bands", "abs(b * x)", "0"),
    ("loose-drift", "bands", "5 if half else 10", "5 if half else 7"),
    ("drop-telescope", "budget", "-U * (cp[1] - c[1])", "0 * (cp[1] - c[1])"),
    ("wrong-lattice-sign", "budget", "(cb - U) * kp[1]", "(U - cb) * kp[1]"),
)


def evaluate(path, body, probe, key):
    name = "simtheory.contracts._crossed_trial"
    module = ModuleType(name)
    module.__package__ = "simtheory.contracts"
    module.__file__ = str(path)
    sys.modules[name] = module
    try:
        exec(compile(body, str(path), "exec"), module.__dict__)
        return probe(module, key)
    finally:
        del sys.modules[name]


def main():
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    tests = runpy.run_path(str(ROOT / "tests/test_walk_crossed8.py"))
    tests["ex"].freeze()
    killed = 0
    for label, key, old, new in EDITS:
        group = "law" if key in ("field", "frame", "links", "hop") else "analysis"
        path = FILES[group]
        probe = tests[group + "_probe"]
        source = path.read_text(encoding="utf-8")
        if source.count(old) != 1 or not evaluate(path, source, probe, key):
            raise RuntimeError(f"ambiguous edit or failed clean probe: {label}")
        changed = source.replace(old, new)
        survived = evaluate(path, changed, probe, key)
        killed += int(not survived)
        print("SURVIVE" if survived else "KILL", label, key, sha256(changed.encode()).hexdigest())
    print(f"XB-8 mutants killed={killed}/{len(EDITS)}")
    return 0 if killed == len(EDITS) and killed >= 16 else 1


if __name__ == "__main__":
    raise SystemExit(main())
