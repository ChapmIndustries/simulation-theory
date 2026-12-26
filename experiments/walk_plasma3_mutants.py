"""XB-3 fault injection. A kill requires a failing call of the named clean test."""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
LAW = Path("src/simtheory/contracts/rational_phase_walk.py")
TEST = Path("tests/test_rational_phase_walk.py")
EDITS = (
    ("round-ties-odd", "k % 2 == 1", "k % 2 == 0", "rounding"),
    ("drop-negative-bound", "abs(a) <= Q // 256", "a <= Q // 256", "angle_guard"),
    ("halve-link-sine", "4 * Q * a,", "2 * Q * a,", "unit_circle"),
    ("kick-sign", "self.V - 355 * self.U", "self.V + 355 * self.U", "first_kicks"),
    ("old-link", "nearest_even(self.Q * h,", "nearest_even(self.Q * self.V,", "first_kicks"),
    ("wrong-neighbor", "self.site(x - 1, y)", "self.site(x + 1, y)", "first_kicks"),
    ("no-west-conjugate", "[2:], 1, b, -c)", "[2:], 1, b, c)", "first_kicks"),
    ("north-sum", "[:2], -1, b, -c)", "[:2], 1, b, -c)", "first_kicks"),
    ("forget-denominator", "D * self.L, U,", "D, U,", "first_kicks"),
    ("flip-divergence", "delta + x - left", "delta + x + left", "balance_signs"),
    ("charge-linear", "self.s * self.s <<", "self.s <<", "charge_and_work"),
    ("wrong-crossing", "e - w, n - s", "w - e, s - n", "charge_and_work"),
    ("ampere-sign", "U = old - ax", "U = old + ax", "charge_and_work"),
    ("old-field-work", "(old + U) * ax", "2 * old * ax", "charge_and_work"),
    ("drop-impulse", "self.current[0] - jx", "self.current[0]", "charge_and_work"),
    ("connect-probe", "(0, 0) if self.mode == FEEDBACK_OFF else (jx, jy)", "(jx, jy)", "controls"),
    ("connect-phase", "self.V if self.mode == PHASE_OFF else", "self.V if False else", "controls"),
    ("skip-reflection", "(w, s) == (rotate(n, 1 + k), rotate(e, -1 + k))", "True", "checkpoints"),
)


def trial(body: bytes, names: list[str], *, mutant: bool) -> None:
    with TemporaryDirectory(prefix="xb3-") as tmp:
        base = Path(tmp)
        for path in (LAW, TEST):
            (base / path.parent).mkdir(parents=True)
        for package in (LAW.parent, LAW.parent.parent):
            (base / package / "__init__.py").touch()
        (base / LAW).write_bytes(body)
        shutil.copyfile(ROOT / TEST, base / TEST)
        env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONPATH=str(base / "src"))
        env.pop("PYTEST_ADDOPTS", None)
        nodes = [f"{TEST.as_posix()}::test_{name}" for name in names]
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "--junitxml=out.xml", *nodes],
            cwd=base,
            env=env,
            capture_output=True,
            text=True,
            timeout=90,
        )
        if result.returncode != int(mutant):
            raise RuntimeError(f"unexpected exit {result.returncode} for {names}\n{result.stdout}\n{result.stderr}")
        report = ElementTree.parse(base / "out.xml")
        cases = sorted(case.get("name", "") for case in report.findall(".//testcase"))
        if (
            cases != sorted("test_" + name for name in names)
            or report.findall(".//error")
            or report.findall(".//skipped")
            or len(report.findall(".//failure")) != int(mutant)
        ):
            raise RuntimeError(f"invalid evidence for {names}\n{result.stdout}")


def main() -> None:
    clean = sorted({name for _, _, _, name in EDITS})
    original = (ROOT / LAW).read_bytes()
    trial(original, clean, mutant=False)
    print(f"PASS clean={len(clean)}")
    seen: set[str] = set()
    for label, old, new, name in EDITS:
        if old == new or original.count(old.encode()) != 1:
            raise RuntimeError(f"edit not unique: {label}")
        body = original.replace(old.encode(), new.encode())
        compile(body, str(LAW), "exec")
        digest = hashlib.sha256(body).hexdigest()
        if digest in seen:
            raise RuntimeError(f"duplicate edit: {label}")
        seen.add(digest)
        trial(body, [name], mutant=True)
        print(f"KILL {label} {digest} test_{name}")
    print(f"PASS kills={len(seen)}/{len(EDITS)}")


if __name__ == "__main__":
    main()
