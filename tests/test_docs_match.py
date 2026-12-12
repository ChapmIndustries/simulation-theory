"""Docs-to-code consistency: numbers and file references in the docs must match the repo."""

import math
import re
from pathlib import Path

from simtheory.contracts import lattice_gas as lg

ROOT = Path(__file__).resolve().parents[1]
DOCS = sorted((ROOT / "docs").rglob("*.md")) + sorted((ROOT / "runs").glob("*.md")) + [ROOT / "README.md"]
PATH_RE = re.compile(r"`((?:src|experiments|tests|docs|runs)/[\w./-]+\.(?:py|md|json))`")


def test_lattice_gas_contract_numbers_match_the_code():
    text = (ROOT / "docs/contracts/CONTRACT_LatticeGas_v0.1.md").read_text()
    d = 0.25
    nu = 1 / (12 * d * (1 - d) ** 3) - 1 / 8
    assert f"{nu:.6f}" in text                      # 0.665123
    assert f"{1 / math.sqrt(2):.5f}" in text         # 0.70711
    assert len(lg.OFFSETS) == 6 and lg.OBSTACLE == 1 << 6


def test_every_file_the_docs_cite_exists():
    missing = []
    for doc in DOCS:
        for ref in PATH_RE.findall(doc.read_text()):
            if not (ROOT / ref).exists() and "*" not in ref:
                missing.append(f"{doc.relative_to(ROOT)} -> {ref}")
    assert not missing, "\n".join(missing)


def test_every_experiment_has_a_run_note_or_ci_step():
    cited = "".join(p.read_text() for p in (ROOT / "runs").glob("*.md"))
    cited += "".join(p.read_text() for p in (ROOT / ".github/workflows").glob("*.yml"))
    cited += (ROOT / "README.md").read_text()
    orphans = [p.name for p in (ROOT / "experiments").glob("*.py")
               if p.stem not in cited and not p.name.startswith("_")]
    assert not orphans, f"experiments with no run note: {orphans}"
