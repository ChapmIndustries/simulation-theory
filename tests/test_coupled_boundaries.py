"""YC-1 representation checks, including malformed inputs equal under Python ==."""

from dataclasses import replace
from types import MappingProxyType

import pytest

from simtheory import coupled_ledger as CL
from simtheory import ledger as L
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import EMPTY, Layer

EAST = ((1, 0), ZERO, ZERO, ZERO)
WEST = (ZERO, ZERO, (1, 0), ZERO)


def initial(closed, field=0):
    em = EMState.vacuum(3, 3, RULESET_PLASMA)
    em.ex = [[field] * 3 for _ in range(3)]
    if closed:
        return ClosedBlock.start(em, {(0, 0): EAST}, {(0, 0): WEST}, units=16)
    return BackreactingBlock.start(em, {(0, 0): EAST}, units=16)


def tick(s, mix=False):
    layer = Layer(mix)
    return s.step(layer, layer) if isinstance(s, ClosedBlock) else s.step(layer)


def successor(parent, state):
    return replace(parent, parent_hash=parent.hash(), height=parent.height + 1, state_root=state.state_root())


def damage(s, fault):
    # Deliberately bypass frozen constructors, including on the second EM copy.
    closed = isinstance(s, ClosedBlock)
    core = s._negative if closed else s._core
    w = core.walk
    if fault == "row":
        core._em.ex[1] = tuple(core._em.ex[1])
    elif fault == "float":
        core._em.ey[1][1] = 0.0
    elif fault == "norm":
        object.__setattr__(w, "n0", True)
    elif fault == "link":
        ax = w.links.ax
        object.__setattr__(w.links, "ax", ((False, *ax[0][1:]), *ax[1:]))
    elif fault == "charge":
        object.__setattr__(s, "units", 16.0)
    elif fault == "book":
        if closed:
            a = replace(s.accounts)  # Never modify the shared genesis default.
            object.__setattr__(a, "plasma", False)
            object.__setattr__(s, "accounts", a)
        else:
            object.__setattr__(s, "background", (*s.background[:2], (0, 0, False)))
    elif fault == "method":
        object.__setattr__(core, "state_root", core.state_root)
    elif fault == "step":
        object.__setattr__(s, "step", s.step)
    else:
        (((x, y), coin),) = w.cells.items()
        if fault == "empty":
            cells = {**w.cells, (2, 2): EMPTY}
        elif fault == "site":
            cells = {(x, False): coin}  # y == 0 for both walkers at both ticks
        else:
            cells = {(x, y): (*coin[:3], (0, False))}
        object.__setattr__(w, "cells", MappingProxyType(cells))


@pytest.mark.parametrize("closed", [False, True])
@pytest.mark.parametrize("parent_side", [False, True])
@pytest.mark.parametrize(
    "fault", ["row", "float", "norm", "link", "charge", "book", "method", "step", "empty", "site", "amplitude"]
)
def test_reject_noncanonical_snapshots(closed, parent_side, fault):
    before = initial(closed)
    parent = CL.genesis(before)
    after = tick(before)
    child = successor(parent, after)
    bad = before if parent_side else after
    damage(bad, fault)
    with pytest.raises(L.InvalidBlock):
        CL.validated_root(bad)
    with pytest.raises(L.InvalidBlock):
        CL.validate(before, parent, child, after)


def test_two_em_copies_must_agree_even_if_both_encode():
    s = tick(initial(True))
    s._negative._em.bz[1][1] += 4  # Same curl mod four. The public .em still gives the positive copy.
    s._negative._em.validate()
    assert s.em != s._negative._em
    assert len(s.state_root()) == 32
    with pytest.raises(L.InvalidBlock):
        CL.validated_root(s)


@pytest.mark.parametrize("closed", [False, True])
def test_overflow_does_not_commit(closed):
    # The east current would decrease a uniform field already at the lower limit.
    s = initial(closed, L.I64_MIN)
    chain = CL.Chain.start(s)
    anchor = CL.genesis(s)
    with pytest.raises(L.InvalidBlock):
        chain.advance()
    assert chain.blocks == [anchor]
    assert chain.world.state_root() == anchor.state_root


@pytest.mark.parametrize("closed", [False, True])
def test_stream_from_authenticated_mixed_checkpoint(closed):
    # The caller independently trusts this non-genesis parent. The prior mix
    # is outside the stream schedule. Its raw weights must retain their scale.
    s = initial(closed)
    mixed = tick(s, True)
    parent = successor(CL.genesis(s), mixed)
    after = tick(mixed)
    child = successor(parent, after)
    assert L.validate(mixed, parent, child) == after
    with pytest.raises(L.InvalidBlock):
        CL.validate_checkpoint(tick(s), parent)


def test_genesis_origin_is_data_not_a_constructor_default():
    s = initial(True)
    parent = CL.genesis(s)
    block = successor(parent, tick(s))
    object.__setattr__(s, "origin", None)
    with pytest.raises(L.InvalidBlock):
        CL.validate_checkpoint(s, parent)
    with pytest.raises(L.InvalidBlock):
        L.validate(s, parent, block)
