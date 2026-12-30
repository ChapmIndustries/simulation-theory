"""WE-AB-4 differential checks. AA_HW4_REPLAY=1 adds the pinned SDK run."""

from __future__ import annotations

import json
import math
import os
from dataclasses import replace
from fractions import Fraction as F
from typing import Any

import pytest

from impl import gauge_walk_hw4_ref as r
from simtheory.quantum import gauge_walk_hw4 as zd

BATCH_SHA = {
    "ideal": "1b675dc2bd32a6411dfb6443fa850be3b94e4e9ea71921e829825151c6c339b9",
    "fake_fez": "6fed7dcb6a2f7e9c42a836608116b65d95c9fe6706a50ca1eefa56b37cc55a38",
    "fake_kingston": "cab52fc9562965ffdb1de4f04dbe78a1bdaa84e95a31a12d719c68e3503b2de1",
}


def _packet() -> dict[str, Any]:
    raw = zd.EVIDENCE.read_text(encoding="utf-8")
    assert r.sha(raw) == "fb484f0e1c55021fcc83b9c89c2f90247762ae6d58bea4fb3964fe1a8eefc6da"
    return json.loads(raw)


def _means() -> dict[str, list[int]]:
    return {key: list(row) for key, row in zip(r.CASES, zd.registration(), strict=True)}


def _compare(rows: dict[str, list[int]], reported: dict[str, Any]) -> r.Score:
    s = r.score(rows)
    assert s.passed == (reported["verdict"] == "PASS")
    # ZD combines the two sides of each band, and reuses each bright
    # gate for the equivalent excess-over-1/4 requirements.
    expected: dict[str, F] = {}
    for c, row in zip(r.CASES, reported["rows"], strict=True):
        assert (row["case"], row["counts"], row["word"]) == (c, rows[c], r.EVENT[c])
        assert s.events[c] == (F(row["L"]), F(row["U"]))
        assert s.tv[c] == F(row["tv"])
        expected[c + "/band"] = min(s.slack[c + ".low"], s.slack[c + ".high"])
        expected[c + "/tv"] = s.slack[c + ".tv"]
        if c.startswith("k"):
            assert s.leakage[c][1] == F(row["parity_U"])
            expected[c + "/parity"] = s.slack[c + ".parity"]
        for tag, key in (("same", "coherent"), ("dephased", "blind"), ("zero", "zero_flux")):
            assert ((c, tag) in s.fits) == (key in row)
            if key in row:
                fit = row[key]
                assert s.fits[c, tag] == r.Fit(F(fit["lambda"]), F(fit["event"]), F(fit["tv"]))
                if tag == "dephased":
                    support = {i for i in range(8) if i % 2 == int(c[1]) % 2}
                else:
                    template = r.ideal(c if tag == "same" else c[:2] + "z")
                    support = {i for i, p in enumerate(template) if p}
                assert sum(x for i, x in enumerate(rows[c]) if i not in support) == fit["off"]
    for name in ("k3z-k3p", "k4z-k4p", "k5z-k5p", "k6p-k6z"):
        a, b = name.split("-")
        assert s.events[a][0] - s.events[b][1] == F(reported["gaps"][name])
        expected[name] = s.slack[a + ".gap"]
        if a in ("k4z", "k6p"):
            expected[a + "/bright"] = s.slack[a + ".bright"]
            assert s.slack[a + ".bright"] == s.slack[a + ".family"]
            expected[name + "/blind"] = s.slack[a + ".rival"]
    assert s.slack["zero6"] == s.slack["k6p.bright"]
    expected["repeat"] = s.slack["null2"]
    expected["zero_flux"] = s.slack["mixture4"]
    assert F(3, 25) - expected["repeat"] == F(reported["repeat_U"])
    assert F(3, 4) - expected["zero_flux"] == F(reported["zero_flux_U"])
    assert len(expected) == 44 and expected == {k: F(v) for k, v in reported["slack"].items()}
    d = reported["diagnostic"]
    assert (s.one_bit, s.errors) == (d["one"], d["errors"])
    if s.diagnostic is None:
        assert d["verdict"] == "INCONCLUSIVE"
    else:
        assert s.diagnostic == (F(d["L"]), F(d["U"]))
        assert d["verdict"] == ("PASS" if s.diagnostic[0] > F(3, 7) else "FAIL")
    return s


