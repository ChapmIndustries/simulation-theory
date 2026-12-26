"""XB-4. Each isolated mutant must fail a specific passing test by AssertionError."""

import os
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
LAW = Path("src/simtheory/contracts/walk_waves.py")
TEST = Path("tests/test_walk_waves.py")
EDITS = (
    ("reverse-trits", "for r in RADII:", "for r in reversed(RADII):", "digits"),
    ("invert-rotation", "2 * r * d))", "-2 * r * d))", "digits"),
    ("double-angle", "1808 * B", "904 * B", "bins"),
    ("truncate-phase", "nearest_even(RADII[0] * h, 1808 * B)", "RADII[0] * h // (1808 * B)", "bins"),
    ("sum-coordinate", "(x - y) % self.w", "(x + y) % self.w", "geometry"),
    ("north-wrap", "i(x, y + 1)", "i(x, y - 1)", "geometry"),
    ("div-sign", "+ a[i][1] - a[down][1]", "- a[i][1] + a[down][1]", "geometry"),
    ("curl-sign", "- a[up][0] + a[i][0]", "+ a[up][0] - a[i][0]", "geometry"),
    ("dual-x", "b[i] - b[down]", "b[down] - b[i]", "geometry"),
    ("dual-y", "b[left] - b[i]", "b[i] - b[left]", "geometry"),
    ("east-sender", "psi[l].psi[:2]", "psi[r].psi[:2]", "hop"),
    ("north-coin", "psi[d].psi[:2], -1", "psi[d].psi[:2], 1", "hop"),
    ("west-no-conjugate", "bar(links[i][0])", "links[i][0]", "hop"),
    ("south-no-conjugate", "bar(links[i][1])", "links[i][1]", "hop"),
    ("tail-transport", "links[l][0]", "links[i][0]", "hop"),
    ("east-flux", "psi[r].weights[0]", "psi[i].weights[0]", "crossings"),
    ("south-flux", "- psi[i].weights[3]", "+ psi[i].weights[3]", "crossings"),
    ("kick-sign", "a - gain * x", "a + gain * x", "kick"),
    ("kick-strength", "PHASE_OFF else 355", "PHASE_OFF else 354", "kick"),
    ("switch", "gain = 0 if c.mode == PHASE_OFF", "gain = 0 if c.mode == FEEDBACK_OFF", "kick"),
    ("wrong-head", "mul(c.frames[r], x)", "mul(c.frames[u], x)", "frames"),
    ("wrong-tail", "tail = bar(c.frames[i])", "tail = c.frames[i]", "frames"),
    ("frame-scale", "den * c.F**2", "den * c.F", "frames"),
    ("root-magnetic", "encode(self.b[i])", "encode(0)", "root"),
)


def trial(body: bytes, targets: list[str], mutant: bool) -> None:
    with TemporaryDirectory(prefix="xb4-") as tmp:
        base = Path(tmp)
        (base / LAW.parent).mkdir(parents=True)
        (base / TEST.parent).mkdir()
        for path in (
            TEST,
            LAW.with_name("rational_phase_walk.py"),
            LAW.with_name("__init__.py"),
            LAW.parent.parent / "__init__.py",
        ):
            shutil.copyfile(ROOT / path, base / path)
        (base / LAW).write_bytes(body)
        nodes = [f"{TEST.as_posix()}::test_{name}" for name in targets]
        env = dict(os.environ, PYTHONPATH=str(base / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="")
        cmd = [sys.executable, "-B", "-m", "pytest", "-q", "--assert=plain", "--junitxml=results.xml", *nodes]
        result = subprocess.run(cmd, cwd=base, env=env, capture_output=True, text=True, timeout=60)
        if result.returncode != int(mutant):
            raise RuntimeError(f"unexpected exit {result.returncode} {nodes}\n{result.stdout}\n{result.stderr}")
        xml = ElementTree.parse(base / "results.xml")
        cases = sorted(c.get("name", "") for c in xml.findall(".//testcase"))
        failures = xml.findall(".//failure")
        if (
            cases != sorted("test_" + t for t in targets)
            or xml.findall(".//error")
            or xml.findall(".//skipped")
            or len(failures) != int(mutant)
            or any("AssertionError" not in f.get("message", "") or TEST.name not in (f.text or "") for f in failures)
        ):
            raise RuntimeError(f"no matching assertion evidence {nodes}\n{result.stdout}")


def main() -> None:
    body = (ROOT / LAW).read_bytes()
    clean = sorted({t for _, _, _, t in EDITS})
    trial(body, clean, False)
    print(f"clean={len(clean)} PASS")
    seen: set[str] = set()
    for label, old, new, target in EDITS:
        if old == new or body.count(old.encode()) != 1:
            raise RuntimeError(f"ambiguous edit {label}")
        changed = body.replace(old.encode(), new.encode())
        compile(changed, str(LAW), "exec")
        digest = sha256(changed).hexdigest()
        if digest in seen:
            raise RuntimeError(f"duplicate {label}")
        trial(changed, [target], True)
        seen.add(digest)
        print(f"KILL {label} test_{target} {digest}")
    if len(seen) < 15:
        raise RuntimeError("too few kills")
    print(f"assertion_kills={len(seen)}/{len(EDITS)} PASS")


if __name__ == "__main__":
    main()
