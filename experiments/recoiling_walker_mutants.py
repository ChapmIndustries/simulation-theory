"""YA. One fresh source tree and one named clean pytest witness per single edit."""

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
SOURCE = Path("src/simtheory/contracts/recoiling_walker.py")
UNIT = "tests/test_recoiling_walker.py"
ORACLE = "tests/test_recoiling_walker_oracle.py"
U = UNIT + "::test_"
CONTACT = U + "contact_and_coast"
PLASMA = ORACLE + "::test_plasma_oracle"
VACUUM = ORACLE + "::test_vacuum_oracle"
TIES = U + "centered_ties_refund_and_wrap"
FUEL = U + "finite_local_energy"
IMPORT = U + "import_and_binding"
CODEC = U + "independent_codec"

# Each tuple gives a literal match, its replacement, and the test required to fail.
EDITS = (
    ("half recoil", "q = 4 * self.units", "q = 2 * self.units", CONTACT),
    ("wrong west impulse", "norm2(c[0]) - norm2(c[2])", "norm2(c[0]) + norm2(c[2])", PLASMA),
    ("frozen selector", "-self.select if q else self.select", "self.select", VACUUM),
    ("flip on zero kick", "-self.select if q else self.select", "-self.select", U + "zero_net_impulse_still_scatters"),
    ("transparent minus", "turn if self.select == -1 else STREAM", "STREAM", VACUUM),
    ("old momentum drift", "self.rx + px + m", "self.rx + self.px + m", CONTACT),
    ("round tie down", "self.rx + px + m", "self.rx + px + m - 1", TIES),
    ("discard remainder", "self.rx + px + m", "px + m", TIES),
    ("no y drift", "self.ry + py + m", "self.ry + m", TIES),
    ("no kinetic cross term", "qx * (self.px + px)", "qx * qx", CONTACT),
    ("unlimited internal energy", "if self.fuel < 0:", "if False:", FUEL),
    ("overspeed allowed", "abs(self.py)) > 2 * m", "abs(self.py)) > 4 * m", FUEL),
    ("stale B", "b = new.bz[y][x]", "b = old.bz[y][x]", PLASMA),
    ("omit carrier kick", "rho[y][r] + 2 * nx", "rho[y][r]", U + "grain_hop_and_vacancy"),
    ("magnetic y sign", "- DEN * b * (jx[y][x]", "+ DEN * b * (jx[y][x]", PLASMA),
    ("repeat tail density", "rho[y][x] + rho[u][x]", "2 * rho[y][x]", PLASMA),
    ("drop carrier work", "+ ny * py)", ")", PLASMA),
    ("reverse work", "return D * work, qx, qy", "return -D * work, qx, qy", CONTACT),
    ("wrong grain priority", "for i in ids:", "for i in reversed(ids):", U + "only_one_recipient"),
    ("bypass site work check", "if _local_u(new, x, y)", "if False and _local_u(new, x, y)", U + "local_audits"),
    (
        "net Gauss only",
        "any(any(row) for row in self.gauss_residuals())",
        "sum(map(sum,self.gauss_residuals()))",
        IMPORT,
    ),
    ("ignore momentum on import", "if actual != origin:", "if actual[0] != origin[0]:", IMPORT),
    ("ignore temporal phase", "old, lp, temporal)", "old, lp, None)", U + "gauge_and_locality"),
    ("omit selector from root", 'pack("<qb", self.units, self.select)', 'pack("<qb", self.units, 0)', CODEC),
    ("omit grain from root", "g.words() for g in self.grains", "g.words() for g in self.grains[1:]", CODEC),
)


def witness(source: str, nodes: list[str], *, mutant: bool) -> None:
    compile(source, str(SOURCE), "exec")
    with TemporaryDirectory(prefix="ya-") as directory:
        base = Path(directory)
        shutil.copytree(ROOT / "src", base / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (base / SOURCE).write_bytes(source.encode())
        (base / "tests").mkdir()
        for path in (UNIT, ORACLE):
            shutil.copyfile(ROOT / path, base / path)
        env = dict(os.environ, PYTHONPATH=str(base / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        env.pop("PYTEST_ADDOPTS", None)
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "--junitxml=proof.xml", *nodes],
            cwd=base,
            env=env,
            capture_output=True,
            text=True,
            timeout=90,
        )
        if result.returncode != int(mutant):
            raise RuntimeError(f"unexpected status {result.returncode} for {nodes}: {result.stdout} {result.stderr}")
        report = ElementTree.parse(base / "proof.xml")
        cases = report.findall(".//testcase")
        if (
            sorted(c.get("name", "") for c in cases) != sorted(n.split("::")[-1] for n in nodes)
            or report.findall(".//skipped")
            or report.findall(".//error")
            or len(report.findall(".//failure")) != int(mutant)
        ):
            raise RuntimeError(f"witness mismatch for {nodes}: {result.stdout}")


def main() -> None:
    original = (ROOT / SOURCE).read_text(encoding="utf-8")
    clean = sorted({node for _, _, _, node in EDITS})
    witness(original, clean, mutant=False)
    print(f"PASS {len(clean)} clean witnesses")
    seen = set()
    for label, old, new, node in EDITS:
        if original.count(old) != 1 or old == new:
            raise ValueError(f"ambiguous edit: {label}")
        changed = original.replace(old, new)
        digest = hashlib.sha256(changed.encode()).hexdigest()
        if digest in seen:
            raise ValueError(f"duplicate mutant: {label}")
        witness(changed, [node], mutant=True)
        seen.add(digest)
        print(f"KILL {label} | {digest} | {node}")
    if len(seen) < 10:
        raise ValueError("insufficient edits")
    print(f"PASS {len(seen)} distinct source mutants killed")


if __name__ == "__main__":
    main()
