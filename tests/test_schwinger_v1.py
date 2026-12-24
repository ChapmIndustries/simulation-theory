"""Schwinger registration v1: exact finite-sample rule, circuit binding, strict records, one verdict."""

import copy
import gzip
import hashlib
import math
from fractions import Fraction
from pathlib import Path

import pytest

from simtheory.contracts import schwinger as sw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as V

RUNS = Path(__file__).resolve().parents[1] / "runs" / "quantum"
SMALL = dict(V.PREREG, shots=4096, ticks=[2, 3], field_ticks=[3], id="test")


def ideal_counts(dist, shots):
    counts = {z: int(p * shots) for z, p in dist.items() if int(p * shots)}
    top = max(counts, key=counts.get)
    counts[top] += shots - sum(counts.values())
    return counts


def bits(counts, sites=4):
    return {format(z, f"0{sites}b"): c for z, c in counts.items()}


QUBITS = [3, 4, 5, 6]


def qasm(tag, qubits=QUBITS):
    return f"OPENQASM 3.0;\n// {tag}\nbit[4] c;\n" + "".join(f"c[{i}] = measure ${q};\n" for i, q in enumerate(qubits))


def blocks(prereg):
    out = []
    for t in prereg["ticks"]:
        tq = qasm(f"science {t}")
        ro = {"physical_qubits": QUBITS}
        for fill in ("all0", "all1"):
            ro[f"{fill}_qasm3"] = qasm(f"{fill} {t}")
            ro[f"{fill}_qasm3_blake2b"] = R.blake(ro[f"{fill}_qasm3"].encode())
        out.append((t, {"logical_qasm3": "l", "logical_qasm3_blake2b": R.blake(b"l"), "transpiled_qasm3": tq,
                        "transpiled_qasm3_blake2b": R.blake(tq.encode()), "physical_qubits": QUBITS,
                        "seed_transpiler": 11, "optimization_level": 3, "audit_max_abs_diff": "1/1000000000000"}, ro))
    return out


def seal(records, prereg):
    """Recompute the manifest hash and the record chain (what an honest runner, or a forger, would do)."""
    name = records[0]["backend"]["name"]
    man = R.blake(R.canonical(V.manifest(prereg, name, V.manifest_entries(records))))
    for r in records:
        r["backend"]["manifest_blake2b"] = man
    return rehash(records)


def chain(prereg=SMALL, kind="fake-snapshot", dists=None):
    backend = {"name": "fake_x", "kind": kind, "job": "j1", "attempts": [{"job": "j1", "state": "DONE"}],
               "calibration_blake2b": R.blake(b"cal"), "retrieved_utc": "2026-12-13T00:00:00Z",
               "pending_jobs": 0, "eligible": [], "manifest_blake2b": "0" * 64}
    software = {"python": "3", "qiskit": "2.6.3", "qiskit_aer": "0", "qiskit_ibm_runtime": "0.52.1",
                "repo_commit": "a" * 40}
    records, parent = [], None
    for t, circ, ro in blocks(prereg):
        q, _, _ = V.targets(t, prereg)
        dist = q if dists is None else dists[t]
        ro = dict(ro, all0={"0000": prereg["shots"]}, all1={"1111": prereg["shots"]})
        rec = V.build(t, bits(ideal_counts(dist, prereg["shots"])), copy.deepcopy(backend), circ, ro, parent, prereg,
                      dict(software))
        records.append(rec)
        parent = rec["record_hash"]
    return seal(records, prereg)


def rehash(records):
    parent = None
    for r in records:
        r["parent"] = parent
        r["record_hash"] = R.record_hash(r)
        parent = r["record_hash"]
    return records


