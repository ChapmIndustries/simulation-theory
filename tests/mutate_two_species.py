"""Run real one-change WB mutants. From the repo root, python tests/mutate_two_species.py."""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = "src/simtheory/contracts/lattice_em_two_species.py"
TEST = "tests/test_lattice_em_two_species.py"
FILES = (
    "pyproject.toml",
    "src/simtheory/__init__.py",
    "src/simtheory/contracts/__init__.py",
    "src/simtheory/contracts/lattice_em.py",
    "experiments/lattice_em_two_species.py",
    "runs/2026-12-25_two_species_REGISTRATION.md",
    TEST,
)
# One edit to production code and a pre-existing behavioral witness per mutant.
MUTANTS = (
    ("ion-sign", "t.ix[j][i] += self.ex", "t.ix[j][i] -= self.ex", "uniform_current"),
    ("ion-mass", "t.iy, self.ion_mass)", "t.iy, MASS)", "uniform_current"),
    ("no-pressure", "t.px[j][i] -= ax", "t.px[j][i] -= self.ex[j][i]", "warm_compression"),
    ("ampere-sign", "+ e.x[j][i] - p.x", "+ e.x[j][i] + p.x", "uniform_current"),
    ("no-ion-arrival", "t.pos[j][i] -= p.div(i, j)", "t.pos[j][i] -= 0", "no_new_arrivals_spent"),
    ("live-density", "n = self.equilibrium\n", "n = self.pos\n", "transport_uses_equilibrium"),
    ("floor-grant", "round_half_even_div(ny * py[j][i], mass)", "(ny * py[j][i]) // mass", "ion_ties_and_wrap"),
    ("wrong-budget", "_grants(self, self.pos,", "_grants(self, self.neg,", "two_donor_budgets"),
    ("faraday-sign", "t.bz[j][i] -= round_half", "t.bz[j][i] += round_half", "fixed_and_very_heavy_projection"),
    ("stale-ion-kick", "self.pos, t.ix, t.iy", "self.pos, self.ix, self.iy", "uniform_current"),
)


def probe(source: str, witness: str = "") -> list[str]:
    """Fresh imports per process. Require assertion failures, never setup errors."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for path in FILES:
            (root / path).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(ROOT / path, root / path)
        (root / TARGET).write_text(source, encoding="utf-8", newline="\n")
        node = TEST + ("::test_" + witness if witness else "")
        env = dict(os.environ, PYTHONPATH="", PYTEST_ADDOPTS="", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "--junitxml=result.xml", node],
            env=env,
            cwd=root,
            text=True,
            capture_output=True,
            timeout=60,
        )
        if result.returncode not in (0, 1):
            raise RuntimeError(result.stdout + result.stderr)
        report = ET.parse(root / "result.xml")
        failures = report.findall(".//failure")
        if (
            not report.findall(".//testcase")
            or report.findall(".//error")
            or report.findall(".//skipped")
            or bool(failures) != bool(result.returncode)
            or any("assert " not in f.get("message", "") for f in failures)
        ):
            raise RuntimeError(result.stdout + result.stderr)
        return [f.get("message", "").splitlines()[0] for f in failures]


def main() -> None:
    original = (ROOT / TARGET).read_text(encoding="utf-8")
    if probe(original):
        raise RuntimeError("clean control failed")
    print("PASS unmodified witnesses")
    seen = set()
    for name, old, new, witness in MUTANTS:
        if original.count(old) != 1:
            raise RuntimeError(f"{name}: missing or ambiguous edit")
        mutated = original.replace(old, new)
        sha = hashlib.sha256(mutated.encode()).hexdigest()
        if mutated == original or sha in seen:
            raise RuntimeError("duplicate or unchanged mutant")
        seen.add(sha)
        failures = probe(mutated, witness)
        if not failures:
            raise RuntimeError(f"survived: {name}")
        print(f"KILLED {name} {sha[:12]} test_{witness} ({len(failures)} failed)")
    print(f"PASS {len(seen)} distinct mutants killed")


if __name__ == "__main__":
    main()
