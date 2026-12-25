"""SA. Pure rule tests plus pinned, local Aer tests. Never contact a provider."""

from __future__ import annotations

import gzip
import re
import sys
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from types import SimpleNamespace

import pytest

from experiments import schwinger_run as runner
from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as V
from simtheory.quantum import schwinger_v3 as S

P = S.PREREG_V3
N = P["shots"]


def test_registration_isolated_and_science_unchanged():
    assert P["status"] == "DRAFT" and P["id"] == "schwinger-n4-v3"
    assert R.blake(R.canonical(P)) == "1809f6aeb62d38329daace4f037e3b5e3d166d89dd4e636917c73d24f6ab8a59"  # VF wording fix; reviewed draft was 4926a7e9...c798
    assert runner.REGISTRATIONS["v3"] == P and "v3" not in V.REGISTRATIONS
    assert P["compile"] is not V.PREREG["compile"]
    for key in V.PREREG.keys() - {"id", "status", "manifest", "retry"}:
        assert P[key] == V.PREREG[key], key
    assert N == 16384 and 2 * len(P["ticks"]) + len(P["field_ticks"]) == 17


def test_hardware_and_quick_refused_before_any_contact(tmp_path, monkeypatch):
    def forbidden(*args):
        pytest.fail("contact or journal attempted")

    for name in ("connect", "_journal"):
        monkeypatch.setattr(runner, name, forbidden)
    monkeypatch.setattr(hw, "get_backend", forbidden)
    path = str(tmp_path / "unused")
    with pytest.raises(SystemExit, match="not frozen"):
        runner.run_hardware(P, path)
    with pytest.raises(SystemExit, match="snapshot-only"):
        runner.run_hardware(dict(P, status="FROZEN test"), path)
    with pytest.raises(SystemExit, match="snapshot-only"):
        runner._run_locked(P, path, {}, tmp_path / "journal")
    for name in ("ibm", "ibm_fez", "fake_unlisted"):
        with pytest.raises(SystemExit, match="registered fake"):
            runner.run_snapshot(name, P, path)
    for flag, message in ((["--backend", "ibm"], "not frozen"), (["--quick"], "full registered")):
        monkeypatch.setattr(sys, "argv", ["runner", "--registration", "v3", *flag])
        with pytest.raises(SystemExit, match=message):
            runner.main()
    assert not list(tmp_path.iterdir())


def test_thresholds_use_exact_strict_comparisons():
    for rate, outside, direction in (("0.004", "LOW", 1), ("0.008", "HIGH", -1)):
        ratio = (1 - 4 * Fraction(rate) / 3) ** 64
        assert S._band(ratio, ratio) == "OPEN"
        adjacent = ratio + direction * Fraction(1, 10**30)
        assert S._band(adjacent, adjacent) == outside
        assert S._band(min(ratio, adjacent), max(ratio, adjacent)) == "OPEN"


@pytest.mark.parametrize("primary", ["PASS", "FAIL"])
@pytest.mark.parametrize("bands, expected", [
    (["LOW", "LOW"], "LOW"), (["HIGH"], "HIGH"), (["LOW", "HIGH"], "OPEN"),
    (["OPEN", "LOW"], "OPEN"), (["HIGH", "UNRESOLVED"], "UNRESOLVED"),
])
def test_no_diagnostic_overrides_primary(primary, bands, expected):
    assert S.reading(primary, bands) == {
        "primary": primary, "band": expected, "interpretation": P["reading"][expected][primary]}


def test_low_fail_text_is_literal():
    # VF (ChatGPT 2026-12-25): a single LOW miss must not be read as rejecting the noise model.
    assert S.reading("FAIL", ["LOW", "LOW"])["interpretation"] == (
        "Miss with LOW echo proxies on every pair. This result alone does not reject the noise model.")


