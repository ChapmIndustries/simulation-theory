"""Schwinger quantum records: the draft pass rule is exactly recomputable and tampering is caught."""

import copy
import gzip
from fractions import Fraction
from pathlib import Path

import pytest

from simtheory.contracts import schwinger as sw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_record as SR

RUNS = Path(__file__).resolve().parents[1] / "runs" / "quantum"
SMALL = dict(SR.PREREG_DRAFT, shots=512, bootstrap=40, ticks=[2, 3], field_ticks=[3], id="test")


def ideal_counts(dist, shots):
    counts = {z: int(p * shots) for z, p in dist.items() if int(p * shots)}
    top = max(counts, key=counts.get)
    counts[top] += shots - sum(counts.values())
    return counts


def bits(counts, sites=4):
    return {format(z, f"0{sites}b"): c for z, c in counts.items()}


def test_draft_is_marked_and_margin_is_below_every_gap_to_the_field_free_model():
    assert "DRAFT" in SR.PREREG_DRAFT["status"]
    margin = Fraction(SR.PREREG_DRAFT["margin"])
    for t in SR.PREREG_DRAFT["ticks"]:
        q, f, nu = SR.targets(t, SR.PREREG_DRAFT)
        nu_free = sum(p * sw.particles(z, 4) for z, p in f.items()) / 4
        assert abs(nu - nu_free) > margin
        assert sum(q.values()) == 1 and sum(f.values()) == 1
    for t in SR.PREREG_DRAFT["field_ticks"]:
        q, f, _ = SR.targets(t, SR.PREREG_DRAFT)
        assert R.tv_exact(q, f) > Fraction(1, 5)


def test_basis_counts_reads_qiskit_bit_order():
    assert SR.basis_counts({"0101": 2, "01 10": 3, "0110": 1}) == {5: 2, 6: 4}


def test_ideal_counts_pass_and_field_free_counts_fail():
    q, f, _ = SR.targets(3, SMALL)
    good = SR.evaluate(ideal_counts(q, 512), 3, SMALL)
    bad = SR.evaluate(ideal_counts(f, 512), 3, SMALL)
    assert good["pass"] is True and good["pass_field"] is True and Fraction(good["discard"]) == 0
    assert bad["pass"] is False and bad["pass_agreement"] is False and bad["pass_field"] is False
    assert SR.evaluate(ideal_counts(q, 512), 3, SMALL) == good        # deterministic bootstrap


def test_field_test_only_at_registered_ticks():
    q, _, _ = SR.targets(2, SMALL)
    res = SR.evaluate(ideal_counts(q, 512), 2, SMALL)
    assert res["pass_field"] is None and res["pass"] is res["pass_agreement"]


def test_too_many_discarded_shots_fail_even_if_the_kept_ones_are_perfect():
    q, _, _ = SR.targets(3, SMALL)
    counts = ideal_counts(q, 200)
    counts[0b0000] = 312                                              # charge +2: detected errors
    res = SR.evaluate(counts, 3, SMALL)
    assert Fraction(res["discard"]) == Fraction(312, 512) and res["pass"] is False
    none_kept = SR.evaluate({0b0000: 512}, 3, SMALL)
    assert none_kept["density_kept"] is None and none_kept["pass"] is False


def make_run(prereg=SMALL, kind="fake-snapshot"):
    backend = {"name": "unit", "kind": kind, "job": "j", "calibration_blake2b": R.blake(b"cal")}
    circ = {"logical_qasm3": "a", "logical_qasm3_blake2b": R.blake(b"a"), "transpiled_qasm3": "b",
            "transpiled_qasm3_blake2b": R.blake(b"b"), "physical_qubits": [3, 4, 5, 6]}
    ro = {"physical_qubits": [3, 4, 5, 6], "all0": {"0000": prereg["shots"]}, "all1": {"1111": prereg["shots"]}}
    records, parent = [], None
    for t in prereg["ticks"]:
        q, _, _ = SR.targets(t, prereg)
        rec = copy.deepcopy(SR.build(t, bits(ideal_counts(q, prereg["shots"])), backend, circ, ro, parent, prereg,
                                     {"v": "1"}))
        records.append(rec)
        parent = rec["record_hash"]
    return records


def rehash(records):
    parent = None
    for r in records:
        r["parent"] = parent
        r["record_hash"] = R.record_hash(r)
        parent = r["record_hash"]
    return records


def test_round_trip_verifies_and_passes():
    records = make_run()
    assert SR.verify(records, SMALL, calibration=b"cal") == []
    assert SR.run_verdict(records, SMALL) and not SR.run_verdict(records[:1], SMALL) and not SR.run_verdict([])
    assert any("calibration" in p for p in SR.verify(records, SMALL, calibration=b"other"))


@pytest.mark.parametrize("name,tamper", [
    ("count", lambda rs: rs[0]["raw_counts"].update({"0101": rs[0]["raw_counts"]["0101"] + 1})),
    ("verdict", lambda rs: rs[1]["result"].update({"pass": False})),
    ("prereg", lambda rs: rs[0]["prereg"].update({"margin": "1/2"})),
    ("schema", lambda rs: rs[0].update({"schema": "x"})),
    ("contract", lambda rs: rs[0].update({"contract": "x"})),
    ("backend", lambda rs: rs[1]["backend"].update({"job": "other"})),
    ("circuit", lambda rs: rs[0]["circuit"].update({"logical_qasm3": "changed"})),
    ("readout", lambda rs: rs[0]["readout"].update({"physical_qubits": [0, 1, 2, 3]})),
    ("width", lambda rs: rs[0].update({"raw_counts": {"00101": 512}})),
    ("shots", lambda rs: rs[0].update({"shots": 511})),
    ("tick", lambda rs: rs[1].update({"ticks": 9})),
    ("missing", lambda rs: rs.pop()),
    ("order", lambda rs: rs.reverse()),
])
def test_tampering_is_caught_even_after_rehashing(name, tamper):
    plain = make_run()
    tamper(plain)
    assert SR.verify(plain, SMALL), name
    again = make_run()
    tamper(again)
    assert SR.verify(rehash(again), SMALL), name


def test_hardware_data_under_a_draft_is_always_rejected():
    records = make_run(kind="hardware")
    assert any("draft" in p for p in SR.verify(records, SMALL))


def test_wrong_preregistration_is_rejected():
    assert SR.verify(make_run(), SR.PREREG_DRAFT)


@pytest.mark.parametrize("name", ["fake_fez", "fake_torino"])
def test_committed_dry_runs_verify(name):
    records = R.load(str(RUNS / f"2026-12-12_schwinger_{name}.jsonl"))
    with gzip.open(RUNS / f"2026-12-12_{name}.calibration.json.gz") as f:
        calib = f.read()
    assert all(r["backend"]["kind"] == "fake-snapshot" for r in records)
    # Full recomputation (every bootstrap) for one snapshot; structure, hashes and one tick for the other.
    full = name == "fake_fez"
    assert SR.verify(records, calibration=calib, recompute=full) == []
    if not full:
        r = records[0]
        assert SR.evaluate(SR.basis_counts(r["raw_counts"]), r["ticks"], SR.PREREG_DRAFT) == r["result"]
    changed = copy.deepcopy(records)
    key = next(iter(changed[2]["raw_counts"]))
    changed[2]["raw_counts"][key] += 1
    assert any("hash" in p for p in SR.verify(changed, recompute=False))
