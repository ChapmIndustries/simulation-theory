"""RM-21 force increment for a prepared, ordered (H, H, O, O) encounter.

Sources: PROPOSAL_SPIN_WEIGHTED_HHO2 and its inherited ReactiveMD v0.8
occupancy and v0.2 quintic and edge conventions. Inputs are validated
collision coordinates in Q ticks. The caller supplies TRANSFER separately
and omits this increment for any other launch composition. No receipts.
"""

from hashlib import blake2b
from math import isqrt

Vec = tuple[int, int, int]
Positions = tuple[Vec, ...]
Q, S, U = 1 << 32, 1 << 96, 1 << 59
_ZERO = (0, ((0, 0, 0),) * 4)


def draw(seed: int, counter: int = 0) -> int:
    """Draw once at first contact. A return encounter retains its label."""
    digest = blake2b(
        counter.to_bytes(8, "little"),
        key=seed.to_bytes(16, "little"),
        digest_size=32,
        person=b"st-chem-v13",
    ).digest()
    return 1 if digest[0] % 4 == 0 else 3


def _edge(a: Vec, b: Vec, width: int) -> Vec:
    h = width // 2
    return (
        (a[0] - b[0] + h) % width - h,
        (a[1] - b[1] + h) % width - h,
        (a[2] - b[2] + h) % width - h,
    )


def _sq(d: Vec) -> int:
    return d[0] ** 2 + d[1] ** 2 + d[2] ** 2


def contact(positions: Positions, width: int) -> bool:
    """Test the incoming H against the three target sites, inclusive."""
    return any(_sq(_edge(positions[0], b, width)) <= (2 * Q) ** 2 for b in positions[1:])


def _even(n: int, d: int) -> int:
    a, b = divmod(n, d)
    return a + (2 * b > d or (2 * b == d and a % 2 == 1))


def _taper(r: int, lo: int, hi: int) -> int:
    t = (100 * r - lo * S) // (hi - lo)
    if t <= 0:
        return S
    if t >= S:
        return 0
    return S - ((t**3 * (10 * S**2 - 15 * t * S + 6 * t**2)) >> 384)


# Each row gives the edge endpoints. The OO row carries L, not an occupancy.
_SINGLET = ((0, 1), (1, 2), (1, 3), (2, 3))
_TRIPLET = ((0, 2), (0, 3), (2, 3))
_C1, _C3 = _even(265 * U, 1000), _even(5105 * U, 1000)


def _weight(i: int, j: int, squared: int) -> int:
    r = isqrt(squared << 128)
    if i == 2:
        return _even(_taper(r, 160, 200) * U, S)
    rest, slope, lo, hi = (74144, 200, 105, 140) if j == 1 else (96966, 230, 125, 168)
    dr = r - _even(rest * S, 100000)
    if dr <= 0:
        return U
    w = _taper(r, lo, hi)
    if w:
        g = S - _even(slope * dr, 102400)
        for _ in range(10):
            g = (g * g) >> 96
        w -= _even(w * (g - S) ** 2, S**2)
    return _even(w * U, S)


def _energy(w: list[int]) -> int:
    # Preserve every multiplication boundary in the two displayed formulas.
    if len(w) == 4:
        hh, a, b, gate = w
        return _even(_even(_C1 * gate, U) * _even(hh * (a + b), U), U)
    a, b, gate = w
    return _even(_even(_C3 * gate, U) * (a + b), U)


def correction(positions: Positions, width: int, label: int) -> tuple[int, Positions]:
    """Return E_extra in U ticks and its four signed, momentum-balanced kicks."""
    if label not in (0, 1, 3) or len(positions) != 4:
        raise ValueError("expected a 0, 1 or 3 label and four sites")
    if not label:
        return _ZERO
    edges = _SINGLET if label == 1 else _TRIPLET
    vectors = [_edge(positions[i], positions[j], width) for i, j in edges]
    squares = [_sq(d) for d in vectors]
    # Each required factor must be reachable even allowing a one-tick probe.
    if squares[-1] > (2 * Q + 1) ** 2 or (label == 1 and squares[0] > (140 * Q // 100 + 1) ** 2):
        return _ZERO
    if min(squares[-3:-1]) > (168 * Q // 100 + 1) ** 2:
        return _ZERO
    weights = [_weight(i, j, squares[k]) for k, (i, j) in enumerate(edges)]
    kicks = [[0, 0, 0] for _ in range(4)]
    for k, (i, j) in enumerate(edges):
        saved = weights[k]
        for axis, component in enumerate(vectors[k]):
            if component == 0:
                continue
            # Vary one independent edge. Its squared length changes by 1 ± 2d.
            weights[k] = _weight(i, j, squares[k] + 1 - 2 * component)
            minus = _energy(weights)
            weights[k] = _weight(i, j, squares[k] + 1 + 2 * component)
            impulse = minus - _energy(weights)
            kicks[i][axis] += impulse
            kicks[j][axis] -= impulse
        weights[k] = saved
    return _energy(weights), tuple((x, y, z) for x, y, z in kicks)
