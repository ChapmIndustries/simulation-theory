"""Native-free checks of the charged 3D law and its rejection paths."""

from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from random import Random

import pytest

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import chemistry_em_3d as law
from simtheory.contracts import reactive_bend as md
from simtheory.contracts.lattice_em_3d import EMState3D

A, D, R = ce.A, ce.D, ce.R
BAND = F(1, 10)
LABELS = (1, -1)


def vertical() -> tuple[md.State, EMState3D]:
    frame = md.State(4 * A, (0, 1), ((A // 2, A // 2, A // 2), (A // 2, A // 2, 3 * A // 2)), (md.ZERO,) * 2)
    em = EMState3D.vacuum(4, 4, 4)
    for i, j, k in product(range(2), repeat=3):
        em.ez[k][j][i] = em.pos[k][j][i] = em.neg[k + 1][j][i] = R // 8
    return frame, em


def test_vertical() -> None:
    frame, em = vertical()
    s = law.CHEMISTRY_EM_3D.State(frame, LABELS, em, BAND)
    assert law.CHEMISTRY_EM_3D.RULESET == 0x454D000A
    assert s.energy.field == s.energy.total == F(49, 16)
    assert s.electric == ((0, 0, 7 << 25), (0, 0, -(7 << 25)))
    nxt, work = s.step()
    assert nxt.frame.p == s.electric
    assert nxt.frame.x[0][2] == A // 2 + round(F(7 << 25, 1032))
    assert nxt.frame.x[1][2] == 3 * A // 2 + round(F(-(7 << 25), 16383))
    assert nxt.em.bx[0][1][0] == R // 32
    assert nxt.em.by[0][0][1] == -R // 32
    assert nxt.energy.field - s.energy.field == work.rounding - work.delivered
    assert nxt.energy.kinetic == work.electric > 0 and work.chemical == 0
    assert nxt.energy.total - s.reference == work.mismatch + work.rounding


def test_split_and_gather() -> None:
    assert law._split(1, A // 2) == ((0, 1), (1, 0))
    assert law._split(3, A // 2) == ((0, 1), (1, 2))
    assert law._split(-3, A // 2) == ((0, -1), (1, -2))
    p = (A // 4, A // 2, 3 * A // 4)
    f = md.State(4 * A, (0,), (p,), (md.ZERO,))
    em = EMState3D.vacuum(4, 4, 4)
    em.ex[1][1][0] = em.ey[1][0][0] = em.ez[0][0][1] = R
    assert law.electric(em, f, (1,)) == ((ce.IMPULSE * 3 // 8, ce.IMPULSE * 9 // 16, ce.IMPULSE // 8),)
    assert dict(law.cloud(p, 4))[0, 1, 1] == 9 * R // 32
    assert law.corrected(((1, 3, -3),), ((0, 0, 0),)) == ((0, 2, -2),)


def test_seams() -> None:
    rng = Random(5001)
    n = 5
    for _ in range(72):
        start = tuple((rng.choice((0, A)) + rng.randrange(-md.Q // 8, md.Q // 8)) % (n * A) for _ in range(3))
        end = tuple((p + rng.randrange(-md.Q // 3, md.Q // 3)) % (n * A) for p in start)
        f = md.State(n * A, (0,), ((start[0], start[1], start[2]),), (md.ZERO,))
        g = replace(f, x=((end[0], end[1], end[2]),))
        j = law.current(f, g, (1,))
        assert law.current(g, f, (1,)) == {k: -v for k, v in j.items()} == law.current(f, g, (-1,))
        assert not law.current(f, g, (0,))
        before, after = law.deposit(f, (1,))[0], law.deposit(g, (1,))[0]
        assert sum(sum(row) for plane in before for row in plane) == R
        for x, y, z in product(range(n), repeat=3):
            div = (
                j.get((0, x, y, z), 0)
                - j.get((0, (x - 1) % n, y, z), 0)
                + j.get((1, x, y, z), 0)
                - j.get((1, x, (y - 1) % n, z), 0)
                + j.get((2, x, y, z), 0)
                - j.get((2, x, y, (z - 1) % n), 0)
            )
            assert after[z][y][x] - before[z][y][x] == -div
        planar = ce.current(f, g, (1,))
        for a, x, y in product(range(2), range(n), range(n)):
            assert sum(j.get((a, x, y, z), 0) for z in range(n)) == planar[a][y][x]


@pytest.mark.parametrize("steps", [1, 32])
def test_receipts(steps: int) -> None:
    frame, em = vertical()
    # Charge-free transverse perturbation, asymmetric B including nonzero div B.
    for z, y, x in product(range(4), repeat=3):
        em.ex[z][y][x] += R // 32 + z + 3 * y
        em.ey[z][y][x] -= R // 64 + x * z
    em.by[1][0][0] = R // 37
    em.bz[0][1][0] = -R // 73
    s = law.State(frame, LABELS, em, BAND, steps=steps)
    for _ in range(4):
        nxt, w = s.step()
        assert nxt.support != md.ZERO and nxt.momentum == s.momentum
        assert nxt.energy.field - s.energy.field == w.rounding - w.delivered
        assert nxt.energy.kinetic - s.energy.kinetic == w.electric + w.chemical
        assert nxt.frame.x[0] != frame.x[0]
        if not s.frame.tick:
            assert nxt.frame.x[0][2] > frame.x[0][2] and nxt.frame.x[1][2] < frame.x[1][2]
        assert nxt.em.token_totals() == (R, R)
        assert not any(any(row) for plane in nxt.em.gauss_residuals() for row in plane)
        assert nxt == law.State(
            nxt.frame, LABELS, nxt.em, BAND, reference=s.reference, support=nxt.support, steps=steps
        )
        s = nxt


def test_paired_chemistry() -> None:
    pos = ((A // 2,) * 3, (A // 2 + md.Q, A // 2, A // 2))
    f = md.State(4 * A, (0, 0), pos, (md.ZERO,) * 2)
    s = law.State(f, (0, 0), EMState3D.vacuum(4, 4, 4), BAND, steps=32)
    nxt, w = s.step()
    assert s.chemical.bonds and w.chemical == nxt.energy.kinetic > 0
    assert w.electric == w.delivered == w.rounding == 0
    assert nxt.energy.potential < s.energy.potential
    assert nxt.frame.momentum() == md.ZERO


def test_snapshot() -> None:
    f, em = vertical()
    s = law.State(f, LABELS, em, BAND)
    original = s.root()
    assert len(original) == 64 and original != law.State(f, LABELS, em, BAND, steps=32).root()
    assert original != law.State(f, LABELS, em, BAND / 2).root()
    em.ez[0][0][0] += 1
    s.em.ez[0][0][0] -= 1
    assert original == s.root() and s.em.ez[0][0][0] == R // 8
    with pytest.raises(ValueError, match="Gauss"):
        law.State(f, LABELS, em, BAND)


def test_guards() -> None:
    f, em = vertical()
    for labels in ((True, -1), (2, -2), (0, -1), (1,)):
        with pytest.raises(ValueError, match="label"):
            law.State(f, labels, em, BAND)
    for steps in (True, 16, 64):
        with pytest.raises(ValueError, match="schedule"):
            law.State(f, LABELS, em, BAND, steps=steps)
    with pytest.raises(TypeError):
        law.State(f, LABELS, None, BAND)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="geometry"):
        law.State(replace(f, tick=1), LABELS, em, BAND)
    with pytest.raises(ValueError, match="genesis"):
        law.State(f, LABELS, em, BAND, reference=F(0))
    with pytest.raises(TypeError, match="support"):
        law.State(f, LABELS, em, BAND, support=(0, 0, True))
    with pytest.raises(ValueError, match="band"):
        law.State(f, LABELS, em, F(11, 100))
    with pytest.raises(ValueError, match="binding"):
        law.State(f, (-1, 1), em, BAND)
    with pytest.raises(ValueError, match="endpoint"):
        law.current(f, replace(f, x=tuple(reversed(f.x))), LABELS)
    with pytest.raises(ValueError, match="microdrift"):
        law.subcycle(f, ((0, 0, 1 << 60), md.ZERO))
    frozen = law.State(f, LABELS, em, F())
    with pytest.raises(ValueError, match="energy band"):
        frozen.step()
    assert frozen.em == em


def test_fail_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    f, em = vertical()
    s = law.State(f, LABELS, em, BAND)
    with monkeypatch.context() as m:
        m.setattr(law, "current", lambda *args: {})
        with pytest.raises(ValueError, match="continuity"):
            s.step()
    for support, w in (((1, 0, 0), F(0)), (md.ZERO, F(1))):
        with monkeypatch.context() as m:

            def broken(*args: object, v: law.Vec = support, work: F = w) -> tuple[law.Vec, F, F]:
                return v, work, F()

            m.setattr(law, "_receipt", broken)
            with pytest.raises(ValueError, match="momentum" if support != md.ZERO else "work"):
                s.step()


def test_predictor() -> None:
    frame, em = vertical()
    for z, p in enumerate(em.ex):
        for j, row in enumerate(p):
            for i in range(len(row)):
                row[i] = (j + 1 + z) * R // 10
    s = law.State(frame, LABELS, em, BAND, steps=32)
    trial, _, _ = law.subcycle(frame, s.electric)
    pred, _ = law.advance(em, frame, trial, LABELS)
    k = law.corrected(s.electric, law.electric(pred, frame, LABELS))
    other = law.corrected(s.electric, law.electric(pred, trial, LABELS))
    assert k != s.electric and k != other
    end, we, wm = law.subcycle(frame, k)
    nxt, w = s.step()
    assert nxt.frame == end and (we, wm) == (w.electric, w.chemical)


def test_column(monkeypatch: pytest.MonkeyPatch) -> None:
    f, _ = vertical()
    p, q = f.x
    g = replace(f, x=((p[0] + 512, p[1], p[2]), q))
    monkeypatch.setattr(ce, "_legs", lambda *args: ())
    with pytest.raises(ValueError, match="column"):
        law.current(f, g, LABELS)


def test_rejects_edge_curl_field() -> None:
    frame, em = vertical()
    em = replace(em, ruleset=0x454D0009)
    with pytest.raises(ValueError, match="LatticeEM3D v0.1 field only"):
        law.CHEMISTRY_EM_3D.State(frame, LABELS, em, BAND)
