"""Physical speed boundary of a committed SUBCYCLE32 tick, without native code."""

from fractions import Fraction

import pytest

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.lattice_em import EMState


@pytest.mark.parametrize("sign", [-1, 1])
def test_free_atom_can_travel_one_angstrom_but_no_faster(sign: int) -> None:
    def launch(extra: int) -> ce.State:
        # Synchronous p64. Exactly Q/32 or one position unit more per microstep.
        p = sign*64*b.MASS[b.H]*(b.Q+32*extra)
        frame = b.State(4*ce.A, (b.H,), (b.ZERO,), ((p, 0, 0),))
        return ce.State(frame, (0,), EMState.vacuum(4, 4), Fraction(), ruleset=ce.SUBCYCLE32)

    initial = launch(0)
    moved, work = initial.step()
    assert moved.frame.x == (((sign*b.Q) % initial.frame.box, 0, 0),)
    assert moved.frame.p == initial.frame.p and moved.energy == initial.energy
    assert work == ce.Work(*(Fraction() for _ in range(4)))
    fast = launch(1)
    root = fast.root()
    with pytest.raises(ValueError, match="microdrift exceeds speed limit"):
        fast.step()
    assert fast.root() == root
