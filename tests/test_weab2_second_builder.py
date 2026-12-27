"""FE independent tests. All except the Qiskit checks run without the SDK."""
from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace

import pytest

from experiments import weab2_compare as cmp
from impl import weab2_second_builder as fe
from impl.weab2_second_builder import ORDER, decision, score


def test_frozen_inputs():
    for path, digest in cmp.PINS.items():
        assert cmp.sha((cmp.ROOT / path).read_bytes().replace(b"\r\n", b"\n")) == digest


@pytest.mark.parametrize("j,name", list(enumerate(ORDER)))
def test_all_ideal_bins_and_costs(j, name):
    law = fe.ideal(name)
    assert sum(law) == 8192 and len(law) == 64
    support = {
        "X0": [12], "Xpi": [15], "Outside": [12],
        "Tag0": [12, 15, 44, 47], "TagPi": [12, 15, 44, 47],
        "MidZ": [2, 28], "MidX": [0, 6, 10, 12, 18, 20, 24, 30],
        "all0": [0], "all1": [63],
    }[name]
    assert {k: v for k, v in enumerate(law) if v} == {k: 8192 // len(support) for k in support}
    d, nd, edges = fe.resources(fe.schedule(name))
    assert (d, nd, len(edges)) == cmp.DIMS[j]
    assert score(name, law) == cmp.IDEAL[j]
    assert all(abs(i - k) == 1 for i, k in edges)


@pytest.mark.parametrize("f", range(4))
@pytest.mark.parametrize("outside", (False, True))
def test_all_fluxes_source_bit_and_path_sum(f, outside):
    field = fe.prepare(f, outside)
    k = 0 if outside else f
    assert field.audit() == ((0, 0, 0, 0, k, 0, 0), (0,) * 7)
    plan = tuple(fe.layers(field))
    phase = [op for layer in plan for op in layer if op[0] in ("s", "z", "sdg")]
    assert phase == ([(("", "s", "z", "sdg")[k], 3)] if k else [])
    law = fe.integer_circuit(plan)
    assert law == fe.paths(field)
    assert score("X0", law) == [(8192, 0), (4096, 4096), (0, 8192), (4096, 4096)][k]
    assert fe.integer_circuit(tuple(fe.layers(field, tag=True))) == fe.paths(field, tag=True)


def test_curl_and_incident_fields_are_checked():
    field = fe.prepare(2)
    bad = ((1,) + (0,) * 11,) + field.ax[1:]
    with pytest.raises(ValueError, match="curl"):
        replace(field, ax=bad).audit()
    ex = [list(row) for row in field.ex]
    ex[5][6] = 1  # link leaving D+
    with pytest.raises(ValueError, match="electric"):
        replace(field, ex=ex).audit()
    bz = [list(row) for row in field.bz]
    bz[6][5] = 4  # zero modulo four still violates the vacuum condition
    with pytest.raises(ValueError, match="magnetic"):
        replace(field, bz=bz).audit()


def test_all_reachable_position_codes_and_reunion():
    # Check each prefix ending at its mask, with channels restored at t=6.
    plan = fe.schedule("X0")
    layers_per_tick = (4, 2, 3, 2, 3, 4)
    for t in range(1, 7):
        law = fe.integer_circuit(plan[:sum(layers_per_tick[:t])])
        a, b = fe.CODES[t]
        assert {z: n for z, n in enumerate(law) if n} == {2 * a + int(t == 6): 4096, 2 * b: 4096}


def test_control_and_tag_timing_and_mutants():
    p = fe.schedule("X0")
    assert p == fe.schedule("Outside")
    assert cmp.em_root("X0") != cmp.em_root("Outside")
    z = fe.schedule("MidZ")
    assert fe.schedule("Tag0") == z + ((("cx", 4, 5),),) + p[len(z):]
    assert fe.schedule("Xpi") == p[:11] + ((("z", 3),),) + p[11:]
    # Removing the tag or moving the phase to the wrong bit destroys the controls.
    assert fe.integer_circuit(p) != fe.ideal("Tag0")
    assert fe.integer_circuit(p[:11] + ((("z", 4),),) + p[11:]) != fe.ideal("Xpi")
    with pytest.raises(ValueError, match="nonparallel"):
        fe.resources(((("x", 1), ("cx", 1, 2)),))


def synthetic(read=0.0, cz=0.0):
    return {"measure": {(i,): SimpleNamespace(error=read) for i in range(6)},
            "cz": {(i, j): SimpleNamespace(error=cz) for i in range(6) for j in range(6)}}


def test_forecast_uniform_zero_and_repeated_directed_edges():
    layout = tuple(range(6))
    for key in ORDER:
        assert fe.forecast(key, synthetic(), layout) == score(key, fe.ideal(key))
        assert fe.forecast(key, synthetic(read=0.5), layout) == score(key, [128] * 64)
    target = synthetic()
    target["cz"][0, 1].error = 0.5
    # 0->1 at ticks 1,6,7. Reverse edges must not acquire this error.
    assert fe.forecast("X0", target, layout) == (1248, 224)
    assert fe.forecast("TagPi", synthetic(cz=1), layout) == (256, 256)
    assert fe.forecast("MidZ", synthetic(cz=1), layout) == (1024,)
    assert fe.forecast("MidX", synthetic(cz=1), layout) == (4096,)
    assert fe.forecast("all1", synthetic(cz=1), layout) == (8192,)


def test_packet_hash_encoding_memory_and_histogram_checks():
    body = {"local": True}
    payload = {"body": body, "sha256": cmp.sha(cmp.canonical(body))}
    raw = cmp.canonical(payload)
    assert cmp.packet(raw) == body
    for broken in (raw + b" ", raw.replace(b"true", b"false")):
        with pytest.raises(ValueError):
            cmp.packet(broken)
    a = "001100" * 8191 + "001111"
    b = "001111" + "001100" * 8191
    assert cmp.histogram(a) == cmp.histogram(b)
    assert list(cmp.memory_diff(a, b)) == [(0, "001100", "001111"), (8191, "001111", "001100")]
    for broken in (a[:-1], a[:-1] + "x"):
        with pytest.raises(ValueError):
            cmp.histogram(broken)
    assert len(list(cmp.differences("bins", [0, 1, 0], [1, True, 0]))) == 2


def test_barrier_exception_does_not_mask_gate_or_wire_changes():
    qasm3 = pytest.importorskip("qiskit.qasm3")
    text = qasm3.dumps(fe.logical(fe.schedule("all1")))
    other = "".join(ln for ln in text.splitlines(True) if not ln.startswith("barrier "))
    assert cmp.same_program("all1", text, other)
    assert not cmp.same_program("Tag0", text, other)
    assert not cmp.same_program("all1", text, other.replace("x q[2]", "x q[1]"))
    assert not cmp.same_program("all1", text, other.replace("c[3]", "c[2]"))


def test_wrong_map_wrong_cx_or_probability_are_rejected():
    pytest.importorskip("qiskit")
    plan = fe.schedule("X0")
    logical = fe.logical(plan)
    wires = tuple(range(6))
    edges = fe.resources(plan)[2]
    assert cmp.gate_audit(logical, wires, "cx", edges, fe.ideal("X0")) < 1e-9
    with pytest.raises(ValueError, match="edge order"):
        cmp.gate_audit(logical, wires, "cx", edges[::-1], fe.ideal("X0"))
    with pytest.raises(ValueError, match="probabilities"):
        cmp.gate_audit(logical, wires, "cx", edges, fe.ideal("Xpi"))
    wrong = logical.copy()
    wrong.data[-1] = wrong.data[-2]
    with pytest.raises(ValueError, match="measurement map"):
        cmp.gate_audit(wrong, wires, "cx", edges, fe.ideal("X0"))


def test_six_bit_scoring_keeps_wrong_channel_and_unused_codes_in_denominator():
    # Each hit includes both values of e. 13 and 14 have the wrong c.
    bins = [0] * 64
    for i, n in {12: 17, 44: 13, 15: 19, 47: 23, 13: 700, 14: 200,
                 26: 3000, 63: 4220}.items():
        bins[i] = n
    assert sum(bins) == 8192
    for name in ("X0", "Xpi", "Outside", "Tag0", "TagPi"):
        assert score(name, bins) == (30, 42)
    assert score("all0", bins) == (0,)
    assert score("all1", bins) == (4220,)


def test_midpoint_marginal_ignores_channel_and_tag():
    # Codes 1,14 have odd parity. 3,15 have even parity, including unused 15.
    bins = [0] * 64
    for i, n in {2: 11, 35: 13, 29: 17, 60: 19, 7: 3000, 62: 5132}.items():
        bins[i] = n
    assert score("MidZ", bins) == (60,)
    assert score("MidX", bins) == (8132,)


def _scores():
    # C = 6145 shots. N = -819 and T = +819 are just inside the two limits.
    return dict(zip(ORDER, [(7000, 0), (855, 7000), (7819, 0),
                            (4281, 3500), (3462, 4100), (8192,), (5735,),
                            (6759,), (6759,)], strict=True))


def test_decision_excess_is_exact_and_uses_larger_absolute_control():
    s = _scores()
    for name, row in (("TagPi", (4281, 3500)), ("Outside", (7000, 0))):
        ok, excess = decision({**s, name: row})
        assert ok and isinstance(excess, Fraction)
        assert excess == Fraction(6145 - 819, 8192) - Fraction(13, 20)


@pytest.mark.parametrize("name,row", [
    ("Xpi", (856, 7000)),        # C exactly 3/4, excess still positive
    ("Outside", (7820, 0)),      # |N| one count too high
    ("TagPi", (3461, 4100)),     # |T| one count too high
    ("Tag0", (4281, 3072)),      # exactly the open lower bound
    ("TagPi", (3462, 4711)),     # above the upper bound
    ("MidX", (5734,)),           # sum = 13926, just below 1.7 * 8192
    ("Xpi", (855, 6758)),
    ("all0", (6758,)),
    ("all1", (6758,)),
])
def test_one_failed_gate_fails_snapshot(name, row):
    s = _scores()
    assert decision(s)[0]
    assert not decision({**s, name: row})[0]


def test_layer_comparison_allows_renaming_and_parallel_order_only():
    qasm3 = pytest.importorskip("qiskit.qasm3")
    text = qasm3.dumps(fe.logical(fe.schedule("TagPi")))
    renamed = (text.replace("qubit[6] q;", "qubit[6] data;").replace("q[", "data[")
               .replace("bit[6] c;", "bit[6] result;").replace("c[", "result["))
    pair = "x data[1];\nx data[2];"
    assert pair in renamed
    reordered = renamed.replace(pair, "x data[2];\nx data[1];", 1)
    assert cmp.same_program("TagPi", text, reordered)
    assert not cmp.same_program("TagPi", text, reordered.replace("z data[3];", "z data[2];"))
    assert not cmp.same_program("TagPi", text, renamed.replace(pair, "x data[1];", 1))
    assert not cmp.same_program("TagPi", text, renamed.replace("barrier data[0], ", "barrier ", 1))
    assert not cmp.same_program("TagPi", text, renamed.replace("cx data[4], data[5];",
                                                               "cx data[5], data[4];"))
    assert not cmp.same_program("TagPi", text, renamed + "x data[1];\n")


def test_native_index_and_noncommuting_order_matter():
    text = ('OPENQASM 3.0;\ninclude "stdgates.inc";\nbit[6] c;\n'
            'rz(pi/2) $141;\nsx $141;\ncz $141, $142;\nc[0] = measure $141;\n')
    changed = text.replace("rz(pi/2) $141;\nsx $141;", "sx $141;\nrz(pi/2) $141;")
    assert not cmp.same_program("X0", text, changed)
    assert not cmp.same_program("X0", text, text.replace("$142", "$143"))
    assert not cmp.same_program("X0", text, text.replace("$141, $142", "$142, $141"))


def test_exact_joint_score_and_limits_reject_bad_counts():
    ideal = {name: score(name, fe.ideal(name)) for name in ORDER}
    record = cmp.score_record(ideal, [v for row in ideal.values() for v in row])
    assert record["verdict"] == "PASS" and record["max_abs_error"] == 0
    assert record["slack"]["gap"] == "7/20"
    assert record["guarded_mid"] == "19/20"
    for value in ((True,), (8193,), (-1,), (8192, 0)):
        with pytest.raises(ValueError):
            decision({**ideal, "MidX": value})


def test_comparison_rejects_reusing_the_same_packet(tmp_path):
    pytest.importorskip("qiskit")
    (tmp_path / "fake_fez.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="same replay input"):
        cmp.compare(SimpleNamespace(name="fake_fez"), tmp_path, tmp_path, tmp_path)


def test_self_consistent_packet_mutants(tmp_path, capsys):
    """Optional integration test on temporary copies after real local runs.

    WEAB2_FE_RUN points to the parent of the first/ and fe/ directories.
    Recompute every changed digest, then give both sides of the replay the
    same mutant. Only the independent checks can detect these changes.
    """
    import os
    from pathlib import Path

    directory = os.environ.get("WEAB2_FE_RUN")
    if not directory:
        pytest.skip("set WEAB2_FE_RUN after the offline Fez batches")
    base = Path(directory)
    cmp.check_pins()
    filename = "fake_fez.json"
    original = (base / "first" / filename).read_bytes()
    device = next(cmp.devices())

    def check(body):
        data = cmp.canonical({"body": body, "sha256": cmp.sha(cmp.canonical(body))})
        a, b = tmp_path / "a", tmp_path / "b"
        for folder in (a, b):
            folder.mkdir(exist_ok=True)
            (folder / filename).write_bytes(data)
        return cmp.compare(device, a, b, base / "fe")

    body = cmp.packet(original)
    assert check(body) == (True, True)
    capsys.readouterr()
    # Move a tagged weight between tag sectors at fixed exit. The 14
    # aggregate ideal scores do not detect this change.
    weights = body["circuits"][3]["weights"]
    weights[12] -= 1
    weights[44] += 1
    assert check(body) == (False, True)
    assert "Tag0 ideal 001100" in capsys.readouterr().out

    body = cmp.packet(original)
    other = body["circuits"][8]
    other["qasm3"][0] = other["qasm3"][0].replace("x q[5];", "x q[4];")
    other["sha256"][0] = cmp.sha(other["qasm3"][0].encode())
    body["score"]["forecast"][6] += 1
    assert check(body) == (False, True)
    output = capsys.readouterr().out
    assert "MISMATCH all1 logical" in output and "MISMATCH score.forecast[6]" in output

    body = cmp.packet(original)
    # Swapping two different shots leaves the histogram and every score unchanged.
    r = body["circuits"][0]
    data = r["memory"]
    i = next(i for i in range(6, len(data), 6) if data[i:i+6] != data[:6])
    r["memory"] = data[i:i+6] + data[6:i] + data[:6] + data[i+6:]
    assert check(body) == (True, False)
    output = capsys.readouterr().out
    assert output.count("PAIRED SHOT DIFF") == 2 and "PAIRED BIN DIFF" not in output
    assert (base / "first" / filename).read_bytes() == original
