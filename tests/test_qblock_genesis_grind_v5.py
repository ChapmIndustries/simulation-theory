"""Pins the measured size of schedule grinding against chain 5 and of its remedy."""

from __future__ import annotations

import importlib.util
from pathlib import Path

from simtheory.quantum import qblock as qb

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("grind5", ROOT / "experiments" / "qblock_genesis_grind_v5.py")
assert _spec and _spec.loader
grind5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(grind5)

N = 300


def _target() -> tuple[int, float]:
    w = qb.reference_weights(qb.VACUUM)
    t = min((b for b in qb.NEUTRAL if b != qb.VACUUM), key=lambda b: abs(w[b] / qb.DENOMINATOR - 0.25))
    return t, w[t] / qb.DENOMINATOR


def test_schedule_chosen_late_steers_the_first_block() -> None:
    """The hole is real: 16 candidate schedules chosen after the pulses are public reach about 0.98."""
    target, p = _target()
    share = sum(1 for t in range(N) if grind5.grind(t, target, 16) == target) / N
    assert share > 0.95
    assert abs(share - (1 - (1 - p) ** 16)) < 0.03


def test_schedule_chosen_blind_does_not() -> None:
    target, p = _target()
    share = sum(1 for t in range(N) if grind5.blind(t, 16) == target) / N
    assert abs(share - p) < 0.08


def test_one_schedule_is_the_baseline() -> None:
    target, _ = _target()
    for t in range(50):
        assert grind5.grind(t, target, 1) == grind5.first_basis(t, *grind5.schedules(1)[0])
