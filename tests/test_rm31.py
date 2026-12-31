"""RM-31 sampling, estimator, optional accelerator and published decisions."""

from __future__ import annotations

import csv
import math
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from random import Random
from typing import Any

import pytest

from experiments import zeldovich as z
from simtheory import qct, zeldovich_core as core
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md import zeldovich_saddle as saddle

NATIVE = pytest.mark.skipif(not Path(z.__file__).with_name("_air.so").exists(), reason="build experiments/_air.so")


def test_seeds_and_no_admission(monkeypatch: pytest.MonkeyPatch) -> None:
    z.saddle_pins()

    def forbidden(*args: Any) -> None:
        pytest.fail("used an entrance decision")

    monkeypatch.setattr(air, "channels", forbidden)
    monkeypatch.setattr(z, "reverse_masks", forbidden)
    assert list(z.SADDLE_N.values()) == [180000, 30000, 30000, 150000]
    for group, (c, tp) in enumerate(((6, 10500), (7, 2500), (-6, 3000), (-7, 9000))):
        expected, *draw = qct.sample_air(abs(c), tp, 310202612310000009 + group*1000000, reverse=c < 0)
        f, *actual = z.saddle_launch(c, 9)
        assert draw == actual and type(f) is saddle.Frame
        assert (f.species, f.x, f.p, f.forces()) == (expected.species, expected.x, expected.p, expected.forces())
        assert f.energy() == expected.energy() and f.root() != expected.root()
        assert f.momentum() == b.ZERO
        assert z._reflect(z._reflect(f)) == f
    for c, i in ((0, 0), (7, 30000), (-7, -1), (-6, 30000)):
        with pytest.raises(ValueError):
            z.saddle_launch(c, i)
    with pytest.raises(TypeError):
        z._reflect(expected)


def test_optional_dispatch(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[str, int]] = []

    class Function:
        def __init__(self, name: str) -> None:
            self.name = name

        def __call__(self, c: int, *args: Any) -> int:
            calls.append((self.name, c))
            return 0

    class Stub:
        integrate = Function("base")
        integrate_saddle = Function("saddle")

    monkeypatch.setattr(core.ct, "CDLL", lambda _: Stub())
    core._library.cache_clear()
    try:
        for c in (-7, 6):
            row = z.saddle_one((c, 0))
            assert row[0] == c and row[-2] == 0
        start = z.launch(7, 0)[0]
        assert z.native(7, start)[1] == start
        assert calls == [("saddle", -7), ("saddle", 6), ("base", 7)]
    finally:
        core._library.cache_clear()


def test_fail_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    f = z.saddle_launch(-7, 0)[0]
    with pytest.raises(ValueError, match="index"):
        core.launch(7, -1)
    with pytest.raises(ValueError, match="input"):
        z.native(7, f)
    with pytest.raises(ValueError, match="input"):
        z.native(7, replace(f, box=f.box + 2), reverse=True)
    with monkeypatch.context() as patch:
        patch.setattr(core, "PIN", "00" * 32)
        with pytest.raises(ValueError, match="registration"):
            z.saddle_pins()
    with monkeypatch.context() as patch:
        patch.setattr(air, "table", lambda _: ((2**56, 0, 0, 0),) * 401)
        with pytest.raises(ValueError, match="table"):
            core._knots(99)

    def faulty(channel: int, x: Any, p: Any, *rest: Any) -> int:
        p[0] += 1
        return 0

    monkeypatch.setattr(core, "_library", lambda law21: faulty)
    with pytest.raises(ArithmeticError, match="momentum"):
        z.native(7, f, reverse=True)
    monkeypatch.setattr(core, "_library", lambda law21: lambda *args: -2)
    with pytest.raises(ArithmeticError, match="native error -2"):
        z.native(7, f, reverse=True)


def test_rate_denominator_and_decisions() -> None:
    rows = [dict(gap="0", E="0", K="0", fate="0") for _ in range(60)]
    rows[0]["fate"], rows[1]["fate"], rows[2]["fate"], rows[3]["fate"] = "1", "4", "2", "3"
    for c, w in ((6, 3 / z.oxygen(2500)), (7, 0.5), (-6, 3 / (4 * z.nitric_oxide(2500))),
                 (-7, 6 / (z.oxygen(2500) * z.nitric_oxide(2500)))):
        result = z.saddle_rate(c, 2500, rows)
        mu = qct.air_mu(abs(c), reverse=c < 0)
        speed = math.sqrt(8*qct.KB*2500 / (math.pi*qct.AMU*mu))
        scale = (z.SADDLE_TP[c]/2500)**3.5
        expected = math.pi * 9e-9 * speed * float(w) * scale / 60
        assert math.isclose(result.k, expected) and math.isclose(result.se, expected)
        assert math.isclose(result.k_all_timeouts, 3*expected)
        assert math.isclose(result.mass, scale) and result.share == result.ess == 1
    rows[0]["fate"] = "0"
    assert z.saddle_rate(7, 2500, rows).k == 0
    with pytest.raises(ValueError):
        z.saddle_rate(-6, 2500, rows[:29])
    for value in (1/3, 3):
        assert z.forward_test(value) == "PASS"
    for value in (0, math.inf, math.nan, math.nextafter(1/3, 0), math.nextafter(3, 4)):
        assert z.forward_test(value) == "FAIL"
    eq = z.equilibrium(7, 2500)
    for scale in (0.5, 2):
        assert z.compare_rates(scale * eq.Kmodel, 0, 1, 0, eq).verdict == "PASS"
    assert z.compare_rates(1, 0, 0, 0, eq).verdict == "FAIL"


