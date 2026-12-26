"""XB-2 fault injection. Run each real source substitution in a fresh temporary tree."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
TEST = Path("tests/test_walk_plasma2.py")
RUN = Path("experiments/walk_plasma2.py")
CONTRACTS = Path("src/simtheory/contracts")
BR = CONTRACTS / "backreaction.py"
GW = CONTRACTS / "quantum_walk_gauge.py"
CS = CONTRACTS / "closed_system.py"
WITNESS = "match_witness"
PAIR = "closed_edge_and_controls"
EDITS = (
    ("kick-sign", BR, "k - e // DEN", "k + e // DEN", WITNESS),
    ("old-links", BR, "after = ready.step(layer)", "after = replace(w.step(layer), links=ready.links)", WITNESS),
    ("ignore-q", GW, "rotate(z, charge * k)", "rotate(z, k)", WITNESS),
    ("swap-ports", GW, "return s, d", "return d, s", WITNESS),
    ("wrong-Faraday", BR, "-= old.curl_e(x, y) // DEN", "+= old.curl_e(x, y) // DEN", "scaling_and_false_alias[full]"),
    ("minus-sign", CS, "+ jm[0][y][x] + cx", "- jm[0][y][x] + cx", PAIR),
    ("omit-minus-y", CS, "+ jm[1][y][x] + cy", "+ cy", "vertical_negative_current"),
    ("round-k", BR, 'raise ValueError("fractional charge per weight")', "return 0", "fractional_scale"),
    ("floor-E", BR, "if any(e % DEN for row in field for e in row):", "if False:", "no_subquantum_electric_step"),
    ("live-control", RUN, '0 if mode == "source-off" else 2', "2", "control_switches"),
    ("wrong-port", RUN, "get((3, 0), EMPTY)[0]", "get((3, 0), EMPTY)[1]", WITNESS),
    ("skip-root", RUN, "and root == b.state_root()", "", "replay_checks_roots"),
    (
        "skip-Ampere",
        RUN,
        "ox + bz - em.bz[y - 1][x] - ex == current.get((x, y, 0), 0)",
        "True",
        "audit_catches_uniform_defect",
    ),
)


def run(names: list[str], edit: tuple[Path, bytes] | None = None) -> None:
    nodes = [f"{TEST.as_posix()}::test_{name}" for name in names]
    with TemporaryDirectory(prefix="xb2-") as directory:
        base = Path(directory)
        shutil.copytree(ROOT / "src", base / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for path in (TEST, RUN):
            (base / path.parent).mkdir(exist_ok=True)
            shutil.copyfile(ROOT / path, base / path)
        if edit is not None:
            path, body = edit
            (base / path).write_bytes(body)
        env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONPATH=str(base / "src"))
        env.pop("PYTEST_ADDOPTS", None)
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "--junitxml=log.xml", *nodes],
            cwd=base,
            env=env,
            capture_output=True,
            text=True,
            timeout=90,
        )
        want = int(edit is not None)
        if result.returncode != want:
            raise RuntimeError(f"unexpected exit {result.returncode} for {names}\n{result.stdout}\n{result.stderr}")
        log = ElementTree.parse(base / "log.xml")
        actual = sorted(case.get("name", "") for case in log.findall(".//testcase"))
        if (
            actual != sorted("test_" + name for name in names)
            or log.findall(".//error")
            or log.findall(".//skipped")
            or len(log.findall(".//failure")) != want
        ):
            raise RuntimeError(f"invalid evidence for {names}\n{result.stdout}")


def main() -> None:
    clean = sorted({entry[-1] for entry in EDITS})
    run(clean)
    print(f"PASS clean={len(clean)}")
    seen: set[str] = set()
    for label, path, old, new, name in EDITS:
        original = (ROOT / path).read_bytes()
        if old == new or original.count(old.encode()) != 1:
            raise RuntimeError(f"edit not unique: {label}")
        mutated = original.replace(old.encode(), new.encode())
        compile(mutated, str(path), "exec")
        digest = hashlib.sha256(mutated).hexdigest()
        if digest in seen:
            raise RuntimeError(f"duplicate mutant: {label}")
        run([name], (path, mutated))
        seen.add(digest)
        print(f"KILL {label} {digest} test_{name}")
    print(f"PASS kills={len(seen)}/{len(EDITS)}")


if __name__ == "__main__":
    main()
