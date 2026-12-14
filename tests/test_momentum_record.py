"""Phase-sensitive walk witness: exact momentum prediction, contrast, records. No qiskit, no numpy."""

import cmath
import copy
import gzip
import math
from fractions import Fraction
from pathlib import Path

import pytest

from simtheory.contracts import quantum_walk as qw
from simtheory.quantum import momentum_record as MR
from simtheory.quantum import record as R

RUNS = Path(__file__).resolve().parents[1] / "runs" / "quantum"
Q2 = MR.Q2


def test_q2_arithmetic_and_exact_order():
    x, y = Q2(Fraction(1), Fraction(-1, 2)), Q2(Fraction(3, 2), Fraction(2))
    assert (x * y).text() == ["-1/2", "5/4"]
    assert (x * x.inverse()) == Q2(Fraction(1))
    # 1.41421356 < sqrt2 < 1.41421357, decided without floats
    assert Q2(Fraction(141421356, 10 ** 8)) < Q2(Fraction(0), Fraction(1)) < Q2(Fraction(141421357, 10 ** 8))
    assert Q2(Fraction(-3), Fraction(2)).sign() == -1 and Q2(Fraction(3), Fraction(-2)).sign() == 1
    assert Q2().sign() == 0 and Q2(Fraction(0), Fraction(-1)).sign() == -1
    assert math.isclose(float(x), 1 - math.sqrt(2) / 2)


