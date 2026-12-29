"""Apply one behavioural change at a time to isolated copies. No repo writes."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parents[1]
S = "src/simtheory/"
A = S + "contracts/reactive_subcycle.py"
I = S + "chem_insertion.py"
R = S + "chem_resolution.py"
M = S + "chem_mayer.py"
TEST = "tests/test_reactive_subcycle.py"
FILES = (
    A,
    I,
    R,
    M,
    TEST,
    "pyproject.toml",
    "experiments/reactive_md_rm3.py",
    "runs/2026-12-28_reactive_md_rm3_REGISTRATION.md",
    S + "__init__.py",
    S + "chem_equilibrium.py",
    S + "chem_shell.py",
    S + "contracts/__init__.py",
    S + "contracts/reactive_bend.py",
    S + "contracts/reactive_md/__init__.py",
    S + "contracts/reactive_md/blocks.py",
    S + "contracts/reactive_md/coordination.py",
    S + "reactive_fast.py",
    S + "contracts/reactive_water5.py",
)

# Only the named failing assertion/test counts. Collection failures never count.
CHANGES = (
    (A, "scale(v, n), j, -1", "scale(v, n), j, 1", "stagger"),
    (A, "scale(f.kick, 2)", "scale(f.kick, 1)", "stagger"),
    (A, "2 * n * n * b.MASS[e]", "2 * n * b.MASS[e]", "worked_example"),
    (A, "b.nearest(c, 2 * n * n * b.MASS[e])", "c // (2 * n * n * b.MASS[e])", "rounding"),
    (A, "b.dot(d, d) > b.Q**2", "b.dot(d, d) > 2*b.Q**2", "rounding"),
    (A, "16 * self.n**2 * BASE", "8 * self.n**2 * BASE", "worked_example"),
    (A, "(p, b.plus(u, f.kick))", "(u, u)", "stagger"),
    (A, "return 2 * abs(residual) + norm", "return 2 * abs(residual)", "bound"),
    (A, "wrap(s.x, d, s.box, 1)", "wrap(s.x, d, s.box, -1)", "worked_example"),
    (A, "h.update(self.n.to_bytes", "h.update((1).to_bytes", "domain"),
    (A, "range(ticks + 1)", "range(ticks)", "audit"),
    (R, "abs(diff) * k", "diff * k", "limits"),
    (R, '4 if k == "water" else 8', '4 if k == "water" else 4', "grid"),
    (R, "a > b1 > c > 0", "a >= b1 > c > 0", "grid"),
    (M, "-0.5 * float", "0.5 * float", "integrals"),
    (M, "bound - CORE_VOLUME - 2 * shell", "bound - CORE_VOLUME + 2 * shell", "marked"),
    (M, "return c * bound,", "return c * edge,", "marked"),
    (I, "1.5 * (sh.N - 1) - 1", "1.5 * (sh.N - 1)", "support"),
    (I, "(1 + overlap * factor)", "(1 + factor)", "support"),
    (I, "if not any(k != TAG", "if True or not any(k != TAG", "component"),
    (I, "return 1 if any(not row[3]", "return 1 if any(row[3]", "insert"),
    (I, "(d + s + r)", "(d + r)", "pooled"),
    (I, "stdev(loo) * (len(rows) - 1)", "stdev(loo) * len(rows)", "pooled"),
    (I, "3.5 * sqrt", "3.0 * sqrt", "decisions"),
    (I, "B1=abs(dev) <= bound", "B1=dev <= bound", "decisions"),
)


def invoke(root: Path, test: str) -> bool:
    target = TEST + ("::test_" + test if test else "")
    cmd = [sys.executable, "-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider", target]
    env = dict(os.environ, PYTHONPATH="src:.", PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    p = subprocess.run(cmd, cwd=root, env=env, capture_output=True, check=False)
    print("argv", cmd, "exit", p.returncode)
    for name, raw in (("stdout", p.stdout), ("stderr", p.stderr)):
        print(name, "bytes", len(raw), "SHA-256", sha256(raw).hexdigest(), flush=True)
        sys.stdout.buffer.write(raw)
        sys.stdout.buffer.flush()
    if not test:
        return p.returncode == 0
    return p.returncode == 1 and ("FAILED " + target).encode() in p.stdout


def main() -> None:
    with TemporaryDirectory() as folder:
        root = Path(folder)
        for filename in FILES:
            dest = root / filename
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(BASE / filename, dest)
        print("clean control")
        if not invoke(root, ""):
            raise RuntimeError("control failed")
        killed = 0
        for index, (path, old, new, test) in enumerate(CHANGES, 1):
            file = root / path
            original = file.read_text()
            if original.count(old) != 1:
                raise RuntimeError(f"mutation target {index} not unique")
            file.write_text(original.replace(old, new))
            print(index, path, repr(old), "->", repr(new))
            try:
                dead = invoke(root, test)
                killed += int(dead)
                print("KILLED" if dead else "SURVIVED")
            finally:
                file.write_text(original)
        print(f"killed {killed}/{len(CHANGES)}")
        if killed != len(CHANGES):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
