"""RM-20. Anchor calibration, independent derivatives and paired kernel checks."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from itertools import permutations
from math import isqrt
from random import Random
from typing import Any

import pytest

from experiments import reactive_md_rm15 as rm
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import ho2oh as h

Q, U = b.Q, b.U
LAW = md.HO2OH_SADDLE


def _anchor(ts: bool) -> b.State:
    return _geometry(117000, 130000, 130000) if ts else _geometry(96966, 180000, 133100)


def _geometry(x: int, y: int, z: int) -> b.State:
    """Source order Oa,Hs,Ht,Od,Ob. Length inputs in 1e-5 Å."""

    def length(n: int) -> int:
        return b.nearest(n * Q, 100000)

    def bent(n: int) -> tuple[int, int]:
        return b.nearest(250380004 * n * Q, 10**14), b.nearest(isqrt((10**18 - 250380004**2) * (n * Q) ** 2), 10**14)

    u, v = bent(96966)
    l, r = bent(z)
    points = ((length(y), 0, 0), (length(y) + u, -v, 0), b.ZERO, (-length(x), 0, 0), (-length(x) - l, r, 0))
    m = qct.BOX // 2
    return b.State(qct.BOX, qct.SP[4], tuple((m + a, m + c, m + d) for a, c, d in points), (b.ZERO,) * 5)


def scan() -> None:
    """Descriptive, unrelaxed straight-line cut. No rate or model selection."""
    for i in range(11):
        frame = _geometry(96966 + b.nearest(20034 * i, 10), 180000 - 5000 * i, 133100 - 310 * i)
        base = md.TRANSFER.forces(frame)
        well = h.forces(frame, well_only=True)
        full = LAW.forces(frame)
        rel = [format(f.potential / U + 11.611, ".8f") for f in (base, well, full)]
        print(i / 10, *rel, max(abs(k) for row in full.kick for k in row))


def _off_axis() -> b.State:
    st = _anchor(True)
    shifts = ((Q // 11, 0, Q // 9), (Q // 8, -Q // 7, 0), (0, Q // 7, 0),
              (-Q // 17, 0, 0), (-Q // 8, Q // 4, Q // 9))
    return replace(st, x=b.plus(st.x, shifts))


def test_anchors() -> None:
    # Two diagonal equations. Each basis function is unity at its centre
    # and zero at the other (q separation > halfwidth).
    for ts, target, amplitude in [(False, -1186510, h.RC), (True, -1167388, h.TS)]:
        frame = _anchor(ts)
        old = md.TRANSFER.forces(frame).potential
        desired = b.nearest(target * U, 100000)
        assert desired - old == amplitude
        assert LAW.forces(frame).potential == desired
        assert h.forces(frame, well_only=True).potential == (old if ts else desired)
    # A signed residual through an energy anchor need not be stationary.
    assert max(abs(c) for d in LAW.forces(_anchor(True)).kick for c in d) > 10**7


def test_derivative() -> None:
    st = _off_axis()
    result = LAW.forces(st)
    graph = LAW.graph(st)
    assert result.potential == LAW.potential(st.species, graph) != md.TRANSFER.forces(st).potential
    kicks = [[0, 0, 0] for _ in st.x]
    for (i, j), vector in graph.items():
        for axis in range(3):
            diff = 0
            for sign in (-1, 1):
                d = list(vector)
                d[axis] += sign
                changed = {**graph, (i, j): (d[0], d[1], d[2])}
                diff -= sign * LAW.potential(st.species, changed)
            kicks[i][axis] += diff
            kicks[j][axis] -= diff
    assert result.kick == tuple(tuple(k) for k in kicks)
    assert all(sum(axis) == 0 for axis in zip(*result.kick, strict=True))


def test_symmetries() -> None:
    st = _off_axis()
    f = LAW.forces(st)
    for ids in permutations(range(5)):
        trial = replace(st, species=tuple(st.species[i] for i in ids), x=tuple(st.x[i] for i in ids))
        g = LAW.forces(trial)
        assert g.potential == f.potential
        assert g.kick == tuple(f.kick[i] for i in ids)
    # Put Ht at a periodic corner and place the other arms across the seam.
    corner = tuple(((x + st.box // 2) % st.box, (y + st.box // 2) % st.box, (z + st.box // 2) % st.box)
                   for x, y, z in st.x)
    assert LAW.forces(replace(st, x=corner)) == f
    # Two equivalent spectator atoms both contribute. Test the residual
    # separately because TRANSFER has its own coordination terms.
    x, y, z = st.x[1]
    pair = replace(st, x=(*st.x, (x, y, z + Q // 5)), species=(*st.species, b.H), p=(*st.p, b.ZERO))
    extra = _residual(pair)
    alternate = replace(st, x=(st.x[0], pair.x[-1], *st.x[2:]))
    assert extra == _residual(st) + _residual(alternate)


def _residual(st: b.State) -> int:
    return LAW.forces(st).potential - md.TRANSFER.forces(st).potential


def test_endpoints() -> None:
    st = _anchor(False)
    shifts = ((6 * Q, 0, 0),) * 2 + (b.ZERO,) * 3
    reactants = replace(st, x=b.plus(st.x, shifts))
    oa, hs, _, od, _ = reactants.x
    ht = (oa[0] - b.nearest(96966 * Q, 100000), oa[1], oa[2])
    ob = (od[0] - b.nearest(120752 * Q, 100000), od[1], od[2])
    products = replace(st, x=(oa, hs, ht, od, ob))
    for end, milli in ((reactants, -11611), (products, -14630)):
        assert LAW.forces(end) == md.TRANSFER.forces(end)
        assert abs(LAW.forces(end).potential - b.nearest(milli * U, 1000)) <= 4
    for c in range(4):
        launch, *_ = qct.sample(9, c, 1500, 100 + c, qct.RADIUS[c])
        assert LAW.forces(launch) == md.TRANSFER.forces(launch)


def test_halo() -> None:
    st = _anchor(False)
    m = st.box // 2
    for step in (-1, 0, 1, 2):
        distance = 245 * Q // 100 + step
        p = ((m + distance, m, m), *st.x[1:])
        assert ((0, 2) in LAW.graph(replace(st, x=p))) == (step <= 1)
    # Capture exists outside the old 2 Å lookup.
    shifts = ((Q // 4, 0, 0),) * 2 + (b.ZERO,) * 3
    long = replace(st, x=b.plus(st.x, shifts))
    assert (0, 2) not in b.neighbours(st.box, long.x)
    assert _residual(long) < 0
    assert LAW.forces(long).potential == LAW.potential(st.species, LAW.graph(long))
    with pytest.raises(ValueError):
        LAW.forces(b.State(11 * Q, (0,), (b.ZERO,), (b.ZERO,)))


def test_oblique_halo_boundary() -> None:
    # An axial step skips the thin shell between +100 and +101.
    st = _anchor(False)
    m = st.box // 2
    limit = 245 * Q + 100
    x = limit // 100
    y = isqrt(limit**2 // 10000 - x*x)
    assert 10000 * (x*x + y*y) <= limit**2 < 10000 * (x*x + (y+1)**2) <= (limit+1)**2
    for dy in (y, y+1):
        trial = replace(st, x=((m+x, m+dy, m), *st.x[1:]))
        assert ((0, 2) in LAW.graph(trial)) == (dy == y)


def test_spectator_falloff() -> None:
    # Stretch Oa-Hs along its original direction. Keep the reactive arms fixed.
    st = _anchor(False)
    oa, hs = st.x[:2]
    for p, q, inside in ((7, 5, True), (3, 2, False)):
        dx, dy = ((hs[j] - oa[j]) * p // q for j in range(2))
        distance2 = 10000 * (dx*dx + dy*dy)
        assert (110*Q)**2 < distance2 < (146*Q)**2
        assert (distance2 < (145*Q)**2) == inside
        moved = (oa[0]+dx, oa[1]+dy, oa[2])
        residual = _residual(replace(st, x=(oa, moved, *st.x[2:])))
        if inside:
            assert h.RC < residual < 0
        else:
            assert residual == 0


def test_single_term_quantization() -> None:
    # Independently orient Ht->Od, Ht->Oa, Od->Ob, Oa->Hs in the anchor.
    def arms(ts: bool) -> list[b.Vector]:
        xyz = _anchor(ts).x
        return [sub.vector(*(xyz[j][k] - xyz[i][k] for k in range(3)))
                for i, j in ((2, 3), (2, 0), (3, 4), (0, 1))]

    rc = arms(False)
    assert h._term(rc, False) == -146478677160299907
    # Angular rejection reaches final rounding. The other two zeros exercise
    # the radial and well-only early returns respectively.
    assert h._term([(-rc[0][0], 0, 0), *rc[1:]], False) == 0
    assert h._term([*rc[:3], b.ZERO], False) == 0
    assert h._term(arms(True), True) == 0


def test_ledger() -> None:
    frame = _off_axis()
    start = LAW.start(frame, Fraction(1, 10))
    receipt = LAW.audit_block(start)
    assert LAW.RULESET == receipt.ruleset == 0x434D000C and receipt.domain == b"st-chem-v12"
    assert receipt.counts == (8,) * 5
    assert len(receipt.energies) == 9 and len(receipt.bounds) == 8
    assert receipt.state.cycle.frame.momentum() == frame.momentum()
    assert LAW.verify(start, receipt) == receipt.state
    assert LAW.undo(receipt) == start
    with pytest.raises(ValueError):
        LAW.verify(start, replace(receipt, counts=(1,) * 5))
    with pytest.raises(ValueError):
        LAW.audit_block(replace(start, band=Fraction(0)))
    # A remote free particle must still be audited on every phase.
    alone = b.State(12 * Q, (0,), ((6 * Q, 0, 0),), (b.ZERO,))
    free = LAW.start(alone, 0)
    full: Any = LAW.audit_block(free)
    coupled: Any = md.COUPLED.audit_block(free)
    assert full.counts == (8,)
    assert coupled.ruleset == 0x434D000B and coupled.domain == b"st-chem-v11"
    assert full.state == coupled.state and full.root() != coupled.root()
    with pytest.raises(ValueError):
        LAW.verify(free, coupled)
    with pytest.raises(ValueError):
        md.COUPLED.verify(free, full)


@pytest.mark.parametrize("law", [12, 13])
def test_native(law: int) -> None:
    native = pytest.importorskip("experiments._qct")
    g = Random(1120)
    for i in range(100):
        anchor = _anchor(bool(i % 2))
        shifts = tuple(sub.vector(*(g.randrange(-Q // 5, Q // 5) for _ in range(3))) for _ in range(5))
        trial = replace(anchor, x=b.plus(anchor.x, shifts)) if i > 1 else anchor
        kick = native.run(law, 4, trial.x, trial.p, -1, rm.WAIT, rm.LIMIT, rm.tables())
        assert kick == h.forces(trial, well_only=law == 13).kick
    frame = _off_axis()
    result = native.run(law, 4, frame.x, frame.p, 16, rm.WAIT, rm.LIMIT, rm.tables())
    for _ in range(16):
        frame = sub.Subcycle(8, frame)._advance(h.forces(frame, well_only=law == 13))[0].frame
    assert result[-2:] == (frame.x, frame.p)
