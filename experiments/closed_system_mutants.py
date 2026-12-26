"""XA. Isolate each single edit and require a failing call to the stated clean pytest witness."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("src/simtheory/contracts/closed_system.py")
UNIT = "tests/test_closed_system.py"
ORACLE = "tests/test_closed_system_oracle.py"
T = UNIT + "::test_"
RANDOM = ORACLE + "::test_random_plasma_and_codec[0]"
PLASMA = T + "limited_grant_and_separate_work"
TURN = T + "pair_and_reversal"
FRONT = T + "first_faces_and_terminal_sector"

EDITS = (
    ("countercharge sign", "after.charge * kp)", "kp)", TURN),
    ("suppress y source", "jm[1][y][x] + cy[y][x]", "cy[y][x]", T + "circulating_y_current"),
    ("ignore plasma x", "jm[0][y][x] + cx[y][x]", "jm[0][y][x]", T + "mobile_charges_and_plasma_together"),
    (
        "stale scale",
        "_current(after, after.charge * kp)",
        "_current(after, after.charge * k)",
        T + "interference_from_counterpacket_routing",
    ),
    (
        "omit temporal phase",
        "_advance(w, old, layer, temporal)",
        "_advance(w, old, layer, None)",
        T + "time_dependent_gauge",
    ),
    ("Faraday sign", "-= old.curl_e(x, y) // DEN", "+= old.curl_e(x, y) // DEN", FRONT),
    ("swap work shares", "return Accounts(wp, wm,", "return Accounts(wm, wp,", PLASMA),
    ("wrong grant sign", "nx * px + MASS * cx", "nx * px - MASS * cx", PLASMA),
    ("old E only", "ex + new.ex[y][x], ey + new.ey[y][x]", "2 * ex, 2 * ey", TURN),
    ("reverse inflow", "MASS * (out - incoming)", "MASS * (out + incoming)", FRONT),
    ("bypass local work", "if balance:", "if False:", T + "reject_nonlocal_energy_cancellation"),
    (
        "global Gauss only",
        "any(any(row) for row in self.gauss_residuals())",
        "sum(map(sum, self.gauss_residuals()))",
        T + "joint_gauss_is_pointwise",
    ),
    ("drop coin recoil", "a.support_x - coin_x", "a.support_x", TURN),
    ("old magnetic force", "DEN * b * (jy[y][x] + jy[y][r])", "DEN * old.bz[y][x] * (jy[y][x] + jy[y][r])", RANDOM),
    ("omit electric force", "ey * (rho[y][x] + rho[u][x])", "0", RANDOM),
    (
        "forget work in root",
        "(*astuple(self.accounts), *self.origin)",
        "self.origin",
        T + "import_and_root_bind_each_account",
    ),
    ("omit second walk", "h.update(self._negative.state_root())", "h.update(self._positive.state_root())", RANDOM),
)


def run(source: str, nodes: list[str], *, mutant: bool) -> None:
    compile(source, str(SOURCE), "exec")
    with TemporaryDirectory(prefix="xa-") as directory:
        base = Path(directory)
        shutil.copytree(ROOT / "src", base / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (base / "tests").mkdir()
        for path in (UNIT, ORACLE):
            shutil.copyfile(ROOT / path, base / path)
        (base / SOURCE).write_bytes(source.encode())
        env = dict(os.environ, PYTHONPATH=str(base / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        env.pop("PYTEST_ADDOPTS", None)
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "--junitxml=result.xml", *nodes],
            cwd=base,
            env=env,
            capture_output=True,
            text=True,
            timeout=90,
        )
        if result.returncode != int(mutant):
            raise RuntimeError(f"unexpected status for {nodes}: {result.stdout} {result.stderr}")
        report = ElementTree.parse(base / "result.xml")
        cases = report.findall(".//testcase")
        if (
            len(cases) != len(nodes)
            or report.findall(".//skipped")
            or report.findall(".//error")
            or len(report.findall(".//failure")) != int(mutant)
            or sorted(c.get("name", "") for c in cases) != sorted(n.split("::")[-1] for n in nodes)
        ):
            raise RuntimeError(f"witness mismatch: {nodes} {result.stdout}")


def main() -> None:
    original = (ROOT / SOURCE).read_text(encoding="utf-8")
    witnesses = sorted({node for _, _, _, node in EDITS})
    run(original, witnesses, mutant=False)
    print(f"PASS {len(witnesses)} clean witnesses")
    seen = set()
    for label, old, new, node in EDITS:
        if original.count(old) != 1 or old == new:
            raise ValueError(f"ambiguous edit: {label}")
        mutant = original.replace(old, new)
        digest = hashlib.sha256(mutant.encode()).hexdigest()
        if digest in seen:
            raise ValueError(f"duplicate mutation: {label}")
        run(mutant, [node], mutant=True)
        seen.add(digest)
        print(f"KILL {label} | {digest} | {node}")
    print(f"PASS {len(seen)} distinct source mutants killed")


if __name__ == "__main__":
    main()
