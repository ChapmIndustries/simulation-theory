"""Tests for the v6 steering experiment (paired, real alternatives)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "2026-12-16_qblock_steer_v6.json"


def test_steer_v6_output_structure() -> None:
    if not OUT.exists():
        pytest.skip("v6 json not yet generated")
    data = json.loads(OUT.read_text())
    assert data["trials_per_attack"] >= 500
    for _name, atk in data["attacks"].items():
        assert atk["trials"] >= 500
        assert atk["paired_disagreements"] == 0
        assert atk["alternatives_built"] > 0
    assert data["selective_verification"] == "undefined" or isinstance(data["selective_verification"], (int, float))
