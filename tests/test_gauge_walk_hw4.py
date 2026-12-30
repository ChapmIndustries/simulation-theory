from __future__ import annotations

import math
from fractions import Fraction as F

import pytest

from simtheory.contracts.quantum_walk import ZERO, GInt
from simtheory.contracts.quantum_walk_gauge import EMPTY, GaugeWalk, Links
from simtheory.quantum import gauge_walk_hw4 as g


def _ring_links(f: int) -> Links:
    chi = tuple(tuple((f // 2) * (y // 2) for _ in range(4)) for y in range(4))
    return Links.from_em(g.snapshot(f)).gauge(chi)


def _advance(state: list[GInt], f: int) -> list[GInt]:
    """Independent ring recurrence using signed seam crossings and endpoint gauge changes."""
    result: list[GInt] = [ZERO] * 8
    for j in range(4):
        (a, b), (u, v) = state[j], state[j + 4]
        for coin, direction in enumerate((1, -1)):
            winding, dest = divmod(j + direction, 4)
            phase = f * winding + (f // 2) * (dest // 2 - j // 2)
            x, y = a + direction * u, b + direction * v
            result[dest + 4 * coin] = ((x, y), (-y, x), (-x, -y), (y, -x))[phase % 4]
    return result


def _check_channels(w: GaugeWalk, state: list[GInt], k: int) -> None:
    assert (w.t, w.mixes, w.weight(), w.denominator) == (2 * k, k, 1 << k, 1 << k)
    for j in range(4):
        assert w.cells.get((-j % 4, j), EMPTY) == (ZERO, ZERO, state[j], state[4 + j])


@pytest.mark.parametrize("f", [0, 2])
def test_integer_ring_every_input_and_prefix(f: int) -> None:
    links = _ring_links(f)
    for word in range(8):
        coin, j = divmod(word, 4)
        state: list[GInt] = [ZERO] * 8
        state[word] = (1, 0)
        injection = (ZERO, ZERO, (1 - coin, 0), (coin, 0))
        w = GaugeWalk.start(links, {(-j % 4, j): injection})
        for k in range(1, 7):
            state = _advance(state, f)
            w = g.step(w)
            _check_channels(w, state, k)


@pytest.mark.parametrize("f", [0, 2])
def test_ring_unitary_all_columns_share_one_phase(f: int) -> None:
    pytest.importorskip("qiskit")
    from qiskit.quantum_info import Operator

    qc = g.circuit(_ring_links(f), 1)
    matrix = Operator(qc.remove_final_measurements(inplace=False)).data
    assert matrix.shape == (8, 8)
    # Column 0 sends |000> to |001> with positive amplitude in either field.
    phase = matrix[1, 0] * math.sqrt(2)
    assert abs(abs(phase) - 1) < 1e-12
    for word in range(8):
        state: list[GInt] = [ZERO] * 8
        state[word] = (1, 0)
        for row, (x, y) in enumerate(_advance(state, f)):
            expected = phase * complex(x, y) / math.sqrt(2)
            assert abs(matrix[row, word] - expected) < 1e-12


@pytest.mark.parametrize("i", range(12))
def test_all_ideal_counts(i: int) -> None:
    pytest.importorskip("qiskit")
    qc, counts, root = g.build(i)
    assert counts == g.registration()[i]
    assert (root is None) == (i >= 10)
    g.audit(qc, i, counts, False)
    assert qc.count_ops().get("cx", 0) == (4 + 2*(i//2) if i < 10 else 0)


def test_snapshots_and_holonomy() -> None:
    assert g.snapshot(0).state_root() != g.snapshot(2).state_root()
    for f in (0, 2):
        links = Links.from_em(g.snapshot(f))
        assert [g.edge(links, j, 0) for j in range(4)] == [0, 0, 0, f]
        for k in range(2, 7):
            oriented, hist, root = g.predict(f, k)
            assert oriented == _ring_links(f) and root == g.snapshot(f).state_root().hex()
            assert hist == g.registration()[2*(k-2)+f//2]
    with pytest.raises(g.Reject):
        g.snapshot(True)
    with pytest.raises(g.Reject):
        g.predict(0, 7)


def test_reject_wrong_shift_measurement_and_gauge() -> None:
    pytest.importorskip("qiskit")
    qc, ref, _ = g.build(4)
    del qc.data[next(i for i, inst in enumerate(qc.data) if inst.operation.name == "cx")]
    with pytest.raises(g.Reject):
        g.audit(qc, 4, ref, False)
    qc = g.circuit(_ring_links(0), 4)
    del qc.data[-3:]
    qc.measure([0, 2, 1], [0, 1, 2])
    with pytest.raises(g.Reject):
        g.audit(qc, 4, ref, False)
    with pytest.raises(g.Reject):
        g.circuit(Links.from_em(g.snapshot(2)), 4)


def test_exact_wilson_rounding() -> None:
    # The two exact roots bracket k/n. Neighboring grid points lie inside the score region.
    for k in range(g.N+1):
        low, high = g.wilson(k)
        def poly(p: F, k: int = k) -> F:
            return 4*(k-g.N*p)**2 - 49*g.N*p*(1-p)
        assert 0 <= low <= F(k, g.N) <= high <= 1
        assert poly(low) >= 0 and poly(high) >= 0
        assert poly(low+F(1, g.GRID)) < 0 and poly(high-F(1, g.GRID)) < 0
    assert g.wilson(0, 1) == (0, F(924528302, 10**9))
    for n, bad in [(0, 0), (1, -1), (1, 2), (4, True)]:
        with pytest.raises(g.Reject):
            g.wilson(bad, n)


def test_null_fits_and_failures() -> None:
    h = g.registration()
    s = g.score(h)
    assert s["verdict"] == "PASS" and s["diagnostic"]["verdict"] == "INCONCLUSIVE"
    assert s["rows"][9]["blind"] == {"off": 0, "lambda": "0", "event": "1/4", "tv": "3/4"}
    assert s["rows"][5]["zero_flux"]["lambda"] == "6/7"
    assert s["rows"][5]["zero_flux"]["tv"] == "3/7"
    assert all(row["coherent"]["tv"] == "0" for row in s["rows"])
    h[9] = h[8]
    assert g.score(h)["verdict"] == "FAIL"
    h = g.registration()
    for i in (1, 3, 5, 7, 9):
        h[i] = h[i-1]
    assert F(g.score(h)["slack"]["zero_flux"]) < 0
    h = [[384]*8 for _ in range(12)]
    assert all(v["blind"]["lambda"] == "1" for v in g.score(h)["rows"][:10])
    assert g.score(h)["verdict"] == "FAIL"
    h[0] = [0, g.N, 0, 0, 0, 0, 0, 0]
    assert g.score(h)["rows"][0]["blind"]["lambda"] == "1"


def test_full_histogram_and_parity_can_fail_alone() -> None:
    h = g.registration()
    h[0][4] -= 650
    h[0][2] += 650
    assert [k for k, x in g.score(h)["slack"].items() if F(x) <= 0] == ["k2z/tv"]
    h[0] = [768, 360, 768, 0, 408, 0, 768, 0]
    assert [k for k, x in g.score(h)["slack"].items() if F(x) <= 0] == ["k2z/parity"]


def test_noise_diagnostic_is_separate() -> None:
    h = g.registration()
    for word, target in [(7, "FAIL"), (3, "PASS")]:
        h[4] = [0]*8
        h[4][2] = g.N - 100
        h[4][word] = 100
        s = g.score(h)
        assert s["verdict"] == "PASS" and s["diagnostic"]["verdict"] == target


def test_malformed() -> None:
    for bad in ([True, g.N-1]+[0]*6, [-1, g.N+1]+[0]*6, [0]*8, [g.N]):
        with pytest.raises(g.Reject):
            g.score([bad] + g.registration()[1:])
    for s in ("", "8"*g.N, "0"*(g.N-1), "0"*(g.N+1)):
        with pytest.raises(g.Reject):
            g.evaluate(["0"*g.N]*11+[s])


def test_time_bounds() -> None:
    b = g.budget([400_000_000]*12)
    assert b["upper_us"] == 18_745_600 and b["serial_us"] == 16_745_600
    assert b["baseline_us"] == 14_902_400
    for bad in (0, -1, True, 400_000_001):
        with pytest.raises(g.Reject):
            g.budget([bad]*12)
    with pytest.raises(g.Reject):
        g.budget([1]*11)


def test_evidence_and_replay(capsys: pytest.CaptureFixture[str]) -> None:
    data = g.frozen()
    g.check_replay(data)
    assert g.report(data) == 0
    assert "QPU s 0" in capsys.readouterr().out
    for name, target in data["targets"].items():
        assert g.manifest(target["circuits"]) == g.MANIFEST[name]
    for batch in data["trials"].values():
        assert g.evaluate(batch["words"]) == batch["score"]
    data["software"]["python"] = "3.12.0"
    g.check_replay(data)
    assert data["software"]["python"] == "3.12.0"
    data["software"]["python"] = "3.11.0"
    with pytest.raises(g.Reject):
        g.check_replay(data)


def test_native_shift_and_serial_timing_without_runtime() -> None:
    pytest.importorskip("qiskit")
    from types import SimpleNamespace

    from qiskit import transpile

    qc, counts, _ = g.build(9)
    tc = transpile(qc, basis_gates=["rz", "sx", "x", "cz"], initial_layout=[2, 3, 4],
                   coupling_map=[[2, 3], [3, 2], [3, 4], [4, 3]], routing_method="none",
                   seed_transpiler=11, optimization_level=0)
    g.audit(tc, 9, counts, True)
    target: dict[str, dict[tuple[int, ...], SimpleNamespace]] = {
        op: {(q,): SimpleNamespace(duration=t) for q in g.LAYOUT}
        for op, t in (("reset", 1e-6), ("measure", 2e-6), ("rz", 0), ("sx", 2e-8), ("x", 2e-8))
    }
    target["cz"] = {(q, 3): SimpleNamespace(duration=8e-8) for q in (2, 4)}
    backend = SimpleNamespace(default_rep_delay=0.00025, target=target)
    result = g.timing(backend, [tc]*12)
    ops = tc.count_ops()
    expected = 259_000_000 + 20_000*(ops["sx"]+ops["x"]) + 80_000*12
    assert result["inclusive_ps"] == [expected]*12
    for bad in (None, float("inf"), float("nan"), -1, True, 0):
        backend.target["cz"][2, 3].duration = bad
        with pytest.raises(g.Reject):
            g.timing(backend, [tc]*12)


def test_sample_preserves_words_and_checks_independent_counts() -> None:
    from types import SimpleNamespace

    class Result:
        success = True
        results = list(range(12))
        corrupt = False

        def get_memory(self, i: int) -> list[str]:
            return [format(j, "03b") for j, n in enumerate(g.registration()[i]) for _ in range(n)]

        def get_counts(self, i: int) -> dict[str, int]:
            return {} if self.corrupt else {format(j, "03b"): n for j, n in enumerate(g.registration()[i]) if n}

    data = Result()
    sim = SimpleNamespace(run=lambda *a, **kw: SimpleNamespace(result=lambda: data))
    out = g.sample(sim, [])
    assert out["score"]["verdict"] == "PASS" and out["words"][9] == "0"*g.N
    data.corrupt = True
    with pytest.raises(g.Reject):
        g.sample(sim, [])


@pytest.mark.parametrize("field", ["order", "qasm", "shot", "score", "timing", "seed", "depth"])
def test_mutated_evidence(field: str) -> None:
    data = g.frozen()
    trial = data["trials"]["fake_fez"]
    target = data["targets"]["fake_kingston"]
    if field == "order":
        s = trial["words"][0]
        assert s != s[1:]+s[:1]
        trial["words"][0] = s[1:]+s[:1]  # identical histogram
    elif field == "qasm":
        target["circuits"][2]["qasm3"][1] += " "
    elif field == "shot":
        trial["words"][1] = "7"*g.N
    elif field == "score":
        trial["score"]["verdict"] = "FAIL"
    elif field == "timing":
        target["timing"]["upper_us"] -= 1
    elif field == "seed":
        data["seed"] += 1
    else:
        target["circuits"][0]["depth"][1] += 1
    with pytest.raises(g.Reject):
        g.check_replay(data)
