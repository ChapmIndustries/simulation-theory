"""RM-3 tests use constructed states, short parity checks and synthetic decisions."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b
from math import exp, log, pi, sqrt
from pathlib import Path
from random import Random
from statistics import mean
from typing import Any

import pytest

from experiments import reactive_md_rm3 as runner
from simtheory import chem_insertion as ins
from simtheory import chem_mayer as may
from simtheory import chem_resolution as res
from simtheory import chem_shell as sh
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub


def test_registration(tmp_path: Path) -> None:
    runner.check()
    path = tmp_path / "other"
    path.write_bytes(runner.PLAN.read_bytes() + b" ")
    with pytest.raises(ValueError):
        runner.check(path)


def test_worked_example() -> None:
    # One free H crosses the seam. R=2nP, P=4M along x.
    m = b.MASS[0]
    box = 16 * b.Q
    a = b.State(box, (0,), ((box - 1, 0, 0),), ((4 * m, 0, 0),))
    s = sub.Subcycle.start(a, 2)
    assert s.frame.p == ((16 * m, 0, 0),)
    assert s.energy() == s.energy(True) == Fraction(4 * m, b.U)
    assert s.step().frame.x == ((1, 0, 0),)
    assert s.step().unstep() == s


def test_stagger() -> None:
    base = res.genesis("water", 1).original()
    j = base.forces().kick
    assert any(any(row) for row in j)
    for n in (1, 2, 4):
        s = sub.Subcycle.start(base, n)
        assert s.frame.p == sub.scale(j, n - 1)
        assert s.step().frame.p == sub.scale(j, n + 1)
        assert s.energy(True) == res.genesis("water", 1).energy(True)
        assert s.energy() < s.energy(True)
        assert s.step().unstep() == s


def test_rotate() -> None:
    def synced(s: sub.Subcycle) -> sub.Vecs:
        return b.plus(s.frame.p, s.frame.forces().kick)

    a = res.genesis("H0", 1)
    c = res.genesis("H5", 4)
    v = synced(a)
    assert synced(c) == sub.scale(v[5:] + v[:5], 4)
    assert a.energy(True) == c.energy(True)
    with pytest.raises(ValueError):
        sub.Subcycle.start(res.genesis("water", 1).original(), 4, 1)


def test_one() -> None:
    for name in ("water", "H0"):
        s = res.genesis(name, 1)
        old = s.original()
        for _ in range(8):
            assert s.energy() == old.energy(old.forces())
            s, old = s.step(), old.step()
            assert s.original() == old


def test_rounding() -> None:
    m = b.MASS[0]
    assert sub.drift(((4 * m, -12 * m, 20 * m),), (0,), 2) == ((0, -2, 2),)
    assert sub.drift(((4 * m + 1, -4 * m - 1, 3 * m),), (0,), 2) == ((1, -1, 0),)
    with pytest.raises(ValueError):
        sub.drift(((2 * m * b.Q, 2 * m, 0),), (0,), 1)


def test_drift_closed_radius() -> None:
    # A free H has R = 2*n*p. Choose p so the rounded shift is exactly ±Q.
    n, box = 2, 7 * b.Q
    unit = n * b.MASS[b.H]
    for sign in (-1, 1):
        x = box - 1 if sign > 0 else 0
        p = sign * unit * b.Q
        initial = b.State(box, (b.H,), ((x, 0, 0),), ((p, 0, 0),))
        start = sub.Subcycle.start(initial, n)
        end = start.step()
        assert end.frame.x == (((x + sign * b.Q) % box, 0, 0),)
        assert end.frame.p == start.frame.p
        assert end.unstep() == start
        # One transverse lattice unit is the smallest excess in squared norm.
        excess = replace(initial, p=((p, unit, 0),))
        with pytest.raises(ValueError, match="excess drift"):
            sub.Subcycle.start(excess, n).step()


def test_bound() -> None:
    assert sub.bound8(-4, ((2, -1, 0),), ((3, 4, 1),), ((5, 1, -3),)) == 25
    for case in ("water", "H0"):
        s = res.genesis(case, 4)
        f = s.frame.forces()
        t, d = s._advance(f)
        g = t.frame.forces()
        assert 8 * b.U * abs(t.energy() - s.energy()) <= sub.bound8(g.potential - f.potential, d, f.kick, g.kick)


def test_audit() -> None:
    s = res.genesis("water", 2)
    e = s.energy()
    assert sub.apply_block(s, 2, e, 1) == s.step().step()
    with pytest.raises(ValueError, match="band"):
        sub.apply_block(s, 1, e, 0)
    with pytest.raises(ValueError, match="band"):
        sub.apply_block(s, 0, e + 1, 0)
    with pytest.raises(ValueError):
        sub.apply_block(s, True, e, 0)
    with pytest.raises(ValueError):
        s.original()
    for k in (0, -1, True, 2**63):
        with pytest.raises(ValueError):
            sub.Subcycle(k, s.frame)


def test_domain() -> None:
    s = res.genesis("H0", 2)
    raw = (0x434D0003).to_bytes(8, "little") + (2).to_bytes(8, "little") + s.frame.root()
    assert s.root() == blake2b(raw, person=b"st-chem-sub", digest_size=32).hexdigest()
    assert s.root() != replace(s, n=4).root()


def test_local_seam() -> None:
    box = 56 * b.Q
    x = ((0, 0, 0), (box - b.Q, 0, 0), (12 * b.Q, 0, 0))
    a = b.State(box, (0, 0, 0), x, (b.ZERO,) * 3)
    c = replace(a, x=x[:2] + ((30 * b.Q, 0, 0),))
    sa, sc = (sub.Subcycle.start(v, 4).step() for v in (a, c))
    assert sa.frame.p[:2] == sc.frame.p[:2]
    assert sa.frame.p[0][0] != 0 and sa.frame.momentum() == b.ZERO
    assert sa.unstep() == sub.Subcycle.start(a, 4)


def test_limits() -> None:
    assert res.within(10, 8, 8, 100, False)
    assert not res.within(11, 0, 8, 100, False)
    assert not res.within(9, -9, 8, 100, False)
    assert res.within(10, -8, 8, 1000000, True)
    assert not res.within(11, 0, 8, 1000000, True)


def test_grid() -> None:
    rows: list[dict[str, Any]] = [
        dict(case=k, n=n, steps=65536 * n, audit=True, band=n == (4 if k == "water" else 8), short=1 / n**2, sync0="1")
        for k, n in res.GRID
    ]
    out = res.resolution(rows)
    assert out["H_median"] == 2 and all(out[k] for k in ("A1", "A2", "A3"))
    rows[0]["band"] = False
    rows[0]["sync0"] = "2"
    assert not res.resolution(rows)["A2"] and not res.resolution(rows)["A3"]
    next(r for r in rows if r["case"] == "H5" and r["n"] == 2)["short"] = 1
    assert not res.resolution(rows)["A1"]
    with pytest.raises(ValueError):
        res.resolution(rows[:-1])


def test_integrals(monkeypatch: pytest.MonkeyPatch) -> None:
    # Unit well on either side of 1.10, analytic spherical volumes.
    import numpy as np

    dv, v = may._mesh()
    assert len(v) == 17000
    fake = np.where(np.arange(len(v)) < 11000, -0.8, -0.4)
    monkeypatch.setattr(may, "_mesh", lambda: (dv, fake))
    i, s, u = may.integrals(1 / sh.ce.KB_EV)
    a = 4 * pi * 1.1**3 / 3
    c = 4 * pi * (1.7**3 - 1.1**3) / 3
    assert i == pytest.approx(a * exp(0.8), rel=1e-8)
    assert s == pytest.approx(-0.5 * c * (exp(0.4) - 1), rel=1e-8)
    assert u == pytest.approx(-0.8 * a * exp(0.8) - 0.4 * c * exp(0.4), rel=1e-8)


def test_marked(monkeypatch: pytest.MonkeyPatch) -> None:
    assert may.pair_factor(2, 10, 5) == pytest.approx(1 / 15)
    assert may.pair_factor(4, 10, 5) == pytest.approx(9 / (10 * 4.75))
    monkeypatch.setattr(may, "integrals", lambda t: (12.0, -2.0, -30.0))
    k = may.pair_factor(128, 30**3, 12 - 4 * pi * 1.1**3 / 3 + 4)
    assert may.composition(30, 10000) == pytest.approx((12 * k, sh.A * 10000 - 30 * k))


def test_support() -> None:
    assert ins.log_background(0) == pytest.approx(189.5 * (log(40) - 1))
    assert ins.weight(50, 51, 3, 10) == pytest.approx(2 * (51 / 50) ** 189.5 / 31)
    assert ins.weight(40, 0, 3, 10) == 0
    assert ins.weight(-1, 1, 0, 1) > 0


def test_insert() -> None:
    gas = ins.Box(38, True, False)
    assert len(gas.x) == 127
    x, y, z = gas.x[0]
    assert gas.tag_factor == pytest.approx((38 * b.Q) ** 3 / (127 * (2 * gas.w + 1) ** 3))
    assert gas.factor == pytest.approx(gas.tag_factor * 127 / 126)
    for offset, expected in ((0.74, 0), (1.099, 0), (1.101, 1), (1.44, 1), (1.71, 2)):
        p = (x + round(offset * b.Q), y, z)
        cat, w = gas.insert(p)
        assert cat == expected
        pe = b.potential((0,) * 128, b.neighbours(gas.box, (*gas.x, p)))
        exp_w = 2 * (1 - pe / (40 * b.U)) ** 189.5 / (1 + int(offset < 1.7) * gas.tag_factor)
        assert w == pytest.approx(exp_w, rel=1e-11)
        assert not gas.adj[127] and gas.pe == 0
    assert gas.insert((x + b.Q, y + b.Q, z + b.Q)) == pytest.approx((2, 2 / (1 + gas.tag_factor)))
    gas.audit()


def test_component() -> None:
    gas = ins.Box(30, True, True)
    x, y, z = gas.x[0]
    # One tagged bond, but a second bond at the central atom.
    # The far H is still in the shell at 0.950 + 0.74144, outside at 0.970 + 0.74144.
    for offset, expected in ((0.95, 1), (0.97, 2)):
        p = (x - round(offset * b.Q), y, z)
        cat, _ = gas.insert(p)
        assert cat == expected
    assert not gas.adj[127]
    gas.audit()


def test_move() -> None:
    gas = ins.Box(80, True, True)
    rng = Random(45129)
    count = sum(gas.background_move(rng) for _ in range(96))
    assert 0 < count < 96
    gas.audit()
    gas.pe += 1
    with pytest.raises(ArithmeticError):
        gas.audit()
    with pytest.raises(ValueError):
        ins.Box(38, False, True).insert(b.ZERO)


def test_pooled() -> None:
    rows = [dict(halves=[[x, 1, 2], [x, 1, 2]], acceptance=0.5) for x in (1, 2, 3, 4)]
    s = ins.stats(rows, 0)
    assert s["n"] == pytest.approx(64 * 10 / 22)
    assert s["sector_share"] == pytest.approx([10 / 22, 4 / 22, 8 / 22])
    vals = [64 * (10 - i) / (19 - i) for i in (1, 2, 3, 4)]
    assert s["se"] == pytest.approx(sqrt(3 * sum((v - mean(vals)) ** 2 for v in vals) / 4))
    assert ins.correction(30, 32, 400) == pytest.approx(30**3 / (127 * 400))
    with pytest.raises(ValueError):
        ins.summarize([], 1)


def test_decisions() -> None:
    p = {str(l): dict(n=20.0, se=0.1, starts=[20.0, 20.0], halves=[20.0, 20.0]) for l in ins.BOXES}
    controls = {l: dict(ideal_n=20.0, mayer_n=20.0) for l in p}
    o = {l: dict(x, n=19.52) for l, x in p.items()}
    out = ins.compare(p, o, controls)
    assert out["B1"] and out["B2"]
    assert out["boxes"]["38"]["bound"] == pytest.approx(3.5 * sqrt(0.02) / 20)
    o["48"].update(n=19.49, starts=[18.0, 20.0])
    out = ins.compare(p, o, controls)
    assert not out["B1"] and not out["B2"]
    assert not ins.quality(dict(p["30"], se=0.201), 20)