@pytest.mark.parametrize("t", range(1, 8))
def test_target_is_a_distribution_and_matches_a_float_fourier_sum(t):
    q = MR.momentum_target(t)
    n = 2 ** MR.register_bits(t)
    assert sum(q.values(), MR.ZERO) == Q2(Fraction(1))
    w = qw.run(t)
    for (k, c), p in q.items():
        amp = sum(complex(*cell[c]) * cmath.exp(2j * math.pi * k * ((x + t) // 2) / n)
                  for x, cell in w.cells.items()) / math.sqrt(n * 2 ** t)
        assert math.isclose(float(p), abs(amp) ** 2, abs_tol=1e-12)
        assert p.sign() >= 0


@pytest.mark.parametrize("t", range(2, 8))
def test_momentum_is_conserved_and_the_coin_turns_at_the_dispersion_rate(t):
    # Each momentum is visited with probability 1/N at every tick (the walk is translation invariant);
    # only the coin at that momentum changes, by the 2x2 matrix diag(1, e^{i kappa}) H per tick.
    q = MR.momentum_target(t)
    n = 2 ** MR.register_bits(t)
    for k in range(n):
        assert q[(k, 0)] + q[(k, 1)] == Q2(Fraction(1, n))
        kappa = 2 * math.pi * k / n
        coin = [1 + 0j, 0j]
        for _ in range(t):
            a, b = (coin[0] + coin[1]) / math.sqrt(2), (coin[0] - coin[1]) / math.sqrt(2)
            coin = [a, b * cmath.exp(1j * kappa)]
        assert math.isclose(float(q[(k, 1)]) * n, abs(coin[1]) ** 2, abs_tol=1e-12)


def test_worked_example_t3():
    q = MR.momentum_target(3)
    f = lambda *v: [Q2(Fraction(x)) for x in v]  # noqa: E731
    assert [q[(k, 0)] for k in range(4)] == f("1/8", "1/4", "1/8", "1/4")
    assert [q[(k, 1)] for k in range(4)] == f("1/8", "0", "1/8", "0")
    d = MR.dephased_target(q)
    assert all(d[(k, c)] == d[(0, c)] for k in range(4) for c in (0, 1))
    assert sum(d.values(), MR.ZERO) == Q2(Fraction(1))


def _counts_from(p: dict, shots: int) -> dict:
    out = {o: int(float(x) * shots) for o, x in p.items()}
    top = max(out, key=lambda o: out[o])
    out[top] += shots - sum(out.values())
    return {o: c for o, c in out.items() if c}


@pytest.mark.parametrize("t", [2, 3, 5])
def test_contrast_is_one_for_the_walk_and_zero_without_coherence(t):
    q = MR.momentum_target(t)
    d = MR.dephased_target(q)
    w, off = MR.weights(t)
    exact = lambda p: sum((p[o] * w[o] for o in p), MR.ZERO) - off  # noqa: E731
    assert exact(q) == Q2(Fraction(1))
    assert exact(d) == MR.ZERO
    # any coin weights, flat in k: still exactly 0
    n = len(q) // 2
    skew = {(k, c): Q2(Fraction(3 if c else 1, 4 * n)) for (k, c) in q}
    assert exact(skew) == MR.ZERO


def test_no_contrast_is_defined_at_one_tick():
    with pytest.raises(ValueError):
        MR.weights(1)


def test_evaluate_passes_the_walk_fails_the_rival_and_is_deterministic():
    pre = dict(MR.PREREG, status="DRAFT (test copy)", bootstrap=40, shots=1024)
    q = MR.momentum_target(4)
    good = MR.evaluate(_counts_from(q, 1024), 4, pre)
    assert good["pass"] and good["coherent"] and good["pass_contrast"] and good["pass_closeness"]
    assert good == MR.evaluate(_counts_from(q, 1024), 4, pre)
    bad = MR.evaluate(_counts_from(MR.dephased_target(q), 1024), 4, pre)
    assert not bad["pass"] and not bad["coherent"]


def test_closeness_catches_a_state_that_fools_the_contrast():
    # Half walk, half one single outcome (k = 1, coin L) at t = 3: contrast 3/2, but 3/8 away from q.
    pre = dict(MR.PREREG, status="DRAFT (test copy)", bootstrap=40, shots=1024)
    q = MR.momentum_target(3)
    spoof = {o: p.scale(Fraction(1, 2)) + (Q2(Fraction(1, 2)) if o == (1, 0) else MR.ZERO) for o, p in q.items()}
    w, off = MR.weights(3)
    assert sum((spoof[o] * w[o] for o in spoof), MR.ZERO) - off == Q2(Fraction(3, 2))
    assert MR.tv_q2(spoof, q) == Q2(Fraction(3, 8))
    r = MR.evaluate(_counts_from(spoof, 1024), 3, pre)
    assert r["pass_contrast"] and not r["pass_closeness"] and not r["pass"]
    assert r["tv_limit"] == ["1/8", "0/1"]


def test_kc_counts_reverses_register_bits():
    # t = 4: 3 register bits + coin. "1100": register 110 -> k = 011 = 3, coin 0.
    assert MR.kc_counts({"1100": 5, "0011": 2, "0 011": 1}, 4) == {(3, 0): 5, (4, 1): 3}


def _records(n_ticks=None):
    pre = dict(MR.PREREG, status="DRAFT (test copy)", bootstrap=20, shots=4096)
    recs, parent = [], None
    for t in pre["ticks"]:
        m = MR.register_bits(t)
        q = MR.momentum_target(t)
        raw = {}
        for (k, c), cnt in _counts_from(q, 4096).items():
            raw[format(int(format(k, f"0{m}b")[::-1], 2), f"0{m}b") + str(c)] = cnt
        phys = list(range(m + 1))
        circ = {"logical_qasm3": "a", "logical_qasm3_blake2b": R.blake(b"a"), "transpiled_qasm3": "b",
                "transpiled_qasm3_blake2b": R.blake(b"b"), "physical_qubits": phys}
        ro = {"physical_qubits": phys, "all0": {"0" * (m + 1): 4096}, "all1": {"1" * (m + 1): 4096}}
        rec = MR.build(t, raw, {"name": "test", "kind": "fake-snapshot"}, circ, ro, parent, pre)
        recs.append(rec)
        parent = rec["record_hash"]
    return recs, pre


def test_records_verify_and_tampering_is_caught():
    recs, pre = _records()
    assert MR.verify(recs, pre) == []
    assert MR.run_verdict(recs)
    bad = copy.deepcopy(recs)
    key = next(iter(bad[1]["raw_counts"]))
    bad[1]["raw_counts"][key] += 1
    assert any("hash mismatch" in p for p in MR.verify(bad, pre))
    bad = copy.deepcopy(recs)
    bad[2]["result"]["pass"] = False
    bad[2]["record_hash"] = R.record_hash(bad[2])
    problems = MR.verify(bad, pre)
    assert any("does not follow" in p for p in problems) and any("parent link" in p for p in problems)
    assert any("pre-registered" in p for p in MR.verify(recs[:-1], pre))
    assert MR.verify(recs, MR.PREREG) != []                # a different pre-registration is not accepted


def _as_hardware(recs, backend, prereg=None):
    parent = None
    for r in recs:
        r["backend"] = backend
        if prereg is not None:
            r["prereg"] = prereg
            r["prereg_hash"] = R.blake(R.canonical(prereg))
        r["parent"] = parent
        r["record_hash"] = R.record_hash(r)
        parent = r["record_hash"]
    return recs


def test_hardware_data_is_refused_under_a_draft():
    recs, pre = _records()
    _as_hardware(recs, {"name": "ibm_x", "kind": "hardware", "job": "j1", "calibration_blake2b": "00"})
    assert any("draft" in p for p in MR.verify(recs, pre))


def test_hardware_records_need_device_and_job():
    recs, pre = _records()
    frozen = dict(pre, status="frozen (test copy)")
    _as_hardware(recs, {"name": "ibm_x", "kind": "hardware", "job": "", "calibration_blake2b": "00"}, frozen)
    assert any("job id" in p for p in MR.verify(recs, frozen, recompute=False))
    _as_hardware(recs, {"name": "ibm_x", "kind": "hardware", "job": "j1", "calibration_blake2b": "00"}, frozen)
    assert MR.verify(recs, frozen, recompute=False) == []


def test_the_registration_is_frozen():
    assert MR.PREREG["id"] == "hwalk-momentum-L-v1" and "DRAFT" not in MR.PREREG["status"]
    assert R.blake(R.canonical(MR.PREREG)) == "c9c512f5fbb1538740472488f5e9b0557a720852bfe54c9cee1441de3747103a"


@pytest.mark.parametrize("name", ["fake_fez", "fake_torino"])
def test_committed_dry_runs_verify_in_full(name):
    path = RUNS / f"2026-12-13_walk_momentum_{name}.jsonl"
    recs = R.load(str(path))
    assert MR.verify(recs) == []
    assert MR.run_verdict(recs)
    assert all(r["result"]["coherent"] for r in recs)


def test_committed_hardware_run_verifies_and_its_registered_verdict_is_fail():
    # IBM Kingston, job dcfhibtorb1c738v7kug, 2026-12-13: the one run of hwalk-momentum-L-v1.
    recs = R.load(str(RUNS / "2026-12-13_walk_momentum_ibm.jsonl"))
    with gzip.open(RUNS / "2026-12-13_walk_momentum_ibm.calibration.json.gz") as f:
        assert MR.verify(recs, calibration=f.read()) == []
    assert recs[0]["backend"]["kind"] == "hardware" and recs[0]["backend"]["name"] == "ibm_kingston"
    assert not MR.run_verdict(recs)
    assert [r["result"]["pass_contrast"] for r in recs] == [True] * 5
    assert [r["result"]["pass_closeness"] for r in recs] == [False, True, True, False, True]


# -- second registration (hwalk-momentum-L-v2): same tests and limits, other device, phase check ----------
def _records_v2():
    pre = dict(MR.PREREG_V2, status="frozen (test copy)", bootstrap=20, shots=4096)
    base, _ = _records()
    recs, parent = [], None
    for b in base:
        t, m = b["ticks"], MR.register_bits(b["ticks"])
        raws, circs = [], []
        for k in pre["phase_check"]["momenta"]:
            good = format(int(format(k, f"0{m}b")[::-1], 2), f"0{m}b") + "0"
            flipped = format(int(good, 2) ^ 0b10, f"0{m + 1}b")          # lowest register clbit = highest bit of k
            raws.append({good: 8000, flipped: 160, good[:-1] + "1": 32})
            circs.append({"momentum": k, "logical_qasm3": "a", "logical_qasm3_blake2b": R.blake(b"a"),
                          "transpiled_qasm3": "b", "transpiled_qasm3_blake2b": R.blake(b"b"),
                          "initial_physical_qubits": b["circuit"]["physical_qubits"]})
        rec = MR.build(t, b["raw_counts"], {"name": "ibm_x", "kind": "hardware", "job": "j2", "calibration_blake2b": "00"},
                       b["circuit"], b["readout"], parent, pre, phase_check=MR.build_phase_check(t, pre, raws, circs))
        recs.append(rec)
        parent = rec["record_hash"]
    return recs, pre


def test_v2_keeps_every_limit_of_v1_and_names_the_failure():
    for key in ("ticks", "verdict_ticks", "shots", "threshold", "bootstrap", "bound", "closeness", "run_rule", "start"):
        assert MR.PREREG_V2[key] == MR.PREREG[key], key
    assert MR.PREREG_V2["id"] != MR.PREREG["id"] and MR.PREREG_V2["seed"] != MR.PREREG["seed"]
    assert MR.PREREG_V2["exclude_devices"] == ["ibm_kingston"]
    assert MR.PREREG_V2["after"]["job"] == "dcfhibtorb1c738v7kug" and "FAIL" in MR.PREREG_V2["after"]["verdict"]
    first = R.load(str(RUNS / "2026-12-13_walk_momentum_ibm.jsonl"))
    assert first[-1]["record_hash"] == MR.PREREG_V2["after"]["final_record_hash"]


def test_phase_result_counts_ideal_outcome_and_wrong_bits():
    # t = 4, k = 1: ideal bitstring is register 100 (k bit-reversed), coin 0.
    raw = {"1000": 90, "0000": 4, "1100": 3, "1010": 2, "1001": 1}
    res = MR.phase_result(raw, 4, 1)
    assert res == {"momentum": 1, "shots": 100, "ideal_outcome": 90, "momentum_bit_wrong": [4, 3, 2], "coin_wrong": 1}


def test_v2_records_verify_and_need_the_phase_check():
    recs, pre = _records_v2()
    assert MR.verify(recs, pre) == []
    assert recs[0]["phase_check"]["result"][0]["ideal_outcome"] == 8000
    assert recs[0]["phase_check"]["result"][0]["momentum_bit_wrong"][-1] == 160
    bad = copy.deepcopy(recs)
    del bad[0]["phase_check"]
    assert any("phase check is missing" in p for p in MR.verify(bad, pre, recompute=False))
    bad = copy.deepcopy(recs)
    bad[1]["phase_check"]["result"][0]["ideal_outcome"] += 1
    assert any("phase check result does not follow" in p for p in MR.verify(bad, pre, recompute=False))
    bad = copy.deepcopy(recs)
    bad[2]["phase_check"]["circuits"][0]["initial_physical_qubits"] = [9, 9, 9, 9]
    assert any("physical qubits" in p for p in MR.verify(bad, pre, recompute=False))
    bad = copy.deepcopy(recs)
    bad[3]["phase_check"]["raw_counts"][0] = {"0000": 1}
    assert any("registered shots" in p for p in MR.verify(bad, pre, recompute=False))


def test_v2_refuses_the_excluded_device_and_the_first_runs_job():
    recs, pre = _records_v2()
    _as_hardware(recs, {"name": "ibm_kingston", "kind": "hardware", "job": "j2", "calibration_blake2b": "00"})
    assert any("excluded" in p for p in MR.verify(recs, pre, recompute=False))
    _as_hardware(recs, {"name": "ibm_x", "kind": "hardware", "job": "dcfhibtorb1c738v7kug", "calibration_blake2b": "00"})
    assert any("another registration" in p for p in MR.verify(recs, pre, recompute=False))


def test_v1_records_may_not_carry_a_phase_check():
    recs, pre = _records()
    recs[0]["phase_check"] = {}
    recs[0]["record_hash"] = R.record_hash(recs[0])
    assert any("has none" in p for p in MR.verify(recs, pre, recompute=False))


def test_the_second_registration_is_frozen():
    assert MR.PREREG_V2["id"] == "hwalk-momentum-L-v2" and "DRAFT" not in MR.PREREG_V2["status"]
    assert R.blake(R.canonical(MR.PREREG_V2)) == "c56d432034c3698bfcd063763ea537116b71f000e3d3c5590d57000706d6dd32"


@pytest.mark.parametrize("name", ["fake_fez", "fake_torino", "fake_marrakesh"])
def test_committed_v2_dry_runs_verify_in_full(name):
    recs = R.load(str(RUNS / f"2026-12-14_walk_momentum_v2_{name}.jsonl"))
    assert MR.verify(recs, MR.PREREG_V2) == []
    assert MR.run_verdict(recs)
    assert all(r["phase_check"]["result"][0]["ideal_outcome"] > 0.85 * 8192 for r in recs)
    assert MR.verify(recs) != []                      # not accepted as records of the first registration


def test_committed_v2_hardware_run_verifies_and_its_registered_verdict_is_pass():
    # IBM Fez, job dcfjinlorb1c738va6h0, 2026-12-14: the one run of hwalk-momentum-L-v2.
    recs = R.load(str(RUNS / "2026-12-14_walk_momentum_v2_ibm.jsonl"))
    with gzip.open(RUNS / "2026-12-14_walk_momentum_v2_ibm.calibration.json.gz") as f:
        assert MR.verify(recs, MR.PREREG_V2, calibration=f.read()) == []
    assert recs[0]["backend"]["kind"] == "hardware" and recs[0]["backend"]["name"] == "ibm_fez"
    assert recs[0]["backend"]["job"] == "dcfjinlorb1c738va6h0"
    assert MR.run_verdict(recs)
    assert [r["result"]["pass_contrast"] for r in recs] == [True] * 5
    assert [r["result"]["pass_closeness"] for r in recs] == [True, True, True, False, True]
    assert [r["phase_check"]["result"][0]["ideal_outcome"] for r in recs] == [7758, 7710, 7351, 7315, 7302]