def test_exact_ideals() -> None:
    assert r.CASES == zd.NAMES and tuple(r.EVENT.values()) == zd.EVENT
    for c, counts in _means().items():
        k, pi = r.parameters(c)
        if k:
            assert counts == zd.predict(2 * int(pi), k)[1]
        assert r.ideal(c) == tuple(F(x, 3072) for x in counts)
        assert sum(r.ideal(c)) == 1


def test_full_grid_and_endpoints() -> None:
    for k in range(3073):
        assert r.wilson(k) == zd.wilson(k)
    for n in (1, 2, 7, 49, 285, 355, 6144):
        for k in {0, 1, n // 2, n - 1, n}:
            assert r.wilson(k, n) == zd.wilson(k, n)


@pytest.mark.parametrize("device", tuple(BATCH_SHA))
def test_recorded(device: str) -> None:
    trial = _packet()["trials"][device]
    memory = trial["words"]
    assert r.sha("".join(memory)) == BATCH_SHA[device]
    counts = {c: list(r.histogram(w)) for c, w in zip(r.CASES, memory, strict=True)}
    assert trial["score"] == zd.evaluate(memory) == zd.score(list(counts.values()))
    assert _compare(counts, trial["score"]).passed


def test_strict_cut_and_nonvoting_diagnostic() -> None:
    rows = _means()
    s = r.score(rows)
    assert s.passed and s.diagnostic is None
    assert not replace(s, slack={**s.slack, "null2": F(0)}).passed
    rows["k6p"][0] -= 96
    rows["k6p"][6] += 96
    s = _compare(rows, zd.score(list(rows.values())))
    assert s.diagnostic is not None and s.diagnostic[1] < F(3, 7) and s.passed


@pytest.mark.parametrize(("case", "src", "dst", "n", "gate"), [
    ("k2z", 6, 4, 560, "k2z.tv"),
    ("k2z", 6, 7, 340, "k2z.parity"),
    ("k2z", 2, 0, 270, "null2"),
    ("k2p", 2, 0, 270, "null2"),
    ("k4z", 2, 4, 560, "k4z.low"),
    ("k6p", 0, 6, 800, "k6p.bright"),
    ("k3z", 5, 1, 800, "k3z.gap"),
    ("k5p", 7, 5, 800, "k5z.gap"),
    ("k4p", 4, 1, 768, "mixture4"),
    ("all0", 0, 2, 600, "all0.tv"),
    ("all1", 7, 0, 750, "all1.low"),
])
def test_redistribution(case: str, src: int, dst: int, n: int, gate: str) -> None:
    rows = _means()
    rows[case][src] -= n
    rows[case][dst] += n
    s = _compare(rows, zd.score(list(rows.values())))
    assert s.slack[gate] < 0 and not s.passed


def test_cross_thresholds() -> None:
    # Locate each primary transition with valid eight-bin histograms.
    for a, b, source, other in (("k4z", "k4p", 2, 0), ("k6p", "k6z", 0, 2)):
        lo, hi = 0, 520
        while lo + 1 < hi:
            x = (lo + hi) // 2
            rows = _means()
            rows[a][source] -= x
            rows[a][other] += x
            rows[b][other] -= x
            rows[b][source] += x
            s = _compare(rows, zd.score(list(rows.values())))
            if s.slack[a + ".gap"] > 0:
                lo = x
            else:
                hi = x
        assert 0 < lo < hi < 520
        for x in (lo, hi):
            rows = _means()
            for c, i, j in ((a, source, other), (b, other, source)):
                rows[c][i] -= x
                rows[c][j] += x
            s = _compare(rows, zd.score(list(rows.values())))
            assert s.passed == (x == lo)


def test_invalid_records() -> None:
    for bad in ("", "2" * (r.N - 1), "7" * (r.N + 1), "8" * r.N, "０" * r.N):
        with pytest.raises(ValueError):
            r.histogram(bad)
    for row in ([True, 3071] + [0] * 6, [3073, -1] + [0] * 6, [0] * 8, [3072]):
        with pytest.raises(ValueError):
            r.score({**_means(), "all0": row})
    incomplete = _means()
    del incomplete["all1"]
    with pytest.raises(ValueError):
        r.score(incomplete)


def test_same_histogram_different_replay() -> None:
    packet = _packet()
    memory = packet["trials"]["fake_fez"]["words"]
    first = memory[0]
    memory[0] = first[-1] + first[:-1]
    assert r.histogram(memory[0]) == r.histogram(first)
    assert r.sha("".join(memory)) != BATCH_SHA["fake_fez"]
    with pytest.raises(zd.Reject):
        zd.check_replay(packet)


def test_ordered_manifest() -> None:
    for key, target in _packet()["targets"].items():
        circuits = target["circuits"]
        q, t = (list(x) for x in zip(*(c["qasm3"] for c in circuits), strict=True))
        rows, digest = r.manifest(q, t)
        assert rows == [(c["case"], *c["sha256"], 3072) for c in circuits]
        assert digest == r.MANIFEST == target["manifest"] == zd.MANIFEST[key] == zd.manifest(circuits)
        assert r.manifest(q[::-1], t[::-1])[1] != digest
        assert r.manifest(q, [t[0] + " ", *t[1:]])[1] != digest


def test_logical_exports_and_basis() -> None:
    pytest.importorskip("qiskit")
    from qiskit import qasm3
    from qiskit.quantum_info import Operator

    frozen = _packet()["targets"]["fake_fez"]["circuits"]
    for i, c in enumerate(r.CASES):
        qc = r.logical(c)
        assert qasm3.dumps(qc) == frozen[i]["qasm3"][0] == qasm3.dumps(zd.build(i)[0])
        k, pi = r.parameters(c)
        if not k:
            continue
        matrix = Operator(r.project(qc, (0, 1, 2))).data
        for src in range(8):
            for dest, value in enumerate(r.amplitudes(k, pi, src)):
                power = int(pi) * ((dest % 4) // 2 - (src % 4) // 2)
                assert abs(matrix[dest, src] - value * (1j**power) / math.sqrt(2**k)) < 1e-12


def test_timing_limits() -> None:
    for item in _packet()["targets"].values():
        times = item["timing"]["inclusive_ps"]
        e = r.estimates(times)
        assert max(times) <= 400_000_000
        assert e["envelope"] == F("18.7456") and e["quick"] == F("14.9024")
        assert math.ceil(e["serial"] * 10**6) == item["timing"]["serial_us"]
        assert max(e["stress"], e["quick"], e["serial"]) <= 15 < e["envelope"] < 20


@pytest.mark.skipif(os.getenv("AA_HW4_REPLAY") != "1", reason="set AA_HW4_REPLAY=1 for full pinned offline replay")
def test_all_exports_probabilities_and_ordered_shots() -> None:
    from qiskit import qasm3
    from qiskit.quantum_info import Statevector

    r.check_pins()
    packet = _packet()
    parsed: dict[str, Any] = {}
    batches: dict[str, tuple[list[Any], Any]] = {}
    for device in r.SNAPSHOTS:
        key = "fake_" + device
        target = packet["targets"][key]
        backend, logical, native = r.compile_batch(device)
        exports = [[qasm3.dumps(c) for c in batch] for batch in (logical, native)]
        rows, digest = r.manifest(*exports)
        assert digest == r.MANIFEST == target["manifest"]
        assert rows == [(c["case"], *c["sha256"], 3072) for c in target["circuits"]]
        worst = 0.0
        for i, item in enumerate(target["circuits"]):
            c = r.CASES[i]
            assert r.ideal(c) == tuple(F(x, r.N) for x in item["ideal"])
            assert item["qasm3"] == [exports[0][i], exports[1][i]]
            assert [logical[i].depth(), native[i].depth()] == item["depth"]
            assert native[i].layout.final_index_layout() == list(r.LAYOUT)
            assert dict(native[i].count_ops()) == item["operations"]
            for j, (qc, wires) in enumerate(((logical[i], (0, 1, 2)), (native[i], r.LAYOUT))):
                text = exports[j][i]
                if text not in parsed:
                    parsed[text] = qasm3.loads(text)
                for circuit in (qc, parsed[text]):
                    probs = Statevector.from_instruction(r.project(circuit, wires)).probabilities()
                    errors = [abs(float(p) - float(q)) for p, q in zip(probs, r.ideal(c), strict=True)]
                    assert max(errors) <= 1e-12
                    worst = max(worst, *errors)
        times = r.serial_ps(device, native)
        assert list(times) == target["timing"]["inclusive_ps"]
        assert zd.timing(backend, native) == target["timing"]
        print(key, "manifest", digest, "max absolute error", worst, "ps", times)
        if device == "fez":
            batches["ideal"] = (native, None)
        batches[key] = (native, backend)
    for key, (native, backend) in batches.items():
        actual = r.sample(native, backend)
        expected = packet["trials"][key]["words"]
        for c, left, right in zip(r.CASES, actual, expected, strict=True):
            assert left == right, (key, c)
        assert r.sha("".join(actual)) == BATCH_SHA[key]
        print(key, sum(map(len, actual)), "ordered words, zero differences", BATCH_SHA[key])
