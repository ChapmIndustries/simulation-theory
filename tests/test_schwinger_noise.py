"""schwinger-n4-noise-v1: protocol parity, decision rule, channel conversion and run guards.

No hardware, no production draws. Tests that need Qiskit Aer skip without it.
"""

from copy import deepcopy
from fractions import Fraction
from pathlib import Path

import pytest

from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_noise as N
from simtheory.quantum import schwinger_v1 as V

P = N.PREREG_NOISE
DRAFT_HASH = "be3c6f8e8c10fa69dce4912558454c767ae46481759675e3ea9eb0ff865d4f90"
ORDER = ["fake_fez", "fake_torino", "fake_marrakesh", "fake_kingston",
         "depol_0.002", "depol_0.004", "depol_0.008"]


@pytest.fixture
def runner(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from experiments import schwinger_noise_run

    return schwinger_noise_run


def test_protocol_matches_both_hardware_registrations():
    assert P["id"] == "schwinger-n4-noise-v1"
    assert P["status"] == "DRAFT" or V.frozen(P)
    for key in V.PREREG.keys() - {"id", "status", "device", "selection", "runtime", "retry"}:
        assert P[key] == V.PREREG[key] == V.PREREG_V2[key], key
    assert P["compile"] is not V.PREREG["compile"]  # a deep copy, so edits cannot leak back
    assert P["seed_simulator"] == hw.SEED_SIMULATOR
    N.check_shared(P)


def test_draft_hash_pinned():
    assert R.blake(R.canonical(dict(P, status="DRAFT"))) == DRAFT_HASH


@pytest.mark.parametrize("key", ["shots", "ticks", "field_ticks", "compile"])
def test_check_shared_rejects_drift(key):
    p = deepcopy(P)
    p[key] = "changed"
    with pytest.raises(ValueError, match="mismatch"):
        N.check_shared(p)


def test_check_shared_rejects_seed_drift():
    with pytest.raises(ValueError, match="seed"):
        N.check_shared(dict(P, seed_simulator=hw.SEED_SIMULATOR + 1))


def test_model_order():
    assert [name for name, _ in N.models(P)] == ORDER
    assert [rate for _, rate in N.models(P)] == [None] * 4 + ["0.002", "0.004", "0.008"]


def rows(verdicts):
    return list(zip(ORDER, verdicts, strict=True))


@pytest.mark.parametrize("synthetic, answer", [
    (["PASS", "PASS", "PASS"], "NONE"),
    (["FAIL", "PASS", "PASS"], "0.002"),
    (["PASS", "FAIL", "FAIL"], "0.004"),
    (["PASS", "FAIL", "PASS"], "0.004"),  # a later PASS is reported, not used
    (["PASS", "PASS", "FAIL"], "0.008"),
    (["FAIL", "FAIL", "FAIL"], "0.002"),
])
def test_first_failure_ignores_snapshots(synthetic, answer):
    for snaps in (["PASS"] * 4, ["FAIL"] * 4):
        assert N.first_failure(P, rows(snaps + synthetic)) == answer


@pytest.mark.parametrize("bad", [
    rows(["PASS"] * 7)[:-1],                       # incomplete
    list(reversed(rows(["PASS"] * 7))),            # wrong order
    rows(["PASS"] * 6 + ["INVALID"]),              # not a verdict
    rows(["PASS"] * 7) + [("depol_0.016", "PASS")],  # extra row
])
def test_first_failure_refuses_bad_rows(bad):
    with pytest.raises(ValueError, match="no decision"):
        N.first_failure(P, bad)


def test_frozen_run_refused_while_draft(runner, tmp_path, monkeypatch):
    # inject a draft so this test can never reach the production path after the freeze (review QG, A13)
    monkeypatch.setattr(N, "PREREG_NOISE", dict(N.PREREG_NOISE, status="DRAFT"))
    monkeypatch.setattr(runner, "prepare", lambda *a: pytest.fail("sampling attempted while DRAFT"))
    with pytest.raises(SystemExit, match="DRAFT"):
        runner.run(tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_prepare_refuses_unregistered_device(runner):
    for name in ("ibm_fez", "fake_brisbane"):
        with pytest.raises(ValueError, match="registered local snapshots"):
            runner.prepare(None, name, P)


def test_depolarizing_conversion(runner):
    pytest.importorskip("qiskit_aer")
    from qiskit.quantum_info import Operator, average_gate_fidelity

    for rate in P["rates"]:
        err = runner.cz_error(rate)
        # The channel is identity-plus-depolarizing; its average infidelity must equal r.
        infid = 1 - average_gate_fidelity(err.to_quantumchannel(), Operator.from_label("II"))
        assert abs(infid - float(Fraction(rate))) < 1e-12


def test_synthetic_path_runs_and_audits(runner, tmp_path):
    """64-shot smoke of one synthetic model: Fez layout, depolarizing CZ, full verify and circuit audit.

    Guards the bug found in review: a bare NoiseModel() shrank Aer's basis and 'x' became unknown.
    """
    pytest.importorskip("qiskit_aer")
    from simtheory.quantum import schwinger_hw as S

    p = deepcopy(P)
    p.update(id=p["id"] + "-smoke", status="DRY RUN", shots=64)
    software = dict(hw.software_info(), repo_commit="test")
    prepared = runner.prepare(S, p["sweep_layout"], p)
    assert 0 < prepared[-1] < 0.01  # mean reported CZ error of the Fez snapshot
    rate, passed, verdict = runner.run_model(S, tmp_path, p, software, prepared, "depol_0.004", "0.004")
    assert rate == "0.004" and verdict in ("PASS", "FAIL") and 0 <= passed <= 17
    assert (tmp_path / "depol_0.004.jsonl").exists()


def test_frozen_registration_hash():
    assert V.frozen(P)
    assert R.blake(R.canonical(P)) == "88aa82eb90fed60a6602dd6c29ad4586088e0c33adc05919b3e52b44768daaea"
