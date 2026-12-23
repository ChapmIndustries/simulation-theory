"""CH-v1. No trajectories, including in the smoke and guard tests."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_three_eighths as ch
from simtheory import fhp_closure as fc

Q = ch.TARGETS["four"][0]
T = ch.TARGETS["three"][1]
P = ch.TARGETS["pair"][1]


@pytest.fixture(autouse=True)
def no_draws(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("unexpected sampling")

    monkeypatch.setattr(fc, "measure", forbidden)
    monkeypatch.setattr(fc, "initial", forbidden)


def test_domains():
    assert ch.IDS == tuple(range(9000)) and ch.TICKS == 4_000_000
    assert fc.SMOKE == (9000, 9001) and fc.SMOKE_TICKS == 100_000
    assert ch.seed(7) == b"CH-v1/d0375/0007"
    assert ch.seed(9001) == b"CH-v1/d0375/9001"
    keys = {fc.run_key(ch.seed(i)) for i in ch.IDS + fc.SMOKE}
    assert len(keys) == 9002 and fc.run_key(b"CE-v1/9000") not in keys
    for prefix in (b"CE-v1/", b"CF-v1/", b"CG-v1/d0125/"):
        assert keys.isdisjoint(fc.run_key(prefix + b"%04d" % i) for i in range(10000))
    ch.check_keys()


@pytest.mark.parametrize("flag", [None, "0", "true", "01"])
def test_closed_by_default(monkeypatch, flag):
    if flag is None:
        monkeypatch.delenv("CH_V1_FROZEN", raising=False)
    else:
        monkeypatch.setenv("CH_V1_FROZEN", flag)
    with pytest.raises(SystemExit, match="CH_V1_FROZEN=1"):
        ch.require_freeze()


def test_small_theory():
    assert (ch.D, ch.L) == (0.375, 64)
    ref = {"pair": [0.229238933546904, 0.427957105807035],
           "three": [0.363883981116003, 0.726468466741355],
           "four": [0.442135120450336]}
    result = ch.predictions(4)
    for name, values in ref.items():
        np.testing.assert_allclose(result[name]["excess"], values, atol=1e-14, rtol=0)
    assert ch.MARGIN == (0.000100, 0.000290)
    assert 0 < ch.MARGIN[0] < (ch.CARRY - Q) / 2
    assert 0 < ch.MARGIN[1] < (T - P) / 2


def test_boundaries():
    for sign in (-1, 1):
        assert ch.decide(sign * 0.75, 0.25, 1, True) == "CONFIRM"
        assert ch.decide(sign * 1.25, 0.25, 1, True) == "INCONCLUSIVE"
        assert ch.decide(sign * 1.26, 0.25, 1, True) == "REFUTE"
        assert ch.decide(sign * 1.26, 0.25, 1, False) == "INCONCLUSIVE"


@pytest.fixture
def rows(monkeypatch):
    monkeypatch.setattr(ch, "IDS", (0, 1))
    monkeypatch.setattr(ch, "mass", lambda i: 9216)
    x = np.tile(fc.boltzmann(ch.D, 64), (2, 2, 1))
    x[:, 0, 16] += 2 * Q
    x[:, 1, 64] += 2 * (T - Q)
    return [(i, ch.TICKS, a) for i, a in enumerate(x)]


@pytest.mark.parametrize("k16,k64,first,last,joint", [
    (Q, T, "CONFIRM", "CONFIRM", "CONFIRM"),
    (ch.CARRY, T, "REFUTE", "CONFIRM", "REFUTE"),
    (Q, P, "CONFIRM", "REFUTE", "REFUTE"),
    (0, 0, "REFUTE", "REFUTE", "REFUTE"),
])
def test_joint(rows, k16, k64, first, last, joint):
    for _, _, a in rows:
        a[:, 3] += k16 - Q
        a[:, 17] += k64 - T - (k16 - Q)
    out = ch.analyse(rows, False)
    np.testing.assert_allclose(out["estimate"], [k16, k64], atol=1e-15, rtol=0)
    assert (out["four16"]["verdict"], out["three64"]["verdict"], out["verdict"]) == (first, last, joint)
    assert (out["pair64"]["verdict"] == "CONFIRM") == (k64 == P)
    assert (out["carry16"]["verdict"] == "CONFIRM") == (k16 == ch.CARRY)


def test_uncertainty_and_gate(rows):
    rows[0][2][:, 64] += 0.001
    rows[1][2][:, 64] -= 0.001
    out = ch.analyse(rows, False)
    assert out["half"][1] == pytest.approx(0.00225)
    assert out["verdict"] == "INCONCLUSIVE"
    for _, _, a in rows:
        a[:, 16] += 0.01
    assert ch.analyse(rows, False)["verdict"] == "REFUTE"
    rows[0][2][1, 2] += 0.003
    out = ch.analyse(rows, False)
    assert out["gate"] is False and out["verdict"] == "INCONCLUSIVE"
    assert out["four16"]["verdict"] == out["three64"]["verdict"] == "INCONCLUSIVE"


def test_packed_mass(monkeypatch):
    monkeypatch.setattr(fc, "initial", lambda *args: np.array([0, 1, 3, 63], dtype=np.uint8))
    assert ch.mass(9000) == 9


def test_control(rows, monkeypatch):
    monkeypatch.setattr(ch, "mass", lambda i: 9216 + 24 * i)
    for i, _, a in rows:
        a[:, 3] += 2.0 * i / 1024
        a[:, 17] += 0.2 * i / 1024
    out = ch.analyse(rows, False)
    np.testing.assert_allclose(out["raw"], [Q + 1 / 1024, T + 1.1 / 1024], atol=1e-15, rtol=0)
    np.testing.assert_allclose(out["estimate"], [Q, T], atol=1e-15, rtol=0)
    assert out["verdict"] == "CONFIRM" and out["records"][1][1] == 9240


def test_bad_records(rows):
    x = rows[1][2]
    for bad in (rows[::-1], rows[:1], [rows[0]] * 2, [rows[0], (1, 1, x)],
                [rows[0], (1, ch.TICKS, x[:, :-1])], [rows[0], (1, ch.TICKS, x.astype(np.float32))]):
        with pytest.raises(ValueError):
            ch.analyse(bad, False)
    x[0, 4] = np.nan
    with pytest.raises(ValueError):
        ch.analyse(rows, False)


def test_smoke_is_blind(monkeypatch):
    def forbidden(*args):
        pytest.fail("smoke must not compute excess")

    monkeypatch.setattr(fc, "excess", forbidden)
    rows = [(i, fc.SMOKE_TICKS, np.zeros((2, 65))) for i in fc.SMOKE]
    out = ch.analyse(rows, True)
    assert out["verdict"] == "SMOKE" and out["half"] is out["gate"] is None
    assert out["records"] == [{"id": i, "shape": [2, 65]} for i in fc.SMOKE]
    with pytest.raises(ValueError):
        ch.analyse(rows, False)
