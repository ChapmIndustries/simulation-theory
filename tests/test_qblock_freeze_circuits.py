"""Test that the frozen circuit files for Registration A regenerate with identical digests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

pytest.importorskip("qiskit")

ROOT = Path(__file__).resolve().parents[1]
import sys  # noqa: E402
sys.path.insert(0, str(ROOT / "experiments"))
import qblock_freeze_circuits as freeze  # noqa: E402


def test_regenerate_matches_manifest(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # regenerate into a temp dir by monkeypatching OUTDIR
    monkeypatch.setattr(freeze, "OUTDIR", tmp_path)
    monkeypatch.setattr(freeze, "MANIFEST", tmp_path / "manifest.json")
    digests = freeze.write_all()
    # compare against a second regeneration
    digests2 = freeze.write_all()
    assert digests == digests2
    # and the written files match the digests
    for name, expected in digests.items():
        data = (tmp_path / name).read_text()
        assert hashlib.sha256(data.encode()).hexdigest() == expected
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["qiskit_version"] == "2.6.3"
    assert set(manifest["circuits"]) == set(digests)
