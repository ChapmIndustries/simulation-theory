"""Driver checks, off-ledger time resolution, and periodic-contact controls."""

from __future__ import annotations

import json
import subprocess
from hashlib import sha256
from pathlib import Path
from shutil import which

import numpy as np
import pytest

pytest.importorskip("simtheory._rm9")
from experiments import rm9_encounters as geom
from experiments import rm12 as run
from experiments import rm12_score as score
from simtheory.bond_events import Event, Graph, classify
from simtheory.contracts import heat_bath as h
from simtheory.contracts.reactive_bend import Q
from simtheory.rm9_trace import Timeline, changes, group


def test_precommit() -> None:
    assert sha256(run.PLAN.read_bytes()).hexdigest() == run.SEAL
    assert run.END == 135168 and score.LATE == 16384
    assert run.KEYS == (291207, 291208, 291209)


@pytest.mark.parametrize(
    ("t", "target"),
    [
        (0, 0),
        (4095, 0),
        (4096, 3000),
        (36863, 3000),
        (36864, 2500),
        (69631, 2500),
        (69632, 2000),
        (102399, 2000),
        (102400, 1500),
        (135167, 1500),
    ],
)
def test_parent(t: int, target: int) -> None:
    for key in run.KEYS:
        bath = run.law_at(key, t)
        assert bath.seed == key and bath.target(t) == target
        assert bath.period == 256 and bath.delay == 4096 and bath.ramp == 1


def test_invalid_key_or_time() -> None:
    for key, t in ((1, 0), (291207, -1), (291209, 135168)):
        with pytest.raises(ValueError):
            run.law_at(key, t)


def test_masks() -> None:
    for t in (0, 4095, 4096, 36864, 102401, 135167):
        assert run.selected(291207, t) == h.RM9.mask(t)
    assert any(run.selected(291208, t) != run.selected(291209, t) for t in range(4096, 4106))


@pytest.mark.parametrize("sign", [-1, 1])
def test_gate_boundaries(sign: int) -> None:
    v = score.verdict(8 * sign, 8 * 16384 * sign)
    assert v["late"] and v["endpoint"]
    v = score.verdict(9 * sign, 8 * 16384 * sign)
    assert v["late"] and not v["endpoint"]
    v = score.verdict(0, (8 * 16384 + 1) * sign)
    assert not v["late"] and v["endpoint"]


@pytest.mark.parametrize("mutate", ["heat", "defect", "peak", "recoil", "counts", "sums"])
def test_bad_receipt(mutate: str) -> None:
    reference = run.history("P")
    r = reference["checkpoints"][1]
    r["initial"] = reference["initial"]
    r["target"] = 0
    r["peak"] = abs(r["defect"])
    score.identity(r, r["initial"])
    if type(r[mutate]) is list:
        r[mutate][0] += 1
    else:
        r[mutate] -= 1
    with pytest.raises(ValueError):
        score.identity(r, r["initial"])


def test_broken_edit_file(tmp_path: Path) -> None:
    one = dict(t=0, made=[[0, 1]], lost=[])
    for bad in (
        dict(t=2, made=[], lost=[[0, 3]]),
        dict(t=1, made=[[0, 1]], lost=[]),
        dict(t=0, made=[[1, 2]], lost=[]),
        dict(t=5, made=[[1, 2], [1, 2]], lost=[]),
    ):
        path = tmp_path / "edits"
        path.write_text(json.dumps(one) + "\n" + json.dumps(bad))
        with pytest.raises(ValueError):
            list(changes(path))


def test_isolation_and_censor() -> None:
    base = ((0, 1), (2, 3))
    tl = Timeline([(100, base), (102, ((0, 1), (1, 2), (2, 3))), (105, base), (110, ())])
    assert tl.at(101) == base
    assert geom.outages(tl, [(0, 1)])[(0, 1)] == [(102, 104), (110, 655360)]
    assert geom.oxygen((0, 0, 1, 0), base, 2) == ("OH", 3)
    assert geom.oxygen((0, 0, 1, 0), tl.at(102), 2) == ("other", -1)
    assert geom.oxygen((0, 0, 1, 0), (), 2) == ("O", -1)


def test_coalescence() -> None:
    sp = (0, 0, 1, 0, 0, 1)
    graphs: list[Graph] = [((0, 1), (2, 3), (4, 5)), ((2, 3),), ((2, 3), (4, 5)), ((1, 2), (2, 3), (4, 5))]
    inp: list[tuple[int, Event, Graph]] = []
    for t, g in enumerate(graphs[1:]):
        for e in classify(sp, graphs[t], g):
            inp.append((t, e, tuple(x for x in graphs[t] if x[0] in e.ids)))
    bursts = list(group(inp, 2))
    assert len(bursts) == 2 and sum(u.edits for u in bursts) == 4
    assert sum(u.initial == u.final for u in bursts) == 1
    assert [e.reaction for u in bursts for e in classify(sp, u.initial, u.final)] == ["H2+OH->H2O+H"]
    assert len(list(group(inp, 1))) == 3


def test_join_two_groups() -> None:
    g = ((0, 1), (2, 3))
    sp = (0, 0, 1, 0)
    one, two = classify(sp, g, ())
    connect = classify(sp, (), ((1, 2),))[0]
    (b,) = list(group([(1, one, ((0, 1),)), (1, two, ((2, 3),)), (2, connect, ())], 2))
    assert b.initial == set(g) and b.final == {(1, 2)} and b.edits == 3


def test_periodic_reader(tmp_path: Path) -> None:
    compiler = which("g++")
    if not compiler:
        pytest.skip("native compiler")
    exe = tmp_path / "reach"
    subprocess.run(
        [compiler, "-std=c++17", "-Wall", "-Wextra", "-Werror", "experiments/rm9_reach.cpp", "-o", str(exe)], check=True
    )
    frame = np.full((7, 384, 3), 10 * Q, dtype="<i8")
    frame[:, 0, 0] = 0
    frame[:, 1, 0] = Q
    frame[:, 2, 0] = [24 * Q - ((9 * Q) // 5 + 1), 23 * Q, 0, 2 * Q, 3 * Q, (9 * Q) // 5 + Q, 23 * Q]
    frame[:, 3, 0] = frame[:, 2, 0]
    frame[:, 3, 1] = 12 * Q
    assert geom.diff(frame[1, 0], frame[1, 2]) == (Q, 0, 0)
    source = tmp_path / "example"
    frame.tofile(source)
    cmd = [str(exe), str(source), "100", "106"]
    a = subprocess.run(cmd, input=b"0 1\n2 -1\n3 -1\n", capture_output=True, check=True)
    assert a.stdout == b"0 1 2 101 103 102 0\n0 1 2 105 106 106 0\n"
    for request in (b"0 1\n1 -1\n", b"0 384\n2 -1\n", b"1 0\n2 -1\n"):
        assert subprocess.run(cmd, input=request, capture_output=True).returncode == 1
    assert subprocess.run([*cmd[:-1], "107"], input=b"0 1\n2 -1\n", capture_output=True).returncode == 1


def test_interaction() -> None:
    origin = (0, 0, 0)
    remote = (origin, (0, Q, 0), (3 * Q, 0, 0), (4 * Q, 0, 0))
    assert geom.interaction(remote) == 0
    approach = (origin, (0, Q, 0), (3 * Q // 2, 0, 0), (9 * Q // 4, 0, 0))
    assert geom.interaction(approach) > 0
    translated = tuple(tuple((u - 2 * Q) % (24 * Q) for u in p) for p in approach)
    assert geom.interaction(approach) == geom.interaction(translated)
