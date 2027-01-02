"""Run targeted EM3D faults in fresh Python interpreters without editing the tree."""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCALAR = "contracts.lattice_em_3d"
LEDGER = "em_ledger"
CONE = "em_cone"
S = "tests/test_lattice_em_3d.py::test_"
L = "tests/test_em_3d_ledger.py::test_"
C = "tests/test_em_cone_3d.py::test_"
A = "tests/test_em_3d_arrays.py::test_"
EDGE = S + "edge_counterexample_and_ties"
MAG = S + "edge_invariants"
BIND = L + "edge_claims_and_law_binding"
FAULTS = (
    ("floor", SCALAR, "round_half_even_div(curl, DEN)", "(curl // DEN)", S + "half_even"),
    ("reverse-Faraday", SCALAR, "-= round_half_even_div", "+= round_half_even_div", S + "cyclic_impulse"),
    ("old-face", SCALAR, "s.curl_b(x, y, z)", "self.curl_b(x, y, z)", S + "cyclic_impulse"),
    ("drop-z-derivative", SCALAR, "b[f][y][x]", "b[z][y][x]", S + "cyclic_impulse"),
    ("flip-Ampere", SCALAR, "e[z][y][x] += curl", "e[z][y][x] -= curl", S + "cyclic_impulse"),
    ("strict-threshold", SCALAR, "max(scores) >= THRESHOLD", "max(scores) > THRESHOLD", S + "drift_tie_and_threshold"),
    ("tie-last", SCALAR, "scores.index(max(scores))", "5 - scores[::-1].index(max(scores))", S + "drift_tie_and_threshold"),
    ("reverse-backflow", SCALAR, "[tz][ty][tx] += sign", "[tz][ty][tx] -= sign", S + "drift_tie_and_threshold"),
    ("forget-neg", SCALAR, "min(scores) <= -THRESHOLD", "False", S + "opposite_crossings_and_no_intermediate_overflow"),
    ("drop-div-z", SCALAR, "- self.ez[z - 1][y][x])", "- self.ez[z][y][x])", S + "3d_gauss_and_populations"),
    ("accept-overflow", SCALAR, "s.validate()\n        return s", "return s", S + "atomic_rejection"),
    ("root-domain", SCALAR, 'b"st-em3d-root"', 'b"st-em-root"', S + "codec"),
    ("root-swap", SCALAR, "self.depth, self.tick))", "self.tick, self.depth))", S + "codec"),
    ("array-half-up", SCALAR, "c + 1 + ((c >> 2) & 1)", "c + 2", A + "vacuum_differential"),
    ("array-wrap", SCALAR, "if wide:\n        fields", "if False:\n        fields", A + "array_checks_and_extremes"),
    ("cone-radius", CONE, "self._grow(self._grow(need))", "self._grow(need)", C + "lazy_footprint_cache_and_overlap"),
    ("cone-z", CONE, "(2, 3, 0, 1, 5, 4)", "(2, 3, 0, 1, 4, 5)", C + "radius_two_is_necessary_along_z"),
    ("cone-skip-face-check", CONE, "_check_words(faces[c])", "pass", C + "adjacent_face_overflow_is_local"),
    ("omit-A1", LEDGER, "before.token_totals() != after.token_totals()", "False", L + "snapshot_header_and_local_audits"),
    ("omit-A2", LEDGER, "before.gauss_residuals() != after.gauss_residuals()", "False", L + "snapshot_header_and_local_audits"),
    ("trust-tip", LEDGER, "if root != block.state_root or", "if", L + "three_dimensional_preimage_and_replay"),
    ("skip-link", LEDGER, "block.parent_hash != parent.hash()", "False", L + "snapshot_header_and_local_audits"),
    ("skip-anchor", LEDGER, "L.H(person, data) != trusted_root", "False", L + "three_dimensional_preimage_and_replay"),
    ("edge-as-face", SCALAR, "edge_law = self.ruleset == RULESET_EDGE_CURL_3D", "edge_law = False", EDGE),
    ("edge-floor", SCALAR, "round_half_even_div(value, DEN)", "(value // DEN)", EDGE),
    ("edge-half-up", SCALAR, "round_half_even_div(value, DEN)", "((value + 2) // DEN)", EDGE),
    ("edge-float", SCALAR, "round_half_even_div(value, DEN)", "round(value / DEN)", EDGE),
    ("edge-double-round", SCALAR, "b[z][y][x] -= curl", "b[z][y][x] -= round_half_even_div(curl, DEN)", EDGE),
    ("edge-sign", SCALAR, "b[z][y][x] -= curl", "b[z][y][x] += curl", EDGE),
    ("edge-miss-x", SCALAR, "edge(c[z][y][r])", "c[z][y][r]", MAG),
    ("edge-skip-J", SCALAR, "for x, y, z, direction, sign in self.moves():",
     "for x, y, z, direction, sign in (() if edge_law else self.moves()):", EDGE),
    ("divB-backward-x", SCALAR, "self.bx[z][y][(x + 1)", "self.bx[z][y][(x - 1)", MAG),
    ("divB-drop-y", SCALAR, "self.by[z][(y + 1) % self.height]", "self.by[z][y]", MAG),
    ("divB-drop-z", SCALAR, "self.bz[(z + 1) % self.depth]", "self.bz[z]", MAG),
    ("array-round-face", SCALAR, "_array_curl(quarter(fields[:3]), True)",
     "quarter(_array_curl(fields[:3], True))", A + "vacuum_differential"),
    ("cone-round-face", CONE, "if self._cp.ruleset == RULESET_EDGE_CURL_3D:", "if False:", C + "against_box"),
    ("cone-edge-sign", CONE, "+ round_half_even_div(e, DEN)", "- round_half_even_div(e, DEN)", C + "against_box"),
    ("skip-divB", LEDGER, "before.magnetic_divergence() != after.magnetic_divergence()", "False", BIND),
    ("allow-law-switch", LEDGER, "if block.ruleset != parent.ruleset:", "if False:", BIND),
    ("decode-old-law", LEDGER, "EMState3D.vacuum(w, h, depth, law)", "EMState3D.vacuum(w, h, depth)",
     L + "three_dimensional_preimage_and_replay"),
)
# Read exactly one replacement module on stdin, before loading any dependent tests.
BOOT = """
import importlib, importlib.util, sys
name = sys.argv[1]
parent, attr = name.rsplit('.', 1)
package = importlib.import_module(parent)
spec = importlib.util.find_spec(name)
module = importlib.util.module_from_spec(spec)
sys.modules[name] = module
setattr(package, attr, module)
exec(compile(sys.stdin.buffer.read(), spec.origin, 'exec'), vars(module))
import pytest
raise SystemExit(pytest.main(['-q', '-x', '--tb=no', '-p', 'no:cacheprovider', sys.argv[2]]))
"""


