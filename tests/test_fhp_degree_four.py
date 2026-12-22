"""CG-v1 runner checks: decision rule, seed domain and smoke analysis (no registered run)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_degree_four as cg  # noqa: E402

from simtheory import fhp_closure as fc  # noqa: E402


def test_decision_rule() -> None:
    assert cg.decide(0.0, 0.0001, True) == "CONFIRM"
    assert cg.decide(0.00012, 0.0001, True) == "CONFIRM"
    assert cg.decide(0.00013, 0.0001, True) == "INCONCLUSIVE"
    assert cg.decide(-0.000445, 0.0001, True) == "REFUTE"
    assert cg.decide(0.0, 0.0001, False) == "INCONCLUSIVE"


def test_margin_separates_degree_three() -> None:
    gap = cg.TARGET - cg.DEGREE_THREE
    assert 0 < cg.MARGIN < gap / 2


def test_fresh_domain() -> None:
    keys = {fc.run_key(cg.seed(i)) for i in cg.IDS + fc.SMOKE}
    assert len(keys) == len(cg.IDS) + len(fc.SMOKE)
    assert cg.seed(7) == b"CG-v1/d0125/0007"
    for old in ("CE-v1/", "CF-v1/"):
        assert not keys & {fc.run_key(f"{old}{i:04d}".encode()) for i in range(4096)}


def test_analyse_smoke_shape() -> None:
    rng = np.random.default_rng(1)
    rows = [(i, fc.SMOKE_TICKS, fc.boltzmann(cg.D, 64) + 1e-4 * rng.standard_normal((2, 65))) for i in fc.SMOKE]
    out = cg.analyse(rows, True)
    assert out["verdict"] == "SMOKE" and out["half"] is None and out["K"] == 16


def test_registered_needs_freeze(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CG_V1_FROZEN", raising=False)
    monkeypatch.setattr(sys, "argv", ["fhp_degree_four.py", "--registered"])
    with pytest.raises(SystemExit):
        cg.main()
