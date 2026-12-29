"""Run the complete XB-13 file against isolated single changes, with receipts."""

import difflib
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = "src/simtheory/contracts/massive_walker.py"
SOURCE = ROOT / PATH
CASES = [
    ("reverse-rotation", "u*a-v*b, v*a+u*b, u*c-v*d, v*c+u*d", "u*a+v*b, -v*a+u*b, u*c+v*d, -v*c+u*d"),
    ("no-loading", "rotate(s.psi, s.n, h)", "rotate(s.psi, s.n, 256)"),
    ("floor-bin", "256*s.k + 2*s.D**2", "256*s.k"),
    ("wrong-guide", "256*n//z", "128*n//z"),
    ("swap-links", 'if s.mode == "neutral" else dp', 'if s.mode == "neutral" else dp[::-1]'),
    ("neutral-leaks", 'if s.mode == "neutral" else dp', 'if False else dp'),
    ("clamp-lost", "tuple(-v for v in mobile)", "tuple(0*v for v in mobile)"),
    ("reverse-faraday", "(m//4)*(4*b0 - _curl(e0))", "(m//4)*(4*b0 + _curl(e0))"),
    ("no-induction", "m*e0 + _dual(b)", "m*e0 - _dual(b)"),
    ("use-old-E", "m*e0[k, i, i]+e[k, i, i]", "2*m*e0[k, i, i]"),
    ("support-leak", "m*m*s.supply + (work if powered else 0)", "m*m*s.supply + work"),
    ("no-refunds", "m*m*s.k + (0 if powered else work)", "m*m*s.k + (0 if powered else min(0,work))"),
    ("wrong-edge", "p = i + side*r", "p = i + side*r + 1"),
    ("inward-flux", "value += side*", "value -= side*"),
    ("unstaggered-shadow", "8*f-2*curl", "8*f"),
    ("missing-electric", "m*m*electric + magnetic", "magnetic"),
    ("wrong-magnet", "magnetic = (4-8*k)", "magnetic = (8*k-4)"),
    ("halve-recoil", "tuple(2*D*x for x in dp)", "tuple(D*x for x in dp)"),
]


def child(tag):
    # Override only this module in a fresh interpreter, before collection.
    # The real file remains pristine. Put the mutated text in linecache too.
    import importlib.util
    import linecache

    import pytest

    import simtheory.contracts as package

    old, new = {k: (a, b) for k, a, b in CASES}[tag]
    body = SOURCE.read_text()
    assert body.count(old) == 1
    body = body.replace(old, new)
    key = "simtheory.contracts.massive_walker"
    spec = importlib.util.spec_from_file_location(key, SOURCE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[key] = package.massive_walker = module
    linecache.cache[str(SOURCE)] = (len(body), None, body.splitlines(True), str(SOURCE))
    exec(compile(body, str(SOURCE), "exec"), module.__dict__)
    return pytest.main(["-p", "no:cacheprovider", "--tb=line", "-q", "tests/test_massive_walker.py"])


def main():
    body = SOURCE.read_text()
    kills = 0
    for name, old, new in CASES:
        assert body.count(old) == 1 and old != new
        mutant = body.replace(old, new)
        print("MUTANT", name, hashlib.sha256(mutant.encode()).hexdigest())
        print("".join(difflib.unified_diff(body.splitlines(True), mutant.splitlines(True),
                                          "a/"+PATH, "b/"+PATH, n=2)), end="")
        cmd = [sys.executable, "tests/massive_walker_mutants.py", name]
        print("argv", cmd, flush=True)
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True,
                           env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"))
        for key, data in [("stdout", p.stdout), ("stderr", p.stderr)]:
            print(key, len(data), "SHA-256", hashlib.sha256(data).hexdigest(), flush=True)
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()
        killed = (p.returncode == 1 and b"FAILED tests/test_massive_walker.py::" in p.stdout
                  and re.search(rb"\d+ failed", p.stdout) and b"ERROR " not in p.stdout)
        print("exit", p.returncode, "KILL" if killed else "REVIEW", name, flush=True)
        kills += int(bool(killed))
    print(f"KILLED {kills}/{len(CASES)}")
    if kills != len(CASES):
        raise SystemExit(1)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        raise SystemExit(child(sys.argv[1]))
    main()
