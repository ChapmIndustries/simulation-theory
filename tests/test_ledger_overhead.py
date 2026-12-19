"""Exercise the CLI and its on-disk contract without performance assertions."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("numpy")

from simtheory import ledger as L

ROOT = Path(__file__).resolve().parents[1]


def test_ledger_overhead_quick(tmp_path: Path) -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join([str(ROOT / "src"), env.get("PYTHONPATH", "")])
    run = subprocess.run(
        [sys.executable, str(ROOT / "experiments" / "ledger_overhead.py"), "--quick"],
        cwd=tmp_path, env=env, capture_output=True, text=True, check=True,
    )
    path = tmp_path / "runs" / "ledger_overhead_quick.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "ledger_overhead.v1"
    assert data["mode"] == "quick"
    assert (data["size"], data["ticks"], data["repeats"]) == (24, 19, 2)
    assert data["seed_hex"] == bytes(32).hex()
    assert data["orders"] == ["ABDC", "BCAD"]
    assert data["warmup_ticks"] == 16
    for key in ("python", "numpy", "platform"):
        assert isinstance(data[key], str) and data[key]
    assert set(data["arms"]) == set("ABCD")
    heights = {"A": [], "B": [], "C": list(range(1, 20)), "D": [16]}
    for arm, row in data["arms"].items():
        assert f"| {arm} |" in run.stdout
        assert row["commit_heights"] == heights[arm]
        ns = row["elapsed_ns"]
        assert isinstance(ns, list) and len(ns) == 2
        assert all(type(value) is int for value in ns)
        for key in ("min_ms_tick", "median_ms_tick", "max_ms_tick"):
            assert type(row[key]) in (int, float)
    assert set(data["added_pct"]) == {"B_over_A", "C_over_B", "D_over_B"}
    assert all(type(v) in (int, float) for v in data["added_pct"].values())

    chain = L.Chain.start(bytes(32), 24, 24, 1, 4)
    for _ in range(19):
        chain.advance()
    expected = chain.blocks[-1].state_root.hex()
    checks = data["checks"]
    assert checks["bytes_equal"] is True
    assert checks["scheduled_roots_match"] is True
    assert checks["final_roots"] == dict.fromkeys("BCD", expected)
