"""Native-free checks of shared experiment cores (rm2_core, rm14_core) against their run notes."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from simtheory import rm2_core, rm14_core


def test_rm2_water_minimum_and_modes_match_run_note() -> None:
    rm2_core.check_registration()
    state, info = rm2_core.minimum(0.586, 0.757)
    # runs/2026-12-28_reactive_md_rm2.md G1: 104.4999997 deg, 0.969660 A
    assert abs(info["angle"] - 104.5) < 1e-6 and abs(info["r"] - 0.96966) < 1e-5
    q = np.array(state.x) / rm2_core.m.Q
    assert abs(np.degrees(rm2_core.internals(q)[0]) - info["angle"]) < 1e-6
    modes = rm2_core.modes(state)
    assert modes["G2"] is True  # G2 PASS in the run note
    assert all(abs(c / t - 1) <= 0.03 for c, t in zip(modes["cm"][-3:], (1595, 3657, 3756), strict=True))
    hot = rm2_core.hot()
    assert len(hot.x) == 16 and all(sum(p[k] for p in hot.p) == 0 for k in range(3))


def test_rm2_registration_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(rm2_core, "REGISTRATION", "0" * 64)
    with pytest.raises(ValueError, match="registration"):
        rm2_core.check_registration()


def test_rm14_core_helpers(tmp_path: Path) -> None:
    rm14_core.validate()
    assert rm14_core.line(1, "a", 2.5) == "1\ta\t2.5\n"
    assert rm14_core.cell(tmp_path, 256, 291401) == tmp_path / "256-291401"
    rows = [json.dumps([t, [[0, 1], [2, 3]] if t == 64 else []]).encode() + b"\n" for t in (0, 64, 128, 192)]
    (tmp_path / "graphs").write_bytes(b"".join(rows))
    digest = hashlib.sha256(b"".join(rows[:3])).hexdigest()
    hist = rm14_core.history(tmp_path, 128, digest)
    assert [t for t, _ in hist] == [0, 64, 128] and hist[1][1] == ((0, 1), (2, 3))
    with pytest.raises(ValueError, match="graph digest"):
        rm14_core.history(tmp_path, 192, digest)
    bad = tmp_path / "checkpoint.json"
    bad.write_text(json.dumps({"root": rm14_core.ORIGIN}))
    with pytest.raises(ValueError, match="checkpoint digest"):
        rm14_core.start(bad)
