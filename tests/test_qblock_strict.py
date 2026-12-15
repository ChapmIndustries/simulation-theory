"""Strict encoder and tie-break tests for P2-QB65-01, P2-QB65-03 and corrected Q17.

Run against current qblock.py; expected to fail on bool acceptance, digest length, and missing exact-tie fixture.
"""

from __future__ import annotations

import pytest
from dataclasses import replace
from fractions import Fraction
from unittest.mock import patch

import importlib.util
import sys
from pathlib import Path

from simtheory.quantum import qblock as qb

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("quantum_block_demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec is not None and _spec.loader is not None
demo = importlib.util.module_from_spec(_spec)
sys.modules["quantum_block_demo"] = demo
_spec.loader.exec_module(demo)


@pytest.fixture
def honest():
    genesis, manifest = demo.setup()
    chain = qb.Chain.start(genesis, manifest)
    return chain.build(qb.synthetic_counts(5, b"strict", 0), "backend", "job-strict", 5, demo.side(5))


def test_integer_fields_reject_bool(honest: qb.Record) -> None:
    int_fields = ["height", "input_basis", "shots", "neutral_shots", "particle_sum",
                  "field_energy_sum", "tv_numerator", "reference_denominator", "successor_basis",
                  "verdict", "circuit_index"]
    for name in int_fields:
        with pytest.raises(ValueError):
            replace(honest, **{name: True}).to_bytes()
        with pytest.raises(ValueError):
            replace(honest, **{name: False}).to_bytes()


def test_digest_fields_reject_wrong_length(honest: qb.Record) -> None:
    digest_fields = ["parent_hash", "region_id", "parent_state_root", "model_digest",
                     "manifest_digest", "logical_circuit_digest", "executed_circuit_digest",
                     "calibration_digest", "successor_state_root"]
    for name in digest_fields:
        with pytest.raises(ValueError):
            replace(honest, **{name: b"short"}).to_bytes()
        with pytest.raises(ValueError):
            replace(honest, **{name: b"x" * 33}).to_bytes()
        with pytest.raises(ValueError):
            replace(honest, **{name: b""}).to_bytes()


def test_backend_job_reject_overlength(honest: qb.Record) -> None:
    with pytest.raises(ValueError):
        replace(honest, backend_name="a" * 65).to_bytes()
    with pytest.raises(ValueError):
        replace(honest, job_id="b" * 65).to_bytes()
    ok = replace(honest, backend_name="a" * 64, job_id="b" * 64)
    assert len(ok.to_bytes()) == qb.RECORD_LENGTH


def test_exact_tie_at_cutoff_goes_to_lower_basis() -> None:
    class FakeState:
        def distribution(self):
            return {b: Fraction(1, 6) for b in qb.NEUTRAL}
    with patch("simtheory.contracts.schwinger.run", return_value=FakeState()):
        w = qb.reference_weights(5)
        expected_up = list(qb.NEUTRAL)[:4]
        for b in qb.NEUTRAL:
            floor = 166666
            assert w[b] == floor + (1 if b in expected_up else 0)
        assert sum(w.values()) == qb.DENOMINATOR


def test_q17_corrected_wording(start_chain=None) -> None:
    genesis, manifest = demo.setup()
    chain = qb.Chain.start(genesis, manifest)
    assert chain.height == 0
    other = replace(chain, basis=6, height=1)
    assert other.basis == 6
    with pytest.raises(qb.Reject):
        chain.advance(b"", demo.side(5))
