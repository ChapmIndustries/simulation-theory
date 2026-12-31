"""Integer and native checks for the explicit Ar experiment and shared paths."""

from dataclasses import replace
from fractions import Fraction
from random import Random

import pytest

from experiments import reactive_md_rm15 as rm
from experiments import rm20
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import argon as ar

Q = b.Q


def test_elastic_pair() -> None:
    # Frame.forces uses i < a. Check the pair API also at the final Ar index.
    for i, twice in enumerate((6, 7, 7, 8, 8, 8, 8)):
        r = twice*Q//2
        assert ar.repulsion(i, 0) == 16*b.U
        assert ar.repulsion(i, (r//2)**2) == 81*b.U//16
        assert ar.repulsion(i, r*r) == ar.repulsion(i, (r+1)**2) == 0
        assert ar.near(i, (r+1, 0, 0)) and not ar.near(i, (r+2, 0, 0))
        assert all(ar.repulsion(i, (u*Q//8)**2) >= ar.repulsion(i, ((u+1)*Q//8)**2) for u in range(32))


def fixture() -> ar.Frame:
    # H at the seam, O2 isolated. A second, Ar–Ar collision is independent.
    xyz = ((1, 0, 0), (10, 10, 10), (10, 11, 10), (31, 0, 0), (0, 20, 16), (3, 20, 16), (17, 0, 1))
    return ar.Frame(32*Q, tuple((x*Q, y*Q, z*Q) for x, y, z in xyz), (b.ZERO,)*7)


def test_impulse() -> None:
    f = fixture()
    a = f.forces()
    assert f.species == (0, 1, 1, 2, 2, 2, 2)
    assert ar.MASSES == (1032, 16383, 16383, 40907, 40907, 40907, 40907)
    assert a.bonds == f.reactive().bonds
    assert a.kick[0][0] == ar.repulsion(0, (2*Q-1)**2)-ar.repulsion(0, (2*Q+1)**2) > 0
    assert a.kick[4][0] < 0 and a.kick[4][0] == -a.kick[5][0]
    assert a.kick[3][0] == -a.kick[0][0] and a.kick[-1] == b.ZERO
    assert not f.clear()
    assert a.potential == f.reactive().potential + ar.repulsion(0, 4*Q**2) + ar.repulsion(4, 9*Q**2)
    assert all(sum(row)==0 for row in zip(*a.kick, strict=True))
    assert ar.delta((0,0,0), (31*Q,0,0), 32*Q) == (Q,0,0)
    assert ar.shifts(sub.scale(a.kick, 2))[3][0] == b.nearest(2*a.kick[3][0], 128*40907)
    end = f.step()
    assert end.p == sub.scale(a.kick, 2)
    assert end.x[3][0] == f.x[3][0] + b.nearest(end.p[3][0], 128*40907)
    assert end.momentum() == b.ZERO and end.undo() == f
    assert end.root() != f.root()


def test_energy() -> None:
    f = fixture()
    # Boost the entire system and check that only translation changes.
    boost = tuple((m*Q, 0, 0) for m in ar.MASSES)
    g = replace(f, p=boost)
    assert g.internal() == f.internal()
    assert g.energy()-f.energy() == Fraction(sum(ar.MASSES)*Q**2, 1024*b.U)
    assert g.root() != f.root()
    assert replace(g, tick=1).root() != g.root()
    with pytest.raises(ValueError):
        replace(f, box=10*Q)
    with pytest.raises(ValueError):
        replace(f, p=((True,0,0), *f.p[1:]))
    with pytest.raises(ValueError):
        replace(f, x=f.x[:3])
    with pytest.raises(ValueError):
        f.undo()


def test_preparation() -> None:
    assert ar.CASE == 5
    seed = 12500021
    roots = (
        "094af8d940b7668b496aabacdb545b332f1c2613bd2ecaa6603522fad1c34563",
        "687eed33fa0cd1aefea4de3c073d5133781d2b5169b7b0a04a3890dc0bf71616",
        "3809cc0c7f115358d1a2cf2de01f2e33a0b0c7da431740a69119748bf9181163",
    )
    for side, root in zip((32,20,14), roots, strict=True):
        f, impact, e = qct.sample_argon(5, 1500, seed, side)
        bare, b0, e0 = qct.sample(9, 2, 1500, seed, 2.9)
        assert (impact, e) == (b0, e0)
        assert f.root() == root and f.momentum() == b.ZERO and f.clear()
        assert all(p != b.ZERO for p in f.p[3:])
        assert f.box == side*Q and f.step().undo() == f
        assert all(not ar.near(i, ar.delta(f.x[i], f.x[j], f.box)) for j in range(3,7) for i in range(j))
        assert f.forces().potential == rm.force(9, bare).potential
    for c, length in ((2, 14), (5, 8)):
        with pytest.raises(ValueError):
            qct.sample_argon(c, 1500, seed, length)


def test_decision() -> None:
    w = rm.WAIT
    h = rm20.HORIZON
    assert (h-1)*qct.DT < 500 <= h*qct.DT
    assert rm20.CAP*qct.DT <= 3000 < (rm20.CAP+1)*qct.DT
    edge = Fraction(-5127,1000)
    inside = edge - Fraction(1,b.U)
    assert rm20.stable(1,w,0,True,inside)
    assert not rm20.stable(1,w,0,True,edge)
    assert not rm20.stable(1,w,0,True,Fraction(-5))
    assert not rm20.stable(0,w,0,True,inside)
    assert not rm20.stable(1,w-1,0,True,inside)
    assert not rm20.stable(1,w,-1,True,inside)
    assert not rm20.stable(1,w,0,False,inside)


def test_native_argon() -> None:
    pytest.importorskip("experiments._qct")
    f = fixture()
    assert rm20.propagate(f, -1) == f.forces().kick
    x, p = rm20.propagate(f, 16)[-2:]
    for _ in range(16):
        f = f.step()
    assert (f.x, f.p) == (x,p)
    rng = Random(11205)
    for n in range(60):
        box = ar.SIDES[n%3]*Q
        coords = tuple(sub.vector(*(rng.randrange(box) for _ in range(3))) for _ in range(7))
        s = ar.Frame(box, coords, (b.ZERO,)*7)
        assert rm20.propagate(s, -1) == s.forces().kick
    f, *_ = qct.sample_argon(5,1500,77,14)
    end = rm20.propagate(f, 3200)
    at = ar.Frame(f.box, end[-2], end[-1], 3200)
    assert rm20.propagate(at, -1) == at.forces().kick
    assert rm20.propagate(at, 1)[-2:] == (at.step().x, at.step().p)


def test_native_observer() -> None:
    native = pytest.importorskip("experiments._qct")
    # Compact HOO at contact, no Ar interaction. At 3 fine steps
    # elapsed, formation counted but no stabilization is possible.
    s = fixture()
    x = ((9*Q,10*Q,10*Q), *s.x[1:])
    obs = native.argon(5,s.box,x,s.p,0,3,100)
    assert obs[:5] == (3,0,-1,3,1)
    x = (*x[:3],(7*Q,10*Q,10*Q),*x[4:])
    assert native.argon(5,s.box,x,s.p,0,3,100)[:5] == (3,0,0,3,1)
    assert native.argon(5,s.box,s.x,s.p,0,3,100)[:5] == (0,-1,-1,0,0)
    with pytest.raises(ValueError):
        native.argon(2,s.box,x,s.p,0,3,100)


def test_identity() -> None:
    pytest.importorskip("experiments._qct")
    for c in range(4):
        for i in (0, 123, 555):
            s = rm.launch(9, c, 1500, i)[0]
            for law in (12, 13):
                assert s == rm.launch(law, c, 1500, i)[0]
                assert rm.advance(9, c, s, 256) == rm.advance(law, c, s, 256)
                assert rm.force(9, s) == rm.force(law, s)
    for law in (12, 13):
        assert rm.launch(law, 4, 1500, 120) == rm.launch(9, 4, 1500, 120)


def test_paired_dispatch_and_start_hashes() -> None:
    """Both the YA pair and the YB shortcut keep their own law IDs."""
    pytest.importorskip("experiments._qct")
    # A short flyby. The shared rows must agree with direct integrations.
    c, t, i = 4, 1500, 1
    job = (911, c, t, i, 1)
    tagged = rm.batch(job, start_digest=True)[1]
    plain = rm.batch(job)[1]
    assert len(tagged) == len(plain) == 2
    for code, row, original in zip((9, 11), tagged, plain, strict=True):
        assert row[0] == code and len(row) == len(rm.WITH_DIGEST)
        assert row[:-1] == original
        assert row[-1] == rm.initial_state(rm.launch(code, c, t, i)[0])[0]
    assert tagged[0][-1] == tagged[1][-1]
    assert rm20.paired(i) == [rm.one(code, c, t, i) for code in (9, 12, 13)]