def run(args: list[str], code: bytes = b"") -> subprocess.CompletedProcess[bytes]:
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    p = subprocess.run([sys.executable, "-B", *args], input=code, cwd=ROOT, env=env, capture_output=True, timeout=120)
    for label, data in (("stdout", p.stdout), ("stderr", p.stderr)):
        print(label, len(data), hashlib.sha256(data).hexdigest())
        print(data.decode(), end="")
    return p


def main() -> int:
    selected = sorted({fault[-1] for fault in FAULTS})
    if run(["-m", "pytest", "-q", *selected]).returncode:
        raise RuntimeError("clean test control failed")
    kills = 0
    for label, module, old, new, test in FAULTS:
        path = (ROOT / "src/simtheory" / module.replace(".", "/")).with_suffix(".py")
        source = path.read_text()
        if source.count(old) != 1:
            raise ValueError(f"nonunique mutation site: {label}")
        data = source.replace(old, new).encode()
        compile(data, str(path), "exec")
        p = run(["-c", BOOT, "simtheory." + module, test], data)
        killed = p.returncode == 1 and ("FAILED " + test).encode() in p.stdout and b"1 failed" in p.stdout
        print("KILL" if killed else "UNRESOLVED", label, test, flush=True)
        kills += int(killed)
    print(f"mutations killed {kills}/{len(FAULTS)}")
    return int(kills != len(FAULTS))


if __name__ == "__main__":
    raise SystemExit(main())
