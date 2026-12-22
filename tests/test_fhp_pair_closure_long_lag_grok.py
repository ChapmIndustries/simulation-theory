"""Killers for three CD-v1 analysis mutants (Grok, briefs EA and FB, 2026-12-21).

Each edit is applied to a private copy of experiments/fhp_pair_closure_long_lag.py;
an unchanged copy loaded the same way must pass where the mutant fails.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
EXP = Path(__file__).resolve().parents[1] / "experiments" / "fhp_pair_closure_long_lag.py"
sys.path.insert(0, str(EXP.parent))


def _load(tmp_path, name, old=None, new=None):
    source = EXP.read_text(encoding="utf-8")
    if old is not None:
        assert source.count(old) == 1 and old != new
        source = source.replace(old, new, 1)
    path = tmp_path / (name + ".py")
    path.write_text(source, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_killer_wrong_window(tmp_path):
    c = np.zeros(257)
    c[65] = 1.0
    orig = _load(tmp_path, "cd_orig")
    mut = _load(tmp_path, "cd_window", "c[..., 65:97]", "c[..., 66:98]")
    assert orig.contrast(c) == pytest.approx(1.0)
    assert mut.contrast(c) != pytest.approx(1.0)


def test_killer_sign_flip(tmp_path):
    c = np.zeros(257)
    c[65:97] = 0.01
    c[161:257] = 0.03
    expected = 0.01 * 32 - 0.03 * 96 / 3
    orig = _load(tmp_path, "cd_orig")
    mut = _load(tmp_path, "cd_sign", "- c[..., 161:257]", "+ c[..., 161:257]")
    assert orig.contrast(c) == pytest.approx(expected)
    assert mut.contrast(c) != pytest.approx(expected)


def test_killer_ddof(tmp_path):
    n = 8
    raw = np.full((n, 2, 257), 0.25)
    raw[:, :, 70] += 0.0001 * (np.arange(n) - n / 2)[:, None]
    rows = [(i, 4_000_000, raw[i]) for i in range(n)]
    reports = []
    for name, old, new in (("cd_orig", None, None), ("cd_ddof", "std(ddof=1)", "std(ddof=0)")):
        module = _load(tmp_path, name, old, new)
        module.IDS = tuple(range(n))
        reports.append(module.analyse(rows, smoke=False))
    errors = module.contrast(raw.mean(axis=1)) - module.TARGET
    assert reports[0]["half"] == pytest.approx(1.97 * np.std(errors, ddof=1) / np.sqrt(n))
    assert reports[1]["half"] != pytest.approx(reports[0]["half"])
