"""KC single-edit source mutants. Run with python -m experiments.spot_mutants.

Run the original test first. Count only a normal pytest assertion failure
in the named test. A syntax, import or collection failure is not a kill.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from simtheory import em_spot

ROOT = Path(__file__).resolve().parents[1]
TEST = "tests/test_spot_crossover.py"
LINK = "reject_bad_parent_or_tick"
DATA = "each_authenticated_region_and_exact_end"
DRAW = "sample_all_sixteen_bits_and_bind_inputs"
CACHE = "exact_dirty_paths_and_old_version"
CODEC = "independent_codec_and_adjacent_pairing"
EDITS = (
    ("ignore parent", LINK, " or link != parent.hash()", ""),
    ("skip tick", LINK, " or tick != parent.height + 1", ""),
    ("ignore law", LINK, " or law != RULE", ""),
    ("ignore nonce", DRAW, "u32(k) + nonce", "u32(k) + bytes(32)"),
    ("ignore header in draw", DRAW, "seed = tip.hash()", "seed = bytes(32)"),
    ("halve population", DRAW, "mask = tip.side * tip.side - 1", "mask = tip.side * tip.side // 2 - 1"),
    ("omit leaf position", CODEC, 'b"jc-em-leaf", u32(i) + raw', 'b"jc-em-leaf", raw'),
    ("unordered children", CODEC, 'b"jc-em-pair", left + right', 'b"jc-em-pair", b"".join(sorted((left, right)))'),
    ("skip old root", DATA, "if _root(tip.side", "if tip.height and _root(tip.side"),
    ("skip new root", DATA, "if _root(tip.side", "if not tip.height and _root(tip.side"),
    ("ignore tail", DATA, "if stream.read(1):", "if False:"),
    ("allow duplicates", "canonical_challenges_and_limits", "sorted(set(indices))", "sorted(indices)"),
    ("skip comparison", "replay_checks_each_owner_field", "return local == outputs", "return True"),
    ("miss owner zero", CACHE, "if raw != previous.owners[i]", "if i and raw != previous.owners[i]"),
    ("stale parents", CACHE, "dirty = {i >> 1 for i in dirty}", "dirty = set()"),
    ("stale unchanged tick", CACHE, "self.root = _root(",
     "self.root = previous.root if previous is not None and not self.changed else _root("),
)
# Resolve only the edited module from the private directory. No checkout changes.
BOOT = """
import sys, pathlib, simtheory
simtheory.__path__.insert(0, sys.argv[1])
from simtheory import em_spot
assert pathlib.Path(em_spot.__file__).parent == pathlib.Path(sys.argv[1])
import pytest
sys.exit(pytest.main(['-q', '--tb=short', '-p', 'no:cacheprovider', sys.argv[2]]))
"""


def exercise(source: str, name: str, test: str, mutant: bool) -> None:
    target = TEST + "::test_" + test
    compile(source, "em_spot.py", "exec")
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "em_spot.py").write_text(source, encoding="utf-8")
        print(f"== {name} | {target} ==", flush=True)
        result = subprocess.run(
            [sys.executable, "-B", "-c", BOOT, tmp, target],
            env={**os.environ, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "PYTHONPATH": str(ROOT / "src")},
            cwd=ROOT, capture_output=True, timeout=90,
        )
    sys.stdout.buffer.write(result.stdout)
    sys.stderr.buffer.write(result.stderr)
    sys.stdout.flush()
    sys.stderr.flush()
    if mutant:
        assertion = any(line.startswith((b"E   AssertionError: assert ", b"E   assert "))
                        for line in result.stdout.splitlines())
        if (result.returncode != 1 or not assertion
                or b"FAILED " + target.encode() not in result.stdout or b"ERROR " in result.stdout):
            raise RuntimeError("survival or invalid kill: " + name)
    elif result.returncode:
        raise RuntimeError("original failed: " + name)


def main() -> None:
    text = Path(em_spot.__file__).read_text(encoding="utf-8")
    for test in dict.fromkeys(row[1] for row in EDITS):
        exercise(text, "original", test, False)
    for name, test, old, new in EDITS:
        if text.count(old) != 1:
            raise ValueError("ambiguous mutation: " + name)
        exercise(text.replace(old, new), name, test, True)
    print(f"KILLED {len(EDITS)}/{len(EDITS)}")


if __name__ == "__main__":
    main()
