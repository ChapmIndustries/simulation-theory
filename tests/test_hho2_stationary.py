"""FC static fingerprints on the actual integer law. No optimizer needed."""

from fractions import Fraction

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import spin

# Remove translations and rotations. O2 is the origin, O3 on +x and H1
# in the xy plane. The free components are R, x1, y1, x0, y0, z0.
AXES = ((3, 0), (1, 0), (1, 1), (0, 0), (0, 1), (0, 2))
Q = b.Q
Matrix = list[list[Fraction]]


def _evaluate(q: tuple[int, ...], label: int, law: int) -> b.Evaluation:
    r, x, y, u, v, w = q
    points = ((u, v, w), (x, y, 0), b.ZERO, (r, 0, 0))
    pos = tuple((i + 14 * Q, j + 14 * Q, k + 14 * Q) for i, j, k in points)
    f = b.State(28 * Q, spin.PREPARED, pos, (b.ZERO,) * 4)
    return spin.capture_forces(f, label) if law == 17 else spin.forces(f, label)


def _hessian(q: tuple[int, ...], label: int, law: int, step: int) -> Matrix:
    columns: list[list[int]] = []
    for i in range(6):
        samples = []
        for shift in (-step, step):
            shifted = (*q[:i], q[i] + shift, *q[i + 1:])
            samples.append(_evaluate(shifted, label, law).kick)
        minus, plus = samples
        columns.append([minus[j][k] - plus[j][k] for j, k in AXES])
    # Symmetric part in eV/Å². Kick is the negative energy difference
    # across two Q32 units, then difference the forces over 2*step.
    scale = Fraction(Q**2, 8 * b.U * step)
    return [[scale * (columns[i][j] + columns[j][i]) for j in range(6)] for i in range(6)]


def _negative(h: Matrix, shift: Fraction) -> int:
    """Count negative pivots of a shifted symmetric matrix by congruence."""
    m = [[x + shift if i == j else x for j, x in enumerate(row)] for i, row in enumerate(h)]
    count = 0
    for i, row in enumerate(m):
        pivot = row[i]
        assert pivot
        count += int(pivot < 0)
        for other in m[i + 1:]:
            factor = other[i] / pivot
            for j in range(i + 1, len(m)):
                other[j] -= factor * row[j]
    return count


# Cartesian coordinates in 10^-7 Å, energy in 0.001 kcal/mol, then
# (negative, near-zero) curvatures. These are local checks of the model,
# independent of the external reference table and the RM-29 exit counts.
@pytest.mark.parametrize("law,label,site,energy,signature", [
    (17, 3, (13218820, -2747919, 10625416, -5319393, 20568031, 0), 3642, (1, 2)),
    (14, 1, (13118711, -2932599, 11339517, -5752533, 22243258, 0), 7641, (1, 2)),
    (17, 1, (13125035, -2933677, 11344151, 6622525, 14437167, 5090116), 3246, (1, 0)),
    (17, 3, (17163415, -2427835, 9387740, 20653942, -5425035, 12358575), 31107, (1, 0)),
    (17, 3, (17414117, -2427835, 9387740, -12702911, -7041338, 0), 36052, (1, 1)),
    (17, 1, (14507824, -2427835, 9387740, 16832380, -3777958, 8606433), -91002, (0, 0)),
    (14, 1, (14518000, -2427835, 9387740, 16945835, -3773381, 8596003), -86154, (0, 0)),
    (17, 1, (13136937, -3128270, 11242048, 7265020, 15500055, 0), 3328, (2, 0)),
    (17, 1, (13125050, -2775066, 11289664, -9883995, 19884754, 0), 6720, (3, 0)),
], ids=["H-triplet", "H-singlet-14", "H-singlet", "two-OH", "water",
        "peroxide", "peroxide-14", "planar", "trans"])
def test_stationary_point(
    law: int, label: int, site: tuple[int, ...], energy: int, signature: tuple[int, int]
) -> None:
    q = tuple(b.nearest(x * Q, 10**7) for x in site)
    ev = _evaluate(q, label, law)
    if label == 3:
        assert ev == _evaluate(q, label, 14)
    assert max(abs(k) for v in ev.kick for k in v) < 2**11
    delta = Fraction(ev.potential, b.U) + Fraction(36, 5)
    assert round(1000 * delta * Fraction("96.48533212331") / Fraction("4.184")) == energy
    tol = Fraction(1, 1000)
    for step in (Q >> 14, Q >> 11):
        h = _hessian(q, label, law, step)
        neg = _negative(h, tol)
        assert (neg, _negative(h, -tol) - neg) == signature
