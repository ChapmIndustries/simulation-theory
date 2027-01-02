"""Boundary decisions and sparse xyz receipts, with no accelerator."""

from fractions import Fraction as F

import pytest

from experiments import rm53
from simtheory.contracts import chemistry_em_3d as law
from simtheory.contracts import reactive_bend as md


def test_dynamical_capture() -> None:
    r = [16, 8, 3, 3, 5, 7, 7, 6, 3] + [4] * 712
    bonds = [v <= 3 for v in r]
    event = rm53.classify(r, bonds, 9)
    assert event == rm53.Outcome("C", 2, [3, 8], [6], -1, 720)
    assert event.event() == 6
    assert rm53.classify(r[:-1], bonds[:-1], 9).label == "other"
    assert rm53.classify(r, [False] * 721, 9).label == "other"
    r[-1] = 9
    late = rm53.classify(r, bonds, 9)
    assert late.label == "E" and late.cross == 720 and late.event() == 6
    r[4:7] = [9, 16, 18]
    early = rm53.classify(r, bonds, 9)
    assert early.label == "E" and early.cross == early.event() == 4 and early.end == 5


def test_nonmonotone_or_open_boundary_fails() -> None:
    assert rm53.bracket(list("CCEEEEE")) == (60, 85)
    for labels in ("CECEEEE", "CCCCCCC", "EEEEEEE", "CC?EEEE", "CCEE"):
        assert rm53.bracket(list(labels)) is None


def test_xyz_packet() -> None:
    frame = rm53.pair(16, (1 << 39, -(1 << 35), 1 << 36))
    nxt, _, _ = law.subcycle(frame, (md.ZERO, md.ZERO))
    links = law.current(frame, nxt, rm53.LABELS)
    pkt = rm53.packet(frame, nxt, links)
    assert all(any(pkt[i : i + 8]) for i in (8, 16, 24))
    assert sum(pkt[:8]) == 0
    with pytest.raises(ValueError, match="continuity"):
        rm53.packet(frame, nxt, {})
    with pytest.raises(ValueError, match="outgoing"):
        rm53.packet(frame, nxt, {(2, 8, 8, 9): 1})
    with pytest.raises(ValueError, match="central"):
        rm53.packet(frame, nxt, {(1, 6, 8, 8): 1})


def test_launch_grid() -> None:
    k, top = F(12, 100), F(-23017, 10000)
    for h, e in rm53.grid(128):
        f = rm53.launch(128, k, top, h, e)
        px, py, pz = f.p[0]
        assert px > 0 and f.momentum() == md.ZERO
        assert (py < 0) == ("Y" in h) and (pz < 0) == ("Z" in h)
        kinetic = F(md.dot(f.p[0], f.p[0]), 2 * md.MASS[0] * md.U * 64**2)
        assert abs(kinetic + rm53.quiet(k, rm53.START) - top - F(e, 10**6)) <= F(1, 10**9)
