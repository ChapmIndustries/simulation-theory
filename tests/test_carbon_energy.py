"""Native-free controls for the CO2 energy decomposition."""

from dataclasses import replace

import pytest

from simtheory.carbon_energy import FLOORS, ZPE, modes, partition
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_subcycle import Vecs

Q, R, BOX = 2**32, round(1.16 * 2**32), 32 * 2**32
Z, P, U = (0, 0, 0), 2**40, 2**69
SP = (3, 1, 1, 0)
M, O, H = 12288, 16383, 1032
S = M + 2 * O
LINE = (Z, (R, 0, 0), (BOX - R, 0, 0), (8 * Q, 0, 0))


def _sync(p: Vecs, x: Vecs = LINE) -> c.Frame:
    f = c.Frame(BOX, SP, x, p)
    return replace(f, p=b.plus(p, f.forces().kick, -1))


def test_linear_modes_and_energy_units() -> None:
    assert ZPE == pytest.approx(0.31560177711171, abs=1e-12)
    assert partition(_sync((Z,) * 4)) == (0, 0, 0)
    stretch = _sync((Z, (P, 0, 0), (-P, 0, 0), Z))
    rotation = _sync((Z, (0, 2 * P, P), (0, -2 * P, -P), Z))
    bend = _sync(((0, -2 * P, 0), (0, P, 0), (0, P, 0), Z))
    assert partition(stretch) == pytest.approx((2 * P**2 / (O * U), 0, 0))
    assert partition(rotation) == pytest.approx((0, 10 * P**2 / (O * U), 0))
    assert partition(bend) == pytest.approx(((4 / M + 2 / O) * P**2 / U, 0, 0))


def test_relative_motion_and_common_boost() -> None:
    for boost in (0, 2**30):
        p = tuple((boost * m, m * Q, 0) for m in (M, O, O)) + ((boost * H, -Q * S, 0),)
        assert partition(_sync(p)) == pytest.approx((0, 0, Q**2 * (S + S**2 / H) / U))


def test_bent_fragment_keeps_axial_motion_and_excludes_hydrogen_potential() -> None:
    # The fragment crosses the seam. O–O lies along y. Both oxygens are
    # displaced in x. Opposite z momenta on C and the O pair carry axial L.
    x = (Z, (Q // 4, R, 0), (Q // 4, BOX - R, 0), (8 * Q, 0, 0))
    p = ((0, 0, -2 * P), (0, 0, P), (0, 0, P), Z)
    far = _sync(p, x)
    near = _sync(p, (*x[:3], (Q // 4, R, Q)))
    assert far.forces().potential != near.forces().potential
    assert partition(near) == partition(far)
    rest = _sync((Z,) * 4)
    potential = (far.forces().potential - rest.forces().potential) / 2**59
    assert potential > 0
    assert partition(far) == pytest.approx((potential + (4 / M + 2 / O) * P**2 / U, 0, 0))
    roll = _sync((Z, (0, 0, P), (0, 0, -P), Z), x)
    assert partition(roll) == pytest.approx((potential, 2 * P**2 / (O * U), 0))


def test_bad_fragment_and_undefined_axis() -> None:
    f = _sync((Z,) * 4)
    with pytest.raises(ValueError, match="C,O,O,H"):
        partition(replace(f, species=SP[::-1]))
    with pytest.raises(ValueError, match="axis"):
        partition(replace(f, x=(Z, LINE[1], LINE[1], LINE[3])))
    with pytest.raises(ValueError):
        modes(replace(f, species=SP[::-1]))


def test_harmonic_coordinate_masses_and_polarizations() -> None:
    assert sum(FLOORS) == pytest.approx(ZPE)
    assert FLOORS[1] / FLOORS[0] == pytest.approx(2396/1351)
    assert FLOORS[2] / FLOORS[0] == pytest.approx(1344/1351)
    assert modes(_sync((Z,)*4)) == pytest.approx((0., 0., 0.), abs=1e-15)
    stretch = _sync((Z, (P, 0, 0), (-P, 0, 0), Z))
    assert modes(stretch) == pytest.approx((2*P**2/(O*U), 0., 0.))
    anti = _sync(((-2*P, 0, 0), (P, 0, 0), (P, 0, 0), Z))
    bend = _sync(((0, -2*P, 0), (0, P, 0), (0, P, 0), Z))
    kinetic = (4/M+2/O)*P**2/U
    assert modes(anti) == pytest.approx((0., kinetic, 0.))
    assert modes(bend) == pytest.approx((0., 0., kinetic))
    x = (Z, (R, Q//4, 0), (BOX-R, Q//4, 0), LINE[3])
    # Rigid rotation around the carbon, plus an arbitrary translation.
    spin = ((M*P, 0, 0), (O*(P-Q//4), O*R, 0), (O*(P-Q//4), -O*R, 0), Z)
    fixed = modes(_sync((Z,)*4, x))
    assert fixed[2] > 0 and fixed[1] == 0
    assert modes(_sync(spin, x)) == pytest.approx(fixed)
    assert modes(_sync((spin[0], spin[2], spin[1], Z), (x[0], x[2], x[1], x[3]))) == pytest.approx(fixed)
