"""ZC-1. Sharp dependency witnesses and integer edge cases against both YC laws."""

import pytest

from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import Layer, Site
from simtheory.coupled_cone import ReactiveCone, ReactiveOwner, read_owner
from simtheory.coupled_ledger import State

EAST = (1, 0), ZERO, ZERO, ZERO
NORTH = ZERO, (1, 0), ZERO, ZERO
STREAM = Layer()


def _check(before: State, *sites: Site) -> dict[Site, ReactiveOwner]:
    after: State
    if isinstance(before, ClosedBlock):
        after = before.step(STREAM, STREAM)
    else:
        after = before.step(STREAM)
    got = ReactiveCone(before).render(sites, after.em.tick)
    assert got == {p: read_owner(after, p) for p in sites}
    return got


@pytest.mark.parametrize("paired", [False, True])
def test_second_ring_changes_grant(paired: bool) -> None:
    inner = [(i % 7, j % 7) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    inputs = []
    for n, expected in [(4, (4, 0)), (1, (7, -3))]:
        em = EMState.vacuum(7, 7, RULESET_PLASMA)
        em.pos[0][:] = em.neg[0][:] = [4, 4, n, 4, 5 - n, 0, 0]
        em.px[0][:] = [-MASS, MASS, 0, MASS, 0, 0, 0]
        packet = {(4, 4): EAST}
        state: State
        if paired:
            state = ClosedBlock.start(em, packet, packet, units=4)
        else:
            state = BackreactingBlock.start(em, packet, units=4)
        # The remote second pair keeps even the total energy and momentum fixed.
        origin = state.origin if isinstance(state, ClosedBlock) else None
        inputs.append((origin, [read_owner(state, p) for p in inner]))
        out = _check(state, (0, 0))[0, 0]
        assert (out.em[4], out.em[0]) == expected
    assert inputs[0] == inputs[1]


@pytest.mark.parametrize("law", ["positive", "negative", "paired"])
def test_one_hop_phase_across_seam(law: str) -> None:
    em = EMState.vacuum(7, 7, RULESET_PLASMA)
    em.ex = [[4] * 7 for _ in range(7)]
    target = (6, 0)
    inputs = []
    for sign in (1, -1):
        packet = {(0, 0): (ZERO, ZERO, (sign, 0), ZERO)}
        state: State
        charges: tuple[int, ...]
        if law == "paired":
            state = ClosedBlock.start(em, packet, packet, units=4)
            charges = (1, -1)
        else:
            charges = (-1,) if law == "negative" else (1,)
            state = BackreactingBlock.start(em, packet, charges[0], units=4)
        inputs.append(read_owner(state, target))
        out = _check(state, target)[target]
        assert out.ax == 3
        assert out.em[0] == (4 if law == "paired" else 8)
        assert tuple(c[2] for c in out.coins) == tuple((0, sign * q) for q in charges)
    assert inputs[0] == inputs[1]


@pytest.mark.parametrize("paired", [False, True])
def test_combined_ampere_range(paired: bool) -> None:
    hi = (1 << 63) - 4
    em = EMState.vacuum(5, 5, RULESET_PLASMA)
    em.ex = [[hi] * 5 for _ in range(5)]
    em.bz[0][0] = 4
    with pytest.raises(OverflowError):
        em.step()
    packet = {(0, 0): EAST}
    state: State
    if paired:
        state = ClosedBlock.start(em, packet, {(0, 0): NORTH}, units=4)
    else:
        state = BackreactingBlock.start(em, packet, units=4)
    got = _check(state, (0, 0), (0, 1))
    assert (got[0, 0].em[0], got[0, 1].em[0]) == (hi, hi - 4)


@pytest.mark.parametrize("paired", [False, True])
def test_nonzero_mix_checkpoint(paired: bool) -> None:
    em = EMState.vacuum(5, 5, RULESET_PLASMA)
    packet = {(4, 4): EAST}
    mix = Layer(mix=True)
    checkpoint: State
    if paired:
        checkpoint = ClosedBlock.start(em, packet, packet, units=8).step(mix, STREAM)
        assert (checkpoint.plus.mixes, checkpoint.minus.mixes) == (1, 0)
    else:
        checkpoint = BackreactingBlock.start(em, packet, units=-8).step(mix)
        assert checkpoint.scale == -4
    got = _check(checkpoint, (4, 4), (4, 0), (0, 4), (1, 4), (4, 1))
    assert got[4, 4].background == (None if paired else 8)
    assert got[0, 4].em[0] == 4
