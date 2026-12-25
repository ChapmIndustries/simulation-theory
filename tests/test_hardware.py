"""Runner helpers with local stand-ins for IBM and Aer. No account or Qiskit installation required."""

import sys
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from simtheory.quantum import hardware as hw


def test_device_rule_skips_excluded_devices():
    def dev(name, pending, family="Heron", revision="2"):
        return NS(name=name, processor_type={"family": family, "revision": revision},
                  status=lambda: NS(pending_jobs=pending))
    devs = [dev("ibm_fez", 0), dev("ibm_kingston", 7), dev("ibm_marrakesh", 3), dev("ibm_old", 0, "Eagle", "3")]
    assert not hw.heron_r2_plus(dev("old", 0, revision="1"))
    assert hw.pick_device(devs).name == "ibm_fez"
    assert hw.pick_device([dev("z", 1), dev("a", 1)]).name == "z"  # walk keeps provider order for ties
    assert hw.pick_device(devs, ("ibm_fez",)).name == "ibm_marrakesh"
    with pytest.raises(SystemExit):
        hw.pick_device(devs[:1], ("ibm_fez",))


def test_backend_selection(monkeypatch):
    fez = NS(name="ibm_fez", processor_type={"family": "Heron", "revision": 2}, status=lambda: NS(pending_jobs=0))
    provider = NS(FakeFez=lambda: fez)
    service = Mock()
    service.return_value.backends.return_value = [fez]
    monkeypatch.setitem(sys.modules, "qiskit_ibm_runtime", NS(fake_provider=provider, QiskitRuntimeService=service))
    monkeypatch.delenv("QISKIT_IBM_TOKEN", raising=False)
    assert hw.get_backend("fake_fez") == (fez, "fake-snapshot")
    with pytest.raises(SystemExit, match="hand-picked"):
        hw.get_backend("ibm_fez")
    with pytest.raises(SystemExit, match="QISKIT_IBM_TOKEN"):
        hw.get_backend("ibm")
    service.assert_not_called()
    monkeypatch.setenv("QISKIT_IBM_TOKEN", "test")
    monkeypatch.setenv("QISKIT_IBM_INSTANCE", "inst")
    assert hw.get_backend("ibm") == (fez, "hardware")
    service.assert_called_once_with(channel="ibm_quantum_platform", token="test", instance="inst")
    service.return_value.backends.assert_called_once_with(operational=True, simulator=False)
    with pytest.raises(SystemExit, match="nothing was submitted"):
        hw.get_backend("ibm", ("ibm_fez",))


def test_calibration_bytes_and_missing_properties():
    props = NS(to_dict=lambda: {"z": 2, "a": [3, 1]})
    assert hw.calibration_blob(NS(properties=lambda: props)) == b'{"a":[3,1],"z":2}'
    assert hw.calibration_blob(NS(properties=lambda: None)) == hw.calibration_blob(NS()) == b"{}"


def test_software_info_records_versions_and_dirty_tree(monkeypatch):
    versions = {"qiskit": "q", "qiskit_aer": "a", "qiskit_ibm_runtime": "r"}
    for name, version in versions.items():
        monkeypatch.setitem(sys.modules, name, NS(__version__=version))
    dirty = "a" * 40 + "+dirty"
    with monkeypatch.context() as patch:
        # Real Git provenance (including dirty trees) is exercised in test_hardware_provenance.
        patch.setattr(hw, "_source_commit", lambda: dirty)
        info = hw.software_info()
    assert info["python"] and info == {**versions, "python": info["python"], "repo_commit": dirty}
    monkeypatch.setattr(hw.subprocess, "run", Mock(side_effect=OSError()))
    assert hw.software_info()["repo_commit"] == ""


def test_snapshot_sampling(monkeypatch):
    sim = Mock()
    monkeypatch.setitem(sys.modules, "qiskit_aer", NS(AerSimulator=sim))
    result = sim.from_backend.return_value.run.return_value.result.return_value
    result.get_counts.side_effect = [{"1": 8}, {"0": 8}]
    circuits = [object(), object()]
    assert hw.SEED_TRANSPILER == 11
    assert hw.sample("fake", "fake-snapshot", circuits, 8) == ([{"1": 8}, {"0": 8}], "aer-local")
    sim.from_backend.assert_called_once_with("fake", seed_simulator=2026)
    sim.from_backend.return_value.run.assert_called_once_with(circuits, shots=8)


@pytest.mark.parametrize("announce", [False, True])
def test_sampler_register_order_and_early_job_id(monkeypatch, capsys, announce):
    backend = NS(name="test")
    circuits = [NS(cregs=[NS(name=k)]) for k in ("a", "b")]

    def result():
        assert capsys.readouterr().out == ("submitted job job1 on test; waiting for the result\n" if announce else "")
        return [NS(data=NS(a=NS(get_counts=lambda: {"0": 4}))), NS(data=NS(b=NS(get_counts=lambda: {"1": 4})))]

    sampler = Mock()
    sampler.return_value.run.return_value = NS(result=result, job_id=lambda: "job1")
    monkeypatch.setitem(sys.modules, "qiskit_ibm_runtime", NS(SamplerV2=sampler))
    assert hw.sample(backend, "hardware", circuits, 4, announce=announce) == ([{"0": 4}, {"1": 4}], "job1")
    sampler.assert_called_once_with(mode=backend)
    sampler.return_value.run.assert_called_once_with(circuits, shots=4)
