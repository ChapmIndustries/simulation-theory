"""EA. Independent spectral stability check for the XB-6 FULL tangent.

In u=z+1/z the DB determinant gives det(zI-M)=(z-1)^3 z^5 P(u).
The fixed neutral factors never enter this calculation. All other multipliers
lie on the unit circle iff the monic quintic P has all roots in [-2,2].
This tests exponential growth only. It does not imply bounded powers of M.
"""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal, getcontext, localcontext

import numpy as np


def quintic(U: Decimal, C: Decimal, s: int) -> tuple[Decimal, ...]:
    """DB polynomial in descending powers of 2 cos(w), twice DB's frequency variable.

    U=cos((kx+ky)/2), C=cos((kx-ky)/2). Expand the two bare-walk
    denominators using X+ + X- = U u and 4 X+ X- = u^2 + 4(U^2-1).
    No division by a bare-walk pole or extraction of complex eigenvalues.
    """
    if type(s) is not int or s not in (1, 2, 3):
        raise ValueError("expected s in 1..3")
    alpha = Decimal(355 * s * s) / (904 * 256)
    U, C = Decimal(U), Decimal(C)
    a, b, v = U * U, C * C, U * C
    f, k, t = 4 * (a - 1), 2 * (b - 1), 3 + b
    # Q+ Q- = u^4 + q3 u^3 + ... + q0.
    q3, q2 = -4 * v, 8 * v * v - 4
    q1, q0 = q3 * (f + k), f * (f + 4) + k * k
    # (3+C^2-4 C X+) Q- plus its sign-reversed partner.
    r3, r2 = q3, t * (4 * a - 2) + 8 * b
    r1, r0 = q3 * (t + f + k), 2 * t * (k - f) + 8 * b * f
    h, w = 1 + v, 4 * alpha * alpha * (1 - b)
    return (
        Decimal(1),
        q3 - h,
        q2 - h * q3 - alpha * r3,
        q1 - h * q2 - alpha * r2,
        q0 - h * q1 - alpha * r1 - w,
        -h * q0 - alpha * r0 - 2 * w,
    )


def stable_poly(coeffs: Sequence[Decimal]) -> bool:
    """Closed interval test for a real monic polynomial, highest degree first.

    In a Sturm chain the variation drop from -infinity to +infinity
    equals the number of distinct real roots. Its upper bound, degree
    minus degree of the final gcd, requires every degree to fall by one
    and every leading coefficient to stay positive. Stop at zero remainder
    to allow multiple roots. For a real-rooted polynomial, both shifted
    polynomials P(2+t) and (-1)^degree P(-2-t) have nonnegative coefficients
    iff no root lies outside [-2,2]. In particular, endpoints count.
    """
    a = [Decimal(x) for x in coeffs]
    if len(a) < 2 or a[0] != 1 or any(not x.is_finite() for x in a):
        raise ValueError("finite monic polynomial of positive degree required")
    # Rounding guard for normalized low-degree polynomials, not a growth cutoff.
    eps = Decimal(1).scaleb(-(getcontext().prec // 2))
    for row in (a.copy(), [x if i % 2 == 0 else -x for i, x in enumerate(a)]):
        while len(row) > 1:
            for i in range(1, len(row)):
                row[i] += 2 * row[i - 1]
            if row.pop() < -eps:
                return False
    degree = len(a) - 1
    b = [x * (degree - i) / degree for i, x in enumerate(a[:-1])]
    while len(b) > 1:
        # Both polynomials are monic, so rem = (u + shift) b - a.
        shift = a[1] - b[1]
        rem = [b[i + 1] + shift * b[i] - a[i + 1] for i in range(1, len(b) - 1)]
        rem.append(shift * b[-1] - a[-1])
        if rem[0] <= eps:
            return all(abs(x) <= eps for x in rem)
        a, b = b, [x / rem[0] for x in rem]
    return True


def _cos(x: Decimal) -> Decimal:
    """Direct series on the first Brillouin zone, no libm in the classification."""
    if not x.is_finite() or abs(x) > 4:
        raise ValueError("expected coordinates in the first Brillouin zone")
    value = term = Decimal(1)
    step = -x * x
    j = 2
    while True:
        term = term * step / (j * (j - 1))
        new = value + term
        if new == value:
            return new
        value = new
        j += 2


def stable_at(x: float | Decimal, y: float | Decimal, s: int) -> bool:
    """Classify a point in radians. For exact multiples of pi use stable_grid."""
    x, y = Decimal(str(x)), Decimal(str(y))
    if not x.is_finite() or not y.is_finite():
        raise ValueError("expected finite wavevector")
    order = max((0, *(-v.adjusted() for v in (x, y, x - y, x + y) if v)))
    with localcontext() as ctx:
        ctx.prec = 112 + 6 * order
        return stable_poly(quintic(_cos((x + y) / 2), _cos((x - y) / 2), s))


def _grid(n: int, s: int, digits: int) -> np.ndarray:
    with localcontext() as ctx:
        ctx.prec = digits
        # Build cos(j pi/n) by half angles. Preserve 0, +1 and -1 exactly.
        c = [Decimal(1), Decimal(-1)]
        while len(c) <= n:
            half = [((1 + x) / 2).sqrt() for x in c]
            c = half + [-x for x in reversed(half[:-1])]
        grid = np.empty((n, n), dtype=bool)
        for i in range(n // 2 + 1):
            for j in range(i, (n // 2 if i == 0 else n - i) + 1):
                # Only exchange and simultaneous reversal are symmetries.
                ok = stable_poly(quintic(c[n - i - j], c[j - i], s))
                grid[i, j] = grid[j, i] = grid[-i, -j] = grid[-j, -i] = ok
        return grid


def stable_grid(n: int, s: int) -> np.ndarray:
    """Bool [i,j] at (-pi+2pi*i/n, -pi+2pi*j/n) on a dyadic grid.

    Require independent 64/100-digit classifications to agree at every
    point. This is a numerical cross-check, not an interval certificate.
    """
    if type(n) is not int or n < 2 or n & (n - 1):
        raise ValueError("expected a power-of-two grid side >= 2")
    coarse = _grid(n, s, 64)
    fine = _grid(n, s, 100)
    if not np.array_equal(coarse, fine):
        raise ArithmeticError("DB stability count depends on precision")
    return fine
