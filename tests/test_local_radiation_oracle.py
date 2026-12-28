"""XB-9e checks using the oriented face-edge incidence matrix."""

import pytest

np = pytest.importorskip("numpy")

from simtheory import local_radiation as lr


def incidence(n):
    k = n * n
    c = np.zeros((k, 2 * k), dtype=object)
    for p in range(k):
        y, x = divmod(p, n)
        right = y * n + (x + 1) % n
        up = ((y + 1) % n) * n + x
        c[p, [p, k + right, up, k + p]] = (1, 1, -1, -1)
    return c


def test_exact_forced_incidence_and_all_sides():
    n = 10
    k = n * n
    c = incidence(n)
    a = abs(c)
    # Signed and beyond machine precision, including across the periodic cut.
    z = np.arange(2 * k, dtype=object)
    e = (z**2 % 31 - 14) * (2**85 + 17) + z
    b = (z[:k] % 11 - 3) * (2**71 - 5)
    j = 4 * (z**3 % 37 - 21)
    b1 = 4 * b - c @ e
    e1 = 4 * e + c.T @ b1 - j
    m = 4 * e + e1

    def edges(v):
        return v.reshape(2, n, n)

    def faces(v):
        return v.reshape(n, n)

    got_e, got_b = lr.update(edges(e), faces(b), edges(j))
    np.testing.assert_array_equal(got_e, edges(e1))
    np.testing.assert_array_equal(got_b, faces(b1))
    # The magnetic term uses the product across adjacent half times.
    h0 = 16 * (a @ (e**2) + 2 * b * b1)
    h1 = a @ (e1**2) + 2 * b1 * (4 * b1 - c @ e1)
    np.testing.assert_array_equal(lr.density(edges(4 * e), faces(4 * b)), faces(h0))
    np.testing.assert_array_equal(lr.density(got_e, got_b), faces(h1))
    flux = m * (a.T @ b1)
    assert not (h1 - h0 + c @ flux + a @ (m * j)).any()
    for r in (1, 2, 4):
        mask = np.zeros((n, n), dtype=object)
        lo, hi = n // 2 - r, n // 2 + r
        mask[lo:hi, lo:hi] = 1
        boundary = edges(c.T @ mask.ravel())
        assert np.count_nonzero(boundary) == 8 * r
        expected = tuple(
            sign * edges(flux)[axis][boundary[axis] == sign].sum() for axis, sign in ((1, 1), (0, -1), (1, -1), (0, 1))
        )
        assert tuple(lr.sides(edges(m), faces(b1), r)) == expected
        lr.audit_faces(faces(h0), faces(h1), edges(m), faces(b1), edges(j), r)


def test_local_defects_cannot_cancel():
    zero = np.zeros((12, 12), dtype=object)
    links = np.zeros((2, 12, 12), dtype=object)
    defect = zero.copy()
    defect[2, 3], defect[9, 8] = 1, -1
    assert defect.sum() == 0
    lr.audit_faces(zero, zero, links, zero, links, 4)
    with pytest.raises(ValueError):
        lr.audit_faces(zero, defect, links, zero, links, 4)