def test_registered_constants_bound_the_logarithms_and_the_candidate_is_not_frozen():
    assert Fraction(V.PREREG["ln_a"]) >= Fraction(math.log(1 / float(Fraction(V.PREREG["alpha"])))).limit_denominator(10 ** 12)
    assert float(Fraction(V.PREREG["ln_a"])) >= math.log(100) and float(Fraction(V.PREREG["ln_b"])) >= math.log(6200)
    assert float(Fraction(V.PREREG["ln_a"])) < math.log(100) + 1e-3 and float(Fraction(V.PREREG["ln_b"])) < math.log(6200) + 1e-3
    assert V.PREREG["outcomes"] == math.comb(4, 2) and 2 ** V.PREREG["outcomes"] - 2 == 62
    assert V.frozen(V.PREREG) == V.PREREG["status"].startswith("FROZEN")
    assert V.frozen(dict(V.PREREG, status="FROZEN 2026")) and not V.frozen(dict(V.PREREG, status="CANDIDATE"))


def test_rule_matches_the_float_formulas_away_from_the_boundary():
    q, f, nu = V.targets(3, SMALL)
    for lam in (0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
        mix = {z: (1 - Fraction(lam).limit_denominator(100)) * q.get(z, 0) + Fraction(lam).limit_denominator(100) * f.get(z, 0)
               for z in set(q) | set(f)}
        counts = ideal_counts(mix, 4096)
        res = V.evaluate(counts, 3, SMALL)
        k = res["kept"]
        dev, tv, s = (float(Fraction(res[x])) for x in ("deviation", "tv_kept_model", "stat"))
        ra, rb = math.sqrt(math.log(100) / (2 * k)), math.sqrt(math.log(6200) / (2 * k))
        for got, value, limit in ((res["pass_agreement"], dev + ra, 0.05), (res["pass_field"], s + 1.5 * rb, 0.0),
                                  (res["pass_distance"], tv + rb, 0.1)):
            if abs(value - limit) > 1e-3:
                assert got is (value < limit)


def test_ideal_counts_pass_and_wrong_models_fail():
    q, f, _ = V.targets(3, SMALL)
    good = V.evaluate(ideal_counts(q, 4096), 3, SMALL)
    assert good["pass"] is True and good["kept"] == 4096 and Fraction(good["discard"]) == 0
    bad = V.evaluate(ideal_counts(f, 4096), 3, SMALL)
    assert bad["pass"] is False and not bad["pass_agreement"] and not bad["pass_field"] and not bad["pass_distance"]
    for wrong in (sw.Params(field=1), sw.Params(mass=2), sw.Params(hop=1), sw.Params(field=4)):
        fails = 0
        for t in V.PREREG["ticks"]:
            dist = sw.run(t, wrong, final_diagonal=False).distribution()
            fails += not V.evaluate(ideal_counts(dist, 16384), t, V.PREREG)["pass"]
        assert fails >= 3


def test_field_at_three_quarters_strength_is_rejected_by_the_distance_test_only():
    """The reason test C exists: the draft's tests A and B pass this wrong model at every tick."""
    np = pytest.importorskip("numpy")
    import importlib.util
    import sys
    path = Path(__file__).resolve().parents[1] / "experiments" / "schwinger_wrong_models.py"
    spec = importlib.util.spec_from_file_location("schwinger_wrong_models", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["schwinger_wrong_models"] = mod
    spec.loader.exec_module(mod)
    models = dict(mod.models(V.PREREG))
    a_b_fail, c_fail, degenerate = 0, 0, 0.0
    for t in V.PREREG["ticks"]:
        p = models["field at 3/4 strength"](t)
        counts = {z: int(round(float(x) * 10 ** 6)) for z, x in enumerate(p) if round(float(x) * 10 ** 6)}
        res = V.evaluate(counts, t, dict(V.PREREG, shots=sum(counts.values())))
        a_b_fail += (not res["pass_agreement"]) + (res["pass_field"] is False)
        c_fail += not res["pass_distance"]
        q, _, _ = V.targets(t, V.PREREG)
        for name in ("mass and field with the wrong sign", "phase before the hops"):
            degenerate = max(degenerate, float(np.abs(models[name](t) - [float(q.get(z, 0)) for z in range(16)]).max()))
    assert a_b_fail == 0 and c_fail >= 3
    assert degenerate < 1e-12                       # known observational degeneracies: identical Z-basis output


def test_uniform_readout_decay_cannot_bias_the_kept_distribution():
    q, _, _ = V.targets(5, V.PREREG)
    ones = {bin(z).count("1") for z in q}
    assert ones == {2}                                # every charge-0 outcome survives uniform decay equally


def test_too_many_discards_or_none_kept_fails():
    q, _, _ = V.targets(2, SMALL)
    counts = ideal_counts(q, 2000)
    counts[0] = counts.get(0, 0) + 2096               # 0000 has charge != 0
    res = V.evaluate(counts, 2, SMALL)
    assert Fraction(res["discard"]) > Fraction(1, 2) and res["pass"] is False
    none = V.evaluate({0: 4096}, 2, SMALL)
    assert none["kept"] == 0 and none["pass"] is False and none["deviation"] is None


def test_logical_gates_are_the_contract_circuit():
    gates = V.logical_gates(3, V.PREREG)
    assert gates[:2] == [["x", [0], "0"], ["x", [2], "0"]]
    assert [g[0] for g in gates].count("hop") == 9 and [g[0] for g in gates].count("rzz") == 6
    assert ["rz", [0], "5/1"] in gates and ["rzz", [0, 1], "4/1"] in gates     # 2c for c = 5/2 and c_01 = 2
    assert V.logical_gates(3, V.PREREG) != V.logical_gates(3, dict(V.PREREG, field=1))


def test_circuit_from_gates_reproduces_the_contract_distribution():
    pytest.importorskip("qiskit")
    from qiskit.quantum_info import Statevector

    from simtheory.quantum import schwinger_circuit as sc
    for t in (2, 5):
        qc = sc.circuit_from_gates(V.logical_gates(t, V.PREREG), 4, (40, 9, 41))
        qc.remove_final_measurements()
        probs = Statevector.from_instruction(qc).probabilities()
        q, _, _ = V.targets(t, V.PREREG)
        assert max(abs(probs[z] - float(q.get(z, 0))) for z in range(16)) < 1e-12


def test_valid_chain_is_accepted_and_every_tampering_is_invalid():
    records = chain()
    assert V.accept(records, SMALL, calibration=b"cal") == ("PASS", [])
    assert V.accept(records, SMALL)[0] == "PASS"                      # a snapshot run may omit the calibration
    assert V.accept(records, SMALL, calibration=b"other")[0] == "INVALID"

    def broken(edit, n=1, reseal=True):
        recs = copy.deepcopy(records)
        edit(recs)
        verdict, problems = V.accept(rehash(recs), SMALL, calibration=b"cal")
        assert verdict == "INVALID" and len(problems) >= n, problems
        if reseal:                                      # the forger also recomputes the manifest hash
            assert V.accept(seal(recs, SMALL), SMALL, calibration=b"cal")[0] == "INVALID"

    broken(lambda r: r[1]["result"].update({"pass": True, "pass_agreement": True, "deviation": "0/1"}))
    broken(lambda r: r[0]["circuit"]["logical_gates"].pop())                      # substituted circuit
    broken(lambda r: r[0]["circuit"].update(logical_gates=V.logical_gates(3, SMALL),
                                            logical_gates_blake2b=R.blake(R.canonical(V.logical_gates(3, SMALL)))))
    broken(lambda r: r[0]["circuit"].update(audit_max_abs_diff="1/1000"))
    broken(lambda r: r[0]["circuit"].pop("audit_max_abs_diff"))
    broken(lambda r: r[0]["circuit"].update(seed_transpiler=12))
    broken(lambda r: r[0]["circuit"].update(physical_qubits=[3, 3, 5, 6]))
    broken(lambda r: r[0]["circuit"].update(physical_qubits=[6, 5, 4, 3]))        # not what the stored text measures
    broken(lambda r: r[0]["readout"].update(physical_qubits=[0, 1, 2, 3]))
    other = qasm("all0 2", [0, 1, 2, 3])                                          # readout on other qubits, rehashed
    broken(lambda r: r[0]["readout"].update(all0_qasm3=other, all0_qasm3_blake2b=R.blake(other.encode())))
    broken(lambda r: r[0]["readout"].pop("all1_qasm3"))
    swapped = qasm("another circuit")                                             # same qubits, different circuit:
    broken(lambda r: r[0]["circuit"].update(transpiled_qasm3=swapped,             # caught by the manifest; a forger who also
    # reseals the manifest is caught only by the hardware audit (tests/test_schwinger_run.py)
    #
                                            transpiled_qasm3_blake2b=R.blake(swapped.encode())), reseal=False)
    broken(lambda r: [x["backend"].update(attempts=[{"job": "j0", "state": "TIMEOUT"}, {"job": "j1", "state": "DONE"}]) for x in r])
    broken(lambda r: [x["backend"].update(attempts=[{"job": "j1", "state": "ERROR"}, {"job": "j1", "state": "DONE"}]) for x in r])
    broken(lambda r: [x["backend"].update(pending_jobs=-1) for x in r])
    broken(lambda r: [x["backend"].update(pending_jobs=True) for x in r])
    broken(lambda r: [x["backend"].update(retrieved_utc="2026-12-13 00:00:00 UTC") for x in r])
    broken(lambda r: [x["backend"].update(calibration_blake2b="ab" * 16) for x in r])
    broken(lambda r: r[0]["circuit"].update(audit_max_abs_diff="-1/2"))
    broken(lambda r: r.reverse())
    broken(lambda r: r.append(copy.deepcopy(r[1])))                               # duplicate tick
    broken(lambda r: r.pop())                                                     # incomplete run
    broken(lambda r: [x["backend"].pop("attempts") for x in r])
    broken(lambda r: [x["backend"].update(job="") for x in r])
    broken(lambda r: [x["backend"].update(attempts=[{"job": "j0", "state": "DONE"}, {"job": "j1", "state": "DONE"}]) for x in r])
    broken(lambda r: [x["software"].pop("repo_commit") for x in r])
    broken(lambda r: r[1]["backend"].update(name="other"))
    broken(lambda r: [x.update(prereg=dict(SMALL, margin="1/2"), prereg_hash=R.blake(R.canonical(dict(SMALL, margin="1/2")))) for x in r])
    recs = copy.deepcopy(records)
    recs[0]["raw_counts"]["0101"] += 1                                            # not rehashed
    assert V.accept(recs, SMALL, calibration=b"cal")[0] == "INVALID"
    assert V.accept([], SMALL)[0] == "INVALID"


def test_failing_data_is_fail_not_invalid():
    _, f3, _ = V.targets(3, SMALL)
    q2, _, _ = V.targets(2, SMALL)
    assert V.accept(chain(dists={2: q2, 3: f3}), SMALL, calibration=b"cal") == ("FAIL", [])


def test_hardware_records_need_a_frozen_registration_a_clean_commit_the_selection_rule_and_the_calibration():
    candidate = dict(SMALL, status="CANDIDATE")
    assert any("not frozen" in p for p in V.verify(chain(candidate, kind="hardware"), candidate, calibration=b"cal"))
    froz = dict(SMALL, status="FROZEN test")

    def hw(**over):
        recs = chain(froz, kind="hardware")
        for r in recs:
            r["backend"].update(eligible=[["ibm_a", 7], ["ibm_b", 3], ["ibm_c", 3]], name="ibm_b", pending_jobs=3)
            for key, val in over.items():
                (r["software"] if key in ("repo_commit", "qiskit") else r["backend"])[key] = val
        return seal(recs, froz)

    assert V.accept(hw(), froz, calibration=b"cal") == ("PASS", [])
    assert any("calibration file" in p for p in V.verify(hw(), froz))
    assert any("selection rule" in p for p in V.verify(hw(name="ibm_c"), froz, calibration=b"cal"))      # tie by name
    assert any("selection rule" in p for p in V.verify(hw(name="ibm_a", pending_jobs=7), froz, calibration=b"cal"))
    assert any("eligible" in p for p in V.verify(hw(eligible=[]), froz, calibration=b"cal"))
    assert any("source tree" in p for p in V.verify(hw(repo_commit="a" * 40 + "+dirty"), froz, calibration=b"cal"))
    assert any("software versions" in p for p in V.verify(hw(qiskit="2.7.0"), froz, calibration=b"cal"))
    retried = hw(attempts=[{"job": "j0", "state": "ERROR"}, {"job": "j9", "state": "DONE_PARTIAL"}, {"job": "j1", "state": "DONE"}])
    assert V.accept(retried, froz, calibration=b"cal") == ("PASS", [])


def test_measure_map_reads_only_a_complete_one_to_one_measurement():
    assert V.measure_map(qasm("x"), 4) == QUBITS
    assert V.measure_map(qasm("x", [9, 8, 7, 6]), 4) == [9, 8, 7, 6]
    assert V.measure_map(qasm("x", [3, 3, 5, 6]), 4) is None                      # one qubit read twice
    assert V.measure_map(qasm("x")[:-18], 4) is None                              # a bit missing
    assert V.measure_map(qasm("x") + "c[0] = measure $9;\n", 4) is None           # a bit written twice
    assert V.measure_map(qasm("x") + "measure $9;\n", 4) is None                  # a measurement it cannot read
    assert V.measure_map(None, 4) is None


def test_basis_counts_reads_qiskit_bit_order():
    assert V.basis_counts({"0101": 2, "01 10": 3, "0110": 1}) == {5: 2, 6: 4}


def test_exact_targets_match_the_pre_refactor_fractions():
    """Full distributions and densities from ecf55bb, in tick and basis order."""
    def pair(x):
        assert isinstance(x, Fraction)
        return [x.numerator, x.denominator]

    def dist(d):
        return [[z, *pair(x)] for z, x in sorted(d.items())]

    rows = []
    for t in V.PREREG["ticks"]:
        q, f, nu = V.targets(t, V.PREREG)
        assert sum(q.values()) == 1 and sum(f.values()) == 1
        nu_free = sum(p * sw.particles(z, V.PREREG["sites"]) for z, p in f.items()) / V.PREREG["sites"]
        assert abs(nu - nu_free) > Fraction(V.PREREG["margin"])
        if t in V.PREREG["field_ticks"]:
            assert R.tv_exact(q, f) > Fraction(1, 5)
        rows.append([t, dist(q), dist(f), pair(nu)])
    assert hashlib.sha256(R.canonical(rows)).hexdigest() == (
        "5b1a0337d285685c9601cf69f85da51fc73b622f1ccd7cdbdfed55d3c7ea3c81"
    )


def test_params_reject_non_integers_and_bad_triples():
    for bad in (dict(triple=(40, 9, -41)), dict(hop=True), dict(mass=1.0), dict(sites=4.0), dict(triple=(40.0, 9, 41))):
        with pytest.raises((TypeError, ValueError)):
            sw.Params(**bad)


@pytest.mark.parametrize("name", ["fake_fez", "fake_torino"])
def test_committed_v1_dry_runs_verify_and_pass(name):
    path = RUNS / f"2026-12-13_schwinger_v1_{name}.jsonl"
    records = R.load(str(path))
    calib = gzip.open(R.calibration_path(str(path))).read()
    assert all(r["backend"]["kind"] == "fake-snapshot" for r in records)
    assert V.accept(records, records[0]["prereg"], calibration=calib) == ("PASS", [])
    assert records[0]["prereg"] == {**V.PREREG, "status": records[0]["prereg"]["status"]}   # same rule; status may freeze
