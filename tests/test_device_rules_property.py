"""Property checks for the two device-selection rules (Grok, brief QA, 2026-12-24; adapted by Claude).

hardware.pick_device: least-busy eligible Heron r2+ device, minus the excluded ones.
schwinger_run.pick_device: the same eligibility, ties broken by name, independent of the provider's order.
Seeded generator, 2,000 cases each, stub backends only. Also kills the mutant of schwinger_noise.check_shared
that drops the comparison against the second hardware registration.
"""

from __future__ import annotations

import importlib.util
import random
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace as NS
from typing import Any

import pytest

pytest.importorskip("qiskit")
pytest.importorskip("qiskit_ibm_runtime")

from simtheory.quantum import hardware as hw  # noqa: E402
from simtheory.quantum import schwinger_noise as N  # noqa: E402
from simtheory.quantum import schwinger_v1 as V  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("schwinger_run_dev", ROOT / "experiments" / "schwinger_run.py")
SR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SR)


def backend(name: str, pending: int, family: str = "Heron", revision: float = 2.0) -> Any:
    return NS(name=name, processor_type={"family": family, "revision": revision},
              status=lambda: NS(pending_jobs=pending))


def service(backends: list[Any]) -> Any:
    return NS(backends=lambda operational=True, simulator=False: list(backends))


def random_fleet(rng: random.Random) -> list[Any]:
    names = rng.sample([f"ibm_{c}" for c in "abcdefghijklmnopqrstuvwxyz"], rng.randint(1, 8))
    return [backend(n, rng.randint(0, 20), rng.choice(["Heron", "Eagle", "Falcon"]), rng.choice([1.0, 2.0, 3.0]))
            for n in names]


def test_hardware_rule_picks_a_least_busy_eligible_device():
    rng = random.Random(20261224)
    for _ in range(2000):
        fleet = random_fleet(rng)
        exclude = tuple(rng.sample([b.name for b in fleet], rng.randint(0, min(2, len(fleet)))))
        eligible = [b for b in fleet if hw.heron_r2_plus(b) and b.name not in exclude]
        if not eligible:
            with pytest.raises(SystemExit):
                hw.pick_device(fleet, exclude)
            continue
        chosen = hw.pick_device(fleet, exclude)
        assert chosen.name not in exclude and hw.heron_r2_plus(chosen)
        assert chosen.status().pending_jobs == min(b.status().pending_jobs for b in eligible)


def test_schwinger_rule_is_least_busy_then_by_name_and_order_independent():
    rng = random.Random(20261225)
    for _ in range(2000):
        fleet = random_fleet(rng)
        exclude = rng.sample([b.name for b in fleet], rng.randint(0, min(2, len(fleet))))
        eligible = [b for b in fleet if hw.heron_r2_plus(b) and b.name not in exclude]
        if not eligible:
            with pytest.raises(SystemExit):
                SR.pick_device(service(fleet), exclude)
            continue
        chosen, listed = SR.pick_device(service(fleet), exclude)
        low = min(b.status().pending_jobs for b in eligible)
        assert chosen.name == min(b.name for b in eligible if b.status().pending_jobs == low)
        assert listed == sorted([b.name, b.status().pending_jobs] for b in eligible)
        shuffled = fleet[:]
        rng.shuffle(shuffled)
        assert SR.pick_device(service(shuffled), exclude)[0].name == chosen.name


def test_schwinger_rule_ties_explicit():
    for order in (["ibm_z", "ibm_a"], ["ibm_a", "ibm_z"]):
        chosen, _ = SR.pick_device(service([backend(n, 1) for n in order]))
        assert chosen.name == "ibm_a"


def test_check_shared_compares_against_the_second_registration_too(monkeypatch):
    p = deepcopy(N.PREREG_NOISE)
    N.check_shared(p)                                     # unchanged: accepted
    key = sorted(N._SHARED)[0]
    other = deepcopy(V.PREREG_V2)
    other[key] = "drifted"                                # only the v2 copy differs
    monkeypatch.setattr(V, "PREREG_V2", other)
    with pytest.raises(ValueError, match="hardware protocol mismatch"):
        N.check_shared(p)