def test_balanced_contrast_cancels_fixed_bias_and_keeps_every_shot():
    # A0 = (7/8, -5/8), A64 = (1/2, -1/4). Both share a 1/8 offset.
    def arm(bits, eighths):
        return {bits: eighths * N // 8, "01": (8 - eighths) * N // 8}

    e = S.estimate([arm("00", 7), arm("11", 5), arm("00", 4), arm("11", 2)], 6)
    assert (e["C0"], e["C64"]) == ("3/4", "3/8")
    assert abs(float(e["r"]) - 0.75 * (1 - 0.5 ** (1 / 64))) < 1e-9
    assert e["band"] == "OPEN"
    perfect = [{"00": N}, {"11": N}]
    assert S.estimate(perfect * 2, 6)["r"] == "0.000000000"
    flat = [{"01": N}] * 2
    for arms in (flat + perfect, perfect + flat, perfect + perfect[::-1], [arm("00", 7), arm("11", 5)] + perfect):
        out = S.estimate(arms, 6)
        assert out["band"] == "UNRESOLVED" and out["r"] is None and out["interval"] is None
    for bad in ({"0": N}, {"00": N - 1}, {"00": N - 1, "01": True}, {"00": N, "11": 0}):
        with pytest.raises(ValueError, match="counts"):
            S.estimate([bad, *perfect, perfect[0]], 1)


@pytest.fixture(scope="module")
def pinned():
    qiskit = pytest.importorskip("qiskit")
    aer = pytest.importorskip("qiskit_aer")
    runtime = pytest.importorskip("qiskit_ibm_runtime")
    pytest.importorskip("qiskit_qasm3_import")
    assert (qiskit.__version__, aer.__version__, runtime.__version__) == ("2.6.3", "0.18.4", "0.52.1")
    return hw.get_backend("fake_torino")[0]


def test_couplers_include_routing_and_both_directions():
    from_qiskit = pytest.importorskip("qiskit")
    tc = from_qiskit.QuantumCircuit(9, 2)
    tc.cz(2, 7)
    tc.cz(7, 2)
    tc.barrier()
    tc.cz(4, 7)
    tc.measure([2, 4], [0, 1])
    assert S.cz_uses([tc]) == {(2, 7): 2, (4, 7): 1}
    tc.cx(2, 7)
    with pytest.raises(ValueError, match="CZ entanglers"):
        S.cz_uses([tc])


@pytest.mark.parametrize("rate, band", [(0.002, "LOW"), (0.004, "OPEN"), (0.005, "OPEN"),
                                        (0.008, "OPEN"), (0.010, "HIGH")])
def test_aer_recovery(pinned, rate, band):
    """Absolute tolerance 0.0004 in average infidelity, N=16384 per arm, fixed seed."""
    from qiskit.quantum_info import average_gate_fidelity
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel, depolarizing_error

    model = NoiseModel(basis_gates=["id", "rz", "sx", "x", "cz"])
    error = depolarizing_error(4 * rate / 3, 2)
    assert abs((1 - average_gate_fidelity(error.to_quantumchannel())) - rate) < 1e-12
    model.add_all_qubit_quantum_error(error, ["cz"])
    sim = AerSimulator.from_backend(pinned, noise_model=model, method="density_matrix", seed_simulator=2026)
    circuits = [S.probe(pinned, (80, 92), k, b) for k in (0, 64) for b in (0, 1)]
    counts = sim.run(circuits, shots=N).result().get_counts()
    est = S.estimate(counts, 1)
    print(f"injected r={rate:.3f}, estimated r={est['r']}, {est['band']}")
    assert abs(float(est["r"]) - rate) <= 0.0004
    assert float(est["interval"][0]) <= rate <= float(est["interval"][1])
    assert est["band"] == band


@pytest.mark.parametrize("size", [2, 4])
def test_local_sampler_preserves_wrong_result_length(monkeypatch, size):
    aer = pytest.importorskip("qiskit_aer")
    result = SimpleNamespace(results=[None] * size, get_counts=lambda i: {"00": N}, success=True)
    job = SimpleNamespace(job_id=lambda: "local-test", result=lambda: result)
    sim = SimpleNamespace(run=lambda circuits, shots: job)
    monkeypatch.setattr(aer.AerSimulator, "from_backend", lambda *a, **kw: sim)
    log = []
    draws, _ = runner._sample_v3(None, [None] * 3, N, log.append)
    assert len(draws) == len(log[-1]["raw"]) == size
    with pytest.raises(ValueError, match="missing or extra"):
        S.records_from([{}], [{}] * 4, draws + [{"00": N}] * 4, {}, {})


@pytest.fixture(scope="module")
def snapshot(tmp_path_factory, pinned):
    """Actual CLI path, one real local sampling call, pinned full-shot fake provider."""
    path = str(tmp_path_factory.mktemp("v3") / "torino.jsonl")
    with pytest.MonkeyPatch.context() as patch:
        calls = []
        sample = runner._sample_v3

        def once(backend, circuits, shots, log):
            calls.append((len(circuits), shots))
            return sample(backend, circuits, shots, log)

        patch.setattr(runner, "_sample_v3", once)
        patch.setattr(runner, "connect", lambda: pytest.fail("hardware contact"))
        patch.setattr(sys, "argv", ["runner", "--registration", "v3", "--backend", pinned.name, "--out", path])
        runner.main()
        assert calls == [(34, N)]
    rows = R.load(path)
    state = R.load(path + ".state.jsonl")
    with gzip.open(R.calibration_path(path)) as f:
        cal = f.read()
    return path, rows, state, cal


def test_one_job_complete_chain_and_audited_round_trip(snapshot):
    path, rows, state, _ = snapshot
    plan, job, data = state
    assert len(rows) == 6 + 4 * 4 and len(data["raw"]) == len(plan["manifest"]["circuits"]) == 34
    assert data["success"]
    digest = R.blake(R.canonical(plan["manifest"]))
    parent = None
    for row in rows:
        assert row["backend"]["manifest_blake2b"] == digest
        assert row["backend"]["job"] == job["job"]
        assert row["parent"] == parent and row["record_hash"] == R.record_hash(row)
        parent = row["record_hash"]
    assert rows[6]["parent"] == rows[5]["record_hash"]
    # Independent occurrence tally, not the terminal measurement layout.
    uses = Counter(tuple(sorted((int(a), int(b)))) for row in rows[:6] for a, b in
                   re.findall(r"cz \$(\d+), \$(\d+);", row["circuit"]["transpiled_qasm3"]))
    assert len(uses) == 4 and sum(uses.values()) == 372
    order = [(pair, k, bit) for pair in sorted(uses) for k in (0, 64) for bit in ("00", "11")]
    for i, (rec, (pair, k, bit)) in enumerate(zip(rows[6:], order, strict=True), 18):
        c = rec["circuit"]
        assert rec["schema"] == S.PROBE_SCHEMA and c["index"] == i and rec["raw_counts"] == data["raw"][i]
        assert (tuple(c["pair"]), c["k"], c["input"]) == (pair, k, bit)
        assert c["science_uses"] == uses[pair] and V.measure_map(c["qasm3"], 2) == list(pair)
        assert c["qasm3"].count("cz ") == c["qasm3"].count(f"cz ${pair[0]}, ${pair[1]};") == k
    assert rows[-1]["reading"]["primary"] == runner.check(path) == "PASS"
    assert runner.check(path, V.PREREG_V2) == "INVALID"
    with pytest.raises(SystemExit, match="never overwritten"):
        runner.run_snapshot("fake_torino", P, path)


def _reseal(rows):
    parent = None
    for row in rows:
        row["parent"] = parent
        row["record_hash"] = R.record_hash(row)
        parent = row["record_hash"]


def test_noisy_unresolved_probes_do_not_veto_or_rescue(snapshot, monkeypatch):
    _, rows, state, cal = snapshot
    plan, _, data = state
    # Cache only the already compiled plan for repeated tests. Real rebuild exercised above.
    monkeypatch.setattr(S, "prepare", lambda device: ([], deepcopy(plan["blocks"]), plan["probes"], plan["manifest"]))
    raw = data["raw"][:18] + [{"10": N}] * len(plan["probes"])
    for primary in ("PASS", "FAIL"):
        if primary == "FAIL":
            raw[0] = {"0000": N}  # all discarded
        chain = S.records_from(plan["blocks"], plan["probes"], raw, rows[0]["backend"], rows[0]["software"])
        assert S.accept(chain, cal) == (primary, [])
        assert chain[-1]["reading"]["band"] == "UNRESOLVED"


def test_cannot_hide_or_replace_a_probe(snapshot, monkeypatch):
    _, rows, state, cal = snapshot
    plan = state[0]
    monkeypatch.setattr(S, "prepare", lambda device: ([], deepcopy(plan["blocks"]), plan["probes"], plan["manifest"]))
    assert S.accept(rows, cal) == ("PASS", [])
    assert S.accept(rows, None)[0] == S.accept(rows, cal + b"x")[0] == "INVALID"
    assert S.accept(rows[:-1], cal)[0] == S.accept(rows[:6], cal)[0] == "INVALID"
    wrong = deepcopy(rows)
    wrong[6]["parent"] = None
    wrong[6]["record_hash"] = R.record_hash(wrong[6])
    assert "chain mismatch" in str(S.accept(wrong, cal)[1])
    for field, value in (("pair", [0, 1]), ("science_uses", 0), ("k", 62), ("index", 19)):
        wrong = deepcopy(rows)
        wrong[6]["circuit"][field] = value
        _reseal(wrong)
        assert S.accept(wrong, cal)[0] == "INVALID"
    for key, value in (("raw_counts", {"0": N}), ("raw_counts", {"00": N - 1}), ("estimate", {}),
                       ("reading", {"primary": "PASS"})):
        wrong = deepcopy(rows)
        wrong[-1][key] = value
        _reseal(wrong)
        assert S.accept(wrong, cal)[0] == "INVALID"
    wrong = deepcopy(rows)
    wrong[7]["backend"]["job"] += "-splice"
    _reseal(wrong)
    assert S.accept(wrong, cal)[0] == "INVALID"
    wrong = deepcopy(rows)
    wrong[-1]["raw_counts"] = {"11": N}
    _reseal(wrong)
    assert S.accept(wrong, cal)[0] == "INVALID"  # valid total, stale estimate
    wrong = deepcopy(rows)
    wrong[8], wrong[9] = wrong[9], wrong[8]
    _reseal(wrong)
    assert S.accept(wrong, cal)[0] == "INVALID"


def test_same_ideal_output_does_not_excuse_optimized_away_czs(snapshot):
    _, orig, state, cal = snapshot
    rows = deepcopy(orig)
    src, dst = rows[6]["circuit"], rows[8]["circuit"]  # k=0 instead of 64, both ideally 00
    assert src["k"] == 0 and dst["k"] == 64
    dst["qasm3"], dst["qasm3_blake2b"] = src["qasm3"], src["qasm3_blake2b"]
    _reseal(rows)
    assert S.accept(rows, cal)[0] == "INVALID"
    man = deepcopy(state[0]["manifest"])
    man["circuits"][dst["index"]][2] = dst["qasm3_blake2b"]
    for r in rows:
        r["backend"]["manifest_blake2b"] = R.blake(R.canonical(man))
    _reseal(rows)
    assert "manifest mismatch" in str(S.accept(rows, cal)[1])


def test_wrong_status_or_calibration_is_never_replayed(snapshot, tmp_path, monkeypatch):
    _, rows, _, cal = snapshot
    changed = deepcopy(rows)
    changed[0]["prereg"]["status"] = "FROZEN test"
    _reseal(changed)
    path = str(tmp_path / "changed.jsonl")
    with gzip.open(R.calibration_path(path), "wb") as f:
        f.write(cal)
    R.dump(changed, path)
    monkeypatch.setattr(hw, "get_backend", lambda *args: pytest.fail("provider lookup before validation"))
    assert runner.check(path) == runner.check(path, P) == "INVALID"
    assert S.accept(rows, cal + b" ")[0] == "INVALID"


def test_partial_snapshot_persists_raw_data_and_blocks_overwrite(pinned, tmp_path, monkeypatch):
    path = tmp_path / "partial.jsonl"
    state = str(path) + ".state.jsonl"
    draws = [{"0000": N}] * 18
    monkeypatch.setattr(S, "prepare", lambda device: ([None] * 34, [{}] * 6, [{}] * 16, {"circuits": []}))

    def partial(backend, circuits, shots, log):
        assert len(R.load(state)) == 1  # intent already durable before sampling
        log({"job": "aer-local:test"})
        log({"raw": draws, "success": True})
        return draws, "aer-local:test"

    monkeypatch.setattr(runner, "_sample_v3", partial)
    assert runner.run_snapshot(pinned.name, P, str(path)) == "INVALID"
    assert not path.exists() and R.load(state)[-1]["raw"] == draws
    with pytest.raises(SystemExit, match="never overwritten"):
        runner.run_snapshot(pinned.name, P, str(path))
