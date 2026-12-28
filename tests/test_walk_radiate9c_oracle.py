"""Small, deterministic XB-9c oracles using oriented boundary matrices."""

import pytest

np = pytest.importorskip("numpy")

from experiments import walk_radiate9c as run


def incidence(n):
    """Row-major sites and faces. Edges are all horizontal, then all vertical."""
    size = n * n
    grad = np.zeros((2 * size, size))
    face = np.zeros((size, 2 * size))
    for p in range(size):
        y, x = divmod(p, n)
        right = y * n + (x + 1) % n
        up = (p + n) % size
        grad[p, [p, right]] = (-1, 1)
        grad[p + size, [p, up]] = (-1, 1)
        face[p, [p, right + size, up, p + size]] = (1, 1, -1, -1)
    return grad, face


def test_split_recovers_known_components_including_seams_and_nyquist():
    n = 8
    grad, face = incidence(n)
    k = np.arange(n * n)
    longitudinal = (grad @ ((k * k + 3) % 13)).reshape(2, n, n)
    transverse = (face.T @ (k % 7 + (-1.0) ** k)).reshape(2, n, n)
    harmonic = np.array([2.5, -1.25])[:, None, None]
    expected = longitudinal, transverse, harmonic
    for actual, target in zip(run.split(sum(expected)), expected, strict=True):
        assert actual.shape == target.shape
        np.testing.assert_allclose(actual, target, rtol=0, atol=1e-12)


def test_corner_faces_each_supply_two_distinct_edges():
    # [-2,2)^2 has NE and SW corner faces at indices (5,5) and (2,2).
    b = np.zeros((8, 8))
    b[5, 5], b[2, 2] = 2, 6
    m = np.zeros((2, 8, 8))
    m[1, 5, 6], m[0, 6, 5] = 2, 3
    m[1, 2, 2], m[0, 2, 2] = 5, 7
    sides, shared = run.contour(m, b, 2)
    np.testing.assert_array_equal(sides, [2, -3, -15, 21])
    np.testing.assert_array_equal(np.sort(shared), [0] * 12 + [1, 1, 3, 3])


def test_forced_step_and_facewise_balance():
    n = 10
    _, face = incidence(n)
    touch = abs(face)
    k = np.arange(2 * n * n, dtype=float)
    e = (7 * k + 3) % 17 - 8
    j = k**2 % 11 - 5
    b = (k[: n * n] * 3) % 13 - 6
    new_b = b - (face @ e) / 4
    new_e = e + face.T @ new_b - j
    m = (e + new_e) / 2

    def mesh(v):
        return v.reshape((n, n) if v.size == n * n else (2, n, n))

    # Dyadic data and small sums make all the following checks exact.
    got_e, got_b = run.step(mesh(e).copy(), mesh(b).copy(), mesh(j).copy())
    np.testing.assert_array_equal(got_e, mesh(new_e))
    np.testing.assert_array_equal(got_b, mesh(new_b))
    energies = []
    for electric, magnetic in ((e, b), (new_e, new_b)):
        # The magnetic part is 2 b(t-1/2) b(t+1/2).
        next_half = magnetic - (face @ electric) / 4
        h = touch @ (electric**2) / 4 + 2 * magnetic * next_half
        np.testing.assert_array_equal(run.density(mesh(electric), mesh(magnetic)), mesh(h))
        energies.append(h)
    w = touch @ (m * j) / 2
    np.testing.assert_array_equal(run.work(mesh(m), mesh(j)), mesh(w))
    shared = (touch.T @ new_b) / 2
    outward = face @ (m * shared)
    np.testing.assert_array_equal(energies[1] - energies[0] + w, -outward)

    # Interior edges cancel in the oriented sum of the selected face rows.
    for radius in (1, 2, 4):
        square = np.zeros((n, n))
        span = slice(n // 2 - radius, n // 2 + radius)
        square[span, span] = 1
        boundary = face.T @ square.ravel()
        sides, samples = run.contour(mesh(m), mesh(new_b), radius)
        np.testing.assert_array_equal(np.sort(samples), np.sort(shared[boundary != 0]))
        np.testing.assert_equal(sum(sides), square.ravel() @ outward)
