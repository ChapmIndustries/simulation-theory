"""Synthetic exact receipts isolating RM-9 thresholds and rejection paths."""

from typing import Any

import pytest

from simtheory.contracts import heat_bath2 as h
from simtheory.rm9_score import END, GROUP, WINDOW, score

D = 6 * 384 * h.DEN * h.KB_NUM * WINDOW


def _counts(w: int, n: int = 1) -> list[int]:
    return [256*n - 2*w, 128*n - w, 0, 0, 0, w, 0, 0, 0, 0]


def _arm(side: str, end: int = 70, mean: int = 70) -> dict[str, Any]:
    parts: list[list[int]] = []
    for i in range(4):
        n = GROUP - int(i == 3)
        tail = end if i == 3 else 0
        low, extra = divmod(mean*GROUP - tail, n)
        major = n if low >= 65 else extra if low == 64 else 0
        parts.append([*_counts(mean*GROUP, GROUP), 1500 * D // (4 * h.KB_DEN), major + int(tail >= 65)])
    return dict(side=side, tick=END, initial=4, final=-1, heat=3, defect=2, peak_defect=3,
                recoil=[4, -2, 1], momentum=[-4, 2, -1], hits=500, gas_root="0"*64,
                ledger_root="a"*64, checkpoint_trace="b"*64, counts=_counts(end), quarters=parts)


def _one_failure(r: dict[str, Any], p: dict[str, Any], key: str) -> None:
    gates = score(r, p, True)
    assert {k for k, v in gates.items() if not v} == {key, "PASS"}


def test_joint():
    r, p = _arm("R"), _arm("P")
    assert score(r, p, True) == dict.fromkeys("QIETCW", True) | {"PASS": True}
    assert not score(r, p, False)["PASS"]
    r["tick"] = p["tick"] = END - 4096
    _one_failure(r, p, "I")


@pytest.mark.parametrize("sign", [-1, 1])
def test_endpoint_gap(sign: int):
    r = _arm("R")
    assert score(r, _arm("P", 70 + sign*8), True)["PASS"]
    _one_failure(r, _arm("P", 70 + sign*9), "C")


@pytest.mark.parametrize("sign", [-1, 1])
def test_mean_gap(sign: int):
    r, p = _arm("R"), _arm("P", mean=70 + sign*8)
    assert score(r, p, True)["PASS"]
    p["quarters"][0][:10] = _counts((70 + sign*8)*GROUP + sign, GROUP)
    _one_failure(r, p, "C")


def test_reactant_end():
    _one_failure(_arm("R", end=65), _arm("P"), "W")
    assert score(_arm("R", end=66), _arm("P", end=60), True)["PASS"]


def test_reactant_mean():
    r, p = _arm("R", mean=64), _arm("P")
    _one_failure(r, p, "W")
    r["quarters"][0][:10] = _counts(64*GROUP + 1, GROUP)
    r["quarters"][0][11] = 1
    assert score(r, p, True)["PASS"]


@pytest.mark.parametrize("arm", [0, 1])
def test_peak(arm: int):
    r, p = _arm("R"), _arm("P")
    a = (r, p)[arm]
    a["peak_defect"] = (24 * h.DEN) // 25
    assert score(r, p, True)["PASS"]
    a["peak_defect"] += 1
    _one_failure(r, p, "E")


@pytest.mark.parametrize("arm", [0, 1])
def test_heat(arm: int):
    r, p = _arm("R"), _arm("P")
    (r, p)[arm].update(heat=0, final=2)
    _one_failure(r, p, "T")


@pytest.mark.parametrize("arm", [0, 1])
@pytest.mark.parametrize("limit,step", [(-(-1350 * D // h.KB_DEN), -1), (1650 * D // h.KB_DEN, 1)])
def test_temperature(arm: int, limit: int, step: int):
    r, p = _arm("R"), _arm("P")
    q = (r, p)[arm]["quarters"]
    q[0][10] = limit - sum(row[10] for row in q[1:])
    assert score(r, p, True)["PASS"]
    q[0][10] += step
    _one_failure(r, p, "T")


@pytest.mark.parametrize("change", [
    {"final": 0}, {"heat": 3.0}, {"tick": END-4096}, {"hits": 501}, {"gas_root": "X"*64},
    {"side": "R"}, {"peak_defect": 1}, {"momentum": [-4, 2, 0]}, {"recoil": [4, -2, True]},
    {"counts": [0]*10}, {"quarters": []},
])
def test_invalid_receipt(change: dict[str, Any]):
    with pytest.raises(ValueError):
        score(_arm("R"), _arm("P") | change, True)


@pytest.mark.parametrize("field,value", [(0, 0), (10, -1), (11, 0), (11, GROUP+1), (11, True)])
def test_invalid_window(field: int, value: int):
    r = _arm("R")
    r["quarters"][2][field] = value
    with pytest.raises(ValueError):
        score(r, _arm("P"), True)
