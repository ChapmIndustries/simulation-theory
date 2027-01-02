"""Native-free resolution test at the onset of the law 25 bare-O barrier."""

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import activated_oxidation as ao
from simtheory.contracts.reactive_md import carbon, mixed


def test_first_resolved_bare_oxygen_impulse() -> None:
    # Carbon at the seam with a 1.25 Å spectator on the left. Seed 0 closes
    # the bare sheet. In Q40, a² rounds to 14 and 15 at 1949 and 1950.
    # The two slopes are 2016 and 2160, straddling the half-kick at 2048.
    q = b.Q
    sp = (b.O, carbon.C, b.O)
    for delta, impulse in ((0, 0), (1, 0), (1949, 0), (1950, 1)):
        x = ((18*q-5*q//4, 0, 0), b.ZERO, (2*q+delta, 0, 0))
        edges = mixed.neighbours(18*q, x)
        base = mixed.evaluate(sp, edges)
        active = ao.ACTIVATED_OXIDATION.evaluate(sp, edges)
        assert (active.potential, active.bonds) == (base.potential, base.bonds)
        assert b.plus(active.kick, base.kick, -1) == (b.ZERO, (impulse, 0, 0), (-impulse, 0, 0))
