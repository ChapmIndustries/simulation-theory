"""Isolated single faults against a clean copy. No edits to the working tree."""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src/simtheory/contracts/chemistry_em_3d.py"
TEST = "tests/test_chemistry_em_3d.py"
CASES = (
    ("split-floor", "md.nearest(v * u, D)", "v * u // D", "split_and_gather"),
    ("z-upper", "layer + 1, high", "layer, high", "vertical"),
    ("sign-swap", "pos if q > 0 else neg", "neg if q > 0 else pos", "vertical"),
    ("one-path", "for point in (start, end):", "for point in (start,):", "seams"),
    ("vertical-sign", "flow -= residue", "flow += residue", "seams"),
    ("wrong-link", "links[2, i, j, k % n]", "links[2, i, j, (k+1) % n]", "seams"),
    ("no-z-kick", "q * ce.IMPULSE * total", "(i!=2) * q * ce.IMPULSE * total", "vertical"),
    ("charge-sign", "q * ce.IMPULSE * total", "abs(q) * ce.IMPULSE * total", "vertical"),
    ("micro-z", "(pos[2] + dz) % frame.box", "pos[2]", "receipts[32]"),
    ("trial-position", "electric(pred, frame, self.labels)", "electric(pred, trial, self.labels)", "predictor"),
    (
        "skip-corrector",
        "kick = corrected(kick, electric(pred, frame, self.labels))",
        "kick = self.electric",
        "predictor",
    ),
    ("reverse-J", "[z][y][x] -= v", "[z][y][x] += v", "vertical"),
    ("raw-field", "(raw - cross) * UNIT", "raw * UNIT", "vertical"),
    ("omit-support", "s[a] -= sign", "s[a] += sign", "receipts[1]"),
    ("old-work", "g[i][z][y][x] + h[i][z][y][x]", "2*g[i][z][y][x]", "vertical"),
    ("rounding-sign", "error += defect", "error -= defect", "receipts[1]"),
    ("accept-band", "abs(energy.total - reference) > band", "False", "guards"),
    ("root-schedule", "bytes([self.steps])", "bytes([1])", "snapshot"),
)
RUN = """import simtheory.contracts,sys,pytest
simtheory.contracts.__path__.insert(0,sys.argv[1])
from simtheory.contracts import chemistry_em_3d as law
from pathlib import Path
assert Path(law.__file__).parent==Path(sys.argv[1])
sys.exit(pytest.main(['-q','--tb=no','-p','no:cacheprovider',sys.argv[2]]))
"""


def probe(source: str, target: str) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / MODULE.name).write_text(source)
        env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        p = subprocess.run(
            [sys.executable, "-B", "-c", RUN, tmp, target], cwd=ROOT, env=env, capture_output=True, timeout=120
        )
    for name, data in (("stdout", p.stdout), ("stderr", p.stderr)):
        print(target, name, len(data), "SHA-256", hashlib.sha256(data).hexdigest(), flush=True)
        print(data.decode(), end="", flush=True)
    if p.returncode == 1 and ("FAILED " + target) not in p.stdout.decode():
        raise RuntimeError("unrelated failure")
    return p.returncode


def main() -> None:
    clean = MODULE.read_text()
    if probe(clean, TEST) != 0:
        raise RuntimeError("clean suite")
    for name, old, new, node in CASES:
        if clean.count(old) != 1:
            raise RuntimeError(f"ambiguous {name}: {clean.count(old)}")
        if probe(clean.replace(old, new), TEST + "::test_" + node) != 1:
            raise RuntimeError(f"survived or invalid: {name}")
        print("KILLED", name, node, flush=True)
    print(len(CASES), "of", len(CASES), "killed")


if __name__ == "__main__":
    main()
