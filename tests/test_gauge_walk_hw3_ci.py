"""Native-free WE-AB-3 checks that run with qiskit core only (no Aer, no runtime, no network)."""

from __future__ import annotations

import math
from fractions import Fraction as F
from typing import Any

import pytest

from simtheory.quantum import gauge_walk_hw3 as g


def test_saved_release_scores_and_reports(capsys: pytest.CaptureFixture[str]) -> None:
    saved = g.local_pass()
    assert g.manifest(saved["circuits"]) == g.MANIFEST
    for model in ("ideal", "fake_fez"):
        assert g.encode(g.evaluate(saved[model]["bits"])) == g.encode(saved[model]["score"])
    assert g.report(saved) == 0
    out = capsys.readouterr().out
    assert out.startswith("LOCAL " + g.REG) and "fake_fez PASS" in out


def test_report_flags_failed_hardware_return(capsys: pytest.CaptureFixture[str]) -> None:
    saved = g.local_pass()
    words = list(saved["fake_fez"]["bits"])
    words[1] = words[0]  # Xpi now looks like X0: the sign test must fail
    claim: dict[str, Any] = {"kind": "hardware", "receipt": "r", "return": {"seconds": 1, "score": g.evaluate(words)}}
    assert claim["return"]["score"]["verdict"] != "PASS"
    assert g.report(claim) == 1
    assert "HARDWARE CLAIM, ORIGIN UNVERIFIED" in capsys.readouterr().out


def test_evaluate_rejects_bad_memory() -> None:
    saved = g.local_pass()
    with pytest.raises(g.Reject):
        g.evaluate(saved["ideal"]["bits"][:-1] + ["2" * g.N])


def test_budget_bounds() -> None:
    ok = g.budget([253_216_000] * len(g.NAMES))
    assert ok["baseline_us"] == 2_000_000 + len(g.NAMES) * g.N * 350
    assert ok["upper_us"] <= g.LIMIT * 10**6
    with pytest.raises(g.Reject):
        g.budget([400_000_001] * len(g.NAMES))
    with pytest.raises(g.Reject):
        g.budget([1] * (len(g.NAMES) - 1))


def _backend() -> Any:
    pytest.importorskip("qiskit")
    from qiskit.providers.fake_provider import GenericBackendV2

    backend = GenericBackendV2(num_qubits=2, basis_gates=["id", "rz", "sx", "x", "cz"], seed=11)
    backend.name = "fake_fez"
    backend.default_rep_delay = 0.00025
    return backend


def test_build_and_compile_on_generic_heron_like_backend(monkeypatch: pytest.MonkeyPatch) -> None:
    backend = _backend()
    from qiskit import qasm3

    seen: dict[str, Any] = {}
    dumps = qasm3.dumps

    def remember(obj: Any) -> str:
        text = dumps(obj)
        seen[text] = obj
        return text

    # CI lacks qiskit_qasm3_import; round-trip through the exact text we emitted instead.
    monkeypatch.setattr(qasm3, "dumps", remember)
    monkeypatch.setattr(qasm3, "loads", lambda text: seen[text])
    for i in range(len(g.NAMES)):
        _, p, root = g.build(i)
        assert p == F(g.IDEAL[i], g.N)
        assert (root is None) == (i in (10, 11))
    circuits, rows = g.compile_rows(backend)
    assert [r["case"] for r in rows] == list(g.NAMES)
    assert rows[0]["qasm3"] == rows[3]["qasm3"] and rows[0]["em_root"] != rows[3]["em_root"]
    times = g.timing(backend, circuits)
    assert times["upper_us"] >= max(times["baseline_us"], times["serial_us"])
    assert all(isinstance(t, int) and t > 0 for t in times["inclusive_ps"])
    assert math.isclose(sum(1 for _ in circuits), len(g.NAMES))


def test_sample_and_prepare_with_stand_ins(monkeypatch: pytest.MonkeyPatch) -> None:
    saved = g.local_pass()
    words = saved["ideal"]["bits"]

    class Result:
        success = True
        results = words

        def get_memory(self, i: int) -> list[str]:
            return list(words[i])

        def get_counts(self, i: int) -> dict[str, int]:
            return {b: words[i].count(b) for b in set(words[i])}

    class Sim:
        def run(self, circuits: Any, **kw: Any) -> Any:
            assert kw["shots"] == g.N and kw["seed_simulator"] == g.SEED
            return type("Job", (), {"result": lambda self: Result()})()

    out = g.sample(Sim(), [None] * len(g.NAMES))
    assert out["bits"] == words and g.encode(out["score"]) == g.encode(saved["ideal"]["score"])
    monkeypatch.setattr(g, "compile_rows", lambda backend: (["c"] * len(g.NAMES), saved["circuits"]))
    monkeypatch.setattr(g, "timing", lambda backend, circuits: saved["timing"])
    assert g.prepare(object()) == (["c"] * len(g.NAMES), saved["circuits"], saved["timing"])


def test_raw_words_from_core_bitarrays() -> None:
    pytest.importorskip("qiskit")
    import numpy as np
    from qiskit.primitives.containers import BitArray, DataBin, SamplerPubResult

    words = g.local_pass()["fake_fez"]["bits"]
    pubs = []
    for w in words:
        arr = np.array([[int(b)] for b in w], dtype=np.uint8)
        pubs.append(SamplerPubResult(DataBin(c=BitArray(arr, 1))))
    assert g.raw_words(pubs) == words
    with pytest.raises(g.Reject):
        g.raw_words(pubs[:-1])


def test_replay_comparison_ignores_only_python_patch_release() -> None:
    saved = g.local_pass()
    other = g.deepcopy(saved)
    other["software"]["python"] = "3.12.3"
    assert g.encode(g.replayable(other)) == g.encode(g.replayable(saved))
    assert saved["software"]["python"] == "3.12.16"  # the stored record keeps the real metadata
    other["ideal"]["bits"][0] = other["ideal"]["bits"][1]
    assert g.encode(g.replayable(other)) != g.encode(g.replayable(saved))
