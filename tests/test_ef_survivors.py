"""Native-free EF witnesses. The two law-19 probes live in test_law19_windows."""

import math
from fractions import Fraction

from experiments import rm29, zeldovich
from simtheory import carbon_score
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md


def test_m1_nearest_no_level_below_half_quantum() -> None:
    # v=0.45 and v=0.55 must have equal weight. A +0.6 bias rounds both up.
    # The tiny tails require a relative comparison without an absolute floor.
    quantum = float(2 * zeldovich.ZPE[4])
    left = zeldovich.gaussian_no(0.95 * quantum)
    right = zeldovich.gaussian_no(1.05 * quantum)
    assert left > 0 and math.isclose(float(left), float(right), rel_tol=1e-12, abs_tol=0.0)


def test_m9_water_excitation_uses_the_registered_offset() -> None:
    # Water plus a distant oxygen. The frozen offset is 2 OH wells plus 691 meV.
    xyz = ((b.Q, 0, 0), (0, b.Q, 0), b.ZERO, (7 * b.Q, 0, 0))
    frame = b.State(28 * b.Q, (b.H, b.H, b.O, b.O), xyz, (b.ZERO,) * 4)
    energy = rm29.internal(frame, frame.p, "H2O", (0, 1, 2))
    well = Fraction(2 * 4411 + 691, 1000)
    assert energy == Fraction(md.TRANSFER.forces(frame).potential, b.U) + well


def test_m12_slope_below_the_log1p_switch() -> None:
    # One binary64 lattice example just below 1/2. Freeze the reporting
    # convention without tying the final rational acceptance gate to libm.
    ratio = Fraction(2**52 - 1, 2**53)
    dx = 1 / 1500 - 1 / 1000
    expected = (math.log(ratio.numerator) - math.log(ratio.denominator)) / dx
    assert carbon_score._slope(Fraction(1), ratio, dx) == expected
