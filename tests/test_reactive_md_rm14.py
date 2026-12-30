"""Make identity expansion, chronology and replay independently falsifiable."""

from fractions import Fraction
from io import BytesIO

import pytest

from experiments import reactive_md_rm14 as run
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import PEROXIDE as law


def test_observer_full_stencil_every_phase() -> None:
    q = b.Q
    # Two free atoms interleaved with a bent radical crossing the box edge.
    frame = b.State(
        24 * q,
        (0, 1, 0, 1, 0),
        ((5 * q, 5 * q, 5 * q), (0, 0, 0), (23 * q, 24 * q - q // 4, 0), (0, 13 * q // 10, 0), (16 * q, 5 * q, 5 * q)),
        ((1000000, -250000, 0), b.ZERO, b.ZERO, b.ZERO, (0, 2000000, 0)),
    )
    parent = law.start(frame, Fraction(1, 10))
    receipt, seen = run.observe(parent)
    assert receipt.counts == (1, 8, 8, 8, 1)
    assert receipt == law.audit_block(parent)
    cycle = parent.cycle
    for t, x, u, bonds in run.lift(cycle.frame, receipt.counts, seen):
        f = law.forces(cycle.frame)
        assert t == cycle.frame.tick and x == cycle.frame.x
        assert u == b.plus(cycle.frame.p, f.kick)
        assert bonds == f.bonds == ((1, 2), (1, 3))
        assert cycle.numerator(f) == receipt.energies[t]
        if t < 8:
            cycle, _ = cycle._advance(f)
    assert cycle == receipt.state.cycle


def test_capture_strict_order() -> None:
    frames, graphs = BytesIO(), BytesIO()
    tape = run.Movie(frames, graphs)
    x = (b.ZERO,) * 384
    tape.put(0, x, x, ())
    with pytest.raises(ValueError, match="phase gap"):
        tape.put(2, x, x, ())
    tape.put(1, x, x, ((2, 5),))
    with pytest.raises(ValueError, match="bath edits"):
        tape.put(-1, x, x, ())
    tape.put(-1, x, x, ((2, 5),))
    assert tape.n == 3 and len(frames.getvalue()) == 3 * run.PACKET.size
    assert graphs.getvalue() == b"[0,[]]\n[1,[[2,5]]]\n"


def test_registration() -> None:
    run.validate()
