"""Forcing contract: reference rule, exact books, and the NumPy engine agree bit for bit."""

import random

import pytest

from simtheory.contracts import forcing as fc
from simtheory.contracts import lattice_gas as lg

np = pytest.importorskip("numpy")


def _box(seed, h, w, obst=0.05):
    rnd = random.Random(seed)
    return [[(lg.OBSTACLE if rnd.random() < obst else 0) | rnd.randrange(64) for _ in range(w)] for _ in range(h)]


def _totals(rows):
    m = p1 = p2 = 0
    for row in rows:
        for s in row:
            m += lg.mass(s)
            a, b = lg.momentum(s)
            p1 += a
            p2 += b
    return m, p1, p2


@pytest.mark.parametrize("k", range(6))
def test_books_balance_exactly(k):
    rows = _box(k, 12, 17)
    key = fc.key_from_seed(b"force-test")
    new, fired = fc.apply(rows, key, 5, k, fc.threshold_for(0.3))
    m0, a0, b0 = _totals(rows)
    m1, a1, b1 = _totals(new)
    da, db = fc.impulse(fired, k)
    assert fired > 0 and m1 == m0 and (a1, b1) == (a0 + da, b0 + db)
    for r, row in enumerate(rows):  # obstacles untouched, only eligible cells changed
        for q, s in enumerate(row):
            if s & lg.OBSTACLE:
                assert new[r][q] == s


@pytest.mark.parametrize("k,thr,q0,r0", [(0, fc.threshold_for(0.2), 0, 0), (2, fc.threshold_for(0.5), -40, 7),
                                         (5, 0, 3, -3), (3, 1 << 32, 100, 200)])
def test_numpy_engine_bit_exact(k, thr, q0, r0):
    rows = _box(99 + k, 23, 31)
    key = fc.key_from_seed(bytes(range(32)))
    arr = np.array(rows, dtype=np.uint8)
    out, fired, per_row = fc.apply_np(arr, key, 1234, k, thr, q0, r0)
    ref = []
    nref = 0
    for r, row in enumerate(rows):
        ref.append([])
        for q, s in enumerate(row):
            ns, f = fc.apply_cell(s, key, 1234, q + q0, r + r0, k, thr)
            ref[-1].append(ns)
            nref += f
    assert out.tolist() == ref and fired == nref == int(per_row.sum())
    if thr == 0:
        assert fired == 0


def test_draw_vectors_and_rate():
    key = fc.key_from_seed(bytes(32))
    # golden values pin the PRF so other implementations can check themselves
    assert key == 0x79535D99F970A226
    assert [fc.draw(key, 0, 0, 0), fc.draw(key, 1, 2, 3), fc.draw(key, 7, -1, -5)] == [4041329151, 957069786, 507715651]
    thr = fc.threshold_for(0.25)
    n = sum(fc.draw(key, t, q, 0) < thr for t in range(40) for q in range(250))
    assert abs(n / 10000 - 0.25) < 0.02


def test_bad_inputs():
    with pytest.raises(ValueError):
        fc.threshold_for(1.5)
    with pytest.raises(ValueError):
        fc.apply_cell(0, 1, 0, 0, 0, 6, 10)
    with pytest.raises(ValueError):
        fc.apply_np(np.zeros((2, 2), np.uint8), 1, 0, 0, (1 << 32) + 1)


def test_channel_with_contract_forcing_books_exact():
    """A small walled channel driven by the contract: particles fixed, and
    momentum(t) == momentum(0) + forcing impulse - wall impulse at every tick."""
    from simtheory import fast

    rng = np.random.default_rng(3)
    H, W = 10, 48
    arr = np.zeros((H + 2, W), dtype=np.uint8)
    for i in range(6):
        arr |= (rng.random((H + 2, W)) < 0.25).astype(np.uint8) << i
    arr[0, :] = lg.OBSTACLE
    arr[H + 1, :] = lg.OBSTACLE

    def tot(a):
        m = p1 = p2 = 0
        for i, (x, y) in enumerate(lg.OFFSETS):
            n = int(((a >> i) & 1).sum())
            m, p1, p2 = m + n, p1 + x * n, p2 + y * n
        return m, p1, p2

    m0, a0, b0 = tot(arr)
    key, thr, seed = fc.key_from_seed(b"chan"), fc.threshold_for(0.05), bytes(32)
    fa = fb = wa = wb = 0
    for t in range(200):
        bits, _ = fast.tie_bits_lazy(seed, t, arr)
        arr, (i1, i2) = fast.step(arr, bits)
        wa, wb = wa + i1, wb + i2
        arr, fired, _ = fc.apply_np(arr, key, t, 0, thr)
        da, db = fc.impulse(fired, 0)
        fa, fb = fa + da, fb + db
        assert tot(arr) == (m0, a0 + fa - wa, b0 + fb - wb)
    assert fa > 0


@pytest.mark.parametrize("k", range(6))
def test_crop_equals_whole_all_directions(k):
    """A verifier recomputing a sub-box (with its origin) gets exactly the whole-box result there."""
    rows = _box(500 + k, 20, 26)
    key = fc.key_from_seed(b"crop")
    thr = fc.threshold_for(0.4)
    arr = np.array(rows, dtype=np.uint8)
    whole, _, per_row = fc.apply_np(arr, key, 77, k, thr, -9, 4)
    sub, fired, _ = fc.apply_np(arr[5:13, 7:19], key, 77, k, thr, -9 + 7, 4 + 5)
    assert np.array_equal(sub, whole[5:13, 7:19])
    changed = (whole != arr).sum(axis=1)
    assert np.array_equal(changed, per_row)  # independent per-row count


def test_rejects_noncanonical_inputs():
    for bad in (True, 0.5, 2**32 + 1, -1):
        with pytest.raises(ValueError):
            fc.apply_cell(1 << 3, 1, 0, 0, 0, 0, bad)
    with pytest.raises(ValueError):
        fc.apply_cell(1 << 3, 1, 0, 1 << 63, 0, 0, 10)
    with pytest.raises(ValueError):
        fc.apply_np(np.zeros((2, 2), np.uint8), 1, -1, 0, 10)


def test_prf_low_correlation():
    key = fc.key_from_seed(b"corr")
    d = np.array([[fc.draw(key, t, q, 0) for q in range(200)] for t in range(30)], dtype=float) / 2**32
    assert abs(d.mean() - 0.5) < 0.02
    for a, b in ((d[:, 1:], d[:, :-1]), (d[1:, :], d[:-1, :])):  # spatial and temporal lag-1
        assert abs(np.corrcoef(a.ravel(), b.ravel())[0, 1]) < 0.05
