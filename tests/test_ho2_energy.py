"""Independent rigid, radial, translational and isolated-trimer checks."""

from __future__ import annotations

from dataclasses import replace
from itertools import combinations

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import PEROXIDE
from simtheory.ho2_energy import energy

BOX = 24 * b.Q
SP = (b.H, b.O, b.O)
IDS = (0, 1, 2)
M = tuple(b.MASS[e] for e in SP)
SCALE = 1024 * b.U
ZERO = (b.ZERO,) * 3


def _wrap(x: sub.Vecs) -> sub.Vecs:
    return tuple((a % BOX, c % BOX, d % BOX) for a, c, d in x)


def _sum_kinetic(vel: sub.Vecs) -> float:
    """Reference relative energy from the three mass-weighted pair speeds."""
    num = 0
    for i, j in combinations(range(3), 2):
        num += M[i] * M[j] * sum((a - c) ** 2 for a, c in zip(vel[i], vel[j], strict=True))
    return num / (sum(M) * SCALE)


@pytest.mark.parametrize(
    "shape",
    [
        ((6, -2, 1), b.ZERO, (-1, 8, 3)),
        ((6, 0, 0), b.ZERO, (-8, 0, 0)),
        ((2, -4, 4), b.ZERO, (-3, 6, -6)),
    ],
)
@pytest.mark.parametrize("spin,dilate", [(1, 0), (0, 1), (1, 1), (0, 0)])
def test_projection(shape: sub.Vecs, spin: int, dilate: int) -> None:
    # Exact rigid rotation about a tilted axis plus isotropic breathing.
    # The centered fields are orthogonal before *and* after mass weighting.
    x = _wrap(sub.scale(shape, b.Q // 6))
    rot = sub.scale(tuple((2 * z - 3 * y, 3 * a - z, y - 2 * a) for a, y, z in shape), spin * 10**7)
    vib = sub.scale(shape, dilate * 10**7)
    boost = ((2**40, -3 * 10**8, 5 * 10**7),) * 3
    velocity = b.plus(b.plus(rot, vib), boost)
    p = tuple((m * a, m * c, m * d) for m, (a, c, d) in zip(M, velocity, strict=True))
    kick = ((345, -7, 1), (-312, 20, 0), (-33, -13, -1))
    frame = b.State(BOX, SP, x, b.plus(p, kick, -1))
    before = frame.root()
    _, v, r = energy(frame, kick, IDS)
    assert frame.root() == before
    assert v == _sum_kinetic(vib)
    assert r == _sum_kinetic(rot)
    assert v + r == pytest.approx(_sum_kinetic(velocity), rel=1e-14)


def test_nearly_linear_one_quantum_offset() -> None:
    # A floating inertia determinant would lose the small rotational mode.
    shape = ((b.Q, 1, 0), b.ZERO, (-5 * b.Q // 4, 0, 0))
    velocity = ((0, 0, 10**8), b.ZERO, b.ZERO)  # rotation about x
    p = ((0, 0, 10**8 * M[0]), b.ZERO, b.ZERO)
    _, v, r = energy(b.State(BOX, SP, _wrap(shape), p), ZERO, IDS)
    assert v == 0
    assert r == _sum_kinetic(velocity)


def test_taper_permutation_and_environment() -> None:
    # The H...terminal O distance lies in the OH taper. Compare to the
    # actual trimer force routine, then add a fourth site and permute IDs.
    x = ((b.Q, 0, 0), b.ZERO, (0, 135 * b.Q // 100, 0))
    mol = b.State(BOX, SP, x, ZERO)
    f = PEROXIDE.forces(mol)
    assert f.bonds == ((0, 1), (1, 2))
    expected = f.potential / b.U
    assert energy(mol, ZERO, IDS) == (expected, 0, 0)
    gas = b.State(BOX, (b.O, b.H, b.O, b.H), (x[2], (0, 3 * b.Q, 0), x[1], x[0]), (b.ZERO,) * 4)
    g = PEROXIDE.forces(gas)
    assert g.potential != f.potential
    kick = (g.kick[3], g.kick[2], g.kick[0])
    result = energy(gas, g.kick, (3, 2, 0))
    assert result == energy(mol, kick, IDS)
    assert result[0] == expected
    assert result[1] + result[2] > 0
    assert result != energy(mol, f.kick, IDS)


def test_coincident_and_bad_ids() -> None:
    gas = b.State(BOX, SP, ZERO, ZERO)
    assert energy(gas, ZERO, IDS)[1:] == (0, 0)
    with pytest.raises(ValueError):
        energy(gas, ZERO, (0, 1, 1))
    with pytest.raises(ValueError):
        energy(gas, ZERO, (0, 1, -1))
    with pytest.raises(ValueError):
        energy(replace(gas, species=(b.O, b.O, b.O)), ZERO, IDS)
