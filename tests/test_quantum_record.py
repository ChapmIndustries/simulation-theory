"""Quantum blocks: records re-verify from their counts alone, with no qiskit and no numpy."""

import copy
from fractions import Fraction
from pathlib import Path

import pytest

from simtheory.quantum import record as R

RUNS = Path(__file__).resolve().parents[1] / "runs" / "quantum"


def test_splitmix64_reference_vector():
    # Standard SplitMix64 from state 0: first output 0xe220a8397b1dcdaf, second 0x6e789e6aa1b965f4.
    assert R.splitmix64(0, 0) == 0xE220A8397B1DCDAF
    assert R.splitmix64(0, 1) == 0x6E789E6AA1B965F4


def test_exact_targets():
    q, c = R.quantum_target(3, "L"), R.classical_target(3)
    assert sum(q.values()) == 1 and sum(c.values()) == 1
    assert c == {0: Fraction(1, 8), 1: Fraction(3, 8), 2: Fraction(3, 8), 3: Fraction(1, 8)}
    assert R.tv_exact(q, c) == Fraction(1, 4)
    assert R.tv_exact(R.quantum_target(3, "sym"), c) == 0   # why the symmetric start needs t >= 4
    assert R.tv_exact(R.quantum_target(7, "L"), R.classical_target(7)) == Fraction(15, 32)


def test_y_counts_drops_coin_bit():
    assert R.y_counts({"0 11": 5, "011": 2, "1010": 3}) == {1: 7, 5: 3}


def test_ideal_counts_pass_classical_counts_fail():
    pre = dict(R.PREREG, bootstrap=50, shots=512)
    for target, want in ((R.quantum_target(5, "L"), True), (R.classical_target(5), False)):
        counts = {y: int(p * 512) for y, p in target.items()}
        counts[2] += 512 - sum(counts.values())
        assert R.evaluate(counts, 5, "L", pre)["pass"] is want


def test_bootstrap_is_deterministic():
    pre = dict(R.PREREG, bootstrap=30)
    counts = {0: 40, 1: 200, 2: 60, 3: 100}
    assert R.evaluate(counts, 3, "L", pre) == R.evaluate(dict(counts), 3, "L", pre)


@pytest.fixture(scope="module")
def fez():
    return R.load(str(RUNS / "2026-12-12_fake_fez.jsonl"))


def test_committed_dry_run_verifies_in_full(fez):
    assert R.verify(fez) == []
    assert R.run_verdict(fez)
    assert fez[0]["backend"]["kind"] == "fake-snapshot"   # a dry run, never to be read as hardware


def test_second_backend_hash_chain():
    tor = R.load(str(RUNS / "2026-12-12_fake_torino.jsonl"))
    assert R.verify(tor, recompute=False) == []


def test_tampered_counts_are_caught(fez):
    bad = copy.deepcopy(fez)
    r = bad[2]
    k = max(r["raw_counts"], key=r["raw_counts"].get)
    r["raw_counts"][k] -= 400
    other = min(r["raw_counts"], key=r["raw_counts"].get)
    r["raw_counts"][other] += 400
    assert "record hash mismatch" in " ".join(R.verify(bad, recompute=False))
    r["record_hash"] = R.record_hash(r)          # forger re-hashes the record ...
    assert "parent link broken" in " ".join(R.verify(bad, recompute=False))   # ... the chain breaks
    want = R.evaluate(R.y_counts(r["raw_counts"]), r["ticks"], r["start"], r["prereg"])
    assert want != r["result"]                   # ... and the stored verdict no longer follows


def test_changed_preregistration_is_caught(fez):
    bad = copy.deepcopy(fez)
    for r in bad:
        r["prereg"] = dict(r["prereg"], ratio="9/10")
        r["prereg_hash"] = R.blake(R.canonical(r["prereg"]))
    assert any("frozen pre-registration" in p for p in R.verify(bad, recompute=False))


def test_run_verdict_rule():
    def recs(passes):
        return [{"ticks": t, "prereg": R.PREREG, "result": {"pass": p}} for t, p in zip(R.PREREG["ticks"], passes)]
    assert R.run_verdict(recs([True, True, True, True, False]))
    assert not R.run_verdict(recs([False, True, True, True, True]))
    assert not R.run_verdict(recs([True, True, True, False, False]))
    assert not R.run_verdict([])
