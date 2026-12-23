"""Killer tests for CH-v1 runner mutants (Grok, brief LA, 2026-12-23).

Re-indented by Claude from the chat paste; logic unchanged.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_three_eighths as ch  # noqa: E402

from simtheory import fhp_closure as fc  # noqa: E402


@pytest.fixture(autouse=True)
def no_draws(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("unexpected sampling")

    monkeypatch.setattr(fc, "measure", forbidden)
    monkeypatch.setattr(fc, "initial", forbidden)


@pytest.fixture
def two_rows():
    base = np.tile(fc.boltzmann(ch.D, 64), (2, 1))
    return [(0, ch.TICKS, base.copy()), (1, ch.TICKS, base.copy())]


def test_beta_sign(monkeypatch, two_rows):
    """Kills wrong beta sign (plus instead of minus)."""
    monkeypatch.setattr(ch, "IDS", (0, 1))
    monkeypatch.setattr(ch, "mass", lambda i: 9216 + 1000)
    out = ch.analyse(two_rows, False)
    expected_shift = -ch.BETA[0] * (1000 / 24576)
    assert out["estimate"][0] == pytest.approx(expected_shift, abs=1e-12)
    assert out["estimate"][0] < 0, "wrong sign would make positive shift"


def test_margin_per_window(monkeypatch, two_rows):
    """Kills swapped margins: identical deltas between the two margins get different verdicts."""
    monkeypatch.setattr(ch, "IDS", (0, 1))
    monkeypatch.setattr(ch, "mass", lambda i: 9216)
    four = ch.TARGETS["four"][0]
    three = ch.TARGETS["three"][1]
    delta = 0.00015
    for _, _, a in two_rows:
        a[:, 3] += four + delta
        a[:, 17] += three - four
    out = ch.analyse(two_rows, False)
    assert out["four16"]["delta"] == pytest.approx(delta, abs=1e-10)
    assert out["three64"]["delta"] == pytest.approx(delta, abs=1e-10)
    assert out["four16"]["verdict"] == "REFUTE"
    assert out["three64"]["verdict"] == "CONFIRM"


def test_verdict_counts_only_primaries(monkeypatch, two_rows):
    """Kills including pair64 or carry16 in the joint verdict."""
    monkeypatch.setattr(ch, "IDS", (0, 1))
    monkeypatch.setattr(ch, "mass", lambda i: 9216)
    four = ch.TARGETS["four"][0]
    three = ch.TARGETS["three"][1]
    for _, _, a in two_rows:
        a[:, 3] += four
        a[:, 17] += three - four
    out = ch.analyse(two_rows, False)
    assert out["four16"]["verdict"] == "CONFIRM"
    assert out["three64"]["verdict"] == "CONFIRM"
    assert out["pair64"]["verdict"] == "REFUTE"
    assert out["verdict"] == "CONFIRM"


def test_missing_conservation_or_early_gate(monkeypatch, two_rows):
    """Kills a runner that drops the early-lag gate (conservation is in measure)."""
    monkeypatch.setattr(ch, "IDS", (0, 1))
    monkeypatch.setattr(ch, "mass", lambda i: 9216)
    for _, _, a in two_rows:
        a[:, 0] += 0.002
        a[:, 3] += ch.TARGETS["four"][0]
        a[:, 17] += ch.TARGETS["three"][1] - ch.TARGETS["four"][0]
    out = ch.analyse(two_rows, False)
    assert out["gate"] is False
    assert out["verdict"] == "INCONCLUSIVE"
    assert out["four16"]["verdict"] == "INCONCLUSIVE"
