"""Docs-to-code consistency: numbers and file references in the docs must match the repo."""

import math
import os
import re
import subprocess
from hashlib import sha256
from pathlib import Path

import pytest

from simtheory.contracts import lattice_gas as lg

ROOT = Path(__file__).resolve().parents[1]
DOCS = sorted((ROOT / "docs").rglob("*.md")) + sorted((ROOT / "runs").glob("*.md")) + [ROOT / "README.md"]
PATH_RE = re.compile(r"`((?:src|experiments|tests|docs|runs|impl)/[\w./-]+\.(?:py|md|json|jsonl))`")
ARCHIVE = ROOT / "docs/ARCHIVE.md"
ZELDOVICH = "8ca7460f88b832d4475a3c7854bc6b3858e4d163"
# Three paths now hold replacements. Check the retired bytes at the snapshot
# and reject those exact versions in the live tree. All other paths must vanish.
REPLACED = {
    "impl/zeldovich_ref.py": "8f56c7796bea7c03bd81374696a448217a00e0764aca665b8de4a50de065d34d",
    "experiments/zeldovich_differential.py": "600093d6a7c43127f5179f0ba8df754ef7d26ea11492b83532fed844a16dc2e6",
    "tests/test_zeldovich_ref.py": "e28f9e3f8c055d9deea4ec69bdfc210e7c37897566d89ba31a9f944160f48bf6",
}
SNAPSHOTS = {
    ZELDOVICH: 4,
    "4df834e3325c83b444f16a06d3c370119848b2b9": 39,
    "0315e2546d1b20243378f26db353bfbd2b9b391d": 4,
    "619e31e92b0d99883e39e80b979e3bb9572bd4d0": 2,
    "ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db": 14,
}
SNAPSHOT_RE = re.compile(r"^\*\*Snapshot commit:\*\* `([0-9a-f]{40})`")
ARCHIVED_RE = re.compile(r"\[`archived: ([\w./-]+)`\]\(https://github\.com/ChapmIndustries/simulation-theory/blob/([0-9a-f]{40})/([\w./-]+)\)")


def test_lattice_gas_contract_numbers_match_the_code():
    text = (ROOT / "docs/contracts/CONTRACT_LatticeGas_v0.1.md").read_text()
    d = 0.25
    nu = 1 / (12 * d * (1 - d) ** 3) - 1 / 8
    assert f"{nu:.6f}" in text                      # 0.665123
    assert f"{1 / math.sqrt(2):.5f}" in text         # 0.70711
    assert len(lg.OFFSETS) == 6 and lg.OBSTACLE == 1 << 6


def test_every_file_the_docs_cite_exists():
    missing = []
    archived = _archive_table_paths()
    for doc in DOCS:
        if doc == ARCHIVE:
            continue  # lists retired files on purpose; checked by test_archived_files_are_retired_and_kept_in_the_snapshot
        for ref in PATH_RE.findall(doc.read_text()):
            # RM-1 froze the original .py filename before the module became a package.
            # Resolve that one citation in its snapshot and pin the entire original text.
            if (doc == ROOT / "runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md"
                    and ref == "src/simtheory/contracts/reactive_md.py"):
                assert sha256(doc.read_bytes()).hexdigest() == "e146597d0007cde48877b6e89d2589b54a36b8bf69b0c1f7aa67167e4c1d0005"
                assert archived[ref] == "ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db"
                assert (ROOT / ref.removesuffix(".py") / "__init__.py").is_file()
                continue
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


def _archive_table_paths() -> dict[str, str]:
    """Associate each retired path with the snapshot above its table."""
    paths = {}
    snapshot = None
    for line in ARCHIVE.read_text().splitlines():
        if line.startswith("## "):
            snapshot = None
        if match := SNAPSHOT_RE.match(line):
            snapshot = match.group(1)
            assert snapshot in SNAPSHOTS
        if line.startswith("| ") and "Retired files" not in line:
            assert snapshot is not None
            for path in PATH_RE.findall(line.split("|")[2]):
                assert path not in paths, path
                paths[path] = snapshot
    return paths


def test_archived_links_point_at_the_snapshot_and_are_listed():
    """Every `archived:` link names the snapshot commit and a file listed as retired in docs/ARCHIVE.md."""
    listed = _archive_table_paths()
    bad = []
    for doc in DOCS:
        for shown, sha, target in ARCHIVED_RE.findall(doc.read_text()):
            if shown != target or listed.get(shown) != sha:
                bad.append(f"{doc.relative_to(ROOT)} -> {shown}")
    assert not bad, "\n".join(bad)


@pytest.mark.parametrize("snapshot,count", SNAPSHOTS.items())
def test_archived_files_are_retired_and_kept_in_the_snapshot(snapshot, count):
    """A retired file is gone from the live tree and present, unchanged, in the snapshot commit."""
    listed = {p for p, sha in _archive_table_paths().items() if sha == snapshot}
    assert len(listed) == count
    replaced = REPLACED if snapshot == ZELDOVICH else {}
    assert replaced.keys() <= listed
    for path, retired_hash in replaced.items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() != retired_hash
    still_live = sorted(p for p in listed - replaced.keys() if (ROOT / p).exists())
    assert not still_live, f"listed as retired but still in the tree: {still_live}"
    have = subprocess.run(["git", "cat-file", "-e", f"{snapshot}^{{commit}}"], cwd=ROOT, capture_output=True)
    if have.returncode != 0:
        if os.environ.get("GITHUB_ACTIONS"):
            pytest.fail("snapshot commit not fetched: the CI checkout needs fetch-depth: 0")
        pytest.skip("snapshot commit not in this clone (shallow checkout)")
    for path, retired_hash in replaced.items():
        original = subprocess.check_output(["git", "show", f"{snapshot}:{path}"], cwd=ROOT)
        assert sha256(original).hexdigest() == retired_hash
    absent = [p for p in sorted(listed)
              if subprocess.run(["git", "cat-file", "-e", f"{snapshot}:{p}"], cwd=ROOT, capture_output=True).returncode]
    assert not absent, f"not in the snapshot commit: {absent}"


def test_handoff_holds_no_source_files():
    """Agent deliveries are kept in handoff/ as text, so no stale copy of live code can be imported or edited."""
    code = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "handoff").rglob("*")
                  if p.suffix in {".py", ".go", ".js", ".c", ".h", ".ts"})
    assert not code, f"rename to .txt (see handoff/README.md): {code}"
