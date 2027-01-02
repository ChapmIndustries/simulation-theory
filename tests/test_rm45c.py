"""Resistive boundary, signed work, surface charge and angle checks."""

from csv import DictReader
from fractions import Fraction as F
from math import isclose

import pytest

from experiments import rm39_capture as r


def test_resistive_sign_and_rounding() -> None:
    r.verify_45c()
    for e in range(-30, 31):
        for v in range(-30, 31):
            j = r.surface_current(e, v)
            assert j == round(F(4*(2*e+v), 19))
            assert j*(2*e+v-j) >= 0
            assert j == -r.surface_current(-e, -v)
    p = r.Resistive()
    p.book(r.Wall(2, -7, 3, -8, 0))
    assert p.sink[-1] == -5*r.UNIT
    with pytest.raises(ValueError, match="passivity"):
        p.book(r.Wall(-1, 9, 0, 0, 0))
    with pytest.raises(ValueError, match="charge"):
        p.book(r.Wall(1, 0, 0, 0, 1))
    assert len(p.ledger) == 2


def test_line_reduction_and_surface_nodes() -> None:
    n = 18
    a = r.EMState.vacuum(n, n)
    e = [13*i-127 for i in range(n)]
    b = [(i+3)**2 for i in range(n-1)]+[0]
    a.ex, a.bz = [[v]*n for v in e], [[v]*(n-1)+[0] for v in b]
    new = a.step()
    p = r.Resistive()
    p.start(r.Mesh(n, 2))
    jx = [[0]*n for _ in range(n)]
    jy = [[0]*n for _ in range(n)]
    p.terminate(a, new, r.EMState.vacuum(n, n), jx, jy)
    x, z = r.resistive_line(e, b)
    assert x == [row[n//2] for row in new.ex]
    assert z == [row[n//2] for row in new.bz]
    assert p.ledger[-1].heat == sum(jx[j][i]*(a.ex[j][i]+new.ex[j][i])
                                    + jy[j][i]*(a.ey[j][i]+new.ey[j][i]) for i in range(n) for j in range(n))
    assert all(not row[-1] for row in jx) and not any(jy[-1])
    assert any(p.wall) and not sum(p.wall)
    assert new.gauss_residuals() == a.gauss_residuals()
    assert not any(jx[n//2]) and not any(row[n//2] for row in jy)
    with pytest.raises(ValueError, match="cut"):
        r.resistive_line(e, b[:-1]+[1])


def test_scalar_load_ledger() -> None:
    box, p = r.Mesh(24, 2), r.Resistive()
    data = r.capture(box, r.LOW, True, probe=p, limit=40)
    assert r.sha256(r.trace(data)).hexdigest() == "05ea7b857e20e3cc9d2e1b7fc2fd554503ee7d123c88bb159d4b82ce0eee6735"
    assert len(data) == len(p.ledger) == len(p.sink) == 41
    assert p.ledger[-1].heat > 0 and p.ledger[-1].reference != 0
    assert any(w.sx for w in p.ledger) and any(w.sy for w in p.ledger)
    assert sum(p.wall) == 0 and any(p.wall)
    assert all(a.heat <= b.heat for a, b in zip(p.ledger, p.ledger[1:]))
    for w, loss in zip(p.ledger, p.sink, strict=True):
        assert loss == r.UNIT*(w.heat+w.reference) and not w.net_charge


def test_linear_band_and_diagonal_launch() -> None:
    e, b = r.diagonal_train()
    assert len(e) == len(b) == 256 and sum(b) == 0
    assert sum(i*j for i, j in zip(e, b, strict=True)) > 0
    assert isclose(r.reflectance(1e-8, 0), 1/961, rel_tol=1e-12)
    for angle, limit in ((0, F(1, 50)), (45, F(1, 20))):
        mean, weight, peak = r.spectrum_45c(512, angle)
        assert 0.999 < weight <= 1
        assert 0 < mean < peak <= r.band_bound(angle) <= limit
        assert r.spectrum_45c(512, angle, 128)[0] > limit
    with pytest.raises(ValueError, match="incident"):
        r.reflectance(0.3, 90)


def test_published_resistive_cases() -> None:
    with r.PLAN.with_name("2027-01-02_rm45c_cases.tsv").open(encoding="ascii") as stream:
        cases = list(DictReader(stream, delimiter="\t"))
    assert [int(z["n"]) for z in cases] == list(r.BOXES)
    for z in cases:
        assert z["last"] == "4000" and z["net_wall_q"] == "0"
        assert z["T"] == "293" and z["capture720"] == "capture"
        assert F(z["heat_meV"]) > 0 and F(z["peak_closed_meV"]) <= F(1, 100)
        assert z["first_cross"] == "-1" and z["late_outer"] != "-" and z["pass"] == "1"
        assert all(len(z[key+"_sha256"]) == 64 for key in ("trace", "diagnostics", "accounts", "motion", "wall"))