def test_signed_input(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(z, "SADDLE_N", {-7: 1})
    path = tmp_path / "one.tsv"
    with pytest.raises(ValueError, match="signed"):
        z.read(path, reverse=True, law21=True)
    for pair in (2, 1):
        with path.open("w") as f:
            out = csv.writer(f, delimiter="\t")
            out.writerow(z.RAW)
            out.writerow([-7, 0, 0, 4, 1, 1, z.WAIT, 4, 0, 1, 1, pair, 0, "aa" * 32])
        if pair == 2:
            assert z.read(path, law21=True)[-7][0]["fate"] == "4"
        else:
            with pytest.raises(ValueError, match="product"):
                z.read(path, law21=True)


def test_published_checks() -> None:
    def rows(name: str) -> list[dict[str, str]]:
        with Path(f"{z.RM31}_{name}.tsv").open() as stream:
            return list(csv.DictReader(stream, delimiter="\t"))

    mirror = rows("mirror")
    assert [(int(r["case"]), int(r["index"])) for r in mirror] == [(c, i) for c in z.SADDLE_N for i in range(16)]
    assert any(float(r["peak_correction_at_boundary_eV"]) > 0 for r in mirror)
    for r in mirror:
        initial = z.saddle_launch(int(r["case"]), int(r["index"]))[0]
        state = saddle.ZELDOVICH_SADDLE.genesis(initial, Fraction(1, 100))
        assert r["start_root"] == state.root() == r["return_root"]
        assert r["status"] == "PASS" and int(r["boundaries"]) == z.MIRROR_BLOCKS + 1
        assert float(r["max_abs_dE_eV"]) <= 0.01
    fates = {int(r["case"]): r for r in rows("fates")}
    rates = {(int(r["case"]), int(r["T"])): r for r in rows("rates")}
    assert set(rates) == {(c, t) for c in z.SADDLE_N for t in (z.TEMPS if c > 0 else z.RM30_T)}
    for (c, t), r in rates.items():
        counts = fates[c]
        total = sum(int(counts[k]) for k in ("escaped", "hit", "unresolved", "guard", "identity"))
        assert z.SADDLE_N[c] == total == int(r["n"]) == int(counts["n"])
        assert r["hits"] == counts["hit"] and float(r["ess"]) <= int(r["hits"])
        if c > 0:
            ratio = float(r["k"]) / z.reference(c, t)
            assert ratio == float(r["ratio"]) and z.forward_test(ratio) == r["verdict"]
        else:
            assert r["verdict"] == "NA"
    checks = rows("balance")
    assert len(checks) == 4
    for r in checks:
        c, t = int(r["case"]), int(r["T"])
        fwd, rev = rates[c, t], rates[-c, t]
        assert (r["kf"], r["kr"]) == (fwd["k"], rev["k"])
        eq = z.equilibrium(c, t)
        assert eq.Kmodel == float(r["Kmodel"])
        test = z.compare_rates(float(fwd["k"]), float(fwd["se"]), float(rev["k"]), float(rev["se"]), eq)
        assert all(str(value) == r[name] for name, value in test._asdict().items())


@NATIVE
def test_barrier_native_impulses() -> None:
    g = Random(31031)
    mid = qct.BOX // 2
    for c in (7, -7):
        start = z.saddle_launch(c, 0)[0]
        for i in range(120):
            # Simultaneous arms, single arms, taper and endpoints in both orderings.
            radius = (3*b.Q//2, 7*b.Q//4, 2*b.Q, g.randrange(b.Q, 2*b.Q))[i % 4]
            oo = g.randrange(b.Q, 2*b.Q+1)
            a, d = (mid, mid, mid), (mid+oo, mid, mid)
            n = (mid+g.randrange(-b.Q, b.Q), mid+radius, mid+i)
            f = replace(start, x=(n, a, d) if c > 0 else (a, d, n))
            assert z.native(7, f, -1, reverse=c < 0)[1].p == f.forces().kick


@NATIVE
@pytest.mark.parametrize("c,i,fate", [(6, 73, 1), (7, 26, 1), (-6, 4, 1), (-7, 179, 1), (-7, 0, 4)])
def test_complete_paths(c: int, i: int, fate: int) -> None:
    start = z.saddle_launch(c, i)[0]
    obs, end = z.native(abs(c), start, reverse=c < 0)
    assert type(end) is saddle.Frame and obs[1] == fate
    f = start
    for _ in range(obs[0]):
        f = f.step()
    assert end == f
    # The observer has stopped after persistence. Run the *same* fixed-step
    # accelerator back across the encounter, without the outcome observer.
    back = z.native(abs(c), end.flip(), obs[0], reverse=c < 0)[1]
    assert type(back) is saddle.Frame and back.tick == 2*obs[0]
    assert replace(back.flip(), tick=2*obs[0] - back.tick) == start
