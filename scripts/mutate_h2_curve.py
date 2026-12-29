"""Run one control and independent semantic mutants without editing the checkout."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
CORE = "src/simtheory/quantum/h2_curve.py"
HW = "src/simtheory/quantum/h2_draft.py"
TEST = "tests/test_h2_curve.py"
FILES = ("pyproject.toml", "src/simtheory/__init__.py", "src/simtheory/contracts/__init__.py",
         "src/simtheory/contracts/reactive_md.py", "src/simtheory/quantum/__init__.py", CORE, HW, TEST)

CHANGES = (
    ("length conversion", CORE, "r_a / BOHR_A", "r_a * BOHR_A"),
    ("primitive exponent", CORE, "3.42525091", "3.42502591"),
    ("kinetic polynomial", CORE, "(3 - 2 * t)", "(3 - t)"),
    ("Boys origin", CORE, "1.0 if t == 0.0", "0.5 if t == 0.0"),
    ("Coulomb density", CORE, "a.p + b.p", "a.p + 2 * b.p"),
    ("nuclear repulsion", CORE, "nuclear = 1 / r", "nuclear = 0.0"),
    ("exchange sign", CORE, "k = (u - v)", "k = (v - u)"),
    ("odd sector", CORE, "jgu - k + nuclear", "jgu + k + nuclear"),
    ("Z convention", CORE, "(g2 - u2) / 2", "(u2 - g2) / 2"),
    ("Ry phase", CORE, "atan2(-self.x", "atan2(self.x"),
    ("half angle", CORE, "sin(theta / 2)", "sin(theta)"),
    ("upper eigenvalue", CORE, "float(lo), float(hi)", "float(lo), float(lo)"),
    ("finite reference", CORE, "(2 * atom_energy() - e)", "(energy(3.0) - e)"),
    ("ledger units", CORE, "potential, rm.ONE", "potential, rm.UNIT"),
    ("readout bias", HW, "2 * 0.0125", "1 * 0.0125"),
    ("shot variance", HW, "sqrt(var)", "sqrt(2 * var)"),
    ("family tails", HW, "0.05 / 48", "0.05 / 24"),
    ("inclusive gate", HW, "low <= row.zero <= high", "low < row.zero < high"),
    ("last basis ignored", HW, "passed &= low <= row.zero <= high", "passed &= j == 23 or low <= row.zero <= high"),
    ("identity missing", HW, "value = h.i", "value = 0.0"),
    ("one basis budget", HW, "len(GRID) * len(BASES)", "len(GRID)"),
)


def trial(label: str, module: str = "", before: str = "", after: str = "") -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for rel in FILES:
            (d / rel).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(ROOT / rel, d / rel)
        if module:
            path = d / module
            old = path.read_text(encoding="utf-8")
            if old.count(before) != 1:
                raise ValueError(f"not a single change: {label}")
            path.write_text(old.replace(before, after), encoding="utf-8")
        # Resolve relative optional dependency paths before switching working directory.
        extra = [str(Path(p).resolve()) for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p]
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(d / "src"), *extra]), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        args = [sys.executable, "-m", "pytest", "-x", "-q", "--tb=line", "--junitxml=case.xml", TEST]
        run = subprocess.run(args, capture_output=True, cwd=d, env=env, timeout=90, check=False)
        print(f"{label} | {' '.join(args)} | exit {run.returncode}")
        for channel, data in (("stdout", run.stdout), ("stderr", run.stderr)):
            print(f"{channel} {len(data)} bytes SHA-256 {hashlib.sha256(data).hexdigest()}", flush=True)
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()
        tree = ElementTree.parse(d / "case.xml")
        failures = tree.findall(".//failure")
        if tree.findall(".//error"):
            raise RuntimeError(f"test error in {label}")
        if not module:
            return run.returncode == 0 and len(tree.findall(".//testcase")) > len(tree.findall(".//skipped"))
        return (run.returncode == 1 and len(failures) == 1
                and "assert " in failures[0].get("message", ""))


def main() -> None:
    if not trial("control"):
        raise SystemExit("baseline failed")
    caught = 0
    for change in CHANGES:
        killed = trial(*change)
        caught += int(killed)
        print(change[0], "KILLED" if killed else "NOT KILLED")
    print("assertion kills", caught, "of", len(CHANGES))
    if caught != len(CHANGES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
