"""Run complete test file against isolated copies. Preserve raw streams and diffs."""
from __future__ import annotations

import difflib
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
KERNEL = "src/simtheory/contracts/reactive_bend.py"
TEST = "tests/test_reactive_bend.py"
CHANGES = (
    ("angle sign", "e = c + (25038", "e = c - (25038"),
    ("bend stiffness", "437 * wa * wb", "337 * wa * wb"),
    ("no arm taper", "437 * wa * wb", "437 * S * S"),
    ("no shared O", "if (i, j) in shared:", "if False:"),
    ("order dependent", "in sorted(oxygen.items())", "in oxygen.items()"),
    ("lost double bond", "w *= 2", "w *= 1"),
    ("flat order", "if x <= 0:", "if x <= 10*S:"),
    ("Hermite slope", "2*(y-z) + dy + dz", "2*(y-z) + dy - dz"),
    ("linear switch", "return S - ((t**3 * (10*S*S - 15*t*S + 6*t*t)) >> 384)", "return S-t"),
    ("frozen radial", "values[edge] = radial(kind, dot(x, x))", "values[edge] = original"),
    ("frozen angular", "edges[edge] = tuple(x)", "edges[edge] = d"),
    ("reversed kick", "pair[0] - pair[1]", "pair[1] - pair[0]"),
    ("no reaction", "kick[j][axis] -= jolt", "kick[j][axis] -= 0"),
    ("floor drift", "nearest(a, MASS[el]) for a in v", "a // MASS[el] for a in v"),
    ("wrong inverse", "plus(self.p, f.kick, -1)", "plus(self.p, f.kick, 1)"),
    ("lost image", "(x-y+half) % box - half", "x-y"),
    ("kinetic factor", "4*MASS[e]", "2*MASS[e]"),
    ("skip endpoint", "range(ticks+1)", "range(ticks)"),
    ("bound removed", "2*abs(residual)+norm", "0"),
    ("partial halo", "(-1, 0, 1)] for a in key", "(0, 1)] for a in key"),
)


def main():
    cmd = [sys.executable, "-m", "pytest", "-q", "--tb=short", TEST]
    env = dict(os.environ, PYTHONPATH="src:.", PYTHONDONTWRITEBYTECODE="1",
               PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    source = (ROOT/KERNEL).read_text()
    killed = 0
    with TemporaryDirectory() as temp:
        work = Path(temp)
        for item in (TEST, "src/simtheory/__init__.py", "src/simtheory/chem_shell.py",
                     "src/simtheory/chem_equilibrium.py", "src/simtheory/contracts/__init__.py",
                     "src/simtheory/contracts/reactive_md/__init__.py",
                     "src/simtheory/contracts/reactive_md/blocks.py",
                     "src/simtheory/contracts/reactive_md/coordination.py",
                     "src/simtheory/reactive_fast.py",
                     "src/simtheory/contracts/reactive_water5.py",
                     "src/simtheory/contracts/reactive_subcycle.py"):
            (work/item).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT/item, work/item)
        for ix, (label, before, after) in enumerate((("control", source, source), *CHANGES)):
            if source.count(before) != 1:
                raise ValueError(label)
            body = source.replace(before, after)
            (work/KERNEL).write_text(body)
            print(f"CASE {ix:02} {label}")
            print("".join(difflib.unified_diff(source.splitlines(True), body.splitlines(True),
                                               "a/"+KERNEL, "b/"+KERNEL, n=2)), end="")
            r = subprocess.run(cmd, cwd=work, env=env, capture_output=True)
            print("ARGV", cmd, "EXIT", r.returncode)
            for stream, data in (("stdout", r.stdout), ("stderr", r.stderr)):
                print(stream, len(data), "SHA-256", hashlib.sha256(data).hexdigest(), flush=True)
                sys.stdout.buffer.write(data)
                sys.stdout.buffer.flush()
                if data and not data.endswith(b"\n"):
                    print()
            if ix == 0 and r.returncode:
                raise SystemExit("baseline failed")
            failure = b"assert " in r.stdout or b"DID NOT RAISE" in r.stdout
            if ix and r.returncode == 1 and b"FAILED tests/" in r.stdout and failure:
                killed += 1
                print("KILLED")
            elif ix:
                print("UNCONFIRMED")
    print("Confirmed", killed, "of", len(CHANGES))
    if killed != len(CHANGES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
